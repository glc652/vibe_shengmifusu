"""Place supporting characters in the landscape recap."""

from dataclasses import dataclass
from functools import lru_cache
from math import sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
ASSETS = {
    '周正': ('配角立绘-大昌.png', 0),
    '王小明': ('配角立绘-大昌.png', 1),
    '叶真': ('配角立绘-旧案.png', 0),
    '张洞': ('配角立绘-旧案.png', 1),
    '张伟': ('配角立绘-终章.png', 0),
    '王珊珊': ('配角立绘-终章.png', 1),
}
# These poses are reflected in the composite so their eyelines lead into frame.
LOOK_INWARD = {'王小明', '叶真', '张洞', '王珊珊'}


@dataclass(frozen=True)
class Placement:
    name: str
    x: int
    height: int
    appear: float = 0.0
    leave: float = 1.0
    tone: float = 1.0
    solo: bool = True


PLACEMENTS = {
    'blackboard': Placement('周正', 245, 503),
    'school': Placement('周正', 188, 419, leave=.52, tone=.78, solo=False),
    'nail': Placement('王小明', 234, 484, leave=.56),
    'graveyard': Placement('叶真', 1043, 504),
    'borrow': Placement('张洞', 235, 494, appear=.10, leave=.75, tone=.85),
    'rudder': Placement('张洞', 252, 477, leave=.55),
    'arcade': Placement('张伟', 192, 475, leave=.85, solo=False),
    'temple': Placement('王珊珊', 196, 478, leave=.54, solo=False),
}


def _ease(value):
    value = min(1.0, max(0.0, value))
    return value * value * (3.0 - 2.0 * value)


def _times(scene, time, placement):
    duration = float(scene['duration'])
    start = placement.appear * duration
    end = placement.leave * duration
    entry = _ease((time - start) / .37)
    exit_fade = 1.0 if placement.leave == 1.0 else _ease((end - time) / .53)
    return entry * exit_fade, entry, max(0.0, time / duration)


@lru_cache(maxsize=len(ASSETS))
def _art(name):
    file, half = ASSETS[name]
    path = ROOT / file
    if not path.is_file():
        return None
    with Image.open(path) as source:
        image = source.convert('RGBA')
    split = image.width // 2
    outer_padding = min(8, split//12)
    bounds = (0, 0, split-outer_padding, image.height) if half == 0 else (
        split+outer_padding, 0, image.width, image.height)
    image = image.crop(bounds)
    subject_bounds = image.getchannel('A').point([0]*28+list(range(28,256))).getbbox()
    if not subject_bounds:
        return None
    image = image.crop(subject_bounds)
    return ImageOps.mirror(image) if name in LOOK_INWARD else image


@lru_cache(maxsize=90)
def _scaled(name, height):
    art = _art(name)
    width = max(1, round(art.width * height / art.height))
    return art.resize((width, height), Image.Resampling.BILINEAR)


def cast_side(scene):
    """Return the side occupied by a solo portrait, leaving dual shots centered."""
    placement = PLACEMENTS.get(scene['id'])
    if placement and placement.solo and _art(placement.name) is not None:
        return 'left' if placement.x < 640 else 'right'
    return None


def has_cast(scene):
    placement = PLACEMENTS.get(scene['id'])
    return placement is not None and _art(placement.name) is not None


def place_cast(image, scene, time, hit=0.0):
    """Composite an animated supporting portrait into the RGBA stage."""
    placement = PLACEMENTS.get(scene['id'])
    if not placement or _art(placement.name) is None:
        return
    opacity, entry, phase = _times(scene, time, placement)
    if opacity <= .02:
        return
    sign = -1 if placement.x < 640 else 1
    breath = 2.8*sin(time*2.14 + phase)
    anchor_x = placement.x + (1-entry)*60*sign + 9*phase*-sign
    anchor_x += 4*sin(time*1.3) + hit*4*sign
    base_y = 692 if placement.solo else 661
    height = round((placement.height + 22 * _ease(phase) + 9 * hit + breath)/3) * 3
    art = _scaled(placement.name, height)
    brightness = opacity*placement.tone
    if brightness < .99:
        art = art.copy()
        art.putalpha(art.getchannel('A').point([round(level*brightness) for level in range(256)]))
    left = round(anchor_x-art.width/2)
    top = round(base_y-art.height-breath*.54)
    image.alpha_composite(art, (left, top))


@lru_cache(maxsize=1)
def _name_font():
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 23)


def draw_cast_name(image, scene, time):
    """Paint a small name outside the moving camera and caption region."""
    placement = PLACEMENTS.get(scene['id'])
    if not placement or _art(placement.name) is None:
        return
    opacity, entry, _ = _times(scene, time, placement)
    visibility = opacity * _ease((entry-.25)/.7)
    if visibility <= .025:
        return
    x = 111 if placement.x < 640 else 1027
    y = 543
    layer = Image.new('RGBA', (150,38))
    draw = ImageDraw.Draw(layer)
    alpha = round(visibility*255)
    draw.rounded_rectangle((0,0,145,36),radius=4,fill=(11,11,16,round(alpha*.68)))
    draw.line((12,18,31,18),fill=(191,132,80,alpha),width=2)
    draw.text((41,18),placement.name,font=_name_font(),fill=(236,208,169,alpha),anchor='lm')
    image.alpha_composite(layer, (x,y))
