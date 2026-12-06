"""Animated evidence diagrams for the latter half of the video."""

from functools import lru_cache
from math import cos, hypot, pi, sin

from PIL import ImageFont


BG = "#101319"
INK = "#E6E2D7"
RED = "#A63B42"
GOLD = "#B59A64"
COOL = "#71838F"
GRID = "#303740"


def _ease(value):
    value = min(1.0, max(0.0, value))
    return value * value * (3 - 2 * value)


def _step(progress, start, end):
    return _ease((progress - start) / (end - start))


@lru_cache(maxsize=256)
def _shade(color, level):
    channels = []
    for index in (1, 3, 5):
        base = int(BG[index:index + 2], 16)
        target = int(color[index:index + 2], 16)
        channels.append(round(base + (target - base) * level / 32))
    return "#%02x%02x%02x" % tuple(channels)


def _tone(color, amount):
    return _shade(color, round(max(0, min(1, amount)) * 32))


@lru_cache(maxsize=12)
def _font(size):
    return ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", size)


def _label(draw, xy, value, size, fill):
    draw.text(xy, value, font=_font(size), fill=fill, anchor="mm")


def _rect(draw, box, outline=GRID, fill=None, width=2):
    draw.rectangle(box, outline=outline, fill=fill, width=width)


def _line(draw, points, fill=GRID, width=2):
    draw.line(points, fill=fill, width=width, joint="curve")


def _dot(draw, x, y, radius, color, hollow=False):
    bounds = (x - radius, y - radius, x + radius, y + radius)
    draw.ellipse(bounds, fill=None if hollow else color, outline=color, width=2)


def _arrow(draw, points, color=COOL, width=2):
    _line(draw, points, color, width)
    previous, tip = points[-2], points[-1]
    dx, dy = tip[0] - previous[0], tip[1] - previous[1]
    length = max(1, hypot(dx, dy))
    ux, uy = dx / length, dy / length
    draw.polygon([tip, (tip[0] - 11 * ux + 5 * uy, tip[1] - 11 * uy - 5 * ux),
                  (tip[0] - 11 * ux - 5 * uy, tip[1] - 11 * uy + 5 * ux)], fill=color)


def _envelope(draw, x, y, width, color, fill=BG):
    height = width * 0.62
    left, top = x - width / 2, y - height / 2
    right, bottom = left + width, top + height
    _rect(draw, (left, top, right, bottom), color, fill)
    _line(draw, [(left, top), (x, y + height * 0.12), (right, top)], color)
    _line(draw, [(left, bottom), (x - width * 0.16, y - 1)], color)
    _line(draw, [(right, bottom), (x + width * 0.16, y - 1)], color)


def _person(draw, x, feet, scale, color, silhouette=False):
    shoulder = 22 * scale
    height = 112 * scale
    head_y = feet - height
    _dot(draw, x, head_y, 13 * scale, color, hollow=not silhouette)
    shape = [(x - shoulder, feet - 15 * scale), (x - shoulder * 0.83, head_y + 22 * scale),
             (x, head_y + 14 * scale), (x + shoulder * 0.83, head_y + 22 * scale),
             (x + shoulder, feet - 15 * scale)]
    if silhouette:
        draw.polygon(shape + [(x, feet - 7 * scale)], fill=color)
    else:
        _line(draw, shape, color, 2)
    _line(draw, [(x - 10 * scale, feet - 14 * scale), (x - 12 * scale, feet)], color, 2)
    _line(draw, [(x + 10 * scale, feet - 14 * scale), (x + 12 * scale, feet)], color, 2)


def _coffin(draw, x, y, width, height, color, fill=BG):
    shape = [(x - width * 0.30, y - height / 2), (x + width * 0.30, y - height / 2),
             (x + width / 2, y - height * 0.24), (x + width * 0.27, y + height / 2),
             (x - width * 0.27, y + height / 2), (x - width / 2, y - height * 0.24)]
    draw.polygon(shape, fill=fill)
    _line(draw, shape + [shape[0]], color, 3)


def _waves(draw, y, color=GRID, phase=0, count=6):
    for row in range(count):
        points = [(x, y + row * 21 + sin(x / 46 + row * 0.8 + phase) * (5 + row))
                  for x in range(70, 657, 12)]
        _line(draw, points, _tone(color, 1 - row * 0.08))


def _house_shape(draw, x, y, width, main=COOL):
    height = width * 0.38
    left, right = x - width / 2, x + width / 2
    _rect(draw, (left + 20, y, right - 20, y + height), main, BG)
    roof = [(left, y + 1), (left + 75, y - 54), (right - 75, y - 54), (right, y + 1)]
    draw.polygon(roof, fill=BG)
    _line(draw, roof + [roof[0]], main, 3)
    _line(draw, [(left + 50, y - 7), (right - 50, y - 7)], GRID, 2)
    _rect(draw, (x - 42, y + 21, x + 42, y + height), main, _tone(RED, 0.18))
    _line(draw, [(x, y + 26), (x, y + height)], GRID, 2)
    for offset in (-0.32, 0.32):
        window_x = x + width * offset
        _rect(draw, (window_x - 23, y + 39, window_x + 23, y + 86), GRID)
        _line(draw, [(window_x, y + 39), (window_x, y + 86)], GRID, 2)
    _line(draw, [(left, y + height), (right, y + height)], main, 3)


def _ship(draw, x, y, scale, color, facing=1):
    def point(px, py):
        return x + px * scale * facing, y + py * scale

    hull = [point(-175, 0), point(-133, 59), point(126, 59), point(174, 2), point(174, -13),
            point(105, -3), point(-175, -3)]
    draw.polygon(hull, fill=BG)
    _line(draw, hull + [hull[0]], color, 4)
    _line(draw, [point(-150, 19), point(147, 19)], GRID, 2)
    _line(draw, [point(-110, -3), point(-110, -46), point(-55, -46), point(-55, -77),
                 point(29, -77), point(29, -5)], color, 3)
    _line(draw, [point(-12, -78), point(-12, -120), point(76, -91)], GRID, 2)
    for px in range(-135, 145, 29):
        cx, cy = point(px, 8)
        _dot(draw, cx, cy, max(1.5, 3 * scale), _tone(RED, 0.8))


def _bus(draw, x, y, scale, color):
    width, height = 178 * scale, 73 * scale
    left, top = x - width / 2, y - height / 2
    draw.rounded_rectangle((left, top, left + width, top + height), radius=8 * scale,
                           fill=BG, outline=color, width=3)
    for index in range(4):
        window_x = left + (13 + index * 38) * scale
        _rect(draw, (window_x, top + 9 * scale, window_x + 27 * scale, top + 43 * scale), GRID)
    for offset in (30, 140):
        _dot(draw, left + offset * scale, top + height, 10 * scale, color, hollow=True)
    _dot(draw, left + width - 8 * scale, top + 55 * scale, 3 * scale, GOLD)


def _post(draw, progress, t):
    _rect(draw, (198, 327, 513, 744), COOL, BG, 3)
    _line(draw, [(182, 327), (530, 327), (483, 300), (229, 300), (182, 327)], GRID, 3)
    active = min(4, int(progress * 6))
    for index in range(5):
        top = 348 + index * 71
        color = INK if index == active else GRID
        _rect(draw, (218, top, 489, top + 55), color)
        for slot in range(4):
            x = 248 + slot * 49
            _rect(draw, (x, top + 14, x + 27, top + 37), COOL if index == active else GRID)
        _label(draw, (467, top + 28), str(5 - index), 15, color)
    _line(draw, [(145, 370), (145, 728), (192, 728)], GRID)
    y = 371 + 72 * active
    _arrow(draw, [(147, y), (194, y)], RED, 3)
    _envelope(draw, 145, y, 59, RED, BG)


def _graveyard(draw, progress, t):
    _line(draw, [(360, 392), (172, 768), (553, 768), (360, 392)], GRID, 2)
    for index in range(24):
        side = 1 if index % 2 else -1
        row = index // 2
        depth = (row + 2) / 14
        x = 360 + side * (38 + (row % 3) * 31 + 114 * depth)
        y = 408 + 341 * depth
        width = 14 + 31 * depth
        height = 24 + 41 * depth
        color = COOL if row <= progress * 13 else GRID
        draw.rounded_rectangle((x - width / 2, y - height, x + width / 2, y), radius=5,
                               outline=color, fill=BG, width=2)
        _line(draw, [(x - width / 4, y - height / 2), (x + width / 4, y - height / 2)], GRID)
    point = _step(progress, 0.1, 0.8)
    _envelope(draw, 360, 728 - point * 204, 61 - point * 22, RED)


def _room301(draw, progress, t):
    _rect(draw, (79, 342, 643, 785), GRID)
    far = (249, 393, 468, 680)
    for near_point, far_point in zip(((79, 342), (643, 342), (643, 785), (79, 785)),
                                     ((249, 393), (468, 393), (468, 680), (249, 680))):
        _line(draw, [near_point, far_point], GRID, 2)
    _rect(draw, far, COOL)
    gap = 68 * _step(progress, 0.25, 0.8)
    _rect(draw, (292, 424, 430, 681), INK, _tone(RED, 0.15), 3)
    door = [(292, 424), (430 - gap, 429 + gap * 0.32), (430 - gap, 678 - gap * 0.18), (292, 681)]
    draw.polygon(door, fill=BG)
    _line(draw, door + [door[0]], COOL, 3)
    _label(draw, (360 - gap * 0.3, 473 + gap * 0.16), "301", 36, INK)
    _dot(draw, 414 - gap, 555, 4, GOLD)
    if gap > 23:
        _person(draw, 406, 643, 0.76, _tone(RED, (gap - 23) / 47), silhouette=True)


def _newspaper(draw, progress, t):
    left, top, right, bottom = 201, 333, 511, 758
    draw.polygon([(left + i * 20, bottom - (i % 2) * 8) for i in range(16)] +
                 [(right, top + 11), (left, top)], fill=_tone(INK, 0.21))
    _line(draw, [(left, top), (right, top + 11), (right, bottom - 8)], COOL, 2)
    _rect(draw, (223, 365, 489, 392), _tone(INK, 0.7))
    for column in range(2):
        x = 224 + column * 136
        for row in range(14):
            y = 422 + row * 21
            width = 111 - (row * 13 + column * 9) % 27
            _line(draw, [(x, y), (x + width, y + 2)], _tone(INK, 0.42), 2)
    for index in range(4):
        start = 0.14 + index * 0.12
        movement = _step(progress, start, start + 0.32)
        y = 459 + 54 * index
        x = 175 + 50 * movement
        _line(draw, [(x, y + 9), (x + 216 * movement, y - 7)], RED, 10)
    _rect(draw, (262, 506, 460, 621), RED, BG, 3)
    _person(draw, 361, 618, 0.78, _tone(INK, 0.83), silhouette=True)
    _line(draw, [(268, 542), (454, 542)], RED, 5)


def _house(draw, progress, t):
    _house_shape(draw, 360, 432, 385, COOL)
    _rect(draw, (316, 517, 404, 566), RED, _tone(RED, 0.22))
    _rect(draw, (324, 525, 396, 559), RED)
    for side in (-1, 1):
        x = 360 + side * 129
        _line(draw, [(x, 410), (x, 449)], GRID, 2)
        _dot(draw, x, 460, 15, _tone(INK, 0.25 + 0.22 * sin(t * 3 + side)), hollow=True)
    for index in range(7):
        x = 130 + index * 76
        active = progress >= index / 7
        color = GOLD if index == 6 and active else INK if active else GRID
        _rect(draw, (x - 24, 699, x + 24, 752), color, BG)
        _label(draw, (x, 725), f"{index + 1:02d}", 16, color)
        if index < 6:
            _line(draw, [(x + 25, 725), (x + 50, 725)], GRID, 2)


def _feast(draw, progress, t):
    draw.ellipse((123, 565, 597, 758), fill=_tone(COOL, 0.13), outline=GRID, width=3)
    for index, x in enumerate((231, 360, 489)):
        y = 645 - 44 * (index % 2)
        draw.arc((x - 39, y - 19, x + 39, y + 53), 12, 168, fill=COOL, width=3)
        draw.ellipse((x - 40, y - 18, x + 40, y + 12), outline=INK, width=2)
        for grain in range(18):
            if (grain * 7 % 18) / 18 > progress * 0.94:
                dx = (grain * 23 % 62) - 31
                dy = ((grain * 17) % 13) - 8
                _line(draw, [(x + dx, y + dy), (x + dx + 4, y + dy - 2)], INK, 2)
        shade = _step(progress, index * 0.21, 0.45 + index * 0.16)
        _person(draw, x, 538 - 14 * (index % 2), 0.91, _tone(RED, 0.65 * shade), silhouette=True)


def _borrow(draw, progress, t):
    _coffin(draw, 336, 572, 279, 342, _tone(RED, 0.55), _tone(RED, 0.08))
    shift = 143 * _step(progress, 0.17, 0.7)
    _coffin(draw, 336 + shift, 572 - shift * 0.19, 260, 325, RED, _tone(RED, 0.19))
    shadow = _step(progress, 0.33, 0.85)
    _person(draw, 308, 661, 1.53, _tone(INK, shadow * 0.9), silhouette=True)
    _line(draw, [(166, 762), (561, 762)], GRID, 3)
    for index in range(4):
        y = 734 + index * 10
        _line(draw, [(170 + index * 15, y), (547 - index * 15, y)], GRID, 2)


def _black_letter(draw, progress, t):
    for index in range(6):
        y = 744 - index * 59
        x = 165 + index * 43
        color = GOLD if index == 5 and progress >= 0.64 else GRID
        _line(draw, [(x, y + 26), (x, y), (x + 88, y)], color, 4)
    _rect(draw, (460, 331, 540, 433), GOLD if progress >= 0.64 else GRID, BG, 3)
    _label(draw, (500, 381), "六楼", 21, GOLD if progress >= 0.64 else GRID)
    separation = 65 * _step(progress, 0.32, 0.77)
    for side in (-1, 1):
        offset = side * separation
        points = [(360 + offset, 524), (360 + side * 106 + offset, 524),
                  (360 + side * 106 + offset, 648), (360 + offset, 648),
                  (360 + side * 11 + offset, 619), (360 - side * 8 + offset, 591),
                  (360 + side * 9 + offset, 560), (360 + offset, 524)]
        draw.polygon(points, fill=BG)
        _line(draw, points, INK, 3)
        _line(draw, [(360 + side * 100 + offset, 531), (360 + side * 12 + offset, 578)], GRID, 2)
    _dot(draw, 360, 588, 6, RED)


def _lake(draw, progress, t):
    for index in range(9):
        width = 195 + index * 48
        height = 56 + index * 34
        y = 565 + index * 9
        alpha = 0.48 + 0.27 * sin(index * 0.8 - t * 1.35)
        draw.ellipse((360 - width / 2, y - height / 2, 360 + width / 2, y + height / 2),
                     outline=_tone(COOL, alpha), width=2)
    for index, (x, y) in enumerate(((255, 502), (430, 524), (472, 598), (194, 619), (389, 677))):
        reach = _step(progress, 0.07 + index * 0.1, 0.4 + index * 0.1)
        _dot(draw, x, y + 49 * reach, 6, _tone(RED, 1 - reach * 0.68))
    _person(draw, 360, 645, 1.28, INK, silhouette=True)
    _dot(draw, 360, 508, 5, RED)


def _skyline(draw, x, bottom, scale, color):
    buildings = ((0, 23, 50), (27, 28, 84), (59, 23, 58), (85, 31, 105), (120, 23, 65),
                 (147, 38, 86), (189, 25, 58), (220, 30, 74), (255, 26, 46))
    for bx, width, height in buildings:
        left = x + bx * scale
        top = bottom - height * scale
        _rect(draw, (left, top, left + width * scale, bottom), color, BG, 2)
        if scale > 0.56:
            _line(draw, [(left + 6 * scale, top + 13 * scale), (left + 6 * scale, bottom - 7)], GRID, 2)


def _painting(draw, progress, t):
    _rect(draw, (150, 347, 571, 730), GOLD, _tone(GOLD, 0.11), 4)
    _rect(draw, (167, 364, 554, 713), GOLD, BG, 2)
    _rect(draw, (186, 383, 535, 694), GRID, _tone(COOL, 0.11), 2)
    for index in range(5):
        y = 518 + index * 25
        _line(draw, [(199, y), (525, y + index * 3)], _tone(COOL, 0.3), 2)
    amount = _step(progress, 0.1, 0.8)
    scale = 1.62 - amount * 0.77
    _skyline(draw, 360 - 141 * scale, 700 - amount * 90, scale, _tone(INK, 1 - amount * 0.27))
    _line(draw, [(186, 694), (535, 694)], GOLD, 2)
    _dot(draw, 360, 449, 20, _tone(RED, 0.8), hollow=True)


def _fleet(draw, progress, t):
    coastline = [(501, 324), (543, 366), (513, 408), (551, 453), (525, 514), (557, 552),
                 (504, 614), (522, 652), (488, 694), (511, 766)]
    draw.polygon(coastline + [(647, 766), (647, 324)], fill=_tone(COOL, 0.14))
    _line(draw, coastline, COOL, 3)
    for radius in (65, 127, 194):
        draw.arc((490 - radius, 530 - radius, 490 + radius, 530 + radius), 90, 270, fill=GRID, width=2)
    x = 183 + 216 * _step(progress, 0.12, 0.89)
    _arrow(draw, [(119, 639), (196, 600), (289, 584), (481, 527)], _tone(RED, 0.58), 2)
    _ship(draw, x, 588 - (x - 183) * 0.23, 0.61, INK)
    for index, (point_x, point_y) in enumerate(((579, 385), (585, 512), (558, 583), (590, 675))):
        _dot(draw, point_x, point_y, 5, GOLD if progress > (index + 1) / 6 else GRID, hollow=True)


def _sea_walk(draw, progress, t):
    _line(draw, [(70, 424), (650, 424)], GRID)
    _ship(draw, 493, 423, 0.72, _tone(COOL, 0.89))
    _waves(draw, 499, COOL, phase=t * 1.6, count=12)
    for index in range(8):
        amount = index / 7
        x = 246 + amount * 124
        y = 761 - amount * 205
        if amount <= progress:
            draw.ellipse((x - 14 + amount * 6, y - 5, x + 14 - amount * 6, y + 5),
                         outline=_tone(GOLD, 1 - amount * 0.46), width=2)
    movement = _step(progress, 0.05, 0.88)
    _person(draw, 246 + 115 * movement, 758 - 190 * movement, 1.2 - 0.43 * movement, INK, silhouette=True)


def _collision(draw, progress, t):
    _waves(draw, 617, COOL, phase=t * 2, count=7)
    approach = _step(progress, 0.06, 0.52)
    aftermath = _step(progress, 0.55, 0.94)
    _ship(draw, 512 - 88 * approach + 18 * aftermath, 555, 0.98, COOL, facing=-1)
    _bus(draw, 176 + 131 * approach - 49 * aftermath, 569 - 11 * approach, 0.96, INK)
    if progress > 0.40:
        flash = max(0.20, 1 - abs(progress - 0.53) * 3.5)
        for index in range(14):
            angle = 2 * pi * index / 14
            growth = 39 + (index % 3) * 32 + 124 * aftermath
            _line(draw, [(353 + cos(angle) * 19, 574 + sin(angle) * 19),
                         (353 + cos(angle) * growth, 574 + sin(angle) * growth)], _tone(GOLD, flash), 3)


def _rudder(draw, progress, t):
    _waves(draw, 636, COOL, phase=t * 1.1, count=6)
    _ship(draw, 376 + 98 * progress, 469 - 46 * progress, 0.68 - 0.2 * progress, _tone(COOL, 1 - 0.51 * progress))
    center_x, center_y = 350, 575
    _dot(draw, center_x, center_y, 115, _tone(GOLD, 0.62), hollow=True)
    _dot(draw, center_x, center_y, 94, GOLD, hollow=True)
    for index in range(8):
        angle = 2 * pi * index / 8 + progress * 1.3
        x, y = cos(angle), sin(angle)
        _line(draw, [(center_x + x * 19, center_y + y * 19), (center_x + x * 126, center_y + y * 126)], GOLD, 4)
        _dot(draw, center_x + x * 128, center_y + y * 128, 5, GOLD)
    _dot(draw, center_x, center_y, 26, BG)
    _dot(draw, center_x, center_y, 26, GOLD, hollow=True)


def _seal(draw, progress, t):
    for index in range(6):
        scale = 1 - index * 0.11
        half_w = 221 * scale
        half_h = 219 * scale
        color = GOLD if progress >= (index + 1) / 7 else GRID
        _rect(draw, (360 - half_w, 545 - half_h, 360 + half_w, 545 + half_h), color, width=3)
    for index, side in enumerate((-1, 1)):
        start_x = 360 + 158 * side
        end_x = 360 + side * (158 - 155 * _step(progress, 0.19 + index * 0.09, 0.91))
        _line(draw, [(start_x, 712), (start_x, 378), (end_x, 403), (end_x, 682), (start_x, 712)], GOLD, 4)
    _person(draw, 311, 747, 0.61, INK, silhouette=True)
    _person(draw, 409, 747, 0.61, COOL, silhouette=True)


def _playground(draw, progress, t):
    base = [(163, 781), (191, 753), (527, 753), (556, 781), (163, 781)]
    statue = [(192, 752), (227, 662), (238, 496), (292, 452), (321, 441), (321, 410),
              (308, 385), (312, 350), (337, 325), (383, 325), (408, 350), (412, 385),
              (399, 410), (399, 441), (428, 452), (482, 496), (493, 662), (529, 752)]
    _line(draw, base, _tone(GOLD, 0.8), 3)
    _line(draw, statue, _tone(GOLD, 0.4 + 0.55 * _step(progress, 0.05, 0.46)), 4)
    for index in range(4):
        inset = index * 11
        draw.rounded_rectangle((247 + inset, 505 + inset, 473 - inset, 696 - inset), radius=74 - inset,
                               outline=GRID, width=2)
    _line(draw, [(360, 554), (360, 653)], GRID, 2)
    _dot(draw, 360, 603, 23, GRID, hollow=True)
    appear = _step(progress, 0.27, 0.62)
    advance = _step(progress, 0.36, 0.76)
    _person(draw, 307 + advance * 14, 628, 0.66, _tone(INK, appear), silhouette=True)
    _person(draw, 414 - advance * 14, 628, 0.49, _tone(INK, appear), silhouette=True)


def _thaw(draw, progress, t):
    movement = _step(progress, 0.09, 0.87)
    _skyline(draw, 83, 667, 1.96, _tone(COOL, 0.44 + 0.56 * movement))
    for index in range(14):
        x = 85 + index * 39
        y = 623 + sin(index * 0.57) * 43
        width = 38 - _step(progress, 0.3 + index % 4 * 0.1, 0.78 + index % 4 * 0.05) * 26
        shade = _tone(GOLD, 0.69 - movement * 0.5)
        _line(draw, [(x, y), (x + width, y + sin(index + 1) * width / 3)], shade, 3)
        if movement > 0.5:
            _dot(draw, x + width + 7, y + 18 * movement, 2, shade)
    for index in range(8):
        x = 99 + 75 * index
        _line(draw, [(x, 694), (x, 726)], COOL if index % 2 == 0 else GRID)
    _line(draw, [(98, 711), (624, 711)], GRID, 3)
    x = 99 + 525 * movement
    _line(draw, [(100, 711), (x, 711)], GOLD, 3)
    _dot(draw, x, 711, 7, GOLD)
    _label(draw, (360, 378), f"{round(60 * movement):02d}年", 48, GOLD)


def _name(draw, progress, t):
    outer = [(169, 362), (545, 350), (563, 731), (179, 750)]
    draw.polygon(outer, fill=_tone(GOLD, 0.13))
    _line(draw, outer + [outer[0]], COOL, 3)
    _rect(draw, (220, 401, 518, 704), GRID)
    for index in range(18):
        x = 200 + (index * 41) % 340
        y = 371 + (index * 29) % 346
        _line(draw, [(x, y), (x + 7 + index % 11, y + 1 + index % 5)], GRID, 2)
    for glyph, x, delay in (("杨", 284, 0.15), ("戬", 450, 0.42)):
        color = _tone(GOLD, _step(progress, delay, delay + 0.27))
        _label(draw, (x, 551), glyph, 115, color)
    if progress > 0.12:
        x = 199 + 340 * min(1, (progress - 0.12) / 0.68)
        _line(draw, [(x, 429), (x, 679)], _tone(GOLD, 0.23), 2)


def _arcade(draw, progress, t):
    _line(draw, [(99, 627), (620, 627)], GRID, 4)
    for index, x in enumerate((242, 478)):
        light = 1 if index == 0 else 1 - _step(progress, 0.56, 0.72)
        glass = _tone(INK, light)
        _rect(draw, (x - 103, 404, x + 103, 609), COOL, BG, 3)
        draw.rounded_rectangle((x - 86, 422, x + 86, 566), radius=15, outline=COOL,
                               fill=_tone(GOLD, light * 0.17), width=3)
        for y in range(431, 558, 8):
            _line(draw, [(x - 75, y), (x + 75, y)], _tone(COOL, light * 0.34))
        for dx in range(-66, 71, 20):
            _line(draw, [(x + dx, 495), (x + dx + 7, 495)], _tone(COOL, light * 0.6), 2)
        _dot(draw, x + 59 * sin(t * 1.2 + index), 493 + 49 * sin(t * 1.85 + index), 4, _tone(GOLD, light))
        _rect(draw, (x - 64, 474, x - 59, 508), glass, glass)
        _rect(draw, (x + 58, 472, x + 63, 506), glass, glass)
        _dot(draw, x + 75, 587, 4, _tone(RED, light))
        color = INK if index == 0 else _tone(COOL, 0.25 + light * 0.75)
        _person(draw, x, 780, 0.98, color, silhouette=True)
        _line(draw, [(x - 39, 783), (x + 38, 783)], GRID, 3)


def _temple(draw, progress, t):
    _house_shape(draw, 360, 479, 472, _tone(COOL, 0.86))
    _line(draw, [(112, 796), (608, 796)], GRID, 2)
    _line(draw, [(153, 750), (567, 750)], GRID, 2)
    _line(draw, [(188, 702), (533, 702)], GRID, 2)
    opened = _step(progress, 0.56, 0.73)
    _rect(draw, (313, 514, 408, 658), GOLD, BG, 3)
    for side in (-1, 1):
        outer = 360 + side * 44
        inset = 360 + side * (4 + opened * 37)
        panel = [(outer, 516), (inset, 516 + opened * 10), (inset, 656 - opened * 9), (outer, 656)]
        draw.polygon(panel, fill=_tone(GOLD, 0.18))
        _line(draw, panel + [panel[0]], GOLD, 2)
    position = _step(progress, 0.67, 0.94)
    if position > 0:
        _person(draw, 360 + position * 61, 665 + position * 88, 0.88,
                _tone(INK, _step(progress, 0.68, 0.83)), silhouette=True)
    minutes = round(7 * _step(progress, 0.12, 0.49))
    _label(draw, (360, 372), f"{minutes:02d}:00", 36, _tone(GOLD, 0.87 - 0.61 * opened))


def _house_cinematic(draw, progress, t):
    reveal = _step(progress, 0.01, 0.26)
    for side in (-1, 1):
        x = 360 + side * (263 - 24 * reveal)
        _line(draw, [(x, 608), (x, 455), (x + side * 87, 406)], _tone(COOL, 0.35), 3)
        _line(draw, [(x, 497), (x + side * 84, 465)], GRID, 2)
    _house_shape(draw, 360, 424, 444, _tone(COOL, 0.35 + 0.65 * reveal))
    _line(draw, [(120, 420), (184, 359), (536, 359), (600, 420)], _tone(GOLD, 0.32 + 0.42 * reveal), 3)
    doorway = (316, 449, 404, 593)
    _rect(draw, doorway, COOL, BG, 3)
    split = 37 * _step(progress, 0.093, 0.57)
    for side in (-1, 1):
        hinge = 360 + side * 42
        edge = 360 + side * (3 + split)
        panel = [(hinge, 450), (edge, 450 + split * 0.2), (edge, 593 - split * 0.14), (hinge, 593)]
        draw.polygon(panel, fill=_tone(RED, 0.17))
        _line(draw, panel + [panel[0]], _tone(GOLD, 0.5), 2)
        lantern_x = 360 + side * 149 + sin(t * 2.6 + side) * 5
        lantern_light = _step(progress, 0.12 if side < 0 else 0.22, 0.40)
        _line(draw, [(360 + side * 149, 411), (lantern_x, 452)], GRID, 2)
        _dot(draw, lantern_x, 467, 15, _tone(GOLD, lantern_light), hollow=True)
        _dot(draw, lantern_x, 467, 7, _tone(RED, lantern_light * 0.75))
    for row in range(5):
        y = 594 + row * 14
        reach = _step(progress, 0.29 + row * 0.037, 0.54 + row * 0.037)
        span = (111 + row * 20) * reach
        _line(draw, [(360 - span, y), (360 + span, y)], _tone(COOL, 0.5), 2)
    for day in range(7):
        x = 132 + day * 76
        mark = _step(progress, 0.29 + day * 0.073, 0.43 + day * 0.073)
        color = _tone(GOLD if day in (4, 5) else INK, 0.22 + mark * 0.73)
        if day:
            _line(draw, [(x - 52, 733), (x - 25, 733)], _tone(COOL, 0.37 + mark * 0.22))
        _rect(draw, (x - 22, 714, x + 22, 752), color, _tone(GOLD, mark * 0.09))
        _label(draw, (x, 733), f"{day + 1:02d}", 15, color)


def _feast_cinematic(draw, progress, t):
    for index, x in enumerate((110, 602, 201, 512, 278, 439, 361)):
        amount = _step(progress, 0.03 + index * 0.072, 0.35 + index * 0.072)
        if amount:
            side = -1 if x < 360 else 1
            walking_x = x + side * 43 * (1 - amount)
            walking_y = 451 + index % 3 * 19 + amount * 122
            lift = abs(sin(t * 9 + index)) * (1 - amount) * 5
            _person(draw, walking_x, walking_y - lift, 0.48 + amount * 0.47,
                    _tone(RED, amount * 0.68), silhouette=True)
    draw.ellipse((103, 574, 617, 757), fill=_tone(COOL, 0.12), outline=_tone(COOL, 0.55), width=3)
    draw.arc((123, 588, 597, 737), 12, 168, fill=GRID, width=2)
    for index, x in enumerate((233, 360, 487)):
        reveal = _step(progress, 0.04 + index * 0.044, 0.26 + index * 0.044)
        if not reveal:
            continue
        y = 649 - 47 * (index % 2) + 31 * (1 - reveal)
        progress_used = _step(progress, 0.38 + index * 0.08, 0.85 + index * 0.06)
        draw.arc((x - 42, y - 19, x + 42, y + 57), 12, 168, fill=_tone(COOL, reveal), width=3)
        draw.ellipse((x - 42, y - 15, x + 42, y + 14), outline=_tone(INK, reveal), fill=BG, width=2)
        for grain in range(21):
            if (grain * 8 % 21) / 21 >= progress_used:
                dx, dy = (grain * 23 % 65) - 32, (grain * 17 % 15) - 7
                _line(draw, [(x + dx, y + dy), (x + dx + 5, y + dy - 2)], _tone(INK, reveal), 2)
        if progress_used > 0.75:
            radius = 43 + 14 * progress_used + 3 * sin(t * 9 + index)
            draw.arc((x - radius, y - 22, x + radius, y + 26), 8, 172,
                     fill=_tone(RED, (progress_used - 0.75) * 3), width=2)


def _borrow_cinematic(draw, progress, t):
    release = _step(progress, 0.602, 0.79)
    lowering = _step(progress, 0.80, 0.98)
    for side in (-1, 1):
        _line(draw, [(360 + side * 283, 803), (360 + side * 83, 486)], _tone(COOL, 0.53), 2)
        for index in range(5):
            x = 360 + side * (72 + index * 18 + release * (114 - index * 14))
            y = 517 + index * 47 + min(7, index * 1.5) * sin(t * 2.8 + index)
            opacity = 0.33 + _step(progress, 0.04 + index * 0.024, 0.24 + index * 0.024) * 0.52
            _person(draw, x, y, 0.45 + index * 0.052, _tone(RED, opacity * (1 - lowering * 0.3)), silhouette=True)

    open_lid = _step(progress, 0.22, 0.51) * (1 - lowering)
    centered_y = 643 + lowering * 83
    width, height = 193 - lowering * 18, 198 - lowering * 22
    _coffin(draw, 360, centered_y, width, height, _tone(RED, 0.83 - lowering * 0.38), _tone(RED, 0.11))
    rise = _step(progress, 0.34, 0.59) * (1 - lowering)
    if rise > 0:
        _person(draw, 360, 683 - 76 * rise, 0.87 + 0.21 * rise,
                _tone(INK, 0.72 * rise), silhouette=True)
    _coffin(draw, 360 + 134 * open_lid, centered_y - 37 * open_lid, width, height,
            _tone(RED, 0.92 - lowering * 0.42), _tone(RED, 0.16))
    pulse = _step(progress, 0.596, 0.619) * (1 - _step(progress, 0.623, 0.77))
    if pulse > 0:
        radius = 64 + release * 163
        draw.ellipse((360 - radius, 541 - radius * 0.34, 360 + radius, 541 + radius * 0.34),
                     outline=_tone(GOLD, pulse), width=2)
    if lowering:
        for index in range(8):
            x = 246 + index * 30
            y = 778 + (index % 3) * 10
            _line(draw, [(x, y), (x + 13 * lowering, y - 1)], _tone(GOLD, lowering * 0.46), 2)


def _collision_cinematic(draw, progress, t):
    anticipation = _step(progress, 0.02, 0.18)
    charge = _step(progress, 0.13, 0.53)
    recoil = _step(progress, 0.53, 0.83)
    kick = _step(progress, 0.525, 0.545) * (1 - _step(progress, 0.55, 0.71))
    impact_x, impact_y = 378, 568
    _waves(draw, 610 + 9 * kick, COOL, phase=t * 2 + recoil * 2.6, count=8)
    for index in range(7):
        y = 543 + index * 15
        end = 177 + 49 * charge + index % 3 * 22
        level = anticipation * (1 - recoil) * (0.43 + (index % 3) * 0.12)
        _line(draw, [(31 + index * 9, y), (end, y - 13 * charge)], _tone(COOL, level), 2)
    _ship(draw, 604 - 61 * charge + 31 * recoil + 11 * kick, 567 - 8 * recoil + sin(t * 3) * 3,
          0.94, _tone(COOL, 0.78 + 0.18 * kick), facing=-1)
    _bus(draw, 126 - 10 * anticipation + 176 * charge - 56 * recoil - 8 * kick,
         589 - 24 * charge + 11 * recoil, 0.92, INK)
    if progress < 0.53:
        tip = 191 + 172 * charge
        _line(draw, [(tip, 577), (tip + 37, 572), (tip + 52, 572)], _tone(GOLD, anticipation * 0.39), 2)
    else:
        spread = _step(progress, 0.53, 0.91)
        flash = 1 - _step(progress, 0.54, 0.83)
        for index in range(16):
            angle = index * pi / 8 + (index % 3) * 0.08
            growth = 23 + (index % 4) * 14 + 139 * spread
            dx, dy = cos(angle), sin(angle) * 0.61
            tail = growth * (0.23 + 0.53 * spread)
            _line(draw, [(impact_x + dx * tail, impact_y + dy * tail),
                         (impact_x + dx * growth, impact_y + dy * growth)],
                  _tone(GOLD, 0.27 + flash * 0.65), 3 if index % 4 == 0 else 2)
        for offset in (0.0, 0.12):
            radius = 21 + 157 * max(0, spread - offset)
            draw.ellipse((impact_x - radius, impact_y - radius * 0.31, impact_x + radius, impact_y + radius * 0.31),
                         outline=_tone(INK, (1 - spread) * 0.65), width=2)


def _arcade_cinematic(draw, progress, t):
    _line(draw, [(92, 684), (626, 684)], GRID, 3)
    loss = _step(progress, 0.704, 0.765)
    key_light = max(_step(progress, center - 0.012, center) * (1 - _step(progress, center, center + 0.11))
                    for center in (0.122, 0.406))
    for index, x in enumerate((233, 487)):
        light = 1 if index == 0 else 1 - loss
        frame = _tone(COOL, 0.54 + 0.37 * light)
        cabinet = [(x - 98, 382), (x + 98, 382), (x + 107, 554), (x + 122, 602),
                   (x + 81, 664), (x - 81, 664), (x - 122, 602), (x - 107, 554)]
        draw.polygon(cabinet, fill=BG)
        _line(draw, cabinet + [cabinet[0]], frame, 3)
        _rect(draw, (x - 86, 394, x + 86, 418), frame, _tone(GOLD, 0.15 * light))
        draw.rounded_rectangle((x - 84, 433, x + 84, 566), radius=13, outline=frame,
                               fill=_tone(GOLD, 0.16 * light), width=3)
        for y in range(444, 558, 8):
            _line(draw, [(x - 72, y), (x + 72, y)], _tone(COOL, light * 0.19))
        active_until = t if index == 0 or progress <= 0.72 else t * 0.72 / progress
        for sign in (-1, 1):
            bar_y = 499 + 26 * sin(active_until * 3.5 + index * 0.8 + sign)
            bar_x = x + sign * 58
            _line(draw, [(bar_x, bar_y - 14), (bar_x, bar_y + 14)], _tone(INK, light), 4)
        _dot(draw, x + 53 * sin(active_until * 4.0 + index * 0.45),
             500 + 36 * sin(active_until * 3.45 + index * 0.3), 4, _tone(GOLD, light))
        if index == 1 and 0.06 < loss < 0.98:
            width = 71 * (1 - loss)
            _line(draw, [(x - width, 500), (x + width, 500)], _tone(INK, 1 - loss), 2)
        _line(draw, [(x - 107, 587), (x + 107, 587)], frame, 2)
        _line(draw, [(x - 49, 604), (x - 42, 588 + 3 * sin(t * 8 + index) * light)], _tone(INK, light), 2)
        for button in range(4):
            amount = 0.25 + 0.75 * _step(sin(t * 10 + button + index), 0.16, 0.93)
            _dot(draw, x + 10 + 13 * button, 600 + 4 * (button % 2), 3 + key_light,
                 _tone(GOLD, light * (amount + 0.39 * key_light)))
        shade = _tone(INK if index == 0 else COOL, 0.26 + 0.70 * light)
        _person(draw, x, 787, 1.31, shade, silhouette=True)
        _line(draw, [(x - 39, 787), (x + 39, 787)], GRID, 2)


def _temple_cinematic(draw, progress, t):
    _house_shape(draw, 360, 493, 469, _tone(COOL, 0.79))
    _line(draw, [(110, 491), (159, 439), (561, 439), (610, 491)], _tone(GOLD, 0.37), 3)
    for index in range(5):
        y, half = 689 + index * 22, 157 + index * 24
        _line(draw, [(360 - half, y), (360 + half, y)], _tone(COOL, 0.50 - index * 0.04), 2)

    wait = _step(progress, 0.10, 0.576)
    opened = _step(progress, 0.67, 0.83)
    closing = 0.14 * (1 - _step(progress, 0.041, 0.117))
    door_angle = opened + closing
    timer_light = (1 - _step(progress, 0.61, 0.79)) * _step(progress, 0.035, 0.18)
    for index in range(7):
        tick = _step(wait, index / 7, (index + 1) / 7)
        x = 306 + index * 18
        _line(draw, [(x, 409), (x, 415 - tick * 13)], _tone(GOLD, timer_light * (0.28 + 0.66 * tick)), 2)
    _label(draw, (360, 373), f"{round(wait * 7):02d}:00", 40, _tone(GOLD, timer_light * 0.97))

    door_y, lintel = 669, 523
    _rect(draw, (310, lintel, 410, door_y), _tone(GOLD, 0.71), BG, 3)
    for side in (-1, 1):
        hinge = 360 + side * 48
        edge = 360 + side * (2 + door_angle * 43)
        panel = [(hinge, lintel), (edge, lintel + door_angle * 11),
                 (edge, door_y - door_angle * 10), (hinge, door_y)]
        draw.polygon(panel, fill=_tone(GOLD, 0.12))
        _line(draw, panel + [panel[0]], _tone(GOLD, 0.7), 2)
    if opened:
        for spread in (28, 45, 62):
            shade = _tone(GOLD, opened * (80 - spread) / 112)
            _line(draw, [(360, door_y - 2), (360 + spread, door_y + 52 + spread * 0.24)], shade, 2)
    steps = _step(progress, 0.748, 0.967)
    if steps:
        _person(draw, 360 + steps * 112, 662 + steps * 120 - abs(sin(t * 9)) * 4,
                0.83 + steps * 0.53, _tone(INK, _step(progress, 0.748, 0.855)), silhouette=True)


_SCENES = {
    "post": _post,
    "graveyard": _graveyard,
    "room301": _room301,
    "newspaper": _newspaper,
    "house": _house,
    "feast": _feast,
    "borrow": _borrow,
    "black_letter": _black_letter,
    "lake": _lake,
    "painting": _painting,
    "fleet": _fleet,
    "sea_walk": _sea_walk,
    "collision": _collision,
    "rudder": _rudder,
    "seal": _seal,
    "playground": _playground,
    "thaw": _thaw,
    "name": _name,
    "arcade": _arcade,
    "temple": _temple,
}

_CINEMATIC_SCENES = {
    "house": _house_cinematic,
    "feast": _feast_cinematic,
    "borrow": _borrow_cinematic,
    "collision": _collision_cinematic,
    "arcade": _arcade_cinematic,
    "temple": _temple_cinematic,
}


def draw_late(draw, scene_id, t, duration, *, cinematic=False):
    """Paint a late scene at local time t, measured in seconds."""
    progress = min(1.0, max(0.0, t / max(duration, 0.001)))
    paint = _CINEMATIC_SCENES.get(scene_id, _SCENES[scene_id]) if cinematic else _SCENES[scene_id]
    paint(draw, progress, t)
