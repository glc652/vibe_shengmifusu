"""Render the editable subtitle-led animation to H.264/AAC MP4."""

import argparse
from functools import lru_cache
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from early_diagrams import draw_early
from late_diagrams import draw_late
from story import CHAPTERS, SCENES


WIDTH, HEIGHT, FPS = 720, 1280, 24
ROOT = Path(__file__).resolve().parent
WINDOWS_FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
INK = "#E6E2D7"
QUIET = "#9AA7AC"
RED = "#A63B42"
GOLD = "#B59A64"
PANEL = "#12161C"
STAGE_WIDTH, STAGE_HEIGHT = 670, 690
STAGE_ORIGIN = (25, 224)
STAGE_MASK = Image.new("L", (STAGE_WIDTH, STAGE_HEIGHT))
ImageDraw.Draw(STAGE_MASK).rectangle((15, 15, STAGE_WIDTH - 16, STAGE_HEIGHT - 16), fill=255)
STAGE_MASK = STAGE_MASK.filter(ImageFilter.GaussianBlur(8))


@lru_cache(maxsize=None)
def font(size, face="msyh.ttc"):
    return ImageFont.truetype(str(WINDOWS_FONTS / face), size)


def ease(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def blend(low, high, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(low, high))


def make_background():
    x = np.linspace(-1, 1, WIDTH, dtype=np.float32)[None, :]
    y = np.linspace(-1, 1, HEIGHT, dtype=np.float32)[:, None]
    shade = np.maximum(0, 1.0 - (0.72 * x**2 + 0.78 * y**2))
    grain = np.random.default_rng(42).integers(0, 4, (HEIGHT, WIDTH))
    pixels = np.stack([base + shade * 6 + grain for base in (11, 14, 20)], axis=2)
    image = Image.fromarray(pixels.astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(image)
    for gx in range(54, WIDTH - 35, 24):
        for gy in range(259, 892, 24):
            draw.point((gx, gy), fill="#282F39")
    draw.rounded_rectangle((24, 38, 696, 1242), radius=11, outline="#252C34", width=1)
    return image


BACKGROUND = make_background()
TOTAL_FRAMES = sum(round(item["duration"] * FPS) for item in SCENES)
CHAPTER_STARTS = {}
_offset = 0
for _scene in SCENES:
    CHAPTER_STARTS.setdefault(_scene["chapter"], _offset)
    _offset += round(_scene["duration"] * FPS)


def draw_cover(draw, scene, time):
    closing = scene["id"] == "outro"
    reveal = ease(time / (0.37 * scene["duration"]))
    focus = (360, 478)
    for step in range(6):
        scale = 1 - step * 0.115
        w = (285 * scale) * (0.84 + 0.16 * reveal)
        h = (239 * scale) * (0.9 + 0.10 * reveal)
        color = blend((45, 54, 64), (88, 55, 56), step / 5)
        draw.rectangle((focus[0] - w, focus[1] - h, focus[0] + w, focus[1] + h), outline=color, width=2)
    for a, b in (((75, 240), (239, 377)), ((645, 240), (481, 377)), ((75, 716), (239, 576)), ((645, 716), (481, 576))):
        draw.line((a, b), fill="#374353", width=2)
    draw.rectangle((301, 361, 419, 578), fill="#0D1016", outline="#62646B", width=3)
    pulse = max(ease(1 - abs(time - beat) / 0.24) for beat, _ in scene["sound"])
    seam = blend((71, 40, 48), (210, 88, 91), pulse)
    draw.line((360, 373, 360, 570), fill=seam, width=3)
    if closing:
        draw.text((360, 754), "原著  佛前献花", font=font(25), fill=QUIET, anchor="mm")
    else:
        draw.rectangle((58, 614, 662, 867), fill="#11151B")
        draw.text((360, 694), "神秘复苏", font=font(102, "Dengb.ttf"), fill=INK, anchor="mm")
        draw.line((327, 765, 393, 765), fill=RED, width=3)
        draw.text((360, 811), "从七中敲门到六十年后", font=font(30), fill=QUIET, anchor="mm")
        draw.text((360, 975), "全书剧情  ·  含结局", font=font(24), fill=INK, anchor="mm")
        draw.text((360, 1030), "原著  佛前献花", font=font(21), fill=QUIET, anchor="mm")


def draw_header(draw, current):
    draw.line((49, 86, 79, 86), fill=RED, width=3)
    draw.text((94, 86), current["chapter"], font=font(22), fill=QUIET, anchor="lm")
    draw.text((669, 86), "神秘复苏", font=font(22, "Dengb.ttf"), fill=INK, anchor="rm")
    draw.line((48, 121, 672, 121), fill="#333B44", width=1)
    size = 52
    title = current["title"]
    while font(size, "Dengb.ttf").getlength(title) > 608:
        size -= 1
    draw.text((48, 170), title, font=font(size, "Dengb.ttf"), fill=INK, anchor="lm")


def draw_caption(draw, scene, time):
    # Equal spacing lets the scene author specify a second caption using |.
    block_length = scene["duration"] / len(scene["captions"])
    index = min(len(scene["captions"]) - 1, int(time / block_length))
    caption = scene["captions"][index]
    if not caption:
        return
    fade = ease((time - index * block_length) / 0.16)
    draw.rectangle((45, 938, 675, 1106), fill=PANEL)
    draw.line((45, 938, 675, 938), fill="#39404A", width=1)
    draw.line((45, 938, 79, 938), fill=GOLD if scene["chapter"] == CHAPTERS[-1] else RED, width=3)
    face = "simsun.ttc" if scene["id"] == "paper" else "msyh.ttc"
    size = 35 if scene["id"] == "paper" else 34
    lines = caption.splitlines()
    while max(font(size, face).getlength(line) for line in lines) > 582:
        size -= 1
    fill = blend((156, 158, 154), (239, 234, 221), fade)
    line_height = max(48, size + 15)
    for i, line in enumerate(lines):
        draw.text((360, 1025 + 8 * (1 - fade) + (i - (len(lines) - 1) / 2) * line_height), line,
                  font=font(size, face), fill=fill, anchor="mm")


def draw_progress(draw, chapter, frame_number):
    left, right, y = 47, 673, 1169
    count = len(CHAPTERS)
    for i, label in enumerate(CHAPTERS):
        slot_left = left + (right - left) * i / count
        slot_right = left + (right - left) * (i + 1) / count - 4
        start = CHAPTER_STARTS[label]
        end = CHAPTER_STARTS[CHAPTERS[i + 1]] if i + 1 < count else TOTAL_FRAMES
        progress = min(1, max(0, (frame_number - start) / max(1, end - start)))
        draw.line((slot_left, y, slot_right, y), fill="#353C45", width=2)
        if progress:
            draw.line((slot_left, y, slot_left + progress * (slot_right - slot_left), y), fill=GOLD if i == count - 1 else RED, width=3)
        draw.text(((slot_left + slot_right) / 2, 1204), label, font=font(16),
                  fill=INK if label == chapter else "#818C95", anchor="mm")


def emphasize_impact(image, scene, time):
    strength = max(
        (ease(1 - (time - at) / 0.32) for at, effect in scene["sound"]
         if effect in ("impact", "glass", "rewind") and at <= time < at + 0.32),
        default=0,
    )
    if not strength:
        return
    zoom = 1 + 0.065 * strength
    x, y = STAGE_ORIGIN
    margin_x = STAGE_WIDTH * (1 - 1 / zoom) / 2
    margin_y = STAGE_HEIGHT * (1 - 1 / zoom) / 2
    stage = image.transform(
        (STAGE_WIDTH, STAGE_HEIGHT), Image.Transform.EXTENT,
        (x + margin_x, y + margin_y, x + STAGE_WIDTH - margin_x, y + STAGE_HEIGHT - margin_y),
        Image.Resampling.BICUBIC,
    )
    image.paste(stage, STAGE_ORIGIN, STAGE_MASK)


def render_frame(scene, frame_number, time):
    image = BACKGROUND.copy()
    draw = ImageDraw.Draw(image)
    scene_id = scene["id"]
    if scene_id in ("intro", "outro"):
        draw_cover(draw, scene, time)
    else:
        draw_header(draw, scene)
        if scene["chapter"] in CHAPTERS[:3]:
            draw_early(draw, scene_id, time, scene["duration"])
        else:
            draw_late(draw, scene_id, time, scene["duration"])
        emphasize_impact(image, scene, time)
    draw_caption(draw, scene, time)
    draw_progress(draw, scene["chapter"], frame_number)
    return image


def locate_ffmpeg():
    candidates = [os.environ.get("FFMPEG_BINARY"), shutil.which("ffmpeg")]
    temp_roots = [Path(tempfile.gettempdir())]
    if local_app_data := os.environ.get("LOCALAPPDATA"):
        temp_roots.append(Path(local_app_data) / "Temp")
    for root in temp_roots:
        candidates.extend(sorted((root / "codex-vibe-encoder").glob("**/ffmpeg*.exe")))
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as exc:
        raise RuntimeError("Install FFmpeg or set FFMPEG_BINARY to its executable.") from exc
    return get_ffmpeg_exe()


def render_video(destination, scenes, *, frame_renderer=render_frame, size=(WIDTH, HEIGHT),
                 audio_builder=None, audio_source=None, title="神秘复苏｜全书剧情快剪版"):
    if audio_source is None and audio_builder is None:
        from audio import build_audio

        audio_builder = build_audio

    ffmpeg = locate_ffmpeg()
    width, height = size
    destination = destination.resolve()
    partial = destination.with_name(f"{destination.stem}.partial.mp4")
    with tempfile.TemporaryDirectory(prefix="vibe-render-") as temp:
        bed = audio_source
        audio_options = ["-c:a", "copy"]
        duration_options = []
        if bed is None:
            bed = Path(temp) / "soundtrack.wav"
            audio_builder(bed, scenes)
            audio_options = ["-c:a", "aac", "-b:a", "192k"]
            duration_options = ["-shortest"]
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
            "-r", str(FPS), "-i", "pipe:0", "-i", str(bed),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "17",
            "-threads", "4",
            *audio_options, "-movflags", "+faststart",
            "-metadata", f"title={title}", *duration_options, str(partial),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
            frame = 0
            try:
                for scene in scenes:
                    print(f"{frame / FPS:6.1f}s  {scene['title'] or scene['id']}", flush=True)
                    for local in range(round(scene["duration"] * FPS)):
                        process.stdin.write(frame_renderer(scene, frame, local / FPS).tobytes())
                        frame += 1
            finally:
                process.stdin.close()
            if process.wait() != 0:
                raise RuntimeError("FFmpeg did not complete the MP4 export.")
        partial.replace(destination)
    print(f"{destination} ({frame / FPS:.2f}s)", flush=True)


def render_music(destination, scenes, *, audio_builder=None, title="神秘复苏｜快剪配乐"):
    if audio_builder is None:
        from audio import build_audio

        audio_builder = build_audio

    destination = destination.resolve()
    partial = destination.with_name(f"{destination.stem}.partial.mp3")
    with tempfile.TemporaryDirectory(prefix="vibe-music-") as temp:
        bed = Path(temp) / "music.wav"
        audio_builder(bed, scenes, include_effects=False)
        subprocess.run([
            locate_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(bed),
            "-c:a", "libmp3lame", "-b:a", "256k", "-metadata", f"title={title}",
            str(partial),
        ], check=True)
        partial.replace(destination)
    print(destination, flush=True)


def render_contact_sheet(destination):
    cell_w, cell_h, columns = 180, 320, 7
    rows = (len(SCENES) + columns - 1) // columns
    sheet = Image.new("RGB", (cell_w * columns, cell_h * rows), "#0B0D12")
    frame = 0
    for index, scene in enumerate(SCENES):
        when = scene["duration"] * 0.64
        thumbnail = render_frame(scene, frame + round(when * FPS), when).resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(thumbnail, (index % columns * cell_w, index // columns * cell_h))
        frame += round(scene["duration"] * FPS)
    sheet.save(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "神秘复苏-Vibe大赏-快剪版.mp4")
    parser.add_argument("--first", type=int, help="Render only this many opening shots.")
    parser.add_argument("--contact-sheet", type=Path, help="Save a frame from each shot and exit.")
    parser.add_argument("--music-only", type=Path, help="Export the score alone as MP3 and exit.")
    args = parser.parse_args()
    if args.contact_sheet:
        render_contact_sheet(args.contact_sheet)
    elif args.music_only:
        render_music(args.music_only, SCENES[:args.first])
    else:
        render_video(args.output, SCENES[:args.first])


if __name__ == "__main__":
    main()
