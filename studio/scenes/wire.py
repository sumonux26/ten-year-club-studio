"""MOTIVATION vs DISCIPLINE vs EGO: 365 DAYS ON THE WIRE. Three tightropes between two towers at night, a safety net under each.
Motivation runs out, freezes and crawls back. Discipline takes small steps with a pole. Ego shows off with no pole, falls into the net...
and the twist: he climbs back up with a pole and makes it too, last, humbled."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='wire', cta='TAKE ONE SMALL STEP TODAY.', topic='Motivation vs Discipline vs Ego: 365 days on the wire',
            yt_title='Motivation vs Discipline vs Ego: 365 Days on the Wire 🌃',
            description='Three tightropes, one year. Motivation runs out fast, Discipline takes one small step a day, Ego shows off with no pole. Who crosses, and what happens to the one who falls? Comment 1, 2 or 3.',
            tags=['one year challenge', 'motivation vs discipline', 'ego', 'stickman', 'animation', 'mindset', 'self improvement'])
T = 30.0; THUMB_T = 9.0
DAYS = Days(1.2, 22.4, 0.55)
X0, X1 = 175, 905
WY = {'M': 880, 'D': 1160, 'E': 1440}
COL = {'M': (1.0, 0.62, 0.25), 'D': (0.5, 0.9, 1.0), 'E': (1.0, 0.3, 0.35)}
NAMES = {'M': 'MOTIVATION', 'D': 'DISCIPLINE', 'E': 'EGO'}
D_ARR, E_FALL, E_BACK, E_ARR = 334, 33, 124, 362
T_EARR = DAYS.t_of(E_ARR)

def prog(k, d):
    if k == 'D': return clamp((d - 2) / (D_ARR - 2)) ** 1.02
    if k == 'M':
        if d < 18: return 0.22 * eout(d / 18)
        if d < 56: return 0.22
        return 0.22 * (1 - ease(clamp((d - 56) / 20)))
    if d < E_FALL: return 0.46 * eout(d / E_FALL)
    if d < E_BACK + 12: return 0.46
    return clamp((d - E_BACK - 12) / (E_ARR - E_BACK - 12))

def wire_y(k, x, px):
    u = clamp((x - X0) / (X1 - X0)); return WY[k] + 22 * math.sin(math.pi * u) + 16 * math.exp(-((x - px) / 90) ** 2)

def gust(t):   # wind gusts, a few per video
    return max(math.exp(-((t - g) / 0.35) ** 2) for g in (5.0, 9.6, 14.2, 18.8))

BG = None
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.02, 0.02, 0.07); g.add_color_stop_rgb(0.55, 0.06, 0.05, 0.16); g.add_color_stop_rgb(1, 0.22, 0.1, 0.22)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    r_ = rr(3)
    for k in range(160): c.new_path(); c.arc(r_.uniform(0, W), r_.uniform(0, 1100), r_.uniform(0.6, 2.0), 0, TAU); c.set_source_rgba(1, 1, 1, r_.uniform(0.2, 0.8)); c.fill()
    c.new_path(); c.arc(760, 520, 58, 0, TAU); c.set_source_rgb(0.95, 0.93, 0.86); c.fill()
    glow(c, 760, 520, 240, (0.8, 0.8, 1), 0.15)
    # the city far below: two layers of towers with lit windows, haze
    for layer, (base, dk, hmax) in enumerate(((1700, 0.6, 520), (1850, 1.0, 380))):
        x = -20
        while x < W:
            bw = r_.uniform(50, 110); bh = r_.uniform(150, hmax)
            c.rectangle(x, base - bh, bw, H); c.set_source_rgb(0.05 * dk + 0.03, 0.05 * dk + 0.03, 0.1 * dk + 0.05); c.fill()
            for wy in range(int(base - bh + 10), H, 18):
                for wx in range(int(x + 6), int(x + bw - 6), 14):
                    if r_.random() < 0.3: c.rectangle(wx, wy, 6, 8); c.set_source_rgba(1, 0.8, 0.45, 0.5 * dk); c.fill()
            x += bw + r_.uniform(4, 20)
        hz = cairo.LinearGradient(0, base - hmax, 0, H); hz.add_color_stop_rgba(0, 0.5, 0.25, 0.5, 0); hz.add_color_stop_rgba(1, 0.5, 0.25, 0.5, 0.35)
        c.rectangle(0, base - hmax, W, H); c.set_source(hz); c.fill()
    # the two towers
    for (x0, x1) in ((0, 165), (915, W)):
        g = cairo.LinearGradient(x0, 0, x1, 0); g.add_color_stop_rgb(0, 0.09, 0.09, 0.14); g.add_color_stop_rgb(1, 0.14, 0.13, 0.2)
        c.rectangle(x0, 640, x1 - x0, H); c.set_source(g); c.fill()
        for wy in range(680, H, 46):
            for wx in range(int(x0 + 18), int(x1 - 20), 40):
                c.rectangle(wx, wy, 22, 28); c.set_source_rgba(1, 0.85, 0.5, 0.65 if r_.random() < 0.45 else 0.06); c.fill()
        for k, y in WY.items():   # ledges
            c.rectangle(x0 - 6, y + 2, x1 - x0 + 12, 22); c.set_source_rgb(0.3, 0.3, 0.36); c.fill()
    s.flush(); return s

def net(c, k, sag=0.0, hole=None):
    y = WY[k] + 120
    c.set_line_width(1.6); c.set_source_rgba(0.85, 0.85, 0.9, 0.35)
    pts = lambda x: y + 40 * math.sin(math.pi * clamp((x - X0) / (X1 - X0))) + (sag * 60 * math.exp(-((x - hole) / 70) ** 2) if hole else 0)
    for q in range(0, 5):
        c.move_to(X0, y + q * 10)
        for x in range(X0, X1 + 1, 20): c.line_to(x, pts(x) + q * 10)
        c.stroke()
    for x in range(X0, X1 + 1, 24): c.move_to(x, pts(x)); c.line_to(x, pts(x) + 40); c.stroke()
    return pts

def pole(c, cx, cy, tilt, L=150):
    dx, dy = math.cos(tilt) * L, math.sin(tilt) * L
    line(c, [(cx - dx, cy - dy), (cx + dx, cy + dy)], (0.85, 0.75, 0.45), 5)

def walker(c, k, d, t, px, has_pole=True, face=1, mood=None, arms=None):
    x = lerp(X0, X1, px); y = wire_y(k, x, x)
    g = gust(t); wob = 0.18 * math.sin(t * 3.1 + len(k)) * (0.3 + g)
    moving = arms != 'freeze'
    P = walk(x, y, t, face=face, speed=1.0 if moving else 0, lean=0.0)
    hip = (P[0][0] + 8 * wob * 10 * 0.1, P[0][1])
    feet = [(x - 14, y), (x + 16, y)] if not moving else [(x - 18 * math.cos(t * math.pi), y - 6 * max(0, math.sin(t * math.pi))), (x + 18 * math.cos(t * math.pi), y - 6 * max(0, -math.sin(t * math.pi)))]
    if arms == 'freeze': hip = (x + 6 * math.sin(t * 30), y - LEG * 0.7); feet = [(x - 30, y), (x + 30, y)]
    sh = (hip[0] + math.sin(wob) * TOR * 0.88, hip[1] - math.cos(wob) * TOR * 0.88)
    if has_pole: hands = [(sh[0] - 46, sh[1] + 30 + 40 * wob), (sh[0] + 46, sh[1] + 30 - 40 * wob)]
    elif arms == 'show': hands = [(sh[0] - 90, sh[1] - 40 + 10 * math.sin(t * 4)), (sh[0] + 40, sh[1] - 100)]
    elif arms == 'freeze': hands = [(sh[0] - 70, sh[1] - 50 + 30 * math.sin(t * 17)), (sh[0] + 70, sh[1] - 50 - 30 * math.sin(t * 19))]
    else: hands = [(sh[0] - 70, sh[1] + 10), (sh[0] + 70, sh[1] + 10)]
    r = fig(c, (hip, wob, hands, feet), face=face, brow=mood or 0.5, mouth='o' if arms == 'freeze' else ('smile' if arms == 'show' else None), sweat=t if arms == 'freeze' else None, rim=COL[k] + (0.55,))
    if has_pole: pole(c, sh[0], sh[1] + 30, -wob * 0.9)
    if arms == 'show':   # phone up for a selfie
        hx, hy = r['hands'][1]; rbox(c, hx - 8, hy - 28, 18, 30, 4); c.set_source_rgb(0.05, 0.05, 0.08); c.fill(); glow(c, hx, hy - 12, 70, (0.6, 0.8, 1), 0.4)
    return r

def frame(c, t):
    global BG
    if BG is None: BG = build_bg()
    d = DAYS(t); heads = {}
    t_fall = DAYS.t_of(E_FALL)
    ze = eio(seg(t, T_EARR - 0.6, T_EARR + 0.5)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    shake = 10 * math.exp(-max(0, t - t_fall - 0.5) * 5) * (t > t_fall + 0.5)
    z = lerp(1.12 + 0.03 * t / T, 1.55, ze); fx = lerp(W / 2, X1 - 40, ze); fy = lerp(1180, WY['E'] - 60, ze)
    c.save(); cam(c, z, fx, fy, shake, t)
    c.set_source_surface(BG); c.paint()
    for k in WY:   # wires + goal lights
        arrived = (k == 'D' and d >= D_ARR) or (k == 'E' and d >= E_ARR)
        glow(c, X1 + 60, WY[k] - 40, 160, COL[k], 0.35 if arrived else 0.08)
    # nets (Ego's sags where he lands)
    netE = None
    for k in WY:
        sag = 0.0; hole = None
        if k == 'E' and E_FALL <= d < E_BACK + 6: sag = eout(seg(d, E_FALL + 2, E_FALL + 3)) * (0.7 + 0.3 * math.exp(-(d - E_FALL - 3) * 0.5) * math.cos((d - E_FALL) * 3)); hole = lerp(X0, X1, 0.46)
        p = net(c, k, sag, hole)
        if k == 'E': netE = p
    # Motivation: runs out, freezes, crawls back, sits on the ledge
    k = 'M'; pm = prog(k, d)
    if d < 18: r = walker(c, k, d, t, pm, has_pole=False, face=1, arms='open', mood=0.2)
    elif d < 56: r = walker(c, k, d, t, pm, has_pole=False, face=1, arms='freeze', mood=-1)
    elif d < 76:
        x = lerp(X0, X1, pm); y = wire_y(k, x, x)
        r = fig(c, ((x, y - 30), 1.2, [(x - 60, y), (x - 40, y + 4)], [(x + 50, y), (x + 70, y + 2)]), face=-1, brow=-1, sweat=t, rim=COL[k] + (0.5,))
    else: r = fig(c, sit(110, WY[k] + 4, t, 'floor', face=1), face=1, brow=-0.5, rim=COL[k] + (0.5,))
    for q in range(1): line(c, [(X0 - 10, WY[k]), (X1 + 10, WY[k])], (0.9, 0.9, 0.95), 0) if False else None
    heads['M'] = r['head']
    # Discipline: small steps, a pole, every day
    k = 'D'; pd = prog(k, d)
    if d < D_ARR: r = walker(c, k, d, t, pd, has_pole=True, face=1, mood=0.8)
    else: r = fig(c, stand(X1 + 50, WY[k] + 2, t, 'up' if d < 350 else 'hips', face=0), face=0, mouth='smile', rim=COL[k] + (0.5,))
    heads['D'] = r['head']
    # Ego: no pole, selfies, falls into the net; climbs back with a pole and makes it last
    k = 'E'; pe = prog(k, d); xe = lerp(X0, X1, 0.46)
    if d < E_FALL: r = walker(c, k, d, t, pe, has_pole=False, face=1, arms='show', mood=0.0)
    elif d < E_FALL + 3:
        u = seg(d, E_FALL, E_FALL + 3); y0 = wire_y(k, xe, xe); y1 = netE(xe) - 10
        y = lerp(y0, y1, ein(u)); spin = u * 2.6
        r = fig(c, ((xe, y - 60), spin, [(xe - 70, y - 120), (xe + 60, y - 130)], [(xe - 50, y + 10), (xe + 40, y - 10)]), face=1, mouth='o', brow=-1)
    elif d < E_BACK:
        r = fig(c, sit(xe, netE(xe) - 6, t, 'hug', shake=0.2), face=-1, brow=-0.8, rim=COL[k] + (0.4,))
    elif d < E_BACK + 12:   # walks the net back, climbs a rope ladder to the ledge
        u = seg(d, E_BACK, E_BACK + 7); v = seg(d, E_BACK + 7, E_BACK + 12)
        line(c, [(X0 + 4, WY[k]), (X0 + 4, netE(X0 + 4))], (0.8, 0.7, 0.5), 3, outline=False); line(c, [(X0 + 24, WY[k]), (X0 + 24, netE(X0 + 24))], (0.8, 0.7, 0.5), 3, outline=False)
        if v <= 0: x = lerp(xe, X0 + 14, eio(u)); r = fig(c, walk(x, netE(x) - 6, t, face=-1), face=-1, brow=0.4)
        else: y = lerp(netE(X0 + 14) - 6, WY[k], eio(v)); r = fig(c, ((X0 + 14, y - LEG * 0.8), 0.0, [(X0 + 4, y - 160 + 20 * math.sin(t * 9)), (X0 + 24, y - 140 - 20 * math.sin(t * 9))], [(X0 + 4, y - 10 * math.sin(t * 9)), (X0 + 24, y + 10 * math.sin(t * 9))]), face=1, brow=0.6)
    elif d < E_ARR: r = walker(c, k, d, t, pe, has_pole=True, face=1, mood=0.7)
    else: r = fig(c, stand(X1 + 50, WY[k] + 2, t, 'up', face=0), face=0, mouth='smile', rim=COL[k] + (0.5,))
    heads['E'] = r['head']
    # the wires on top of the feet
    for k in WY:
        px = lerp(X0, X1, prog(k, d))
        pts = [(x, wire_y(k, x, px)) for x in range(X0 - 10, X1 + 12, 12)]
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(0.95, 0.95, 1, 0.9); c.set_line_width(3); c.stroke()
    # wind streaks
    g = gust(t)
    if g > 0.05:
        for q in range(26):
            r_ = rr(q + int(t * 2) * 50); y = r_.uniform(700, 1600); x = (r_.uniform(0, W) + t * 1600) % (W + 400) - 200
            c.move_to(x, y); c.line_to(x + 160, y + 4); c.set_source_rgba(1, 1, 1, 0.3 * g); c.set_line_width(2); c.stroke()
    c.restore()
    bloom(c.get_target(), c, 0.28, 0.4, 130)
    c.save(); cam(c, z, fx, fy, shake, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in WY:
        chip(c, NAMES[k], X0 + 10, WY[k] + 70, COL[k], a, 24)
        mono(c, f'{int(prog(k, d) * 100):3d}%', X1 - 10, WY[k] + 76, 26, (1, 1, 1), a)
    caps(c, {'M': [("I'M *READY!*", 2, 14), ('*TOO* HIGH.', 22, 50), ("I'LL TRY *NEXT YEAR.*", 230, 300)],
             'D': [('ONE *SMALL* STEP.', 60, 110), ('WIND IS *PART* OF IT.', 160, 215)],
             'E': [('NO POLE. *WATCH THIS.*', 4, 30), ('...', 60, 110), ('*AGAIN.* SLOWER.', 126, 170), ('THE FALL *TAUGHT* ME.', 300, 352)]}, d, heads, COL, size=40)
    c.restore()
    # header: question + the three names
    hd = 1 - ze
    if hd > 0:
        c.push_group()
        g = cairo.LinearGradient(0, 0, 0, 420); g.add_color_stop_rgba(0, 0, 0, 0, 0.9); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.rectangle(0, 0, W, 420); c.set_source(g); c.fill()
        k = seg(t, 0.1, 0.6)
        title_parts(c, [('WHO CROSSES ', (1, 1, 1)), ('THE WIRE?', (1, 0.3, 0.35))], W / 2, 150, 96, k)
        font(c, 'Anton', 40); parts = [('MOTIVATION', COL['M']), ('  vs  ', (0.7, 0.7, 0.75)), ('DISCIPLINE', COL['D']), ('  vs  ', (0.7, 0.7, 0.75)), ('EGO', COL['E'])]
        tw = sum(c.text_extents(p)[4] for p, _ in parts); x = W / 2 - tw / 2
        for p, col in parts: c.move_to(x, 222); c.set_source_rgba(*col, seg(t, 0.4, 0.8)); c.show_text(p); x += c.text_extents(p)[4]
        a2 = seg(t, 0.9, 1.3); font(c, 'Anton', 70); s = f'DAY {int(d)}'; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, 320); c.set_source_rgba(1, 1, 1, a2); c.show_text(s)
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    if t > t_fall + 0.3 and t < t_fall + 1.6: pop(c, 'EGO FELL.', W / 2, 560, 90, COL['E'], seg(t, t_fall + 0.3, t_fall + 0.6) * (1 - seg(t, t_fall + 1.3, t_fall + 1.6)))
    t_d = DAYS.t_of(D_ARR)
    if t_d + 0.1 < t < t_d + 1.6: pop(c, 'DISCIPLINE MADE IT.', W / 2, 560, 76, COL['D'], seg(t, t_d + 0.1, t_d + 0.4) * (1 - seg(t, t_d + 1.3, t_d + 1.6)))
    e = seg(t, T_EARR + 0.6, T_EARR + 1.0) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'THE ONE WHO FELL', W / 2, 520, 80, (1, 1, 1), e); pop(c, 'MADE IT TOO.', W / 2, 620, 96, COL['E'], seg(t, T_EARR + 0.9, T_EARR + 1.3) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (1, 0.3, 0.35), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T); t_fall = DAYS.t_of(E_FALL)
    music(mx, T, 'phonk', 'am', 126)
    for g in (5.0, 9.6, 14.2, 18.8): mx.sfx(g - 0.3, 'whoosh', 0.6)
    mx.sfx(t_fall + 0.1, 'gasp', 0.6); mx.sfx(t_fall + 0.45, 'boing', 0.6); mx.sfx(t_fall + 0.5, 'thud', 0.5)
    mx.sfx(DAYS.t_of(D_ARR), 'ding', 0.5); mx.sfx(T_EARR, 'shimmer', 0.6); mx.sfx(T_EARR + 0.6, 'tada', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    wind = bpf(snd.noise(n, 31), 200, 1200) * (0.25 + 0.2 * np.sin(x * 0.7)) * 0.6
    master(mx, path, T, 1.0, wind.astype(np.float32))
