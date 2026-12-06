"""Original, fixed-tempo score for the subtitle-led cut."""

from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import wave

import numpy as np

from audio import EFFECT_LENGTHS, SAMPLE_RATE, TAU, _add, _decay, _effect, _frequency, _noise, _sine, _time


BPM = 144
BEAT = 60 / BPM
STEP = BEAT / 4
BAR = 4 * BEAT

# These harmonies carry the film's recurring motif through a continuous beat grid.
HARMONY = (
    (42, (0, 3, 7, 14)),
    (38, (0, 4, 7, 11)),
    (47, (0, 3, 7, 14)),
    (37, (0, 3, 7, 13)),
)
MOTIF = (
    ((0, 0), (4, 7), (7, 3), (10, 14), (12, 7)),
    ((2, 0), (6, 11), (8, 4), (11, 7), (14, 11)),
    ((0, 7), (4, 14), (6, 3), (9, 7), (13, 0)),
    ((0, 3), (3, 7), (6, 13), (10, 7), (14, 3)),
)

# Strength of bass, drums, lead, and sustained harmony across the recap.
ARRANGEMENT = (
    (1.00, 0.74, 0.90, 0.71),
    (1.06, 0.93, 1.00, 0.84),
    (0.96, 0.87, 1.03, 0.78),
    (0.82, 0.81, 1.02, 0.76),
    (0.68, 0.61, 0.97, 1.06),
    (1.19, 1.08, 1.05, 0.89),
    (0.44, 0.44, 1.00, 1.17),
)


def _taper(t, duration, seconds):
    return np.clip((duration - t) / seconds, 0, 1)


@lru_cache(maxsize=48)
def _bass(note, steps):
    duration = steps * STEP
    t = _time(round(duration * SAMPLE_RATE))
    fundamental = _frequency(note)
    body = 0.77 * _sine(t, fundamental / 2) + 0.66 * _sine(t, fundamental)
    body += 0.22 * _sine(t, fundamental * 2) + 0.15 * _sine(t, fundamental * 3)
    return body * _decay(t, 0.013, 0.41) * _taper(t, duration, 0.049)


@lru_cache(maxsize=48)
def _plucked(note):
    duration = 0.48
    t = _time(round(duration * SAMPLE_RATE))
    frequency = _frequency(note)
    phase = TAU * frequency * t
    harmonics = np.sin(phase + 0.43 * np.exp(-t / 0.085) * np.sin(phase * 2))
    harmonics += 0.37 * _sine(t, frequency * 2.004) + 0.15 * _sine(t, frequency * 3.011)
    return harmonics * _decay(t, 0.009, 0.18) * _taper(t, duration, 0.085)


@lru_cache(maxsize=24)
def _pad(note):
    duration = BAR + 0.26
    t = _time(round(duration * SAMPLE_RATE))
    frequency = _frequency(note)
    phase = TAU * t * frequency + 0.38 * _sine(t, 0.79)
    pad = 0.76 * np.sin(phase) + 0.31 * _sine(t, frequency * 1.003)
    pad += 0.18 * _sine(t, frequency * 2.003)
    envelope = np.minimum(t / 0.19, 1) * _taper(t, duration, 0.34)
    sidechain = 0.66 + 0.34 * (1 - np.exp(-(t % BEAT) / 0.17))
    return pad * envelope * sidechain


def _drums(rng):
    t = _time(round(0.33 * SAMPLE_RATE))
    phase = TAU * (45 * t + 1.87 * (1 - np.exp(-t / 0.024)))
    kick = (np.sin(phase) + 0.28 * np.sin(phase * 2)) * _decay(t, 0.003, 0.12) * _taper(t, 0.33, 0.05)

    t = _time(round(0.25 * SAMPLE_RATE))
    snare = 0.84 * _noise(rng, len(t), 470, 5700) * _decay(t, 0.003, 0.065)
    snare += 0.36 * _sine(t, 176) * _decay(t, 0.002, 0.043)

    t = _time(round(0.16 * SAMPLE_RATE))
    hats = [_noise(rng, len(t), 2100, 9800) * _decay(t, 0.002, length)
            for length in (0.026, 0.049)]
    return kick, snare, hats


def _compose(track, chapter_starts, rng):
    kick, snare, hats = _drums(rng)
    duration = len(track) / SAMPLE_RATE
    for bar, current in enumerate(np.arange(0.0, duration, BAR)):
        index = min(bisect_right(chapter_starts, current + BEAT) - 1, len(ARRANGEMENT) - 1)
        bass_level, drum_level, lead_level, pad_level = ARRANGEMENT[index]
        chord = (bar // 2) % len(HARMONY)
        root, intervals = HARMONY[chord]

        def at(step, offset=0.0):
            return round((current + step * STEP + offset) * SAMPLE_RATE)

        for interval, pan in zip(intervals, (-0.53, 0.46, -0.19, 0.33)):
            _add(track, at(0), _pad(root + 12 + interval), 0.035 * pad_level, pan)

        bass_pattern = ((0, 0, 3.8), (4, 0, 2.9), (7, 0, 1.6), (10, 12, 1.8), (12, 0, 3.2))
        if bar % 2:
            bass_pattern = ((0, 0, 3.8), (4, 0, 2.8), (7, 0, 1.4), (10, 0, 1.6), (12, 7, 2.8), (15, 0, 1.1))
        for step, pitch, length in bass_pattern:
            _add(track, at(step, 0.004), _bass(root + pitch, length), 0.123 * bass_level)

        for step, strength in ((0, 1), (6, 0.81), (10, 0.76), (12, 0.93)):
            _add(track, at(step), kick, 0.155 * strength * drum_level)
        _add(track, at(8, 0.011), snare, 0.185 * drum_level, 0.1)
        if bar % 4 == 3:
            _add(track, at(15, 0.008), snare, 0.071 * drum_level, -0.18)
        for step in (2, 4, 6, 7, 10, 12, 14, 15):
            performance = 1 if step in (2, 6, 10, 14) else 0.53
            _add(track, at(step, 0.007), hats[(step // 2) % 2], 0.086 * drum_level * performance,
                 pan=-0.31 if step % 4 else 0.28)

        for step, degree in MOTIF[chord]:
            pitch = root + 24 + degree
            pan = -0.38 if (step // 2) % 2 else 0.32
            pluck = _plucked(pitch)
            _add(track, at(step, 0.017), pluck, 0.107 * lead_level, pan)
            _add(track, at(step + 3, 0.018), pluck, 0.028 * lead_level, -pan)
        if bar % 8 == 7 or index == len(ARRANGEMENT) - 1:
            _add(track, at(13, 0.004), _plucked(root + intervals[1] + 36), 0.041 * lead_level, 0.22)


def _scene_effects(track, scenes, starts):
    rng = np.random.default_rng(22648)
    chime_count = 0
    for index, scene in enumerate(scenes):
        for offset, name in scene.get("sound", ()):
            local = float(offset)
            if name not in EFFECT_LENGTHS or not 0 <= local < float(scene["duration"]):
                continue
            start = int(starts[index] + round(local * SAMPLE_RATE))
            if name in ("knock", "chime", "cut", "impact"):
                before = max(0, start - round(0.047 * SAMPLE_RATE))
                after = min(len(track), start + round(0.22 * SAMPLE_RATE))
                t = (np.arange(before, after, dtype=np.float32) - start) / SAMPLE_RATE
                width = np.where(t < 0, 0.025, 0.107)
                track[before:after] *= (1 - 0.24 * np.exp(-(t / width) ** 2))[:, None]
            pan = 0 if name in ("knock", "pulse", "impact") else (-0.16 if index % 2 else 0.16)
            level = 0.91 if name in ("knock", "impact", "chime") else 0.81
            _add(track, start, _effect(name, rng, chime_count), gain=level, pan=pan)
            chime_count += name == "chime"


def build_cinematic_audio(path: Path, scenes: list[dict], *, include_effects: bool = True) -> None:
    """Write a 48 kHz stereo WAV with the complete score or its music stem."""
    durations = [float(scene["duration"]) for scene in scenes]
    starts = np.rint(np.cumsum([0.0, *durations]) * SAMPLE_RATE).astype(np.int64)
    track = np.zeros((int(starts[-1]), 2), dtype=np.float32)
    chapter_starts = [starts[index] / SAMPLE_RATE for index, scene in enumerate(scenes)
                      if index == 0 or scene.get("chapter") != scenes[index - 1].get("chapter")]
    _compose(track, chapter_starts, np.random.default_rng(45219))
    if include_effects:
        _scene_effects(track, scenes, starts)

    fade = min(len(track), round(1.0 * SAMPLE_RATE))
    if fade:
        track[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)[:, None]
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        for start in range(0, len(track), 5 * SAMPLE_RATE):
            segment = track[start:start + 5 * SAMPLE_RATE]
            mastered = 0.86 * np.tanh(segment * (1.63 / 0.86))
            out.writeframesraw(np.rint(mastered * 32767).astype("<i2").tobytes())
