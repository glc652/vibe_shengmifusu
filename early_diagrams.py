"""Procedural illustrations for the opening half of the video."""

from functools import lru_cache
from math import cos, exp, hypot, pi, sin

from PIL import ImageFont


BACKGROUND = '#101319'
INK = '#E6E2D7'
RED = '#A63B42'
GOLD = '#B59A64'
COOL = '#71838F'
GRID = '#303740'
PANEL = '#191E27'
DARK_RED = '#2D1A21'
DARK_GOLD = '#24211E'


@lru_cache(maxsize=20)
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size)


def progress(value, start=0.0, end=1.0):
    value = min(1.0, max(0.0, (value - start) / (end - start)))
    return value * value * (3.0 - 2.0 * value)


def circle(draw, x, y, radius, outline=None, fill=None, width=2):
    draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=fill, outline=outline, width=width)


def segment(draw, start, end, color=INK, width=2, amount=1.0):
    sx, sy = start
    ex, ey = end
    draw.line([start, (sx + (ex-sx) * amount, sy + (ey-sy) * amount)], fill=color, width=width)


def dashed(draw, start, end, color=GRID, length=9, gap=8):
    sx, sy = start
    ex, ey = end
    total = hypot(ex-sx, ey-sy)
    if total == 0:
        return
    for position in range(0, int(total), length + gap):
        stop = min(total, position + length)
        draw.line((sx + (ex-sx)*position/total, sy + (ey-sy)*position/total,
                   sx + (ex-sx)*stop/total, sy + (ey-sy)*stop/total), fill=color, width=2)


def label(draw, position, content, color=INK, size=26, anchor='mm'):
    draw.text(position, content, font=font(size), fill=color, anchor=anchor)


def brackets(draw, box, color=GRID, length=18):
    x1, y1, x2, y2 = box
    for x, y, horizontal, vertical in ((x1, y1, 1, 1), (x2, y1, -1, 1),
                                       (x1, y2, 1, -1), (x2, y2, -1, -1)):
        draw.line([(x+horizontal*length, y), (x, y), (x, y+vertical*length)], fill=color, width=2)


def dot(draw, x, y, color=RED, radius=6):
    circle(draw, x, y, radius, fill=color)
    circle(draw, x, y, radius+5, outline=color, width=1)


def eye(draw, x, y, size, openness=1.0, color=RED):
    half_height = max(2, size * .44 * openness)
    points = [(x-size+i*size/10, y-sin(i*pi/20)*half_height) for i in range(21)]
    points += [(x+size-i*size/10, y+sin(i*pi/20)*half_height) for i in range(21)]
    draw.polygon(points, fill=BACKGROUND)
    draw.line(points + [points[0]], fill=color, width=4, joint='curve')
    if openness > .25:
        circle(draw, x, y, half_height*.67, outline=color, width=3)
        circle(draw, x, y, max(2, half_height*.2), fill=color)


def figure(draw, x, ground, scale=1.0, color=COOL, head=True):
    if head:
        circle(draw, x, ground-99*scale, 13*scale, outline=color, fill=BACKGROUND, width=3)
    paths = [(-20,-25),(-17,-66),(-8,-77),(8,-77),(17,-66),(20,-25)]
    draw.line([(x+px*scale, ground+py*scale) for px,py in paths], fill=color, width=3, joint='curve')
    draw.line([(x-10*scale,ground-56*scale),(x-8*scale,ground),(x-20*scale,ground)], fill=color, width=3)
    draw.line([(x+10*scale,ground-56*scale),(x+8*scale,ground),(x+20*scale,ground)], fill=color, width=3)


def coffin(draw, x, y, scale, color=GOLD, fill=DARK_GOLD, width=3):
    form = [(-46,-122),(46,-122),(77,-53),(48,126),(-48,126),(-77,-53)]
    points = [(x+px*scale,y+py*scale) for px,py in form]
    draw.polygon(points, fill=fill)
    draw.line(points + [points[0]], fill=color, width=width, joint='curve')


def paper(draw, p):
    y = 320 + 24 * (1-progress(p, 0, .27))
    corners = [(164,y+17),(539,y),(569,y+43),(558,y+440),(525,y+464),(170,y+450),(148,y+424),(150,y+61)]
    draw.polygon([(x+12,py+16) for x,py in corners], fill='#0A0D11')
    draw.polygon(corners, fill=DARK_GOLD)
    draw.line(corners+[corners[0]], fill=GOLD, width=3, joint='curve')
    brackets(draw, (126, y-22, 598, y+488), COOL, 26)
    for index in range(45):
        x = 174 + index*73 % 365
        yy = y + 38 + index*67 % 388
        segment(draw, (x,yy), (x+13+index*11 % 25,yy+(index%5)-2), '#342C25')
    rows = [(213, .12, 203, 472), (267, .24, 234, 513), (314, .40, 211, 455)]
    for row, start, left, right in rows:
        reveal = progress(p, start, start + .25)
        for glyph in range(11):
            gx = left + (right-left) * glyph / 11
            if glyph >= reveal*11:
                break
            xx = 10 + (glyph*13 + int(row)) % 7
            draw.line([(gx,y+row-6),(gx+xx,y+row-5),(gx+xx*.62,y+row+11)], fill=GOLD, width=2)
            segment(draw, (gx+4,y+row+5), (gx+xx-1,y+row+3), COOL)
    eye(draw, 360, y+112, 64, progress(p,.26,.64), RED)
    circle(draw, 501, y+390, 25, outline=RED, width=2)
    draw.rectangle((492, y+381, 508, y+399), outline=RED, width=2)


def forum(draw, p):
    draw.rounded_rectangle((110, 329, 390, 762), radius=32, fill=PANEL, outline=COOL, width=3)
    draw.rounded_rectangle((128, 353, 372, 732), radius=18, fill=BACKGROUND, outline=GRID, width=2)
    draw.rounded_rectangle((214, 340, 278, 346), radius=3, fill=GRID)
    label(draw, (151, 391), '论坛', COOL, 23, 'lm')
    for row in range(5):
        yy = 423 + row * 30
        circle(draw, 150, yy, 5, fill=COOL)
        segment(draw, (168, yy), (284+36*(row%2), yy), GRID, 4, progress(p, .025*row, .18+.025*row))
    draw.rounded_rectangle((145, 584, 355, 667), radius=9, fill=DARK_RED, outline=RED, width=2)
    for index in range(22):
        height = 9 + ((index*11) % 19) * (.5 + .5*sin(index*.34))
        height *= progress(p, .12 + index*.012, .24 + index*.012)
        line_y = 625
        segment(draw, (160+index*8,line_y-height), (160+index*8,line_y+height), RED, 3)
    door = (493, 410, 617, 702)
    draw.rectangle(door, fill='#0A0E14', outline=COOL, width=4)
    draw.rectangle((504, 424, 603, 702), outline=GRID, width=2)
    circle(draw, 583, 571, 5, fill=GOLD)
    dashed(draw,(390,625),(494,571),COOL)
    for index in range(3):
        reach = progress(p,.37+index*.13,.65+index*.13)
        if reach:
            xx = 405 + index*27
            radius = 13 + 27*reach
            draw.arc((xx-radius,584-radius,xx+radius,584+radius), -62,62,fill=RED,width=3)


def blackboard(draw, p):
    draw.rectangle((93, 344, 627, 755), fill=DARK_GOLD, outline=GOLD, width=3)
    draw.rectangle((108, 358, 612, 720), fill='#142021', outline=GRID, width=2)
    draw.line([(93,728),(627,728)], fill=GOLD, width=3)
    for i in range(31):
        x = 123 + (i*91) % 456
        y = 381 + (i*47) % 309
        segment(draw,(x,y),(x+18+i%11,y+3),(35,48,47),1)
    for index, title in enumerate(('鬼无法被杀死。','能对付鬼的只有鬼。','洞察鬼的规律')):
        show = progress(p, .04+index*.21, .22+index*.21)
        if show <= 0:
            continue
        y = 440 + index*92
        dot(draw, 146, y, color=RED if index == 2 else COOL, radius=4)
        count = max(1, int(len(title)*show))
        label(draw,(180,y),title[:count], INK,35,'lm')
        segment(draw,(178,y+29),(544,y+29), RED if index == 2 else GRID,2,show)
    draw.line([(159,737),(187,737)], fill=INK, width=3)
    draw.line([(501,737),(542,739)], fill=COOL, width=5)


def school(draw, p):
    lift = progress(p,.20,.72)
    vanishing = (360, 515)
    frame = (84,340,636,749)
    draw.rectangle(frame, outline=GRID, width=2)
    for x,y in ((84,340),(636,340),(84,749),(636,749),(84,573),(636,573)):
        segment(draw, (x,y), vanishing, COOL, 2)
    for index in range(4):
        extent = (index+1) / 4
        st = 255 * extent
        draw.rectangle((360-st, 516-extent*160, 360+st, 516+extent*203), outline=GRID, width=2)
    door = (316,433,404,609)
    draw.rectangle(door, fill=BACKGROUND, outline=COOL, width=3)
    draw.rectangle((326,445,394,609), outline=GRID)
    for offset in range(4):
        wave = progress(p,.06+offset*.10,.23+offset*.10)
        if wave:
            circle(draw, 360, 515, 30+offset*21+wave*10, outline=GRID, width=2)
    eye(draw, 360, 515, 91, lift)
    walk = progress(p,.54,.9)
    dashed(draw,(366,614),(513,711),COOL,6,8)
    dot(draw,366+(513-366)*walk,614+(711-614)*walk,RED,5)
    brackets(draw, (74,330,647,760), COOL)


def market(draw,p):
    draw.rounded_rectangle((80,354,640,758), radius=12, fill=PANEL, outline=GRID, width=2)
    for shelf in (142,239,481,578):
        draw.rectangle((shelf-34,431,shelf+34,642), outline=COOL, width=2)
        for yy in range(464,630,36):
            segment(draw,(shelf-34,yy),(shelf+34,yy),GRID,2)
    end = progress(p,.32,.8)
    figure(draw,360,605+end*79,1.55-end*.83,RED,head=False)
    box_y = 665 + (1-progress(p,.14,.48))*45
    draw.polygon([(316,box_y),(404,box_y),(430,box_y+32),(343,box_y+32)], fill=DARK_GOLD)
    draw.line([(316,box_y),(404,box_y),(430,box_y+32),(343,box_y+32),(316,box_y),(316,box_y+62),(343,box_y+92),(430,box_y+92),(430,box_y+32)], fill=GOLD,width=3)
    segment(draw,(343,box_y+32),(343,box_y+92),GOLD,2)
    if end > .72:
        lid = progress(p,.74,.94)
        segment(draw,(316,box_y),(404,box_y),INK,3,lid)
        dot(draw,383,box_y+56,GOLD,4)


HOUSES = [(135,432,58,45), (207,388,60,45), (328,393,61,45), (440,383,66,55),
          (527,431,56,52), (155,542,65,55), (262,516,61,49), (399,530,64,47),
          (499,555,55,60), (133,657,59,47), (252,633,55,49), (456,645,51,66),
          (528,694,49,51)]


def village(draw, p):
    close = progress(p, .25, .76)
    for index, (x,y,w,h) in enumerate(HOUSES):
        x += ((360-x)*.36)*close
        y += ((551-y)*.25)*close
        draw.rectangle((x,y,x+w,y+h), fill=PANEL, outline=GRID if index%4 else COOL, width=2)
        draw.line([(x,y+7),(x+w/2,y-12),(x+w,y+7)], fill=COOL, width=2)
    for i in range(4):
        x = 113+i*137
        dashed(draw,(x,408),(x+37,741),GRID)
    coffin(draw, 360,553, .62 + .3*close, GOLD, DARK_GOLD)
    for j in range(9):
        angle = j / 9 * 2*pi
        x = 360 + 220*cos(angle)
        y = 555 + 185*sin(angle)
        color = RED if p < .34+j*.065 else GRID
        dot(draw,x,y,color,4)
        if color == RED:
            segment(draw,(x,y),(x+(360-x)*.17,y+(553-y)*.17),RED)
    label(draw,(360,806),'黄岗村',COOL,24)


def coffin_scene(draw,p):
    coffin(draw,360,546,1.38, GOLD, DARK_GOLD)
    coffin(draw,360,546,1.19, GRID, DARK_GOLD, 2)
    body_y = 582 - 144 * progress(p,.08,.45)
    figure(draw,359,body_y,.74,COOL)
    lock = progress(p,.43,.72)
    coffin(draw,360+206*(1-lock),546,1.38,GOLD,DARK_GOLD,2)
    if lock > .52:
        eye(draw,360,541,48,progress(p,.59,.79))
    for i,(x,label_text,color) in enumerate(((145,'鬼眼',RED),(576,'鬼影',COOL))):
        start = progress(p,.61+i*.04,.89)
        if start:
            circle(draw,x,737,34,outline=color,width=2)
            label(draw,(x,737),label_text,color,22)
            target = 328 if i == 0 else 392
            segment(draw,(x,691),(target,671),color,2,start)


def hunger(draw,p):
    expanding = progress(p,.12,.8)
    brackets(draw,(66,341,654,765),COOL)
    label(draw,(360,795),'大昌市',COOL,24)
    for i in range(22):
        x = 89 + (i*73 % 497)
        y = 370 + (i*83 % 338)
        distance = hypot(x-360,y-550)
        fill = DARK_RED if distance < expanding*283 else PANEL
        outline = RED if distance < expanding*245 else GRID
        w = 24 + i*17%54
        h = 17 + i*13%32
        draw.rectangle((x,y,x+w,y+h),fill=fill,outline=outline,width=2)
    for r in (67,133,195,247):
        reached = expanding * r
        if reached > 7:
            circle(draw,360,550,reached,outline=RED,width=2)
    circle(draw,360,550,28,fill=DARK_RED,outline=RED,width=3)
    figure(draw,360,566,.28,RED)


def mirror(draw,p):
    shift = progress(p,.38,.76)
    draw.rounded_rectangle((282,326,438,738), radius=76, fill=DARK_GOLD, outline=GOLD, width=3)
    draw.rounded_rectangle((293,338,427,725), radius=64, fill=PANEL, outline=COOL, width=2)
    for i in range(3):
        segment(draw,(306+i*15,432+i*27),(400+i*4,366+i*31),GRID,2)
    figure(draw,362,644,1.14,RED if shift>.7 else GRID)
    circle(draw,362,527,14,outline=RED,width=2)
    x = 456+102*shift
    figure(draw,x,647,1.08,GRID if shift>.62 else COOL,head=False)
    figure(draw,153,647,1.08,COOL if shift>.5 else GRID)
    dashed(draw,(176,536),(284,536),COOL)
    dashed(draw,(438,536),(x-22,536),COOL)
    if shift > .65:
        eye(draw,169,719,32,1)
        draw.rectangle((524,697,598,741),outline=GRID,width=2)
        segment(draw,(552,705),(552,733),COOL,4)
        segment(draw,(570,705),(570,733),COOL,4)


def clock_face(draw, x, y, minutes, color):
    circle(draw,x,y,116,outline=GRID,width=2)
    circle(draw,x,y,102,outline=color,width=3)
    for i in range(12):
        a = i*pi/6
        segment(draw,(x+91*sin(a),y+91*cos(a)),(x+98*sin(a),y+98*cos(a)),color,3 if i%3==0 else 2)
    for ticks, length, width in ((minutes,72,4), (minutes/12+40,51,5)):
        angle = ticks*pi/30
        segment(draw,(x,y),(x+length*sin(angle),y-length*cos(angle)),color,width)
    circle(draw,x,y,8,fill=color)


def rewind(draw,p):
    rewind_amount = progress(p,.24,.68)
    clock_face(draw,210,542,49 - 40*rewind_amount,RED)
    clock_face(draw,510,542,49 + 7*p,COOL)
    label(draw,(210,692),'城内',RED,27)
    label(draw,(510,692),'城外',COOL,27)
    segment(draw,(360,372),(360,734),GRID)
    angle = -90 - rewind_amount*240
    if rewind_amount > 0:
        draw.arc((76,408,344,676),angle,-90,fill=RED,width=4)
        label(draw,(210,782),f'−{round(40*rewind_amount):02d} 分钟',INK,27)


def nail(draw,p):
    field = progress(p,.02,.36)
    impact = progress(p,.34,.72)
    for i in range(4):
        rad = 75+i*37
        circle(draw,453,550,rad,outline=RED if i == 3 else GRID,width=3 if i==3 else 2)
    eye(draw,142,550,63,.85)
    figure(draw,453,602,.74,RED)
    if field > 0:
        segment(draw,(148,550),(443,550),RED,3,field)
    strike_x = 152+298*impact
    if impact > 0:
        draw.polygon([(strike_x-56,543),(strike_x-56,557),(strike_x-44,554),(strike_x,550),(strike_x-44,546)],fill=GOLD)
    if impact > .96:
        circle(draw,451,550,31,outline=GOLD,width=2)
        for i in range(12):
            a=i*pi/6
            draw.line((451+37*cos(a),550+37*sin(a),451+57*cos(a),550+57*sin(a)),fill=GOLD,width=2)
    label(draw,(453,792),'重启范围',COOL,24)


@lru_cache(maxsize=128)
def _dim_color(color, level):
    return tuple(round(int(BACKGROUND[index:index+2], 16) * (1 - level / 24)
                       + int(color[index:index+2], 16) * level / 24)
                 for index in (1, 3, 5))


def _light(color, amount):
    return _dim_color(color, round(min(1, max(0, amount)) * 24))


def cinematic_school(draw, p):
    door_opens = progress(p, .18, .52)
    pupil_reveal = progress(p, .48, .66)
    escape = progress(p, .66, .94)
    center = (360, 508)
    frame = (82, 337, 638, 760)
    draw.rectangle(frame, outline=GRID, width=2)
    for edge in ((82, 337), (638, 337), (82, 760), (638, 760), (82, 575), (638, 575)):
        segment(draw, edge, center, _light(COOL, .58))
    for index in range(4):
        depth = (index + 1) / 4
        width = 259 * depth
        draw.rectangle((360-width, 510-depth*154, 360+width, 510+depth*211),
                       outline=_light(COOL, .23 + .19 * door_opens), width=2)

    left, top, right, bottom = 310, 411, 411, 616
    slit = 95 * door_opens
    if slit > 1:
        for layer in range(3):
            spread = (22 + layer * 17) * door_opens
            shade = _light(RED, .22 - layer * .052)
            draw.polygon([(right-slit, bottom), (right, bottom), (right+spread, 740),
                          (right-slit-spread, 740)], fill=shade)
    draw.rectangle((left, top, right, bottom), fill='#0A0D12', outline=COOL, width=3)
    if door_opens > .42:
        trace = progress(p, .31, .53)
        figure(draw, 374+17*trace, 610-4*trace, .6, _light(RED, .72 * (1 - pupil_reveal)))
    edge = right - slit
    panel_top, panel_bottom = top + 10 + 20*door_opens, bottom - 11 - 16*door_opens
    panel = [(left+9, top+10), (max(left+14, edge-8), panel_top),
             (max(left+14, edge-8), panel_bottom), (left+9, bottom-10)]
    draw.polygon(panel, fill=PANEL)
    draw.line(panel + [panel[0]], fill=COOL, width=2)
    if slit < 81:
        circle(draw, edge-17, 530+13*door_opens, 3, fill=_light(GOLD, 1-door_opens*.5))
    if slit > 2:
        segment(draw, (right-2, top+8), (right-2, bottom-4), _light(RED, .5 + pupil_reveal*.5), 3)

    if pupil_reveal > 0:
        blink = .76 + .24 * progress(p, .57, .72)
        power = _light(RED, .36 + pupil_reveal * .64)
        eye(draw, 360, 514, 48 + 49*pupil_reveal, blink*pupil_reveal, power)
        if p < .87:
            reach = progress(p, .53, .87)
            for index in range(3):
                radius = 62 + 26*index + 46*reach
                amount = (1-reach) * (.38-index*.08)
                draw.arc((360-radius, 514-radius, 360+radius, 514+radius), -31, 25,
                         fill=_light(RED, amount), width=2)
    dashed(draw, (360, 628), (522, 730), _light(COOL, .35 + .28*escape), 6, 8)
    for index in range(4):
        step = max(0, escape - index*.19)
        if step > 0:
            dot(draw, 360+162*step, 628+102*step, RED if index == 0 else INK, 5 if index == 0 else 3)
    brackets(draw, (73, 328, 646, 768), COOL)


def cinematic_mirror(draw, p):
    # Each of the existing sound cues lands on a visual reaction.
    approach = progress(p, .17, .51)
    locked = progress(p, .48, .62)
    recovery = progress(p, .72, .91)
    glass_hit = max(0.0, 1 - abs(p - .887) / .07)
    rebound = max(0, p - .492)
    recoil = 13 * exp(-rebound*15) * sin(rebound*52)
    center = 360 + recoil

    for index in range(2):
        inset = 10 * index
        draw.rounded_rectangle((center-101+inset, 325+inset, center+101-inset, 743-inset), radius=68-inset,
                               fill=DARK_GOLD if index == 0 else PANEL, outline=GOLD if index == 0 else COOL, width=3)

    reflection_ground = 654 - 10 * approach
    # The reflected figure holds position while the external shadow continues moving.
    figure(draw, center, reflection_ground + 13*max(0, 1-abs(p-.16)/.10), 1.25,
           _light(RED, .45 + .49*locked))
    shadow_x = 553 - 94*approach + 13*locked
    human_x = 172 + 53*approach - 65*recovery
    dashed(draw, (human_x+23, 556), (center-94, 556), _light(COOL, .48 + .24*locked))
    dashed(draw, (center+94, 556), (max(center+108, shadow_x-23), 556), _light(RED, .4 + .47*locked))
    if approach > .02:
        for index in range(3, 0, -1):
            trail_x = shadow_x + index * (13 - locked*10)
            figure(draw, trail_x, 661 + index*3, 1.17, _light(RED, .36*(1-locked)*(.95-index*.2)), head=False)
    figure(draw, shadow_x, 661, 1.17, _light(COOL, .55 + .44*approach), head=False)
    figure(draw, human_x, 661, 1.13, _light(INK, .41+.55*recovery))

    fracture = progress(p, .155, .29)
    for x, y in ((-65, -98), (60, -126), (39, 106), (-55, 74)):
        pivot = (center + x*.55*fracture, 531 + y*.40*fracture)
        segment(draw, (center, 531), pivot, _light(GOLD, .26+.43*glass_hit), 2)
        segment(draw, pivot, (center+x*fracture, 531+y*fracture), _light(GOLD, .22+.35*glass_hit), 2)
    if locked > 0:
        radius = 39+11*(1-locked)
        circle(draw, center, 531, radius, outline=_light(RED, .34+.58*locked), width=2)
    if glass_hit or recovery > .74:
        eye(draw, human_x, 714, 29, max(recovery, glass_hit*.72), _light(RED, .52+.39*recovery))
    brackets(draw, (102, 315, 615, 759), _light(COOL, .6))


def cinematic_rewind(draw, p):
    movement = progress(p, .32, .80)
    tick = 43 + 10 * p
    center_x, center_y = 210, 546
    if movement > 0:
        for index in range(7, 0, -1):
            history = progress(p-index*.018, .32, .8)
            difference = movement - history
            if difference > .003:
                angle = (tick - 40 * history) * pi / 30
                position = (center_x+78*sin(angle), center_y-78*cos(angle))
                segment(draw, (center_x, center_y), position, _light(RED, .61-index*.065), 3)
        for index in range(2):
            radius = 128 + index*12
            draw.arc((center_x-radius, center_y-radius, center_x+radius, center_y+radius),
                     -90-movement*240, -90, fill=_light(RED, .95-index*.50), width=4-index)
    clock_face(draw, center_x, center_y, tick-40*movement, RED)
    clock_face(draw, 511, center_y, tick, COOL)
    for x, title, color in ((center_x, '城内', RED), (511, '城外', COOL)):
        label(draw, (x, 700), title, color, 28)
    segment(draw, (360, 383), (360, 741), GRID)
    if movement > 0:
        label(draw, (center_x, 785), f'−{round(40*movement):02d} 分钟', INK, 30)
    if .60 < p < .78:
        for index in range(3):
            origin = 303-index*15
            amount = progress(p, .60+index*.022, .69+index*.021)
            if amount > 0:
                x = origin - amount*26
                draw.line([(x+10, 412), (x, 419), (x+10, 426)],
                          fill=_light(RED, .74*(1-amount*.48)), width=3)


def cinematic_nail(draw, p):
    locked = p >= .70
    focus = progress(p, .07, .43)
    approach = progress(p, .46, .70) ** 1.35
    settle = progress(p, .70, .96)
    cx, cy = 451, 549
    for index in range(4):
        radius = (78 + index*35)*(1 + .035*sin(p * 18 + index)*(1-settle))
        boundary = RED if index == 3 else GRID
        circle(draw, cx, cy, radius, outline=_light(boundary, 1 - .27*settle), width=3 if index == 3 else 2)
    eye(draw, 145, cy, 53+7*focus, .4+.58*focus, _light(RED, .74+.26*focus))
    figure(draw, cx, 610, .91, _light(RED, 1-.52*settle))
    dashed(draw, (196, cy), (cx, cy), _light(COOL, .43+.45*focus), 7, 6)
    if focus:
        segment(draw, (199, cy), (cx, cy), _light(RED, .57+.26*focus), 2, focus)
    if approach:
        tip_x = 192 + (cx-192)*approach
        if not locked:
            for index in range(5, 0, -1):
                length = (18+index*15)*approach
                y = cy + ((index+1)//2)*4*(-1 if index % 2 else 1)
                segment(draw, (max(154, tip_x-length-20), y), (tip_x-19, y),
                        _light(GOLD, .83-index*.12), 2)
        polygon = [(tip_x-59, cy-6), (tip_x-61, cy-14), (tip_x-70, cy-14), (tip_x-70, cy+14),
                   (tip_x-61, cy+14), (tip_x-59, cy+6), (tip_x-42, cy+5), (tip_x, cy), (tip_x-42, cy-5)]
        draw.polygon(polygon, fill=GOLD)
        segment(draw, (tip_x-58, cy), (tip_x-16, cy), INK, 2)
    if locked:
        elapsed = p - .70
        flare = _light(INK, .51 + .49 * exp(-elapsed * 19))
        for index in range(12):
            angle = index*pi/6
            reach = 44 + settle*(44+index%3*8)
            ray_start = 16 + settle * 38
            segment(draw, (cx+ray_start*cos(angle), cy+ray_start*sin(angle)),
                    (cx+reach*cos(angle), cy+reach*sin(angle)), _light(GOLD, .81*(1-settle)), 2)
        circle(draw, cx, cy, 15+23*settle, outline=_light(GOLD, 1-.69*settle), width=2)
        circle(draw, cx, cy, 4, fill=flare)
        brackets(draw, (cx-38, cy-38, cx+38, cy+38), _light(GOLD, .5+.5*settle), 9)
    label(draw, (cx, 791), '重启范围', COOL, 24)


def bus_body(draw, center_x, y, protected=True, seated=False, wheel_phase=0.0):
    x = center_x - 232
    shell = COOL if protected else GRID
    draw.rounded_rectangle((x,y,x+464,y+214),radius=25,fill=PANEL,outline=shell,width=4)
    draw.rounded_rectangle((x+17,y+27,x+449,y+125),radius=11,fill=BACKGROUND,outline=shell,width=2)
    for position in range(78,404,76):
        segment(draw,(x+position,y+28),(x+position,y+125),shell,2)
    segment(draw,(x+15,y+152),(x+449,y+152),shell,3)
    for position in (93,370):
        circle(draw,x+position,y+212,34,outline=shell,fill=BACKGROUND,width=3)
        circle(draw,x+position,y+212,19,outline=GRID,width=2)
        for j in range(3):
            angle=j*2*pi/3 + wheel_phase
            segment(draw,(x+position,y+212),(x+position+17*sin(angle),y+212+17*cos(angle)),shell,2)
    for position in range(29,330,76):
        draw.line([(x+position,y+107),(x+position,y+80),(x+position+13,y+88),(x+position+29,y+88),(x+position+29,y+107)],fill=GRID,width=3)
    if seated:
        circle(draw,x+411,y+59,12,outline=RED,width=2)
        draw.line([(x+401,y+70),(x+394,y+86),(x+384,y+81)],fill=RED,width=3)
    return x


def bus(draw,p):
    road_y = 697
    for step in (0,29,58,90):
        segment(draw,(66,road_y+step),(656,road_y+step),GRID)
    for index in range(9):
        left = 82 + ((index*78 - p*135) % 555)
        segment(draw,(left,road_y+30),(min(652,left+39),road_y+30),COOL,2)
    x = bus_body(draw,342+32*progress(p,.06,.9),462,True,p<.28,p*8*pi)
    if p >= .28:
        amount = progress(p,.28,.53)
        circle(draw,x+411+13*amount,521+39*amount,12,outline=RED,width=2)
        segment(draw,(x+400+13*amount,531+34*amount),(x+382+11*amount,547+36*amount), RED,3)
    for j in range(6):
        yy = 499+j*23
        length = 18 + (j*13)%23
        segment(draw,(x-35,yy),(x-35+length,yy),COOL,width=2)
    brackets(draw,(86,413,645,813),GRID,23)


def bus_stop(draw,p):
    out = progress(p,.57,.83)
    stopped = p >= .73
    x = bus_body(draw,353,537,not stopped)
    draw.rounded_rectangle((275,348,445,456),radius=12,outline=COOL,fill=PANEL,width=3)
    count = '04' if p < .35 else '05'
    label(draw,(360,396),count,GOLD if p < .35 else RED,47)
    label(draw,(360,491),'车上厉鬼',COOL,26)
    for i in range(4):
        start = progress(p,.29+i*.07,.50+i*.07)
        x_pos = x+44+i*77
        if start:
            circle(draw,x_pos,606,16,outline=RED,width=2)
            segment(draw,(x_pos-14,640),(x_pos+14,640),RED,3,start)
    segment(draw,(66,801),(652,801),GRID,2)
    if stopped:
        for i in range(3):
            stroke = out * 36
            x_pos = x+453+i*12
            segment(draw,(x_pos,615+i*16),(x_pos+stroke,592+i*24),RED,3)
        label(draw,(360,839),'熄火',RED,27)


def hotel(draw,p):
    creep = progress(p,.26,.77)
    focus = (360,484)
    outer = (80,341,640,770)
    draw.rectangle(outer,fill=PANEL,outline=GRID,width=2)
    for x,y in ((80,341),(640,341),(80,770),(640,770)):
        segment(draw,(x,y),focus,COOL,2)
    for i in range(7):
        f = (i+1)/7
        s = f * (.82+creep*.18)
        draw.rectangle((360-269*s,484-141*s,360+269*s,484+277*s),outline=GRID,width=2)
    for x, name in ((139,'13'),(581,'31')):
        panel = (x-41,424,x+41,483)
        draw.rounded_rectangle(panel,radius=7,outline=GOLD,fill=DARK_GOLD,width=2)
        label(draw,(x,452),name,GOLD,35)
        dashed(draw,(x,491),(360+(x-360)*.5,553),COOL)
    if creep > .23:
        size = 7+40*creep
        blade = [(360-size*.35,555-size),(367,555-size),(359+size*.37,554),(351,566),(352,552)]
        draw.polygon(blade,fill=RED)
        segment(draw,(355,558),(355,571+size*.39),COOL,4)
    label(draw,(360,806),'凯撒大酒店',COOL,25)


def training(draw,p):
    size = progress(p,.08,.55)
    overlap = progress(p,.51,.88)
    brackets(draw,(67,339,653,766),COOL)
    for xx in range(104,654,43):
        segment(draw,(xx,359),(xx,754),GRID)
    for yy in range(359,755,43):
        segment(draw,(82,yy),(642,yy),GRID)
    dark = (2,4,8)
    circle(draw,265,565,53+140*size, fill=dark, outline=RED, width=3)
    for i,(x,y) in enumerate(((121,434),(354,420),(385,669),(176,714),(544,666),(559,432))):
        if hypot(x-265,y-565) > (53+140*size):
            figure(draw,x,y,.45,COOL)
        elif i%2:
            dot(draw,x,y-16,RED,4)
    frame_x = 597-200*overlap
    frame = (frame_x-88,440,frame_x+49,695)
    draw.rectangle(frame,fill='#242631',outline=GOLD,width=4)
    draw.rectangle((frame[0]+10,frame[1]+12,frame[2]-10,frame[3]-12),outline=COOL,width=2)
    for i in range(17):
        x = frame[0]+17+(i*13)%103
        y = frame[1]+22+(i*23)%212
        segment(draw,(x,y),(x+7,y+3),COOL)
    label(draw,(172,788),'鬼差',RED,25)
    label(draw,(529,788),'鬼画',GOLD,25)


def scissors(draw,p):
    split = progress(p,.44,.71)
    stroke = progress(p,.17,.45)
    x, y = 411,461
    for i in range(11):
        xx = 124+i*45
        segment(draw,(xx,382),(xx,708),GRID)
    for i in range(8):
        yy = 376+i*45
        segment(draw,(103,yy),(616,yy),GRID)
    figure(draw,250-61*split,680,1.66,COOL,head=False)
    circle(draw,250+55*split,521-44*split,22,outline=RED,fill=BACKGROUND,width=3)
    circle(draw,490,y+88,38,outline=GOLD,width=4)
    circle(draw,595,y+121,39,outline=GOLD,width=4)
    segment(draw,(470,y+60),(x,y),GOLD,5)
    segment(draw,(567,y+92),(x,y),GOLD,5)
    tip_x = 279-36*stroke
    segment(draw,(x,y),(tip_x,y-57+stroke*24),INK,5)
    segment(draw,(x,y),(tip_x,y+44-stroke*23),INK,5)
    dot(draw,x,y,RED,5)
    if stroke > .98:
        dashed(draw,(103,543),(374,543),RED,length=12,gap=7)
    brackets(draw,(77,337,648,755),COOL)


def music_box(draw,p):
    open_amount = progress(p,.05,.35)
    move = progress(p,.53,.88)
    draw.rounded_rectangle((209,474,516,705),radius=13,fill=DARK_GOLD,outline=GOLD,width=4)
    lid_top = 491 - 113*open_amount
    draw.polygon([(204,lid_top),(518,lid_top),(505,490),(215,490)],fill=PANEL)
    draw.line([(204,lid_top),(518,lid_top),(505,490),(215,490),(204,lid_top)],fill=GOLD,width=4)
    draw.rounded_rectangle((232,534,493,627),radius=10,outline=GRID,fill=BACKGROUND,width=2)
    for i in range(11):
        xx = 247+i*22
        lift = sin(i*2.7+p*18)*11*open_amount
        segment(draw,(xx,548+lift),(xx,603+lift),GOLD if i%3==0 else COOL,3)
    draw.rounded_rectangle((329,642,392,685),radius=4,outline=GOLD,width=3)
    dot(draw,360,663,RED,5)
    draw.arc((253,336,468,544),200,200+280*open_amount,fill=COOL,width=2)
    if move > 0:
        for x, name in ((145,'灵位'),(588,'鬼棺')):
            draw.rounded_rectangle((x-47,745,x+47,805),radius=6,outline=COOL,fill=PANEL,width=2)
            label(draw,(x,775),name,INK,24)
            segment(draw,(360,711),(x,739),RED,2,move)
    brackets(draw,(76,323,646,835),GRID)


SCENES = {
    'paper': paper,
    'forum': forum,
    'blackboard': blackboard,
    'school': school,
    'market': market,
    'village': village,
    'coffin': coffin_scene,
    'hunger': hunger,
    'mirror': mirror,
    'rewind': rewind,
    'nail': nail,
    'bus': bus,
    'bus_stop': bus_stop,
    'hotel': hotel,
    'training': training,
    'scissors': scissors,
    'music_box': music_box,
}


CINEMATIC_SCENES = {
    'school': cinematic_school,
    'mirror': cinematic_mirror,
    'rewind': cinematic_rewind,
    'nail': cinematic_nail,
}


def draw_early(draw, scene_id, t, duration, *, cinematic=False):
    """Paint a 720 × 1280 scene at t seconds into a cue of given duration."""
    progress_in_cue = min(1.0, max(0.0, t / duration))
    painter = CINEMATIC_SCENES.get(scene_id) if cinematic else None
    (painter or SCENES[scene_id])(draw, progress_in_cue)
