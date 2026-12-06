"""Original score and effect synthesis for the visual recap."""

import wave
from itertools import groupby
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt


SAMPLE_RATE = 48_000
TAU = 2 * np.pi
# Root, BPM, chord intervals, repeating lead steps, and percussion intensity.
CUES = (
    (38, 120, (0, 3, 7), (0, None, 7, 3, None, 10, 7, None), 0.86),
    (38, 124, (0, 3, 8), (0, 7, None, 3, 8, None, 7, 3), 0.94),
    (36, 124, (0, 3, 7), (0, None, 7, 10, None, 12, 7, None), 0.91),
    (38, 126, (0, 3, 7, 10), (0, 3, 7, None, 10, 7, None, 3), 0.98),
    (34, 126, (0, 4, 7), (7, None, 4, 7, None, 12, 7, 4), 0.95),
    (38, 134, (0, 3, 7), (0, 7, 3, 10, 7, 12, 10, 7), 1.18),
    (38, 112, (0, 5, 7, 12), (7, None, 5, None, 12, 7, 5, None), 0.71),
)
EFFECT_LENGTHS = {
    "knock": 0.66, "pulse": 1.12, "latch": 0.55, "glass": 1.18,
    "rewind": 1.20, "impact": 1.27, "brake": 1.38, "windup": 1.00,
    "bell": 2.00, "paper": 0.78, "soil": 0.9, "tide": 2.45,
    "chime": 1.30, "cut": 0.41, "keys": 0.69,
}


def _time(samples):
    return np.arange(samples, dtype=np.float32) / SAMPLE_RATE


def _frequency(midi_note):
    return 440 * 2 ** ((midi_note - 69) / 12)


def _sine(t, frequency):
    return np.sin(TAU * frequency * t)


def _sweep(t, start, end, duration):
    return np.sin(TAU * (start * t + (end - start) * t ** 2 / (2 * duration)))


def _decay(t, attack, decay):
    return np.minimum(t / attack, 1) * np.exp(-t / decay)


def _bump(t, center, width):
    return np.exp(-((t - center) / width) ** 2)


def _noise(rng, samples, low, high):
    coeffs = butter(2, (low, high), btype="bandpass", fs=SAMPLE_RATE, output="sos")
    return sosfilt(coeffs, rng.standard_normal(samples, dtype=np.float32)).astype(np.float32)


def _add(track, start, signal, gain=1, pan=0):
    size = min(len(signal), len(track) - start)
    if size <= 0:
        return
    track[start:start + size, 0] += signal[:size] * (gain * (1 - 0.6 * pan))
    track[start:start + size, 1] += signal[:size] * (gain * (1 + 0.6 * pan))


def _percussion(rng):
    kick_t = _time(round(0.30 * SAMPLE_RATE))
    kick_phase = TAU * (46 * kick_t + 2.25 * (1 - np.exp(-kick_t / 0.026)))
    kick = np.sin(kick_phase) * _decay(kick_t, 0.003, 0.105) * 0.19
    kick += _sweep(kick_t, 225, 97, 0.30) * _decay(kick_t, 0.002, 0.038) * 0.045
    kick *= np.minimum((0.30 - kick_t) / 0.045, 1)

    snare_t = _time(round(0.27 * SAMPLE_RATE))
    snare = _noise(rng, len(snare_t), 390, 4850) * _decay(snare_t, 0.003, 0.049) * 0.22
    snare += _sine(snare_t, 182) * _decay(snare_t, 0.002, 0.035) * 0.074

    hat_t = _time(round(0.15 * SAMPLE_RATE))
    hat = _noise(rng, len(hat_t), 2300, 8700) * _decay(hat_t, 0.0018, 0.027) * 0.104
    return kick, snare, hat


def _lead_note(midi_note, beat):
    duration = 1.20 * beat
    t = _time(round(duration * SAMPLE_RATE))
    frequency = _frequency(midi_note)
    phase = TAU * t * frequency
    transient = np.exp(-t / 0.07)
    lead = np.sin(phase + 0.48 * transient * np.sin(2 * phase))
    lead += _sine(t, frequency * 2.002) * 0.29
    lead += _sine(t, frequency * 3.001) * 0.17 * transient
    envelope = _decay(t, 0.012, 0.29 * beat) * np.minimum((duration - t) / 0.060, 1)
    return lead * envelope


def _bass_note(midi_note, beat):
    duration = 1.45 * beat
    t = _time(round(duration * SAMPLE_RATE))
    frequency = _frequency(midi_note)
    bass = _sine(t, frequency) + 0.44 * _sine(t, frequency * 2)
    bass += 0.23 * _sine(t, frequency * 3) + 0.13 * _sine(t, frequency * 4)
    envelope = _decay(t, 0.012, beat * 0.54) * np.minimum((duration - t) / 0.073, 1)
    return bass * envelope


def _score(track, cue_index, rng):
    root, bpm, intervals, melody, energy = CUES[min(cue_index, len(CUES) - 1)]
    beat = 60 / bpm
    t = _time(len(track))
    duration = len(track) / SAMPLE_RATE
    swell = 0.83 + 0.10 * _sine(t, 0.13) + 0.07 * _sine(t, 0.37)
    groove = 0.56 + 0.44 * (1 - np.exp(-(t % beat) / 0.16))

    for voice, interval in enumerate(intervals):
        frequency = _frequency(root + interval + 12)
        phase = 0.4 * _sine(t, 0.13 + 0.028 * voice)
        pad = np.sin(TAU * t * frequency + phase) * 0.033
        pad += _sine(t, frequency * 1.003) * 0.016
        pad += _sine(t, frequency * 2.0005) * 0.011
        pad += _sine(t, frequency * 3.002) * 0.004
        _add(track, 0, pad * swell * groove, pan=(-0.48, 0.51, -0.16, 0.32)[voice])

    kick, snare, hat = _percussion(rng)
    lead = {note: _lead_note(root + 24 + note, beat) for note in set(melody) if note is not None}
    bass = {offset: _bass_note(root + offset, beat) for offset in (0, 7, 12)}
    for index, at in enumerate(np.arange(0.06, duration, beat / 2)):
        start = round(at * SAMPLE_RATE)
        position = index % 8
        if position in (0, 3, 4, 6):
            bass_step = 7 if position == 6 else 12 if position == 3 else 0
            _add(track, start, bass[bass_step], 0.105 * (0.80 + 0.20 * energy))
        if position in (0, 4) or position == 6 and energy > 1:
            _add(track, start, kick, energy * (1.0 if position == 0 else 0.83))
        if position in (2, 6):
            _add(track, start + round(0.010 * SAMPLE_RATE), snare, energy * 0.86, pan=0.13)
        if index % 2 or energy > 1:
            _add(track, start + round(0.015 * SAMPLE_RATE), hat, energy * (0.84 if index % 2 else 0.51), pan=(-0.32 if position < 4 else 0.32))
        note = melody[position]
        if note is not None:
            pan = -0.37 if position < 4 else 0.37
            _add(track, start, lead[note], 0.101 * (0.88 + 0.12 * energy), pan)
            _add(track, start + round(beat * 0.72 * SAMPLE_RATE), lead[note], 0.024, -pan)

    envelope = np.minimum(t / 0.115, 1) * np.minimum((duration - t) / 0.31, 1)
    track *= envelope[:, None]


def _effect(name, rng, cue_number):
    duration = EFFECT_LENGTHS[name]
    t = _time(round(duration * SAMPLE_RATE))
    noise = lambda low, high: _noise(rng, len(t), low, high)
    match name:
        case "knock":
            # A consistent hollow wood tone repeats through the film.
            knock = _sine(t, 119) + 0.42 * _sine(t, 237) + 0.21 * _sine(t, 421)
            signal = knock * _decay(t, 0.0017, 0.09) * 0.24
            signal += noise(390, 1950) * _decay(t, 0.0014, 0.031) * 0.23
            signal += _sine(t, 133) * _bump(t, 0.018, 0.006) * 0.055
        case "pulse":
            signal = _sweep(t, 108, 39, duration) * _decay(t, 0.022, 0.26) * 0.19
            signal += _sine(t, 185) * _bump(t, 0.24, 0.061) * 0.069
        case "latch":
            signal = (noise(480, 3500) + _sine(t, 510) * 0.33) * _bump(t, 0.029, 0.013) * 0.36
            signal += (_sine(t, 147) + 0.35 * noise(80, 900)) * _bump(t, 0.13, 0.042) * 0.18
        case "glass":
            signal = noise(2100, 7900) * _decay(t, 0.004, 0.084) * 0.18
            for frequency, decay, level in ((604, 0.22, 0.047), (890, 0.28, 0.06), (1471, 0.17, 0.055), (2180, 0.11, 0.023)):
                signal += _sine(t, frequency) * _decay(t, 0.006, decay) * level
        case "rewind":
            signal = (_sweep(t, 980, 124, duration) * 0.072 + noise(230, 4300) * 0.125)
            signal *= (0.45 + 0.55 * _sine(t, 19) ** 2) * _bump(t, 0.61, 0.33)
        case "impact":
            signal = _sweep(t, 112, 39, 0.81) * _decay(t, 0.003, 0.24) * 0.25
            signal += noise(100, 2600) * _decay(t, 0.003, 0.13) * 0.25
            signal += _sine(t, 287) * _decay(t, 0.004, 0.17) * 0.07
        case "brake":
            signal = (_sweep(t, 450, 163, duration) * 0.068 + noise(260, 3400) * 0.22)
            signal *= _bump(t, 0.57, 0.29) * (0.71 + 0.29 * _sine(t, 13))
            signal += _sine(t, 71) * _decay(t, 0.044, 0.35) * 0.092
        case "windup":
            signal = _sweep(t, 185, 516, duration) * _bump(t, 0.65, 0.27) * 0.031
            tick_noise = noise(610, 4600)
            for center in (0.07, 0.19, 0.31, 0.43, 0.54, 0.64, 0.73, 0.81):
                signal += tick_noise * _bump(t, center, 0.011) * 0.24
        case "bell":
            signal = (_sine(t, 222) * 0.17 + _sine(t, 333) * 0.085 + _sine(t, 509) * 0.026)
            signal *= _decay(t, 0.012, 0.58)
        case "paper":
            scratch = noise(820, 6500) * 0.16 + noise(160, 1500) * 0.13
            signal = scratch * (_bump(t, 0.115, 0.08) + _bump(t, 0.30, 0.053) * 0.75)
        case "soil":
            rumble = noise(85, 1400) * 0.29 + _sine(t, 70) * 0.06
            signal = rumble * (_bump(t, 0.17, 0.09) + _bump(t, 0.35, 0.12) * 0.61)
        case "tide":
            signal = (noise(93, 2300) * 0.22 + noise(35, 620) * 0.32) * _bump(t, 1.0, 0.66)
            signal += _sine(t, 52) * _bump(t, 1.18, 0.49) * 0.063
        case "chime":
            frequency = (523.25, 587.33, 659.25, 783.99)[cue_number % 4]
            signal = (_sine(t, frequency) * 0.115 + _sine(t, frequency * 2.01) * 0.025)
            signal *= _decay(t, 0.013, 0.26)
        case "cut":
            signal = (noise(800, 6400) + 0.21 * _sweep(t, 415, 110, duration))
            signal *= _decay(t, 0.0023, 0.057) * 0.21
        case "keys":
            signal = np.zeros_like(t)
            clicks = noise(550, 4800) + 0.26 * _sine(t, 265)
            for center in (0.025, 0.091, 0.18, 0.218, 0.336, 0.422):
                signal += clicks * _bump(t, center, 0.009) * 0.16

    taper = np.clip((duration - t) / min(0.16, duration / 4), 0, 1)
    return signal * taper


def _duck(track, start, name):
    before = 0.12 if name == "cut" else 0.065
    after = 0.43 if name == "cut" else 0.30
    left = max(0, start - round(before * SAMPLE_RATE))
    right = min(len(track), start + round(after * SAMPLE_RATE))
    t = (np.arange(left, right, dtype=np.float32) - start) / SAMPLE_RATE
    width = np.where(t < 0, before / 2, after / 2)
    track[left:right] *= (1 - 0.38 * np.exp(-(t / width) ** 2))[:, None]


def build_audio(path: Path, scenes: list[dict], *, include_effects: bool = True) -> None:
    """Write a stereo WAV with the original score and optional scene effects."""
    score_rng = np.random.default_rng(11823)
    starts = np.rint(np.cumsum([0.0, *(float(scene["duration"]) for scene in scenes)]) * SAMPLE_RATE).astype(np.int64)
    track = np.zeros((int(starts[-1]), 2), dtype=np.float32)
    for cue_index, (_, chunk) in enumerate(groupby(enumerate(scenes), key=lambda item: item[1].get("chapter"))):
        indices = [index for index, _ in chunk]
        _score(track[starts[indices[0]]:starts[indices[-1] + 1]], cue_index, score_rng)

    if include_effects:
        effects_rng = np.random.default_rng(20893)
        cues = [(starts[index] + round(float(at) * SAMPLE_RATE), name)
                for index, scene in enumerate(scenes) for at, name in scene.get("sound", ())
                if name in EFFECT_LENGTHS and 0 <= float(at) < float(scene["duration"])]
        for start, name in cues:
            if name in ("knock", "cut", "chime"):
                _duck(track, start, name)

        chime_count = 0
        for index, (start, name) in enumerate(cues):
            pan = 0 if name in ("knock", "pulse", "impact") else (0.19 if index % 2 else -0.19)
            _add(track, start, _effect(name, effects_rng, chime_count), pan=pan)
            if name == "chime":
                chime_count += 1

    if len(track):
        fade_out = min(len(track), round(1.3 * SAMPLE_RATE))
        track[-fade_out:] *= np.linspace(1, 0, fade_out, dtype=np.float32)[:, None]
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        for start in range(0, len(track), SAMPLE_RATE * 5):
            segment = track[start:start + SAMPLE_RATE * 5]
            # Soft-limit the rare stacked transient while keeping the score level
            # consistent between the music-only export and the full mix.
            mastered = 0.92 * np.tanh(segment * (1.58 / 0.92))
            pcm = np.rint(mastered * 32767).astype("<i2")
            out.writeframesraw(pcm.tobytes())
