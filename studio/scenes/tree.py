"""WHO GROWS A TREE IN 1 YEAR? Three plots in one garden through all four seasons.
Hype floods his seedling then forgets it, Patience waters a little every day, Doubt never plants the seed."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='tree', cta='WATER YOUR SEED TODAY.', topic='One seed each: who grows a tree in 1 year?', yt_title='Who grows a tree in 1 year? 🌳',
            description='Three people, three seeds, one year. Hype goes all in for a week, Patience waters a little every day, Doubt never plants. Who has a tree after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'patience', 'consistency', 'stickman', 'animation', 'growth', 'mindset'])
T = 28.5; THUMB_T = 21.0
DAYS = Days(1.2, 23.6, 0.6)
GY = 1640
LANE = [(0, 360), (360, 720), (720, 1080)]
CX = [180, 540, 900]
COL = {'H': (1.0, 0.5, 0.7), 'P': (0.5, 1.0, 0.55), 'D': (0.72, 0.6, 1.0)}
NAMES = {'H': 'HYPE', 'P': 'PATIENCE', 'D': 'DOUBT'}

def sn_of(d): return clamp((d - 1) / 364) * 4.0      # 0 spring .. 4 the next spring
def leaf_amt(sn):
    if sn < 1: return 0.3 + 0.7 * ease(sn)            # spring: leaves come in
    if sn < 2: return 1.0
    if sn < 3: return 1 - 0.85 * ease(sn - 2)         # autumn: leaves fall
    if sn < 3.55: return 0.15 * (1 - ease((sn - 3) / 0.55))
    return ease((sn - 3.55) / 0.45)                   # second spring: blossom
def leaf_col(sn):
    if sn < 1: return mix((0.6, 0.95, 0.45), (0.3, 0.75, 0.3), sn)
    if sn < 2: return (0.25, 0.68, 0.28)
    if sn < 3: return mix((0.3, 0.65, 0.25), (0.95, 0.5, 0.15), ease((sn - 2) * 1.6))
    if sn < 3.55: return (0.8, 0.45, 0.2)
    return (1.0, 0.72, 0.82)

SKY = [((0.45, 0.72, 0.95), (0.85, 0.95, 1.0)), ((0.3, 0.6, 0.95), (0.75, 0.9, 1.0)), ((0.55, 0.5, 0.65), (1.0, 0.8, 0.6)), ((0.45, 0.52, 0.65), (0.85, 0.88, 0.92))]
GRASS = [(0.42, 0.75, 0.32), (0.32, 0.62, 0.25), (0.62, 0.55, 0.25), (0.9, 0.92, 0.95)]
def sea_col(tab, sn):
    i = int(sn) % 4; j = (i + 1) % 4; u = ease(sn - int(sn)); return mix(tab[i], tab[j], u) if not isinstance(tab[0][0], tuple) else None

def world(c, d, t):
    sn = sn_of(d); i = int(sn) % 4; j = (i + 1) % 4; u = ease(sn - int(sn))
    top = mix(SKY[i][0], SKY[j][0], u); bot = mix(SKY[i][1], SKY[j][1], u)
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    glow(c, 860, 520, 300, (1, 0.95, 0.75), 0.35); c.new_path(); c.arc(860, 520, 60, 0, TAU); c.set_source_rgba(1, 0.97, 0.85, 0.9); c.fill()
    for k in range(4):
        r_ = rr(k + 11); x = (r_.uniform(0, W) + t * r_.uniform(10, 24)) % (W + 500) - 250; y = r_.uniform(450, 900)
        c.save(); c.translate(x, y); c.scale(1, 0.38)
        for q in range(5): c.new_path(); c.arc(q * 55 - 110, -abs(q - 2) * 24, 80 - abs(q - 2) * 14, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.55); c.fill(); c.restore()
    # far hills
    gc = mix(GRASS[i], GRASS[j], u)
    for k, (y0, dk) in enumerate(((1380, 0.82), (1480, 0.9))):
        c.new_path(); c.move_to(0, H)
        for x in range(0, W + 41, 40): c.line_to(x, y0 + 60 * math.sin(x / 260 + k * 2) + 30 * math.sin(x / 90 + k))
        c.line_to(W, H); c.close_path(); c.set_source_rgb(*(v * dk for v in gc)); c.fill()
    c.rectangle(0, GY, W, H - GY); c.set_source_rgb(*gc); c.fill()
    c.rectangle(0, GY + 40, W, H - GY); c.set_source_rgb(0.36, 0.25, 0.17); c.fill()
    for x in (360, 720):   # little fences between the plots
        for k in range(-2, 3):
            px = x + k * 26; line(c, [(px, GY + 6), (px, GY - 46)], (0.95, 0.92, 0.85), 7)
        line(c, [(x - 60, GY - 32), (x + 60, GY - 32)], (0.95, 0.92, 0.85), 6)
    for k in range(3):   # soil mounds
        c.save(); c.translate(CX[k] + (40 if k != 2 else 0), GY + 4); c.scale(2.2, 0.5); c.new_path(); c.arc(0, 0, 30, math.pi, TAU); c.restore()
        c.set_source_rgb(0.45, 0.3, 0.2); c.fill()
    # weather
    if 2.9 < sn < 3.6:
        a = seg(sn, 2.9, 3.05) * (1 - seg(sn, 3.45, 3.6))
        for k in range(90):
            r_ = rr(k); x = (r_.uniform(0, W) + 30 * math.sin(t + k)) % W; y = (r_.uniform(0, H) + t * r_.uniform(70, 140)) % H
            c.new_path(); c.arc(x, y, r_.uniform(2, 4.5), 0, TAU); c.set_source_rgba(1, 1, 1, 0.8 * a); c.fill()
    if 0.3 < sn < 0.7:
        a = seg(sn, 0.3, 0.38) * (1 - seg(sn, 0.62, 0.7))
        for k in range(80):
            r_ = rr(k + 500); x = (r_.uniform(0, W) - t * 80) % W; y = (r_.uniform(0, H) + t * r_.uniform(900, 1300)) % H
            c.move_to(x, y); c.line_to(x - 6, y + 26); c.set_source_rgba(0.8, 0.9, 1, 0.5 * a); c.set_line_width(2); c.stroke()

def branches(c, x, y, ang, L, depth, seed, grow, tips, w):
    if depth == 0 or L < 6: tips.append((x, y)); return
    ex, ey = x + math.sin(ang) * L, y - math.cos(ang) * L
    line(c, [(x, y), (ex, ey)], (0.42, 0.28, 0.17), max(2, w), outline=True)
    r_ = rr(seed); n = 2 if depth > 1 else 3
    for k in range(n):
        da = (k - (n - 1) / 2) * r_.uniform(0.38, 0.6) + r_.uniform(-0.12, 0.12)
        branches(c, ex, ey, ang + da, L * r_.uniform(0.66, 0.8) * clamp(grow * 1.2), depth - 1, seed * 3 + k + 1, grow, tips, w * 0.68)

def draw_tree(c, x, d, t):
    g = clamp((d - 4) / 361); sn = sn_of(d)
    if d < 4: return
    h = 34 + 205 * g ** 0.75; depth = 3 + int(4 * clamp(g * 1.25)); sway = 0.03 * math.sin(t * 1.3)
    tips = []
    c.save(); branches(c, x, GY, sway, h, depth, 7, g, tips, 6 + 34 * g ** 0.9); c.restore()
    la = leaf_amt(sn); lc = leaf_col(sn); rad = 18 + 34 * g
    if la > 0.02:
        for k, (tx, ty) in enumerate(tips):
            r_ = rr(k + 99)
            for q in range(3):
                ox, oy = r_.uniform(-1, 1) * rad, r_.uniform(-1, 0.6) * rad; rr_ = rad * r_.uniform(0.55, 0.9) * la ** 0.5
                c.new_path(); c.arc(tx + ox + 3 * math.sin(t * 2 + k), ty + oy, rr_, 0, TAU)
                cc = mix(lc, (0.1, 0.25, 0.1), 0.25 * r_.random()) if sn < 3.55 else mix(lc, (1, 1, 1), 0.35 * r_.random())
                c.set_source_rgba(*cc, 0.95); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(2); c.stroke()
    if 2.0 < sn < 3.2:   # autumn leaves falling
        for k in range(26):
            r_ = rr(k + 300); u = (t * r_.uniform(0.25, 0.45) + r_.random()) % 1
            fx = x + r_.uniform(-1, 1) * h * 0.8 + 40 * math.sin(u * 9 + k); fy = lerp(GY - h * 1.2, GY, u)
            c.save(); c.translate(fx, fy); c.rotate(u * 12); c.scale(1, 0.5); c.new_path(); c.arc(0, 0, 9, 0, TAU); c.restore()
            c.set_source_rgba(0.95, 0.5 + 0.2 * r_.random(), 0.15, 0.9 * (1 - seg(sn, 3.0, 3.2))); c.fill()
    if sn > 3.75:   # fruit + falling petals in the second spring
        fa = seg(sn, 3.75, 3.92)
        for k, (tx, ty) in enumerate(tips[::5]):
            r_ = rr(k + 7); c.new_path(); c.arc(tx + r_.uniform(-20, 20), ty + r_.uniform(0, 25), 13 * fa, 0, TAU); c.set_source_rgb(0.9, 0.15, 0.15); c.fill()
            c.new_path(); c.arc(tx + r_.uniform(-20, 20) - 4, ty + r_.uniform(0, 25) - 4, 4 * fa, 0, TAU); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
        for k in range(30):
            r_ = rr(k + 800); u = (t * r_.uniform(0.2, 0.35) + r_.random()) % 1
            px = x + r_.uniform(-1.2, 1.2) * h + 50 * math.sin(u * 7 + k); py = lerp(GY - h * 1.3, GY, u)
            c.new_path(); c.arc(px, py, 5, 0, TAU); c.set_source_rgba(1, 0.8, 0.88, 0.9 * fa); c.fill()
    return h

def can(c, hand, tilt, pour, t, x0):
    c.save(); c.translate(*hand); c.rotate(tilt); rbox(c, -22, -10, 44, 36, 6); c.set_source_rgb(0.35, 0.65, 0.85); c.fill_preserve(); c.set_source_rgb(0.05, 0.05, 0.08); c.set_line_width(3); c.stroke()
    c.move_to(20, 0); c.line_to(52, -18); c.set_line_width(7); c.stroke(); c.move_to(20, 0); c.line_to(52, -18); c.set_source_rgb(0.35, 0.65, 0.85); c.set_line_width(4); c.stroke(); c.restore()
    if pour > 0:
        sx = hand[0] + math.cos(tilt) * 52 + math.sin(tilt) * 18; sy = hand[1] + math.sin(tilt) * 52 - math.cos(tilt) * 18
        for k in range(8):
            u = ((t * 2.5 + k / 8) % 1); c.new_path(); c.arc(sx + 18 * u, lerp(sy, GY, u), 4, 0, TAU); c.set_source_rgba(0.6, 0.85, 1, 0.9 * pour); c.fill()

def frame(c, t):
    d = DAYS(t); sn = sn_of(d); heads = {}
    ze = eio(seg(t, 23.4, 24.4)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    c.save(); cam(c, lerp(1.12 + 0.02 * t / T, 1.22, ze), lerp(W / 2, 560, ze), lerp(1170, 1290, ze), 0, t)
    world(c, d, t)
    # Hype's plant: shoots up fast, then wilts once he stops
    hp = clamp(d / 25) * (1 - seg(d, 40, 110))
    stem = 30 + 90 * clamp(d / 25); droop = seg(d, 40, 110)
    if d > 2:
        bx = CX[0] + 40; tx = bx + math.sin(droop * 1.9) * stem; ty = GY - math.cos(droop * 1.9) * stem
        line(c, [(bx, GY), (bx + (tx - bx) * 0.5, GY - stem * 0.75), (tx, ty)], mix((0.35, 0.75, 0.3), (0.45, 0.33, 0.2), droop), 6)
        for k in (-1, 1):
            c.save(); c.translate(tx, ty); c.rotate(k * 0.9 + droop); c.scale(1, 0.45); c.new_path(); c.arc(14 * k, 0, 16, 0, TAU); c.restore()
            c.set_source_rgb(*mix((0.4, 0.8, 0.35), (0.5, 0.38, 0.2), droop)); c.fill()
    if d < 30:   # watering a lot
        P = stand(CX[0] - 40, GY, t, s=1.0); hip = P[0]; hand = (hip[0] + 50, hip[1] - 60)
        P = (hip, 0.15, [hand, (hand[0] - 6, hand[1] + 6)], P[3]); r = fig(c, P, face=1, mouth='smile', brow=0.2)
        can(c, hand, 0.5 + 0.15 * math.sin(t * 5), 1, t, CX[0])
    elif d < 70:   # selfies with the plant
        P = stand(CX[0] - 50, GY, t, 'phone', face=1); r = fig(c, P, face=1, mouth='smile')
        hx, hy = r['hands'][0]; rbox(c, hx - 6, hy - 26, 18, 30, 4); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
        if (t * 1.3) % 1 < 0.08: c.set_source_rgba(1, 1, 1, 0.6); c.paint()
    else:   # in a deck chair, on the phone
        c.save(); c.translate(CX[0] - 50, GY); line(c, [(-40, 0), (10, -60), (60, -60), (90, 0)], (0.9, 0.35, 0.4), 8); c.restore()
        r = fig(c, sit(CX[0] - 30, GY - 10, t, 'phone'), face=1, brow=-0.2)
        hx, hy = r['hands'][0]; rbox(c, hx - 6, hy - 22, 16, 28, 4); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    heads['H'] = r['head']
    # Patience: waters a little every day, then sits under the tree
    h = draw_tree(c, CX[1] + 40, d, t) or 0
    if d < 352:
        a, strike, ph = swing_cycle(t, 0.7)
        P = stand(CX[1] - 70, GY, t); hip = P[0]; hand = (hip[0] + 46, hip[1] - 50)
        r = fig(c, (hip, 0.12, [hand, (hand[0] - 6, hand[1] + 6)], P[3]), face=1, brow=0.5, rim=None)
        tilt = 0.2 + 0.4 * eio(clamp(math.sin(t * 2.2) * 1.2 + 0.2)); can(c, hand, tilt, clamp((tilt - 0.4) * 5), t, CX[1])
    else:
        u = seg(d, 352, 360); P = blend(stand(CX[1] - 70, GY, t), sit(CX[1] - 40, GY - 6, t, 'floor'), u)
        r = fig(c, P, face=1, mouth='smile')
        if sn > 3.9:   # an apple drops into his hand
            k = seg(t, 25.2, 25.7); ax, ay = r['hands'][0]
            c.new_path(); c.arc(lerp(CX[1] + 20, ax, k), lerp(GY - h, ay - 8, eio(k)), 13, 0, TAU); c.set_source_rgb(0.9, 0.15, 0.15); c.fill()
    heads['P'] = r['head']
    # Doubt: holds the seed, never plants it
    if d < 200: P = stand(CX[2] - 10, GY, t, 'hug', face=-1); r = fig(c, P, face=-1, brow=-0.8, sweat=t)
    else: r = fig(c, sit(CX[2] - 20, GY, t, 'hug', face=-1, shake=0.6), face=-1, brow=-0.9)
    sx, sy = r['hands'][0]; c.new_path(); c.save(); c.translate(sx, sy); c.scale(1, 0.7); c.arc(0, 0, 8, 0, TAU); c.restore(); c.set_source_rgb(0.55, 0.38, 0.2); c.fill()
    heads['D'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.18, 0.25, 150)
    c.save(); cam(c, lerp(1.12 + 0.02 * t / T, 1.22, ze), lerp(W / 2, 560, ze), lerp(1170, 1290, ze), 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k, key in enumerate('HPD'): chip(c, NAMES[key], CX[k], GY + 110, COL[key], a, 30, 0.5)
    mono(c, f'TREE {h / 55:3.1f} m', CX[1], GY + 190, 28, (1, 1, 1), a, 0.5)
    says(c, {'H': [('GROW FASTER!', 3, 24), ('#PLANTLIFE', 34, 64), ('PLANTS ARE BORING.', 120, 170), ('MINE DIED. BAD SEED.', 250, 300)],
             'P': [('A LITTLE EVERY DAY.', 26, 60), ("IT'S NOT DEAD. IT'S WINTER.", 280, 320)],
             'D': [("WHAT IF IT DOESN'T GROW?", 6, 50), ('THE SOIL IS WRONG.', 75, 115), ('TOO LATE TO START NOW.', 180, 230)]}, d, heads, COL)
    c.restore()
    header(c, t, d, [('WHO GROWS A TREE ', (1, 1, 1)), ('IN 1 YEAR?', (0.55, 1.0, 0.55))], 'ONE SEED EACH. FOUR SEASONS.', (0.3, 0.75, 0.35), 'calendar', seg(t, 0.9, 1.3), month0=2)
    e = seg(t, 24.4, 24.8) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'PATIENCE GREW A TREE.', W / 2, 470, 78, COL['P'], e)
    end_card(c, t, T, (0.5, 1.0, 0.55), cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'piano', 'c', 84)
    pours = [tt for tt in np.arange(1.5, DAYS.t_of(352), 2 * math.pi / 2.2)]
    for tt in pours: mx.put(mx.fx, tt + 0.3, (bpf(snd.noise(int(0.6 * snd.SR), int(tt * 10)), 1500, 6000) * np.exp(-np.arange(int(0.6 * snd.SR)) / snd.SR * 4) * 0.25).astype(np.float32))
    for k in range(8): mx.sfx(DAYS.t_of(34 + k * 4), 'clink', 0.3)   # camera shutter-ish clicks
    mx.sfx(DAYS.t_of(110), 'sadbone' if False else 'thud', 0.3)
    mx.sfx(24.3, 'shimmer', 0.7); mx.sfx(25.6, 'pop', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; birds = np.zeros(n, np.float32)
    for k in range(14):
        r_ = rr(k); t0 = r_.uniform(1, T - 4); m = int(0.18 * snd.SR); x = np.arange(m) / snd.SR
        chirp = np.sin(TAU * np.cumsum(3000 + 1500 * np.sin(x * 60)) / snd.SR) * np.exp(-x * 18) * 0.08
        s0 = int(t0 * snd.SR); birds[s0:s0 + m] += chirp[:max(0, min(m, n - s0))].astype(np.float32)
    master(mx, path, T, 1.0, birds)
