"""Render the widescreen 神秘复苏 motion-graphics edition."""

import argparse
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from early_diagrams import draw_early
from late_diagrams import draw_late
from render import FPS, ROOT, ease, font, render_music, render_video
from story import CHAPTERS
from vibe_cast import cast_side, draw_cast_name, has_cast, place_cast
from vibe_motion import beat_lift, camera_move, hit_motion, shock_ring, transition
from vibe_stage import make_stage
from vibe_story import SCENES


SIZE = WIDTH, HEIGHT = (1280, 720)
INK = "#F1E8D8"
GOLD = "#F2CF82"
PORTRAITS = ROOT / "杨间-角色立绘.png"
PORTRAIT_SHOTS = {
    "intro": ("school", "right"),
    "forum": ("school", "left"),
    "school": ("school", "right"),
    "hunger": ("school", "left"),
    "mirror": ("school", "right"),
    "scissors": ("coat", "left"),
    "newspaper": ("coat", "right"),
    "painting": ("coat", "left"),
    "seal": ("coat", "right"),
    "name": ("coat", "left"),
    "outro": ("coat", "right"),
}
WIDE_SHOTS = {"hotel", "bus", "bus_stop", "house", "collision", "fleet", "arcade", "temple"}


@lru_cache(maxsize=32)
def serif(size, weight=650):
    face = font(size, "NotoSerifSC-VF.ttf")
    face.set_variation_by_axes([weight])
    return face


@lru_cache(maxsize=2)
def portrait(era):
    if not PORTRAITS.is_file():
        return None
    with Image.open(PORTRAITS) as image:
        sheet = image.convert("RGBA")
    split = sheet.width // 2
    box = (0, 0, split, sheet.height) if era == "school" else (split, 0, sheet.width, sheet.height)
    character = sheet.crop(box)
    alpha_box = character.getchannel("A").getbbox()
    return character.crop(alpha_box) if alpha_box else None


def reveal(time, start, end):
    return ease((time - start) / (end - start))


def accent_at(scene, time):
    return max((reveal(time, at - 0.04, at) * (1 - reveal(time, at, at + 0.37))
                for at, effect in scene["sound"] if effect in {"impact", "rewind", "glass", "chime"}),
               default=0.0)


def spectral_eye(image, x, y, time, amount, *, gold=False, pulse=0):
    layer = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(layer)
    color = (245, 180, 96) if gold else (218, 59, 75)
    for ring in range(6):
        radius = 72 + ring * 26 + (time % 1.67) * 12 + pulse * (16 + ring * 5)
        opacity = int((65 - ring * 7 + 13 * pulse) * amount)
        draw.arc((x - radius, y - radius, x + radius, y + radius),
                 12 + time * 13, 335 + time * 13, fill=(*color, opacity), width=1)

    width = 139
    opening = (0.60 + 0.25 * cos(time * 1.7) + 0.26 * pulse) * 38
    pupil = x + sin(time * 1.2) * 9
    contour = [(x - width + 2 * width * step / 40, y - opening * sin(pi * step / 40))
               for step in range(41)]
    contour += [(x + width - 2 * width * step / 40, y + opening * sin(pi * step / 40))
                for step in range(41)]
    draw.polygon(contour, fill=(12, 6, 9, int(225 * amount)))
    draw.line(contour, fill=(*color, int(200 * amount)), width=2)
    draw.ellipse((pupil - 16, y - opening * 0.85, pupil + 16, y + opening * 0.85),
                 outline=(*color, int(208 * amount)), width=2)
    draw.polygon(((pupil, y - opening * 0.72), (pupil + 4 + 4 * pulse, y),
                  (pupil, y + opening * 0.72), (pupil - 4 - 4 * pulse, y)),
                 fill=(*color, int(233 * amount)))
    image.alpha_composite(layer)


def draw_walker(image, x, ground, time, *, gold, scale=1):
    """One continuous, animated silhouette for the city and the closing walk."""
    draw = ImageDraw.Draw(image)
    line = "#BD9E6E" if gold else "#B74C53"
    shadow = "#0D0B12"
    swing = sin(time * pi * 2.4) * 14
    bob = 2.5 * abs(sin(time * pi * 2.4))
    head = (x, ground - (119 + bob) * scale)
    waist = (x - 4 * scale, ground - (63 + bob) * scale)
    draw.ellipse((x - 30 * scale, ground - 4, x + 29 * scale, ground + 5),
                 fill=(12, 8, 16, 160))
    for direction in (-1, 1):
        knee = (x + (direction * 9 + swing * direction * 0.5) * scale, ground - 30 * scale)
        toe = (x + (direction * 13 + swing * direction) * scale, ground)
        draw.line((waist, knee, toe, (toe[0] + 8 * scale, ground)), fill=line, width=2, joint="curve")
    body = [
        (x - 11 * scale, head[1] + 16 * scale),
        (x + 9 * scale, head[1] + 15 * scale),
        (x + (18 + swing * 0.2) * scale, ground - 48 * scale),
        (x - 17 * scale, ground - 43 * scale),
    ]
    draw.polygon(body, fill=shadow, outline=line, width=2)
    draw.line(((x + 8 * scale, head[1] + 19 * scale), (x + 19 * scale, ground - 83 * scale),
               (x + (27 + swing * 0.4) * scale, ground - 85 * scale)), fill=line, width=2)
    radius = 10 * scale
    draw.ellipse((head[0] - radius, head[1] - radius, head[0] + radius, head[1] + radius),
                 fill=shadow, outline=line, width=2)
    draw.ellipse((x + 3 * scale, head[1] - 3, x + 6 * scale, head[1] + 1), fill="#EA6B58")


@lru_cache(maxsize=2)
def portrait_glow(era):
    art = portrait(era)
    width, height = (max(1, edge // 5) for edge in art.size)
    mask = Image.new("L", (width + 24, height + 24))
    mask.paste(art.getchannel("A").resize((width, height), Image.Resampling.BILINEAR), (12, 12))
    mask = mask.filter(ImageFilter.GaussianBlur(7)).point(lambda alpha: alpha // 3)
    glow = Image.new("RGBA", mask.size, (219, 117, 56) if era == "coat" else (177, 46, 75))
    glow.putalpha(mask)
    return glow


def place_portrait(image, entry, time, p, hit, *, paired=False):
    era, side = entry
    art = portrait(era)
    x = 275 if side == "left" else 1005
    if paired:
        x = 238 if side == "left" else 1036
    if art is None:
        draw_walker(image, x, 612, time, gold=era == "coat", scale=3.3)
        return x
    direction = 1 if side == "left" else -1
    breath = sin(time * 2.35) * 3
    height = round((570 if paired else 601) + 34 * ease(p) + 16 * hit + breath)
    width = round(art.width * height / art.height)
    scaled = art.resize((width, height), Image.Resampling.BILINEAR)
    lean = direction * (1.35 * sin(time * 1.4) + 2.2 * hit)
    posed = scaled.rotate(lean, Image.Resampling.BICUBIC, expand=True)
    entry_slide = (1 - reveal(time, 0, 0.49)) * 65 * direction
    x += round(entry_slide + sin(time * 1.3) * 10 + hit * 9 * direction)
    y = round(716 - posed.height - breath * 0.6)
    if hit > 0.09:
        glow = portrait_glow(era)
        width_scale = width / (glow.width - 24)
        height_scale = height / (glow.height - 24)
        halo = glow.resize((round(glow.width * width_scale), round(glow.height * height_scale)),
                           Image.Resampling.BILINEAR)
        image.alpha_composite(halo, (x - halo.width // 2, y - round(12 * height_scale)))
    image.alpha_composite(posed, (x - posed.width // 2, y))
    return x


def diagram(image, scene, time, p, *, subject_side=None, supporting=False):
    artwork = Image.new("RGBA", (720, 930))
    draw = ImageDraw.Draw(artwork)
    draw_diagram = draw_early if scene["chapter"] in CHAPTERS[:3] else draw_late
    draw_diagram(draw, scene["id"], time, scene["duration"], cinematic=True)
    artwork = artwork.crop((12, 244, 708, 914))
    cx = 910 if subject_side == "left" else 370 if subject_side == "right" else WIDTH // 2
    hit = accent_at(scene, time)
    zoom = 0.96 + 0.10 * ease(p) + 0.045 * hit
    stretch = 1.28 if scene["id"] in WIDE_SHOTS and subject_side is None else 1
    if supporting:
        cx = 837 if subject_side == "left" else 457 if subject_side == "right" else 670
        if scene["id"] in {"arcade", "temple"}:
            cx = 742
        zoom *= 0.90
        stretch = min(stretch, 1.12)
    size = (round(698 * zoom * stretch), round(586 * zoom))
    artwork = artwork.resize(size, Image.Resampling.BILINEAR)
    offset = (1 - reveal(time, 0, 0.24)) * 19
    image.alpha_composite(artwork, (round(cx - size[0] / 2), round(333 - size[1] / 2 + offset)))
    return cx - WIDTH // 2


@lru_cache(maxsize=1)
def footer():
    base = Image.new("RGBA", (1, 165))
    base.putdata([(4, 4, 8, round(238 * (index / 164) ** 1.3)) for index in range(165)])
    return base.resize((WIDTH, 165))


def draw_headline(image, scene):
    draw = ImageDraw.Draw(image)
    label = scene["chapter"] + "  /  " + scene["title"]
    draw.line((61, 49, 82, 49), fill="#C68859", width=2)
    draw.text((96, 49), label, font=font(19, "msyh.ttc"), anchor="lm", fill="#CCAFA1",
              stroke_width=1, stroke_fill="#100A0D")


def paint_caption(image, caption, keywords, onset):
    image.alpha_composite(footer(), (0, HEIGHT - 165))
    # At 720p most cuts read in one line. Retain two lines only when necessary.
    collapsed = caption.replace("\n", " ")
    lines = [collapsed] if serif(38).getlength(collapsed) <= 1080 else caption.splitlines()
    size = 36 if len(lines) > 1 else 38
    while max(serif(size + 3).getlength(line) for line in lines) > 1100:
        size -= 1
    draw = ImageDraw.Draw(image)
    y = 652 - (len(lines) - 1) * 21 + round(9 * (1 - reveal(onset, 0, 0.16)))
    for line in lines:
        eligible = [key for key in keywords if key and key in line]
        if eligible:
            key = eligible[0]
            left, right = line.split(key, 1)
            segments = ((left, INK, size), (key, GOLD, size + 3), (right, INK, size))
        else:
            segments = ((line, INK, size),)
        widths = [serif(part_size).getlength(part) for part, _, part_size in segments]
        x = WIDTH / 2 - sum(widths) / 2
        for (part, color, part_size), width in zip(segments, widths):
            draw.text((x, y), part, font=serif(part_size), fill=color, anchor="lm",
                      stroke_width=2, stroke_fill="#10090C")
            x += width
        y += 42


@lru_cache(maxsize=1)
def paper_card():
    card = Image.new("RGBA", (820, 290))
    draw = ImageDraw.Draw(card)
    corners = [(10, 18), (775, 7), (810, 19), (805, 272), (764, 281), (14, 279), (4, 254)]
    draw.polygon(corners, fill="#CBA879", outline="#F4CA95", width=2)
    draw.line((37, 40, 781, 38), fill="#AF8959", width=2)
    draw.line((36, 247, 783, 247), fill="#B48C5E", width=2)
    for step in range(340):
        x = 22 + (step * 317 % 770)
        y = 21 + (step * 97 % 251)
        draw.line((x, y, x + (step % 8 + 1), y + 1), fill="#BD9B70", width=1)
    shadow = Image.new("RGBA", (900, 350))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.ellipse((3, 6, 897, 344), fill=(182, 25, 44, 114))
    shadow = shadow.filter(ImageFilter.GaussianBlur(29))
    shadow.alpha_composite(card, (40, 30))
    return shadow


def draw_paper(image, scene, time):
    lift = round(18 * (1 - reveal(time, 0, 0.35)))
    image.alpha_composite(paper_card(), (190, 120 + lift))
    draw = ImageDraw.Draw(image)
    for line, y in zip(scene["captions"][0].splitlines(), (260, 330)):
        draw.text((640, y + lift), line, font=font(49, "simkai.ttf"), anchor="mm", fill="#55232A")
    draw_walker(image, 999 + min(1, time / 2) * 38, 608, time, gold=True, scale=1.02)


def draw_cover(image, scene, frame_number, time, p, force, sway):
    closing = scene["id"] == "outro"
    x = 805 + 15 * ease(p)
    spectral_eye(image, x, 192, time, 0.98, gold=closing, pulse=force + 0.25 * beat_lift(frame_number))
    place_portrait(image, PORTRAIT_SHOTS[scene["id"]], time, p, force)
    image = camera_move(image, scene, time, frame_number, force, sway)
    fade = 1 - reveal(time, 0, 0.25)
    draw = ImageDraw.Draw(image)
    left = 96 - round(fade * 23)
    upper = 240 if closing else 220
    title = "杨  间" if closing else "神秘复苏"
    draw.line((left, upper - 54, left + 50, upper - 54), fill="#C88653", width=3)
    draw.text((left + 67, upper - 54), "原著  佛前献花", font=font(22), fill="#D4BAA5", anchor="lm")
    draw.text((left, upper), title, font=serif(127 if closing else 112, 760), anchor="lt",
              fill=GOLD, stroke_width=2, stroke_fill="#694027")
    draw.text((left + 2, upper + 160), "再有人呼名，就现身救人" if closing else "从七中敲门，到镇守人间",
              font=serif(38), fill=INK)
    if closing:
        paint_caption(image, scene["captions"][0], scene.get("keywords", ()), time)
    else:
        draw.text((left + 3, upper + 220), "全书剧情  ·  含结局", font=font(24, "msyh.ttc"), fill="#D5A487")
    return image


def render_frame(scene, frame_number, time):
    scene_id = scene["id"]
    image = make_stage(scene, time, frame_number).convert("RGBA")
    p = time / scene["duration"]
    force, sway = hit_motion(scene, time)
    if scene_id in {"intro", "outro"}:
        return draw_cover(image, scene, frame_number, time, p, force, sway).convert("RGB")
    if scene_id == "paper":
        draw_paper(image, scene, time)
        image = camera_move(image, scene, time, frame_number, force, sway)
        transition(image, scene, time)
        return image.convert("RGB")

    hit = max(accent_at(scene, time), force)
    entry = PORTRAIT_SHOTS.get(scene_id)
    supporting = has_cast(scene)
    if entry:
        era, side = entry
        x = 468 if side == "left" else 812
        if scene_id in {"school", "hunger", "mirror", "seal", "name"}:
            spectral_eye(image, x, 208, time, min(0.96, 0.68 + 0.28 * hit),
                         gold=scene_id in {"name", "seal"}, pulse=0.75 * hit)
        shift = diagram(image, scene, time, p, subject_side=cast_side(scene) if supporting else side,
                        supporting=supporting)
        place_cast(image, scene, time, hit)
        place_portrait(image, entry, time, p, hit, paired=supporting)
    else:
        shift = diagram(image, scene, time, p, subject_side=cast_side(scene), supporting=supporting)
        if scene_id in {"rewind", "nail", "lake", "thaw", "playground"} and not supporting:
            draw_walker(image, 180 + 92 * ease(p), 573, time, gold=scene["chapter"] == CHAPTERS[-1])
        place_cast(image, scene, time, hit)
    shock_ring(image, scene, time, focal=795, horizontal_shift=shift if supporting else 0)
    image = camera_move(image, scene, time, frame_number, force, sway)
    transition(image, scene, time)
    draw_headline(image, scene)
    draw_cast_name(image, scene, time)
    blocks = scene["captions"]
    split = scene["duration"] * scene["caption_split"]
    index = int(len(blocks) == 2 and time >= split)
    paint_caption(image, blocks[index], scene.get("keywords", ()), time - split if index else time)
    return image.convert("RGB")


def contact_sheet(path):
    cell = (320, 180)
    columns = 4
    sheet = Image.new("RGB", (cell[0] * columns, cell[1] * ((len(SCENES) + columns - 1) // columns)))
    frame = 0
    for index, scene in enumerate(SCENES):
        when = scene["duration"] * 0.68
        image = render_frame(scene, frame + round(when * FPS), when)
        sheet.paste(image.resize(cell, Image.Resampling.LANCZOS),
                    (index % columns * cell[0], index // columns * cell[1]))
        frame += round(scene["duration"] * FPS)
    sheet.save(path)


def main():
    from vibe_score import build_cinematic_audio

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "神秘复苏-Vibe大赏-横屏版.mp4")
    parser.add_argument("--music-only", type=Path)
    parser.add_argument("--contact-sheet", type=Path)
    parser.add_argument("--audio-from", type=Path, help="Reuse the audio stream from the full cut.")
    parser.add_argument("--first", type=int)
    args = parser.parse_args()
    if args.audio_from and args.first is not None:
        parser.error("--audio-from expects the full cut without --first")
    scenes = SCENES[:args.first]
    if args.contact_sheet:
        contact_sheet(args.contact_sheet)
    elif args.music_only:
        render_music(args.music_only, scenes, audio_builder=build_cinematic_audio, title="神秘复苏｜横屏版配乐")
    else:
        render_video(args.output, scenes, frame_renderer=render_frame, size=SIZE,
                     audio_builder=build_cinematic_audio, audio_source=args.audio_from,
                     title="神秘复苏｜横屏动画版")


if __name__ == "__main__":
    main()
