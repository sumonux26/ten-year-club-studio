"""WHO DRIVES THEIR OWN CAR IN 1 YEAR? An engineering blueprint sheet: three drawing panels, white technical lines on blue.
Perfectionist redraws the plan forever (REV counter), Dreamer pins up a poster of a dream car, Doer builds an ugly real car
part by part. Twist: when the ugly car starts, Doer's panel turns from blueprint into the real, coloured world and he drives off."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='blueprint', cta='BUILD THE UGLY VERSION TODAY.', topic='Perfectionist vs Dreamer vs Doer: who drives their own car in 1 year?',
            yt_title='Perfectionist vs Dreamer vs Doer: Who Drives in 1 Year? 🚗',
            description='One year to build a car. Perfectionist keeps redrawing the plan, Dreamer pins up a poster, Doer builds an ugly one part by part. Who actually drives? Comment 1, 2 or 3.',
            tags=['one year challenge', 'perfectionism', 'done is better than perfect', 'stickman', 'animation', 'mindset', 'action'])
T = 30.0; THUMB_T = 24.0
DAYS = Days(1.2, 21.6, 0.55)
PAN = {'P': (420, 860), 'R': (880, 1320), 'D': (1340, 1780)}       # panel y ranges
COL = {'P': (0.55, 0.85, 1.0), 'R': (1.0, 0.75, 0.9), 'D': (1.0, 0.85, 0.35)}
NAMES = {'P': 'PERFECTIONIST', 'R': 'DREAMER', 'D': 'DOER'}
LINE = (0.92, 0.96, 1.0)
DONE = 345; T_GO = DAYS.t_of(DONE)
def floor_of(k): return PAN[k][1] - 50
STEPS = [(4, 'frame'), (30, 'wheels'), (70, 'engine'), (110, 'seat'), (150, 'wheel'), (190, 'body1'), (240, 'body2'), (290, 'lights'), (330, 'paint')]

BG = None
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 1300); g.add_color_stop_rgb(0, 0.09, 0.3, 0.62); g.add_color_stop_rgb(1, 0.04, 0.16, 0.38)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    for x in range(0, W, 30): c.move_to(x, 0); c.line_to(x, H); c.set_source_rgba(1, 1, 1, 0.05 if x % 150 else 0.12); c.set_line_width(1); c.stroke()
    for y in range(0, H, 30): c.move_to(0, y); c.line_to(W, y); c.set_source_rgba(1, 1, 1, 0.05 if y % 150 else 0.12); c.set_line_width(1); c.stroke()
    n = fbm((H // 2, W // 2), 120, 8)   # paper texture
    a = np.zeros((H // 2, W // 2, 4), np.uint8); v = np.clip((n - 0.5) * 60 + 30, 0, 255).astype(np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = 255; a[..., 3] = v
    tex = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W // 2, H // 2)
    c.save(); c.scale(2, 2); c.set_source_surface(tex); c.paint_with_alpha(0.25); c.restore()
    c.rectangle(24, 24, W - 48, H - 48); c.set_source_rgba(*LINE, 0.8); c.set_line_width(4); c.stroke()
    for k, (y0, y1) in PAN.items():
        c.rectangle(40, y0, W - 80, y1 - y0); c.set_source_rgba(*LINE, 0.7); c.set_line_width(3); c.stroke()
    # title block
    c.rectangle(640, 1800, 400, 92); c.set_source_rgba(*LINE, 0.8); c.set_line_width(3); c.stroke()
    c.move_to(640, 1830); c.line_to(1040, 1830); c.stroke()
    font(c, 'DejaVu Sans Mono', 18); c.set_source_rgba(*LINE, 0.85)
    for i, s_ in enumerate(('PROJECT: MY OWN CAR', 'DWG NO. 365        SCALE 1:1', 'DRAWN BY: THREE PEOPLE')): c.move_to(652, 1822 + i * 28 + (6 if i else 0)); c.show_text(s_)
    s.flush(); return s

def tl(c, pts, a=0.95, lw=3, dash=None, col=LINE):
    if dash: c.set_dash(dash)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(*col, a); c.set_line_width(lw); c.stroke()
    if dash: c.set_dash([])

def dim(c, x0, x1, y, label):
    tl(c, [(x0, y), (x1, y)], 0.7, 1.5)
    for x, s in ((x0, 1), (x1, -1)): tl(c, [(x + 10 * s, y - 6), (x, y), (x + 10 * s, y + 6)], 0.7, 1.5)
    font(c, 'DejaVu Sans Mono', 16); w = c.text_extents(label)[4]; c.move_to((x0 + x1) / 2 - w / 2, y - 8); c.set_source_rgba(*LINE, 0.8); c.show_text(label)

def car_outline(c, x, y, s=1.0, a=0.9, dash=None, col=LINE, fill=None):
    """a neat sports-car outline (the plan / the dream)"""
    pts = [(-150, 0), (-150, -30), (-110, -44), (-60, -80), (40, -82), (90, -48), (150, -40), (160, -10), (150, 0)]
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    if fill: c.set_source_rgba(*fill); c.fill_preserve()
    if dash: c.set_dash(dash)
    c.set_source_rgba(*col, a); c.set_line_width(3 / s); c.stroke(); c.set_dash([])
    for wx in (-95, 100): c.new_path(); c.arc(wx, 0, 26, 0, TAU); c.set_source_rgba(*col, a); c.stroke()
    tl(c, [(-50, -74), (-20, -44), (70, -44), (40, -76)], a, 2 / s, dash, col)
    c.restore()

def ugly_car(c, x, y, have, t, colour=False, run=0.0):
    """the real car, one part at a time; mismatched panels; coloured in the end"""
    C = (lambda rgb: rgb) if colour else (lambda rgb: None)
    def part(path_fn, rgb):
        path_fn()
        if colour: c.set_source_rgb(*rgb); c.fill_preserve()
        c.set_source_rgba(*(LINE if not colour else (0.1, 0.08, 0.08)), 0.95); c.set_line_width(3); c.stroke()
    bob = 3 * math.sin(t * 30) * run
    if 'frame' in have: part(lambda: c.rectangle(x - 150, y - 46 + bob, 300, 14), (0.45, 0.35, 0.25))
    if 'wheels' in have:
        for wx in (-110, 110):
            c.new_path(); c.arc(x + wx, y - 24, 26, 0, TAU)
            if colour: c.set_source_rgb(0.12, 0.12, 0.14); c.fill_preserve()
            c.set_source_rgba(*(LINE if not colour else (0.05, 0.05, 0.05)), 0.95); c.set_line_width(3); c.stroke()
            sp = t * 12 * run
            for q in range(3): tl(c, [(x + wx, y - 24), (x + wx + 22 * math.cos(sp + q * 2.1), y - 24 + 22 * math.sin(sp + q * 2.1))], 0.8, 2, col=LINE if not colour else (0.7, 0.7, 0.7))
    if 'engine' in have: part(lambda: c.rectangle(x + 60, y - 96 + bob, 80, 50), (0.55, 0.55, 0.6))
    if 'seat' in have: part(lambda: (c.rectangle(x - 70, y - 86 + bob, 60, 40), c.rectangle(x - 76, y - 140 + bob, 16, 60)), (0.75, 0.3, 0.25))
    if 'wheel' in have: tl(c, [(x + 10, y - 60 + bob), (x + 34, y - 110 + bob)], 0.95, 4, col=LINE if not colour else (0.15, 0.15, 0.15)); c.new_path(); c.arc(x + 34, y - 116 + bob, 14, 0, TAU); c.set_source_rgba(*(LINE if not colour else (0.15, 0.15, 0.15)), 0.95); c.stroke()
    if 'body1' in have: part(lambda: (c.move_to(x - 150, y - 46 + bob), c.line_to(x - 150, y - 90 + bob), c.line_to(x - 96, y - 90 + bob), c.line_to(x - 90, y - 46 + bob), c.close_path()), (0.3, 0.55, 0.85))
    if 'body2' in have: part(lambda: (c.move_to(x + 140, y - 46 + bob), c.line_to(x + 150, y - 100 + bob), c.line_to(x + 160, y - 46 + bob), c.close_path()), (0.35, 0.75, 0.4))
    if 'lights' in have:
        c.new_path(); c.arc(x + 156, y - 64 + bob, 7, 0, TAU); c.set_source_rgb(1, 0.95, 0.6); c.fill()
        if colour: glow(c, x + 200, y - 60, 120, (1, 0.9, 0.5), 0.5)
    if 'paint' in have and not colour:
        for q in range(6): tl(c, [(x - 140 + q * 16, y - 50), (x - 128 + q * 16, y - 86)], 0.5, 1.5)   # hatch = "paint here"

def frame(c, t):
    global BG
    if BG is None: BG = build_bg()
    d = DAYS(t); heads = {}
    go = seg(t, T_GO, T_GO + 0.8)                           # the panel turns real
    drive = ein(seg(t, T_GO + 0.9, T_GO + 3.2))
    ze = eio(seg(t, T_GO - 0.2, T_GO + 0.8)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    z = lerp(1.0, 1.5, ze); fx = lerp(W / 2, 600 + 160 * eio(drive), ze); fy = lerp(H / 2, PAN['D'][0] + 230, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    c.set_source_surface(BG); c.paint()
    # --- Perfectionist: drafting table, REV counter, crumpled papers
    y0, y1 = PAN['P']; fy_ = floor_of('P')
    rev = 1 + int(d * 0.4)
    tl(c, [(560, fy_ - 150), (900, fy_ - 230)], 0.9, 4); tl(c, [(620, fy_ - 162), (620, fy_)], 0.9, 3); tl(c, [(860, fy_ - 222), (860, fy_)], 0.9, 3)
    c.save(); c.translate(730, fy_ - 196); c.rotate(-0.23)
    er = (t * 0.7) % 1
    car_outline(c, 0, 20, 0.55, 0.9 * (0.3 + 0.7 * min(1, er * 3)), dash=None if er > 0.3 else [6, 6])
    dim(c, -82, 88, -40, '4.20 m'); c.restore()
    for q in range(min(14, rev // 10)):   # crumpled papers
        r_ = rr(q); c.new_path(); c.arc(130 + q * 28 + r_.uniform(-6, 6), fy_ - 14 - (q % 3) * 10, 14, 0, TAU); c.set_source_rgba(*LINE, 0.25); c.fill_preserve(); c.set_source_rgba(*LINE, 0.8); c.set_line_width(2); c.stroke()
    P = stand(520, fy_, t); hip = P[0]; pen = (610 + 40 * math.sin(t * 6), fy_ - 190 + 14 * math.cos(t * 6))
    r = fig(c, (hip, 0.25, [pen, (hip[0] + 40, hip[1] - 70)], P[3]), face=1, brow=0.9, shadow=None)
    if go > 0: r = r   # he only looks up when the real car starts
    heads['P'] = r['head']
    font(c, 'DejaVu Sans Mono', 26); s = f'REV {rev}'; c.move_to(W - 200, y0 + 44); c.set_source_rgba(*COL['P'], 0.95); c.show_text(s)
    # --- Dreamer: a poster of the dream car, he just looks at it
    y0, y1 = PAN['R']; fy_ = floor_of('R')
    c.rectangle(520, y0 + 60, 420, 240); c.set_source_rgba(1, 0.75, 0.9, 0.12); c.fill_preserve(); c.set_source_rgba(*COL['R'], 0.9); c.set_line_width(3); c.stroke()
    car_outline(c, 730, y0 + 230, 0.9, 0.9, col=COL['R'])
    font(c, 'Anton', 30); c.move_to(560, y0 + 100); c.set_source_rgba(*COL['R'], 0.9); c.show_text('ONE DAY.')
    for q in range(4):   # dream sparkles
        u = (t * 0.7 + q / 4) % 1; c.new_path(); c.arc(560 + q * 110, y0 + 290 - 60 * u, 4, 0, TAU); c.set_source_rgba(*COL['R'], 1 - u); c.fill()
    tl(c, [(250, fy_), (260, fy_ - 60), (330, fy_ - 60), (340, fy_)], 0.9, 3); tl(c, [(260, fy_ - 60), (250, fy_ - 150)], 0.9, 3)
    P = sit(300, fy_ - 10, t, 'chair'); hip = P[0]; P = (hip, -0.15, [(hip[0] - 10, hip[1] - 120), (hip[0] + 20, hip[1] - 100)], P[3])
    r = fig(c, P, face=1, mouth='smile', eyes=not (d > 120 and (t % 3) < 1.2), zz=t if d > 200 else None, shadow=None)
    heads['R'] = r['head']
    # --- Doer: builds the real car, one ugly part at a time
    y0, y1 = PAN['D']; fy_ = floor_of('D')
    if go > 0:   # blueprint -> the real world (a sunset road), wiping in from the car
        c.save(); c.rectangle(42, y0 + 2, W - 84, y1 - y0 - 4); c.clip()
        rx = lerp(560, W + 400, go)
        c.new_path(); c.arc(560, fy_ - 60, 60 + 1400 * eout(go), 0, TAU); c.clip()
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, 0.98, 0.55, 0.35); g.add_color_stop_rgb(0.7, 1.0, 0.82, 0.55); g.add_color_stop_rgb(1, 0.95, 0.9, 0.7)
        c.rectangle(0, y0, W, y1 - y0); c.set_source(g); c.fill()
        c.new_path(); c.arc(860, y0 + 220, 80, 0, TAU); c.set_source_rgb(1, 0.95, 0.75); c.fill(); glow(c, 860, y0 + 220, 300, (1, 0.8, 0.5), 0.4)
        off = (t - T_GO) * 260 * drive
        for q in range(14):
            h = rr(q).uniform(40, 120); bx = (60 + q * 140 - off) % (14 * 140) - 140; c.rectangle(bx, fy_ - 20 - h, 90, h); c.set_source_rgb(0.75, 0.45, 0.45); c.fill()
        c.rectangle(0, fy_ - 20, W, 80); c.set_source_rgb(0.3, 0.3, 0.34); c.fill()
        for q in range(0, W + 90, 90): c.rectangle(q - ((t - T_GO) * 700 * drive) % 90, fy_ + 10, 46, 6); c.set_source_rgb(0.98, 0.9, 0.5); c.fill()
        c.restore()
    have = [n for dd, n in STEPS if d >= dd]
    cx_ = 560 + 200 * eio(drive)
    if go <= 0 or True:
        ugly_car(c, cx_, fy_ + 6, have, t, colour=go > 0.5, run=drive)
    if go <= 0:
        ph = (t * 1.3) % 1; P = stand(330, fy_, t); hip = P[0]
        tool = (cx_ - 160 + 90 * clamp(len(have) / 9), fy_ - 60 - 30 * math.sin(ph * TAU))
        r = fig(c, (hip, 0.2, [tool, (hip[0] + 40, hip[1] - 60)], P[3]), face=1, brow=0.6, sweat=t if 100 < d < 200 else None, shadow=None)
        line(c, [r['hands'][0], (r['hands'][0][0] + 22, r['hands'][0][1] - 18)], (0.8, 0.8, 0.85), 5, outline=False)
        if ph < 0.15:
            for q in range(5): c.new_path(); c.arc(tool[0] + rr(q + int(t * 9)).uniform(-14, 20), tool[1] + rr(q).uniform(-20, 10), 2.5, 0, TAU); c.set_source_rgba(1, 0.9, 0.5, 0.9); c.fill()
    else:   # in the driver's seat
        hip = (cx_ - 40, fy_ - 70); P = (hip, 0.1, [(cx_ + 30, fy_ - 112), (cx_ + 36, fy_ - 110)], [(cx_ + 20, fy_ - 46), (cx_ + 30, fy_ - 46)])
        r = fig(c, P, face=1, mouth='smile', shadow=None)
        if drive > 0:
            for q in range(6):
                u = (t * 2 + q / 6) % 1; c.new_path(); c.arc(cx_ - 170 - 80 * u, fy_ - 40 - 20 * u, 10 + 20 * u, 0, TAU); c.set_source_rgba(0.85, 0.85, 0.85, 0.6 * (1 - u)); c.fill()
    heads['D'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.18, 0.25, 150)
    c.save(); cam(c, z, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in PAN: chip(c, NAMES[k], 70, PAN[k][0] + 46, COL[k], a, 26)
    mono(c, f'PARTS {len(have)}/9', W - 70, PAN['D'][0] + 46, 26, COL['D'], a)
    caps(c, {'P': [('IT MUST BE *PERFECT* FIRST.', 6, 50), ('REV 90. ALMOST *RIGHT.*', 220, 270)],
             'R': [('*ONE DAY* I WILL.', 52, 96), ('STILL *DREAMING.*', 274, 320)],
             'D': [("IT'S *UGLY.* IT'S REAL.", 100, 150), ('ONE PART A *MONTH.*', 160, 210)]}, d, heads, COL, dy=-60, size=34)
    caps_t(c, {'P': [('WAIT... *IT WORKS?!*', T_GO + 0.6, T_GO + 2.2)]}, t, heads, COL, dy=-60, size=36)
    c.restore()
    hd = 1 - ze
    if hd > 0:
        c.push_group()
        g = cairo.LinearGradient(0, 0, 0, 420); g.add_color_stop_rgba(0, 0.02, 0.08, 0.2, 0.9); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.rectangle(0, 0, W, 420); c.set_source(g); c.fill()
        title_parts(c, [('WHO DRIVES ', (1, 1, 1)), ('IN 1 YEAR?', (1, 0.85, 0.35))], W / 2, 150, 100, seg(t, 0.1, 0.6))
        font(c, 'Anton', 38); parts = [('PERFECTIONIST', COL['P']), ('  vs  ', (0.8, 0.85, 0.9)), ('DREAMER', COL['R']), ('  vs  ', (0.8, 0.85, 0.9)), ('DOER', COL['D'])]
        tw = sum(c.text_extents(p)[4] for p, _ in parts); x = W / 2 - tw / 2
        for p, col in parts: c.move_to(x, 220); c.set_source_rgba(*col, seg(t, 0.4, 0.8)); c.show_text(p); x += c.text_extents(p)[4]
        font(c, 'DejaVu Sans Mono', 46); s = f'DAY {int(d):03d}'; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, 320); c.set_source_rgba(*LINE, seg(t, 0.9, 1.3)); c.show_text(s)
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_GO + 2.4, T_GO + 2.8) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'DONE', W / 2, 520, 140, (1, 0.85, 0.35), e); pop(c, 'BEATS PERFECT.', W / 2, 650, 100, (1, 1, 1), seg(t, T_GO + 2.7, T_GO + 3.1) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (1, 0.85, 0.35), cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'phonk', 'em', 124, stop=T_GO - 0.2)
    late = snd.Mixer(T); music(late, T, 'phonk', 'em', 124, start=T_GO + 0.9); s0 = int((T_GO + 0.9) * SR); mx.mus[s0:] += late.mus[s0:]
    for dd, n in STEPS: mx.sfx(DAYS.t_of(dd), 'clank', 0.5)
    tt = 1.2
    while tt < T_GO:   # pencil on paper
        m = int(0.08 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (bpf(snd.noise(m, int(tt * 33)), 2500, 8000) * np.sin(np.pi * x / 0.08) * 0.06).astype(np.float32)); tt += 0.3
    m = int(2.6 * SR); x = np.arange(m) / SR   # the engine starts: sputter, then a roar
    eng = np.sign(np.sin(TAU * (40 + 30 * np.minimum(1, x / 1.5)) * x)) * (0.5 + 0.5 * (np.sin(TAU * 7 * x) > -0.2)) * np.minimum(1, x / 0.2) * 0.35
    mx.put(mx.fx, T_GO, lpf(eng.astype(np.float32), 900), 1.0)
    mx.sfx(T_GO + 0.2, 'shimmer', 0.6); mx.sfx(T_GO + 2.4, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 0.9)
