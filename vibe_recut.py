"""Re-render cast additions and reuse the rest of the horizontal edit."""

import argparse
from itertools import groupby
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from render import FPS, locate_ffmpeg
from vibe_story import SCENES


def _encoder():
    try:
        return locate_ffmpeg()
    except RuntimeError:
        # The managed desktop sometimes redirects LOCALAPPDATA into a sandbox.
        portable = Path.home() / 'AppData' / 'Local' / 'Temp' / 'codex-vibe-encoder'
        candidate = next(portable.glob('**/ffmpeg*.exe'), None)
        if candidate is None:
            raise
        return str(candidate)


def _ffmpeg(executable, *arguments, cwd=None):
    result = subprocess.run(
        [executable, '-hide_banner', '-v', 'error', *arguments],
        cwd=cwd, capture_output=True, encoding='utf-8', errors='replace',
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f'FFmpeg returned {result.returncode}.')
    return result.stdout


def _packet_crc(executable, path, stream):
    result = _ffmpeg(executable, '-i', str(path), '-map', f'0:{stream}:0', '-c', 'copy', '-f', 'framecrc', '-')
    time_base = next(line.split(':', 1)[1].strip() for line in result.splitlines() if line.startswith('#tb '))
    records = [tuple(part.strip() for part in line.split(','))
               for line in result.splitlines() if line and not line.startswith('#')]
    return time_base, records


def _presentation_timing(executable, path):
    time_base, records = _packet_crc(executable, path, 'v')
    return time_base, sorted((int(packet[2]), int(packet[3])) for packet in records)


def _audio_sha256(executable, path):
    return _ffmpeg(executable, '-i', str(path), '-map', '0:a:0', '-c:a', 'copy', '-f', 'hash', '-hash', 'sha256', '-').strip()


def _blocks(changed):
    frame = 0
    for should_render, chunk in groupby(SCENES, key=lambda item: item['id'] in changed):
        scenes = tuple(chunk)
        count = sum(round(scene['duration'] * FPS) for scene in scenes)
        yield should_render, frame, frame + count, scenes
        frame += count


def _render_block(executable, path, scenes, frame):
    from vibe_render import SIZE, render_frame

    width, height = SIZE
    scene_times = []
    end = 0
    for scene in scenes:
        scene_times.append(f'{end / FPS:.9f}')
        end += round(scene['duration'] * FPS)
    command = [executable, '-hide_banner', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{width}x{height}', '-r', str(FPS), '-i', 'pipe:0', '-an',
               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'fast', '-crf', '17',
               '-threads', '4', '-force_key_frames', ','.join(scene_times), str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        assert encoder.stdin is not None
        try:
            for scene in scenes:
                print(f'{frame / FPS:6.2f}s  {scene["title"]}', flush=True)
                for local in range(round(scene['duration'] * FPS)):
                    image = render_frame(scene, frame, local / FPS)
                    encoder.stdin.write(image.tobytes())
                    frame += 1
        except BaseException:
            encoder.terminate()
            raise
        finally:
            encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f'An updated video segment could not be encoded: {path.name}')


def recut(source, output, changed, *, title=None):
    if source == output:
        raise ValueError('Choose an output distinct from the source video.')
    if not changed:
        raise ValueError('No scenes with cast additions were identified.')
    unknown = set(changed) - {scene['id'] for scene in SCENES}
    if unknown:
        raise ValueError(f'Unknown scene IDs: {sorted(unknown)}')

    executable = _encoder()
    blocks = list(_blocks(changed))
    expected_timing = _presentation_timing(executable, source)
    expected_frames = blocks[-1][2]
    if len(expected_timing[1]) != expected_frames:
        raise RuntimeError('Source frame count differs from the horizontal scene timeline.')
    audio_hash = _audio_sha256(executable, source)
    source_audio = _packet_crc(executable, source, 'a')
    output.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix='.vibe-recut-', dir=output.parent) as temporary:
        folder = Path(temporary)
        cut_times = ','.join(f'{start / FPS:.9f}' for _, start, _, _ in blocks[1:])
        if cut_times:
            _ffmpeg(executable, '-i', str(source), '-map', '0:v:0', '-c:v', 'copy',
                    '-f', 'segment', '-segment_times', cut_times, '-segment_time_delta', '0.020833',
                    '-reset_timestamps', '1', 'source-%02d.mp4', cwd=folder)
        else:
            _ffmpeg(executable, '-i', str(source), '-map', '0:v:0', '-c:v', 'copy', 'source-00.mp4', cwd=folder)

        originals = sorted(folder.glob('source-*.mp4'))
        if len(originals) != len(blocks):
            raise RuntimeError('Source does not contain all scene-boundary keyframes required for this recut.')
        entries = []
        for index, ((render, start, end, scenes), original) in enumerate(zip(blocks, originals)):
            if len(_presentation_timing(executable, original)[1]) != end - start:
                raise RuntimeError(f'Source segment at {start / FPS:.3f}s has an unexpected frame count.')
            segment = original
            if render:
                segment = folder / f'updated-{index:02d}.mp4'
                _render_block(executable, segment, scenes, start)
            entries.extend([f"file '{segment.name}'", f'duration {(end-start)/FPS:.9f}'])

        listing = folder / 'concat.txt'
        listing.write_text('\n'.join(entries) + '\n', encoding='ascii')
        partial = folder / 'result.mp4'
        metadata = ['-metadata', f'title={title}'] if title else []
        _ffmpeg(executable, '-f', 'concat', '-safe', '0', '-i', listing.name, '-i', str(source),
                '-map', '0:v:0', '-map', '1:a:0', '-map_metadata', '1', '-c', 'copy',
                *metadata, '-movflags', '+faststart', partial.name, cwd=folder)

        if _presentation_timing(executable, partial) != expected_timing:
            raise RuntimeError('The assembled MP4 has different video presentation timestamps than the source.')
        if _audio_sha256(executable, partial) != audio_hash or _packet_crc(executable, partial, 'a') != source_audio:
            raise RuntimeError('The assembled MP4 does not preserve the original audio packets and timing.')
        _ffmpeg(executable, '-xerror', '-i', str(partial), '-map', '0:v:0', '-f', 'null', '-')
        partial.replace(output)
    print(f'{output} ({expected_frames} frames, audio {audio_hash})', flush=True)


def main():
    from vibe_cast import PLACEMENTS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--scenes', nargs='+', help='Scene IDs to render. Defaults to cast additions.')
    parser.add_argument('--title')
    args = parser.parse_args()
    recut(args.source.resolve(strict=True), args.output.resolve(),
          set(args.scenes or PLACEMENTS), title=args.title)


if __name__ == '__main__':
    main()
