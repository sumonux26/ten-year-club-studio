"""WHO SWIMS ACROSS THE LAKE IN 1 YEAR? A half-and-half view: the bright surface above, the deep blue lake below
(light rays, caustics, bubbles, fish). Floatie never lets go of his ring, Rusher dives into the deep end on day one and nearly
sinks, Daily swims a bit further every day. Twist: on the final crossing Rusher tries again and cramps; Daily turns back,
carries him, and both reach the far shore."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='lake', cta='SWIM ONE MORE LENGTH TODAY.', topic='Floatie vs Rusher vs Daily: who swims across the lake in 1 year?',
            yt_title='Who Swims Across the Lake in 1 Year? 🏊',
            description='One lake, one year. Floatie never lets go of his ring, Rusher dives into the deep end on day one, Daily swims a little further every day. Who makes it across, and who does he bring? Comment 1, 2 or 3.',
            tags=['one year challenge', 'learn to swim', 'consistency', 'stickman', 'animation', 'courage', 'mindset'])
T = 30.0; THUMB_T = 23.4
DAYS = Days(1.2, 21.0, 0.55)
SURF = 1040; DOCK = 210; SHORE = 960
LANE = {'F': (SURF - 6, 1.0), 'R': (SURF + 4, 1.1), 'D': (SURF + 16, 1.25)}   # y on the surface, scale (depth cue)
COL = {'F': (1.0, 0.8, 0.35), 'R': (1.0, 0.45, 0.4), 'D': (0.45, 0.95, 1.0)}
NAMES = {'F': 'FLOATIE', 'R': 'RUSHER', 'D': 'DAILY'}
T_GO = DAYS.t_of(352)
T_CRAMP = T_GO + 1.0; T_SAVE = T_GO + 1.8; T_ARR = T_GO + 3.4
def daily_x(d): return lerp(DOCK + 60, DOCK + 60 + (SHORE - DOCK - 160) * 0.82, clamp((d - 3) / 345) ** 0.9)

BG = None
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, SURF); g.add_color_stop_rgb(0, 0.35, 0.62, 0.95); g.add_color_stop_rgb(1, 0.82, 0.93, 1.0)
    c.rectangle(0, 0, W, SURF); c.set_source(g); c.fill()
    c.new_path(); c.arc(220, 560, 70, 0, TAU); c.set_source_rgb(1, 0.97, 0.85); c.fill(); glow(c, 220, 560, 300, (1, 0.95, 0.8), 0.35)
    # far hills + pine trees, the far shore with a flag
    c.new_path(); c.move_to(0, SURF)
    for x in range(0, W + 1, 30): c.line_to(x, SURF - 120 - 50 * math.sin(x / 180) - 20 * math.sin(x / 55))
    c.line_to(W, SURF); c.close_path(); c.set_source_rgb(0.42, 0.62, 0.55); c.fill()
    r_ = rr(5)
    for q in range(30):
        x = r_.uniform(0, W); h = r_.uniform(50, 110); y = SURF - 80 - 40 * math.sin(x / 180)
        c.new_path(); c.move_to(x, y - h); c.line_to(x - h * 0.3, y); c.line_to(x + h * 0.3, y); c.close_path(); c.set_source_rgb(0.2, 0.42, 0.33); c.fill()
    c.new_path(); c.move_to(SHORE - 40, SURF + 4); c.curve_to(SHORE + 20, SURF - 40, W, SURF - 50, W, SURF - 50); c.line_to(W, SURF + 4); c.close_path(); c.set_source_rgb(0.9, 0.82, 0.6); c.fill()
    line(c, [(SHORE + 50, SURF - 34), (SHORE + 50, SURF - 200)], (0.9, 0.9, 0.95), 5)
    c.new_path(); c.move_to(SHORE + 50, SURF - 200); c.line_to(SHORE + 120, SURF - 180); c.line_to(SHORE + 50, SURF - 160); c.close_path(); c.set_source_rgb(0.95, 0.3, 0.3); c.fill()
    # underwater
    g = cairo.LinearGradient(0, SURF, 0, H); g.add_color_stop_rgb(0, 0.12, 0.55, 0.75); g.add_color_stop_rgb(0.5, 0.05, 0.3, 0.52); g.add_color_stop_rgb(1, 0.02, 0.1, 0.25)
    c.rectangle(0, SURF, W, H - SURF); c.set_source(g); c.fill()
    c.new_path(); c.move_to(0, H)
    for x in range(0, W + 1, 20): c.line_to(x, 1820 + 40 * math.sin(x / 120) + 20 * math.sin(x / 37))
    c.line_to(W, H); c.close_path(); c.set_source_rgb(0.12, 0.18, 0.22); c.fill()
    for q in range(26):   # rocks + weeds on the bottom
        x = r_.uniform(0, W); c.new_path(); c.arc(x, 1840, r_.uniform(14, 40), math.pi, TAU); c.set_source_rgb(0.18, 0.24, 0.28); c.fill()
    # the dock
    c.rectangle(0, SURF - 40, DOCK + 40, 26); c.set_source_rgb(0.55, 0.38, 0.22); c.fill()
    for px in (30, 120, DOCK + 20): c.rectangle(px, SURF - 20, 16, 200); c.set_source_rgb(0.4, 0.28, 0.16); c.fill()
    s.flush(); return s

def water_front(c, t):
    """the surface band in front of the swimmers: waves, caustic light below, god rays"""
    c.new_path(); c.move_to(0, SURF + 60)
    for x in range(0, W + 1, 16): c.line_to(x, SURF + 6 * math.sin(x / 40 + t * 2.4) + 4 * math.sin(x / 13 - t * 3.1))
    c.line_to(W, SURF + 60); c.close_path(); c.set_source_rgba(0.6, 0.88, 1, 0.35); c.fill()
    c.move_to(0, SURF)
    for x in range(0, W + 1, 16): c.line_to(x, SURF + 6 * math.sin(x / 40 + t * 2.4) + 4 * math.sin(x / 13 - t * 3.1))
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for q in range(7):   # god rays
        x = 80 + q * 150 + 30 * math.sin(t * 0.4 + q)
        g = cairo.LinearGradient(0, SURF, 0, 1700); g.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.12); g.add_color_stop_rgba(1, 0.6, 0.9, 1, 0)
        c.new_path(); c.move_to(x, SURF); c.line_to(x + 50, SURF); c.line_to(x + 180, 1700); c.line_to(x + 60, 1700); c.close_path(); c.set_source(g); c.fill()
    for q in range(60):   # caustic dashes
        r_ = rr(q); x = (r_.uniform(0, W) + 20 * math.sin(t * 1.3 + q)) % W; y = SURF + 30 + r_.uniform(0, 260)
        c.move_to(x, y); c.curve_to(x + 10, y - 6, x + 20, y + 6, x + 30, y); c.set_source_rgba(0.7, 0.95, 1, 0.12 + 0.08 * math.sin(t * 3 + q)); c.set_line_width(2); c.stroke()
    c.restore()
    for q in range(5):   # fish
        r_ = rr(q + 40); y = r_.uniform(1250, 1750); sp = r_.uniform(40, 90) * (1 if q % 2 else -1)
        x = (r_.uniform(0, W) + t * sp) % (W + 200) - 100; f = 1 if sp > 0 else -1
        c.save(); c.translate(x, y); c.scale(f, 1); c.new_path(); c.save(); c.scale(1.8, 1); c.arc(0, 0, 12, 0, TAU); c.restore()
        c.move_to(-20, 0); c.line_to(-34, -10 + 3 * math.sin(t * 9 + q)); c.line_to(-34, 10 + 3 * math.sin(t * 9 + q)); c.close_path(); c.set_source_rgba(0.95, 0.65, 0.3, 0.8); c.fill(); c.restore()

def swim(c, x, y, t, s=1.0, face=1, sp=1.0, strong=True):
    """front crawl: arms windmill, head turns to breathe, legs flutter under the water"""
    ph = t * 2.2 * sp * math.pi
    hip = (x - 40 * s * face, y + 6 * s)
    lean = face * (math.pi / 2 - 0.12)
    sh = (hip[0] + math.sin(lean) * TOR * 0.88 * s, hip[1] - math.cos(lean) * TOR * 0.88 * s)
    a1 = ph; a2 = ph + math.pi
    hands = [(sh[0] + face * 70 * s * math.cos(a1), sh[1] - 60 * s * math.sin(a1)), (sh[0] + face * 70 * s * math.cos(a2), sh[1] - 60 * s * math.sin(a2))]
    kick = 14 * s * math.sin(t * 14 * sp) if strong else 4 * s
    feet = [(hip[0] - face * 100 * s, hip[1] + 20 * s + kick), (hip[0] - face * 100 * s, hip[1] + 20 * s - kick)]
    r = fig(c, (hip, lean, hands, feet), face=face, scale=s, brow=0.6, shadow=None, eyes=math.sin(ph) > -0.3)
    for k in range(3):   # splash at the hands entering the water
        u = (t * 2.2 * sp + k / 3) % 1; c.new_path(); c.arc(sh[0] + face * (60 + 20 * u) * s, y - 10 * u, 5 * (1 - u) * s, 0, TAU); c.set_source_rgba(1, 1, 1, 0.8 * (1 - u)); c.fill()
    return r

def bubbles(c, x, y, t, n=10, seed=0, spread=40):
    for k in range(n):
        r_ = rr(seed + k); u = (t * r_.uniform(0.4, 0.8) + r_.random()) % 1
        c.new_path(); c.arc(x + r_.uniform(-spread, spread) + 6 * math.sin(t * 3 + k), lerp(y, SURF, u), 3 + 5 * u, 0, TAU)
        c.set_source_rgba(0.85, 0.97, 1, 0.6 * (1 - u)); c.set_line_width(1.8); c.stroke()

def frame(c, t):
    global BG
    if BG is None: BG = build_bg()
    d = DAYS(t); heads = {}
    ze = eio(seg(t, T_SAVE - 0.4, T_SAVE + 0.6)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    end_x = lerp(daily_x(352), SHORE - 30, clamp((t - T_SAVE) / (T_ARR - T_SAVE)))
    z = lerp(1.3, 1.6, ze); fx = lerp(560, min(end_x, SHORE - 160), ze); fy = lerp(SURF + 90, SURF + 40, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    c.set_source_surface(BG); c.paint()
    # FLOATIE: always in his ring near the dock
    y, s = LANE['F']; x = DOCK + 120 + 20 * math.sin(t * 0.6)
    P = (( x, y + 10 * s), 0.05 * math.sin(t * 1.3), [(x - 60 * s, y - 30 * s), (x + 60 * s, y - 30 * s)], [(x - 20 * s, y + 90 * s + 8 * math.sin(t * 2)), (x + 20 * s, y + 90 * s - 8 * math.sin(t * 2))])
    r = fig(c, P, face=0, scale=s, brow=-0.3 if d > 60 else 0.2, mouth='smile' if d < 60 else None, shadow=None)
    c.save(); c.translate(x, y - 6 * s); c.scale(1, 0.34); c.new_path(); c.arc(0, 0, 64 * s, 0, TAU); c.set_source_rgb(1, 0.85, 0.3); c.set_line_width(26 * s); c.stroke()
    for q in range(4): c.new_path(); c.arc(0, 0, 64 * s, q * math.pi / 2, q * math.pi / 2 + 0.5); c.set_source_rgb(1, 0.35, 0.3); c.stroke()
    c.restore(); heads['F'] = r['head']
    # RUSHER: dives in day one, sinks, scrambles back; sits on the dock; tries again on the final day and cramps
    y, s = LANE['R']
    if d < 3:
        u = seg(d, 1, 3); x = lerp(DOCK, DOCK + 260, u); yy = lerp(SURF - 140, SURF + 200, u) - 220 * math.sin(u * math.pi)
        r = fig(c, ((x, yy), lerp(0.4, 2.6, u), [(x + 80, yy - 120), (x + 90, yy - 110)], [(x - 70, yy + 60), (x - 80, yy + 50)]), face=1, mouth='smile', shadow=None)
    elif d < 14:   # flailing under the water
        x = DOCK + 260 - 90 * seg(d, 8, 14); yy = SURF + 150 - 140 * seg(d, 8, 14)
        r = fig(c, ((x, yy), 0.3 * math.sin(t * 12), [(x - 70, yy - 150 + 30 * math.sin(t * 15)), (x + 70, yy - 150 - 30 * math.sin(t * 15))], [(x - 30, yy + 90), (x + 30, yy + 80)]), face=0, mouth='o', brow=-1, shadow=None)
        bubbles(c, x, yy - 60, t, 14, 7, 50)
    elif t < T_GO:
        r = fig(c, sit(165, SURF - 40, t, 'floor'), face=1, brow=-0.5 if d < 300 else 0.3, shadow=None)
    else:
        u = seg(t, T_GO, T_GO + 0.5)
        if t < T_CRAMP:
            x = lerp(DOCK + 40, DOCK + 330, seg(t, T_GO + 0.2, T_CRAMP)); r = swim(c, x, y, t, s, 1, 1.3)
        elif t < T_SAVE:   # cramp: sinking, reaching up
            x = DOCK + 330; yy = y + 120 * seg(t, T_CRAMP, T_SAVE)
            r = fig(c, ((x, yy + 40), 0.2 * math.sin(t * 10), [(x - 20, yy - 160), (x + 30, yy - 170 + 20 * math.sin(t * 14))], [(x - 30, yy + 140), (x + 20, yy + 130)]), face=0, mouth='o', brow=-1, scale=s, shadow=None)
            bubbles(c, x, yy - 40, t, 16, 9, 40)
        else:   # carried on Daily's back to the far shore
            x = end_x - 70; r = fig(c, ((x, y - 10), math.pi / 2 - 0.3, [(x + 80, y - 40), (x + 70, y - 30)], [(x - 100, y + 10), (x - 110, y)]), face=1, eyes=False, scale=s, shadow=None)
    heads['R'] = r['head']
    # DAILY: a little further every day; turns back at the end
    y, s = LANE['D']
    if t < T_CRAMP: r = swim(c, daily_x(d) if t < T_GO else lerp(daily_x(352), daily_x(352) + 120, seg(t, T_GO, T_CRAMP)), y, t, s, 1, 0.8 + 0.5 * clamp(d / 365))
    elif t < T_SAVE:
        x = lerp(daily_x(352) + 120, DOCK + 380, eio(seg(t, T_CRAMP, T_SAVE))); r = swim(c, x, y, t, s, -1, 1.6)
    else:
        if t < T_ARR: r = swim(c, end_x, y, t, s, 1, 1.0)
        else:
            x = SHORE + 20; r = fig(c, stand(x, SURF - 36, t, 'up'), face=0, mouth='smile', shadow=None)
            fig(c, sit(x - 90, SURF - 36, t, 'floor'), face=1, mouth='smile', shadow=None)
    heads['D'] = r['head']
    if t < T_GO and d > 3: bubbles(c, daily_x(d) - 90, SURF + 80, t, 6, 30, 20)
    water_front(c, t)
    c.restore()
    bloom(c.get_target(), c, 0.2, 0.3, 150)
    c.save(); cam(c, z, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['F'], DOCK + 120, SURF + 150, COL['F'], a, 26, 0.5); chip(c, NAMES['R'], 230, SURF - 200, COL['R'], a, 26, 0.5)
    if t < T_GO: chip(c, NAMES['D'], daily_x(d), SURF + 210, COL['D'], a, 26, 0.5)
    mono(c, f'{int(clamp((daily_x(d) - DOCK) / (SHORE - DOCK)) * 1000):4d} m', daily_x(d), SURF + 260, 26, (1, 1, 1), a, 0.5)
    caps(c, {'F': [('NOT *WITHOUT* MY RING.', 30, 80), ('STILL *SAFE* HERE.', 250, 300)],
             'R': [("I'LL SWIM IT *TODAY!*", 1, 3), ('*NEVER* AGAIN.', 20, 66), ('SWIMMING IS *NOT* FOR ME.', 150, 200)],
             'D': [('ONE MORE *LENGTH.*', 84, 130), ('SLOW. *STILL* SWIMMING.', 205, 250)]}, d, heads, COL, dy=-60, size=36)
    caps_t(c, {'R': [("I'M *COMING* TOO!", T_GO + 0.1, T_CRAMP - 0.05), ('*HELP!*', T_CRAMP + 0.1, T_SAVE)], 'D': [('*HOLD ON.*', T_SAVE + 0.05, T_SAVE + 1.2)]}, t, heads, COL, dy=-70, size=40)
    c.restore()
    hd = 1 - ze
    if hd > 0:
        c.push_group(); header(c, t, d, [('WHO SWIMS ACROSS ', (1, 1, 1)), ('IN 1 YEAR?', (0.45, 0.95, 1.0))], 'FLOATIE vs RUSHER vs DAILY', (0.45, 0.95, 1.0), 'calendar', seg(t, 0.9, 1.3), month0=4)
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_ARR + 0.2, T_ARR + 0.6) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'HE SWAM ACROSS.', W / 2, 1450, 86, COL['D'], e); pop(c, 'AND BROUGHT SOMEONE WITH HIM.', W / 2, 1550, 54, (1, 1, 1), seg(t, T_ARR + 0.5, T_ARR + 0.9) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (0.45, 0.95, 1.0), cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'lofi', 'c', 84, stop=T_GO - 0.1)
    late = snd.Mixer(T); music(late, T, 'epic', 'c', 92, start=T_SAVE); s0 = int(T_SAVE * SR); mx.mus[s0:] += late.mus[s0:]
    mx.sfx(DAYS.t_of(1.5), 'whoosh', 0.5); m = int(1.2 * SR); x = np.arange(m) / SR
    mx.put(mx.fx, DAYS.t_of(2.3), (bpf(snd.noise(m, 4), 300, 4000) * np.exp(-x * 3) * 1.2).astype(np.float32))   # the big splash
    tt = 1.4
    while tt < T_ARR:   # swim strokes
        m = int(0.16 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (bpf(snd.noise(m, int(tt * 13)), 600, 3500) * np.sin(np.pi * x / 0.16) * 0.25).astype(np.float32)); tt += 0.45
    mx.sfx(T_CRAMP, 'gasp', 0.7); mx.sfx(T_SAVE - 0.3, 'whoosh', 0.5); mx.sfx(T_ARR + 0.2, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    lake = lpf(snd.noise(n, 51), 400) * (0.35 + 0.15 * np.sin(x * 0.9))
    master(mx, path, T, 1.1, lake.astype(np.float32))
