"""Camera moves and scene transitions for the widescreen recap."""

from functools import lru_cache
from math import cos, exp, pi, sin, sqrt

from PIL import Image, ImageDraw, ImageFilter

from render import ease


WIDTH, HEIGHT = 1280, 720

# Focal point, starting and ending camera distance, and horizontal travel.
CAMERA = {
    "intro": (810, 345, 1.13, 1.02, -26),
    "paper": (640, 308, 1.06, 1.01, 14),
    "forum": (830, 335, 1.04, 1.10, 35),
    "school": (445, 329, 1.02, 1.19, -14),
    "village": (568, 344, 1.03, 1.12, 65),
    "coffin": (640, 317, 1.15, 1.03, -15),
    "hunger": (840, 330, 1.02, 1.15, 47),
    "mirror": (370, 310, 1.04, 1.18, -28),
    "rewind": (633, 330, 1.08, 1.05, 4),
    "nail": (686, 339, 1.02, 1.09, 50),
    "bus": (545, 375, 1.07, 1.02, 62),
    "bus_stop": (640, 310, 1.02, 1.16, 0),
    "hotel": (640, 330, 1.01, 1.15, 6),
    "scissors": (842, 331, 1.01, 1.08, 61),
    "music_box": (642, 321, 1.14, 1.02, 12),
    "room301": (640, 344, 1.03, 1.18, -19),
    "house": (641, 371, 1.02, 1.15, -28),
    "feast": (634, 339, 1.13, 1.04, 0),
    "borrow": (638, 365, 1.03, 1.16, 38),
    "lake": (650, 340, 1.11, 1.02, 26),
    "fleet": (680, 347, 1.11, 1.04, 62),
    "sea_walk": (633, 358, 1.02, 1.13, -29),
    "collision": (700, 371, 1.02, 1.11, 65),
    "rudder": (665, 352, 1.13, 1.02, -39),
    "seal": (457, 338, 1.03, 1.12, -40),
    "playground": (647, 338, 1.13, 1.03, -16),
    "thaw": (650, 414, 1.02, 1.11, 35),
    "name": (706, 345, 1.08, 1.02, 28),
    "arcade": (640, 345, 1.01, 1.14, -11),
    "temple": (640, 340, 1.15, 1.02, 0),
    "outro": (860, 376, 1.08, 1.02, -9),
}
HARD_HITS = {
    "intro": ("knock", 0.51),
    "blackboard": ("knock", 0.58),
    "school": ("pulse", 0.58),
    "mirror": ("glass", 0.62),
    "rewind": ("rewind", 0.85),
    "nail": ("impact", 1.02),
    "bus_stop": ("cut", 0.71),
    "scissors": ("cut", 0.85),
    "borrow": ("impact", 0.8),
    "collision": ("impact", 1.3),
    "seal": ("latch", 0.60),
    "name": ("chime", 0.36),
    "arcade": ("cut", 0.40),
    "temple": ("cut", 0.32),
}
TRANSITIONS = {
    "paper": ("paper", 0.25),
    "school": ("red", 0.28),
    "rewind": ("red", 0.16),
    "bus": ("blue", 0.28),
    "post": ("paper", 0.27),
    "house": ("paper", 0.31),
    "lake": ("blue", 0.33),
    "fleet": ("blue", 0.27),
    "seal": ("red", 0.25),
    "name": ("gold", 0.38),
    "temple": ("gold", 0.43),
}
COLORS = {"red": (123, 21, 37), "blue": (24, 44, 70),
          "paper": (78, 50, 37), "gold": (140, 92, 46)}


def hit_motion(scene, time):
    effect, scale = HARD_HITS.get(scene["id"], (None, 0))
    # The recoil peaks on the cue, then settles without a second hard cut.
    force = 0.0
    sway = 0.0
    for at, name in scene["sound"]:
        age = time - at
        if name != effect or not -0.12 < age < 0.50:
            continue
        settle = exp(-max(0, age) * 12)
        approach = ease(1 + age / 0.12) if age < 0 else 1
        force = max(force, approach * settle * scale)
        sway += settle * scale * sin(age * 40) if age >= 0 else 0
    return force, sway


def beat_lift(frame):
    # The replacement score's first regular kick is at 0.88 s, then 128 BPM.
    elapsed = frame / 24 - 0.88
    return exp(-(elapsed % (60 / 128)) * 13) if elapsed >= 0 else 0


def camera_move(image, scene, time, frame, force, sway):
    kind = scene["id"]
    phase = ease(time / scene["duration"])
    x, y, start, stop, travel = CAMERA.get(kind, (640, 345, 1.018, 1.068, 25))
    if kind == "mirror":
        phase = sin(pi * min(1, time / scene["duration"])) ** 1.35
    zoom = start + (stop - start) * phase + 0.038 * force + 0.008 * beat_lift(frame)
    width, height = WIDTH / zoom, HEIGHT / zoom
    left = x * (1 - 1 / zoom) + (phase - 0.5) * travel + sway * 20
    top = y * (1 - 1 / zoom) - sway * 8
    left = max(0, min(WIDTH - width, left))
    top = max(0, min(HEIGHT - height, top))
    return image.transform((WIDTH, HEIGHT), Image.Transform.EXTENT,
                           (left, top, left + width, top + height), Image.Resampling.BICUBIC)


@lru_cache(maxsize=12)
def _transition_plate(kind, frame):
    layer = Image.new("RGBA", (320, 180))
    draw = ImageDraw.Draw(layer)
    color = COLORS[kind]
    progress = ease(frame / 24)
    strength = 1 - progress
    wing = -84 + progress * 440
    for width, alpha in ((84, 25), (61, 48), (27, 62)):
        draw.polygon(((wing - width, 0), (wing + width, 0),
                      (wing + width - 48, 180), (wing - width - 48, 180)),
                     fill=(*color, round(alpha * strength)))
    layer = layer.filter(ImageFilter.GaussianBlur(11))
    return layer.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)


def transition(image, scene, time):
    spec = TRANSITIONS.get(scene["id"])
    if spec is None or time >= spec[1]:
        return
    kind, length = spec
    frame = round(time / length * 24)
    # A short tinted wipe bridges locations while keeping captions stable.
    fill = COLORS[kind]
    fade = round((1 - ease(time / length)) * 67)
    image.alpha_composite(Image.new("RGBA", image.size, (*fill, fade)))
    image.alpha_composite(_transition_plate(kind, frame))


def shock_ring(image, scene, time, focal, *, horizontal_shift=0):
    targets = {
        "rewind": (480, 337, (171, 67, 81), 0.70),
        "nail": (754, 327, (250, 191, 102), 0.58),
        "borrow": (660, 357, (239, 170, 89), 0.81),
        "collision": (640, 372, (144, 203, 230), 0.65),
        "name": (focal, 212, (255, 208, 124), 0.87),
    }
    target = targets.get(scene["id"])
    if target is None:
        return
    cue, _ = HARD_HITS[scene["id"]]
    first = next((at for at, effect in scene["sound"] if effect == cue), None)
    if first is None:
        return
    x, y, color, duration = target
    x += horizontal_shift
    age = (time - first) / duration
    if not 0 <= age < 1:
        return
    layer = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(layer)
    for index, width in enumerate((3, 2, 1)):
        phase = max(0, age * 1.2 - index * 0.13)
        radius = 14 + 420 * sqrt(phase)
        alpha = round((1 - age) ** 2 * (129 - index * 26))
        draw.ellipse((x - radius, y - radius * .53, x + radius, y + radius * .53),
                     outline=(*color, alpha), width=width)
    for index in range(13):
        angle = index * pi * 2 / 13 + cos(index * 19.3) * 0.28
        radius = (45 + (index * 53 % 76)) * (1 + 3 * age)
        dx, dy = cos(angle), sin(angle) * 0.51
        draw.line((x + dx * radius, y + dy * radius,
                   x + dx * (radius + 15), y + dy * (radius + 15)),
                  fill=(*color, round(145 * (1 - age) ** 2)), width=2)
    image.alpha_composite(layer)
