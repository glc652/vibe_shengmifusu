"""Original scenic plates for the landscape video."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw


WIDTH, HEIGHT, OVERSCAN = 1280, 720, 30
SKY = {
    'corridor': ((5, 7, 13), (33, 43, 58), (110, 47, 40)),
    'archive': ((9, 7, 12), (38, 22, 24), (112, 64, 40)),
    'village': ((5, 9, 13), (26, 40, 40), (116, 82, 36)),
    'city': ((7, 8, 16), (34, 24, 42), (142, 32, 45)),
    'road': ((4, 10, 18), (23, 39, 58), (43, 91, 108)),
    'sea': ((4, 9, 19), (18, 36, 61), (49, 94, 128)),
    'ghost': ((7, 8, 16), (24, 26, 41), (100, 39, 60)),
    'paint': ((7, 9, 18), (31, 32, 51), (85, 62, 124)),
    'gold': ((10, 8, 15), (44, 34, 34), (145, 98, 54)),
}

LOCATIONS = {
    'intro': 'corridor', 'paper': 'archive', 'forum': 'corridor', 'blackboard': 'corridor',
    'school': 'corridor', 'market': 'corridor', 'village': 'village', 'coffin': 'village',
    'hunger': 'city', 'mirror': 'archive', 'rewind': 'city', 'nail': 'city',
    'bus': 'road', 'bus_stop': 'road', 'hotel': 'corridor', 'training': 'ghost',
    'scissors': 'ghost', 'music_box': 'archive', 'post': 'archive', 'graveyard': 'village',
    'room301': 'corridor', 'newspaper': 'archive', 'house': 'village', 'feast': 'village',
    'borrow': 'village', 'black_letter': 'archive', 'lake': 'sea', 'painting': 'paint',
    'fleet': 'sea', 'sea_walk': 'sea', 'collision': 'sea', 'rudder': 'sea',
    'seal': 'ghost', 'playground': 'gold', 'thaw': 'city', 'name': 'gold',
    'arcade': 'gold', 'temple': 'gold', 'outro': 'gold',
}


def _place_light(color, amount, alpha=255):
    return (*(int(component * amount) for component in color), alpha)


@lru_cache(maxsize=None)
def _sky(location):
    dark, ambient, key = (np.array(color, dtype=np.float32) for color in SKY[location])
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    x /= WIDTH
    y /= HEIGHT
    focal_x, focal_y = (.45, .34) if location != 'gold' else (.65, .30)
    glow = np.exp(-(((x-focal_x)/.42)**2 + ((y-focal_y)/.39)**2) * 1.65)
    ambient_glow = np.maximum(0.0, 1.0 - ((x-.5)/.74)**2 - ((y-.45)/.63)**2)
    horizontal_halo = np.exp(-((y - .46 - (x-.5)*.17)/.23)**2) * .15
    grain = np.random.default_rng(271 + list(SKY).index(location)).normal(0, .76, (HEIGHT, WIDTH))
    pixels = dark + ambient_glow[...,None] * ambient * .57
    pixels += (glow * .72 + horizontal_halo)[...,None] * key
    pixels += grain[...,None]
    pixels *= np.clip(1.08 - np.maximum(0,y-.75)*.60, .83, 1.05)[...,None]
    return Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8), 'RGB')


def _corridor(draw, variant, approach):
    center_x = (656 if variant == 'hotel' else 640) + 24 * (approach - .50)
    center_y = 349 - approach * 14
    zoom = .88 + approach * .28
    haze = (71, 59, 62, 103) if variant == 'hotel' else (47, 61, 78, 104)
    black = (3, 6, 11, 74)
    portals = ((47,164,.95),(110,227,.74),(160,276,.56), (202,313,.39), (249,346,.24))
    for level,(top, bottom, amount) in enumerate(portals):
        half = 656 * amount * zoom
        left, right = center_x-half, center_x+half
        ceiling = center_y + (top + 54 - center_y) * zoom
        floor = center_y + (HEIGHT - bottom + 130 - center_y) * zoom
        color = tuple(haze[i] if i == 3 else max(22, haze[i] - level*3) for i in range(4))
        draw.line([(left, floor),(left, ceiling),(right, ceiling),(right, floor)], fill=color, width=2)
        offset = 22*amount
        draw.line([(left+offset,floor),(left+offset,ceiling+offset),(right-offset,ceiling+offset),(right-offset,floor)], fill=black, width=2)
    for x in range(-140, WIDTH + 180, 175):
        draw.line((x,669,center_x,center_y),fill=(48,59,74,117),width=1)
    for index in range(5):
        perspective = 416 + (index + approach * .5)**2 * 14
        draw.line((20,perspective,WIDTH-20,perspective),fill=(40,49,61,117),width=1)
    left_bank = 277 - approach * 73
    right_bank = 1080 + approach * 73
    draw.polygon([(0,540),(left_bank,471),(left_bank+5,594),(0,672)], fill=(7,9,14,115))
    draw.polygon([(WIDTH,513),(right_bank+34,472),(right_bank,561),(WIDTH,618)], fill=(7,9,14,131))
    if variant in {'school','blackboard','forum'}:
        shift = approach * 57
        for x,y in ((142-shift,356),(1082+shift,328)):
            draw.rounded_rectangle((x,y,x+90,y+145),radius=3,outline=(92,86,83,113),width=2)
            for line_x in (x+31,x+61):
                draw.line((line_x,y+1,line_x,y+145),fill=(62,71,83,115),width=1)
            draw.line((x,y+71,x+90,y+71),fill=(62,71,83,115),width=1)


def _buildings(draw, gold, far, glowing=False):
    rng = np.random.default_rng(670 + far * 93)
    width = WIDTH + 2 * OVERSCAN
    bottom = 635 if far else 665
    for index, x in enumerate(range(-40, width+30, 71 if far else 98)):
        x += int(rng.integers(-14,18))
        span = int(rng.integers(39,74) if far else rng.integers(48,86))
        building_height = int(rng.integers(52,173) if far else rng.integers(54,198))
        top = bottom - building_height
        shell = (14,20,32,176) if far else (11,16,26,230)
        if gold:
            shell = (22,22,29,149) if far else (13,16,26,207)
        outline = (63,60,74,113) if far else (66,69,86,137)
        if gold:
            outline = (82,73,63,101) if far else (83,76,72,144)
        if not glowing:
            draw.rectangle((x,top,x+span,bottom),fill=shell,outline=outline,width=2)
            if index % 5 == 3:
                draw.line((x+span*.35,top,x+span*.35,top-20),fill=outline,width=2)
        for window_x in range(x+9,x+span-4,14):
            for window_y in range(top+12,bottom-10,19):
                if rng.random() < (.52 if far else .55):
                    continue
                if gold:
                    light = (176,134,79, int(rng.integers(60,120)))
                else:
                    light = (105,123,151, int(rng.integers(52,117)))
                if glowing:
                    draw.ellipse((window_x-3,window_y-4,window_x+6,window_y+10),fill=(222,150,69,40))
                    light = (241,183,102,168)
                draw.rectangle((window_x,window_y,window_x+3,window_y+6),fill=light)


def _village(draw, graveyard):
    rng = np.random.default_rng(8071)
    points = [(0,556)]
    points.extend((x, 524 + int(rng.integers(-38,36))) for x in range(0, WIDTH+90, 56))
    points.extend(((WIDTH+OVERSCAN*2,647),(0,647)))
    draw.polygon(points, fill=(7,14,17,197))
    if graveyard:
        for index in range(19):
            x = 8 + index*77
            y = 555 + int(rng.integers(-35,65))
            h = int(rng.integers(17,55))
            draw.rounded_rectangle((x,y-h,x+14,y),radius=4,fill=(20,29,33,170),outline=(57,70,72,129),width=1)
        return
    for x,y,w in ((32,489,161),(184,537,142),(870,517,137),(1002,489,210),(1204,546,164)):
        peak = y - w*.23
        draw.polygon([(x,y),(x+w*.48,peak),(x+w,y)],fill=(11,17,19,236),outline=(60,64,57,166))
        draw.rectangle((x+17,y,x+w-17,y+w*.30),fill=(11,17,19,235),outline=(38,48,46,117),width=1)
        for window in range(x+26, x+w-24, 29):
            draw.rectangle((window,y+15,window+6,y+27),fill=(103,92,60,75))
    for x in (104,258,1143,1224):
        draw.line((x,485,x-4,611),fill=(47,53,39,141),width=2)
        for step in range(3):
            draw.line((x,503+step*19,x-17-step*5,481+step*18),fill=(52,62,43,102),width=2)
            draw.line((x,511+step*19,x+19+step*4,489+step*18),fill=(52,62,43,102),width=2)


def _archive(draw):
    for edge in (11,1131):
        for i in range(3):
            x = edge + i*68
            draw.rectangle((x,197,x+62,556),fill=(11,10,15,130),outline=(100,72,65,86),width=1)
            for row in range(5):
                y = 223 + row * 64
                draw.line((x+4,y,x+57,y),fill=(121,91,69,67),width=1)
                for j in range(5):
                    h = 11 + ((i*17 + row*13 + j*23) % 27)
                    draw.line((x+7+j*10,y-h,x+7+j*10,y-2),fill=(115,80,57,80),width=2)
    for y in (587,620,654):
        draw.line((0,y,WIDTH+2*OVERSCAN,y),fill=(102,73,59,62),width=1)


def _water(draw, road=False):
    width = WIDTH + 2 * OVERSCAN
    horizon = 435 if road else 410
    draw.polygon([(0,horizon),(width,horizon),(width,HEIGHT),(0,HEIGHT)],fill=(2,8,18,125))
    draw.line((0,horizon,width,horizon),fill=(68,98,130,72),width=1)
    if road:
        for x in (-200,170,600,1193,1540):
            draw.line((x,700,650+(x-650)*.09,horizon),fill=(84,105,128,83),width=2)
        for x in (93,1160):
            draw.line((x,454,x,534),fill=(47,68,90,149),width=3)
            draw.line((x-1,453,x+12,453),fill=(104,133,150,147),width=2)
        return
    rng = np.random.default_rng(1101)
    for i in range(47):
        y = horizon + i*5
        x = int(rng.integers(-100,width-70))
        span = int(rng.integers(45,322) + i * 1.8)
        draw.line((x,y,x+span,y),fill=(57,95,125,int(rng.integers(25,82))),width=1)


@lru_cache(maxsize=None)
def _scenery(location, variant=''):
    layer = Image.new('RGBA', (WIDTH+2*OVERSCAN,HEIGHT))
    draw = ImageDraw.Draw(layer)
    if location in {'city','gold'}:
        _buildings(draw, location=='gold', False)
    elif location == 'village':
        _village(draw, variant=='graveyard')
    elif location == 'archive':
        _archive(draw)
    elif location in {'road','sea'}:
        _water(draw, location=='road')
    else:
        for i in range(1,6):
            span = 72 + i*91
            draw.rectangle((670-span,354-span*.67,670+span,354+span*.67),outline=(90,91,127,35+i*6),width=1)
        for i in range(17):
            x = 126 + i*68
            draw.line((x,192,x,668),fill=(66,80,107,61),width=1)
    return layer


@lru_cache(maxsize=2)
def _far_city(location):
    layer = Image.new('RGBA', (WIDTH+2*OVERSCAN,HEIGHT))
    _buildings(ImageDraw.Draw(layer), location=='gold', True)
    return layer


@lru_cache(maxsize=1)
def _window_bloom():
    layer = Image.new('RGBA', (WIDTH+2*OVERSCAN,HEIGHT))
    _buildings(ImageDraw.Draw(layer), True, False, glowing=True)
    return layer


@lru_cache(maxsize=None)
def _mist(location, front):
    yy, xx = np.mgrid[0:74,0:960].astype(np.float32)
    xx /= 960
    yy /= 74
    centerline = .47 + .11*np.sin(xx*24 + front*1.7) + .05*np.cos(xx*69)
    band = np.exp(-((yy-centerline)/(.14+.03*front))**2)
    texture = .56 + .22*np.sin(xx*19+yy*12) + .12*np.cos(xx*52-yy*15)
    texture += .07*np.sin(xx*138+yy*18)
    shades = {
        'village': (104,118,91), 'corridor': (77,98,117), 'sea': (96,130,155),
        'city': (145,56,67), 'gold': (197,145,90), 'ghost': (101,99,128),
    }
    pixels = np.empty((74,960,4),dtype=np.uint8)
    pixels[...,:3] = shades[location]
    pixels[...,3] = np.clip(band * texture * (50 if front else 35),0,255).astype(np.uint8)
    return Image.fromarray(pixels).resize((1920,148),Image.Resampling.BILINEAR)


def _drifting_mist(image, location, t, phase):
    if location not in {'village','corridor','sea','city','gold','ghost'}:
        return
    foreground = 489 if location == 'sea' else 513
    for depth, height in enumerate((374,foreground)):
        plate = _mist(location,bool(depth))
        side = -1 if depth == 0 else 1
        x = -320 + (73+depth*27)*sin(t*(.16+depth*.08)+side*phase*1.14)
        shift_y = 25*sin(t*.19+depth*.8)
        image.paste(plate,(round(x),round(height+shift_y)),plate)


@lru_cache(maxsize=2)
def _warm_pool(wide):
    width,height = (460,196) if wide else (135,94)
    yy, xx = np.mgrid[0:height,0:width].astype(np.float32)
    radius = ((xx-width*.50)/(width*.27))**2 + ((yy-height*.58)/(height*.25))**2
    pixels = np.empty((height,width,4),dtype=np.uint8)
    pixels[...,:3] = (166,94,53) if wide else (255,168,75)
    pixels[...,3] = (np.exp(-radius)*(35 if wide else 78)).astype(np.uint8)
    return Image.fromarray(pixels)


def _village_warmth(image,t,phase):
    pool = _warm_pool(True)
    center = 403 + 30*sin(phase*pi/2) + 14*sin(t*.4)
    image.paste(pool,(round(center),426),pool)
    ember = _warm_pool(False)
    for index,(x,y) in enumerate(((172,520),(1085,505),(1193,539))):
        time_offset = index*.7+t
        lift = 4*sin(time_offset*.42)
        image.paste(ember,(round(x+lift-67),round(y-lift-54)),ember)


def _parallax(image, plate, offset):
    left = OVERSCAN + round(offset)
    stage = plate.crop((left,0,left+WIDTH,HEIGHT))
    image.paste(stage,(0,0),stage)


def _sea_motion(draw,t,storm):
    for index in range(36):
        depth = index / 35
        reach = 39 + depth * 159
        span = WIDTH + reach * 2
        x = (index*223 - t*(42+depth*118)) % span - reach
        y = 418 + depth**1.65 * 233
        swell = (4+depth*11)*sin(t * (1.7+depth*.9) + index*.9)
        points = [(x,y+swell),(x+reach*.28,y+swell-2-depth*4),
                  (x+reach*.73,y+swell+depth*4),(x+reach,y+swell+1)]
        draw.line(points,fill=(78,122,154,15+int(depth*46)),width=1+int(depth>.69))
    if storm:
        for index in range(60):
            depth = .20 + index%13 / 15
            y = (index*79 + t*(144+depth*261)) % 665 - 54
            x = (index*193 - t*(63+depth*116)) % (WIDTH+120) - 30
            strike = 10+19*depth
            draw.line((x,y,x-strike*.43,y+strike),fill=(117,157,184,int(15+depth*31)),width=1)


def _rise(value):
    value = min(1.0,max(0.0,value))
    return value*value*(3-2*value)


def _city_bloom(image, drift, phase, opening):
    strength = .40 + _rise((phase-.13)/.68)*.59 if opening else .74 + .20*_rise(phase)
    source = _window_bloom()
    left = OVERSCAN + round(drift*14)
    plate = source.crop((left,0,left+WIDTH,HEIGHT))
    alpha = plate.getchannel('A').point([round(i*strength) for i in range(256)])
    image.paste(plate,(0,0),alpha)


def _atmosphere(draw, location, scene_id, t, phase):
    _, ambient, key = SKY[location]
    if location in {'city','gold','ghost','paint'}:
        ridge = 180 + sin(phase*pi*.8)*68
        for w,index in ((95,0),(67,1),(37,2),(17,3)):
            edge = [(0,ridge+w),(WIDTH,ridge-w*.6-90),(WIDTH,ridge-w*.9-137),(0,ridge-w*.83)]
            draw.polygon(edge, fill=_place_light(key, 1, (3,7,9,11)[index]))
    if location == 'gold' and scene_id in {'name','outro'}:
        light = _rise((phase-.13)*1.68) if scene_id == 'name' else .77
        origin_x = 814 + 25*sin(phase*2.6)
        origin_y = 211 - 15*light
        for ray in range(8):
            angle = pi*(.014+ray*.138)
            a = angle + sin(t*.31)*.038
            end = (origin_x+1020*cos(a),origin_y+850*sin(a))
            side = .044+.007*(ray%3)
            front = (origin_x+1020*cos(a+side),origin_y+850*sin(a+side))
            draw.polygon([(origin_x,origin_y),end,front],fill=(181,125,61,int(4+22*light)))
    if location == 'sea':
        _sea_motion(draw,t,scene_id in {'fleet','sea_walk','collision','rudder'})
    elif location == 'road':
        for index in range(14):
            x = int((index*131-t*26)%(WIDTH+155))-55
            y = 443 + (index*49)%162
            length = 29 + (index*19)%83
            draw.line((x,y,x+length,y),fill=(65,110,153,29 + (index*11)%26),width=1)
    for seed in range(36):
        rate = 3.0+seed%7
        x = (seed*173 + (t*rate) * (1 if seed%3 else -1)) % WIDTH
        y = (93 + seed*97 - t*(5+seed%5)) % HEIGHT
        if y > 642:
            continue
        alpha = 12+int((.5+.5*sin(t*1.33+seed*.7))*(18+seed%15))
        size = 1+(seed%8==0)
        particle = tuple(max(a,k) for a,k in zip(ambient,key))
        draw.ellipse((x,y,x+size,y+size),fill=_place_light(particle,1,alpha))


def make_stage(scene, time, frame_number):
    """Paint a 1280 × 720 RGB scene plate, with no foreground or typography."""
    location = LOCATIONS.get(scene['id'], 'ghost')
    phase = min(1, max(0, time/max(float(scene['duration']), .001)))
    image = _sky(location).copy()
    t = frame_number / 24.0
    drift = sin((phase-.5)*pi*.78)
    scene_id = scene['id']
    if location in {'city','gold'}:
        _parallax(image,_far_city(location),drift*6)
    if location == 'corridor':
        approach = .18 + phase*.82 if scene_id in {'intro','school','hotel','room301'} else .12 + phase*.43
        _corridor(ImageDraw.Draw(image,'RGBA'),scene_id,approach)
    else:
        specific = scene_id if location == 'village' else ''
        _parallax(image,_scenery(location,specific),drift*14)
    if location == 'village':
        _village_warmth(image,t,phase)
    _drifting_mist(image,location,t,phase)
    _atmosphere(ImageDraw.Draw(image,'RGBA'),location,scene_id,t,phase)
    if scene_id in {'name','outro'}:
        _city_bloom(image,drift,phase,scene_id=='name')
    return image
