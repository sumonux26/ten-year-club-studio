"""'valley' template for Ten Year Club: glowing lines on black.
#1 (loser) walks an easy flat road; at the twist the road cracks and breaks into a deep valley of fire (a.pit, e.g. PAIN OF REGRET).
#2 (winner) walks through a small fire pit first (b.pit, e.g. PAIN OF DISCIPLINE) that shrinks every year, then climbs to the top."""
import math, random
import numpy as np
import cairocffi as cairo
from kit import W, H, FPS, WHITE, GOLD, RED, clamp, ease, back, lerp, seg, font, rrect, figure, walk_pose, climb_pose, mix_pose, POSES, rich, text
from firetex import Fire

GOLD2 = (1.0, 0.74, 0.28); COOL = (0.82, 0.86, 0.94); FIRE = (1.0, 0.45, 0.12)
FIRES = {11: Fire(150, 170, 1), 5: Fire(130, 120, 2)}
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3

S = D = None; T = 30.0; N, TW = 10, 6; BREAK = CRACK = 0.0; EP = {}; SHOW = None
def setup(show):
    global S, D, T, N, TW, BREAK, CRACK, EP, SHOW
    SHOW = show; S, D, T, N, TW, EP = show.S, show.D, show.T, show.N, show.TW, show.ep
    BREAK = S[3] + D[3] * 0.72; CRACK = S[3] - 0.25
def year(t):
    keys = [(S[1], 0.0), (S[2], TW * 0.45), (S[3] - 0.1, TW - 1.0), (BREAK, float(TW)), (S[5], float(N))]
    if t <= keys[0][0]: return 0.0
    for (a, ya), (b, yb) in zip(keys, keys[1:]):
        if t <= b: return ya + (yb - ya) * (t - a) / max(1e-6, b - a)
    return float(N)
def up(s, n): return str(s or '').upper()[:n]

# ------------------------------------------------------------------ geometry
def poly_len(p): return [0] + list(np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:])]))
def at(p, L, d):
    d = clamp(d, 0, L[-1])
    for i in range(len(p) - 1):
        if d <= L[i + 1]:
            u = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); a, b = p[i], p[i + 1]
            return lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.atan2(b[1] - a[1], b[0] - a[0])
    return p[-1][0], p[-1][1], 0
def y_on(p, x):
    for a, b in zip(p, p[1:]):
        if a[0] <= x <= b[0]: return lerp(a[1], b[1], (x - a[0]) / max(1e-6, b[0] - a[0]))
    return p[-1][1]
def curve(pts, n=14):
    out = []; P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n; u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
    out.append(pts[-1]); return out

TOPY = 760; PX0, PX1 = 540, 940; PBOT = TOPY + 200
TOP_BROKEN = curve([(-40, TOPY), (PX0 - 20, TOPY), (PX0 + 20, TOPY + 30), (PX0 + 90, PBOT - 15), (740, PBOT), (PX1 - 90, PBOT - 15), (PX1 - 20, TOPY + 30), (PX1 + 20, TOPY), (1120, TOPY)])
BOT0 = 1480
BOTPATH = curve([(-40, BOT0), (140, BOT0), (180, BOT0 + 25), (245, BOT0 + 105), (320, BOT0 + 115), (395, BOT0 + 105), (450, BOT0 + 25), (490, BOT0), (620, BOT0 - 35),
                 (760, BOT0 - 100), (880, BOT0 - 150), (960, BOT0 - 165), (1120, BOT0 - 165)])
BL = poly_len(BOTPATH)
D_END = next(d for d in range(0, int(BL[-1])) if at(BOTPATH, BL, d)[0] >= 905)
D_PIT = next(d for d in range(0, int(BL[-1])) if at(BOTPATH, BL, d)[0] >= 500)

def ground(c, pts, bottom, col_line, a_line=1.0, lw=4.5, fill_top=(0.075, 0.075, 0.09), draw=1.0, rim=None):
    c.save(); c.push_group()
    c.new_path(); c.move_to(pts[0][0], bottom)
    for p in pts: c.line_to(*p)
    c.line_to(pts[-1][0], bottom); c.close_path()
    ys = min(p[1] for p in pts)
    g = cairo.LinearGradient(0, ys, 0, bottom); g.add_color_stop_rgb(0, *fill_top); g.add_color_stop_rgb(1, 0.01, 0.01, 0.015)
    c.set_source(g); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(ease(draw)); c.restore()
    if draw < 1:
        xm = lerp(pts[0][0], pts[-1][0], ease(draw)); pts = [p for p in pts if p[0] <= xm] + [(xm, y_on(pts, xm))]
        if len(pts) < 2: return
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*col_line, a_line); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    if rim:   # fire light on the ground line
        rx, ry, rr_, rk = rim
        g = cairo.RadialGradient(rx, ry, 0, rx, ry, rr_); g.add_color_stop_rgba(0, 1, 0.5, 0.15, 0.95 * rk); g.add_color_stop_rgba(1, 1, 0.45, 0.1, 0)
        c.set_source(g); c.set_line_width(lw + 1.5); c.stroke()
    c.new_path()

# ------------------------------------------------------------------ fire
def flame(c, x, yb, h, w, t, j):
    sway = math.sin(t * 7 + j * 2.1) * w * 0.35 + math.sin(t * 13 + j) * w * 0.12
    tipx = x + sway
    for scale, col in ((1.0, (0.85, 0.15, 0.05, 0.85)), (0.72, (1.0, 0.45, 0.08, 0.95)), (0.45, (1.0, 0.8, 0.3, 1.0)), (0.22, (1, 0.97, 0.8, 1))):
        hh = h * scale; ww = w * (0.35 + 0.65 * scale)
        c.new_path(); c.move_to(x - ww, yb)
        c.curve_to(x - ww * 1.1, yb - hh * 0.45, lerp(x, tipx, 0.6) - ww * 0.4, yb - hh * 0.75, lerp(x, tipx, scale), yb - hh)
        c.curve_to(lerp(x, tipx, 0.6) + ww * 0.4, yb - hh * 0.75, x + ww * 1.1, yb - hh * 0.45, x + ww, yb); c.close_path()
        c.set_source_rgba(*col); c.fill()

def flick(t, seed): return 0.85 + 0.1 * math.sin(t * 11 + seed) + 0.05 * math.sin(t * 23 + seed * 2)

def fire(c, x0, x1, yb, t, k, seed, walls=None):
    if k <= 0.01: return
    cx = (x0 + x1) / 2; wd = (x1 - x0) / 2; fl = flick(t, seed)
    g = cairo.RadialGradient(cx, yb - 20, 0, cx, yb - 20, wd * 1.9)
    g.add_color_stop_rgba(0, 1, 0.42, 0.1, 0.5 * k * fl); g.add_color_stop_rgba(0.4, 0.85, 0.18, 0.04, 0.2 * k * fl); g.add_color_stop_rgba(1, 0.5, 0.05, 0, 0)
    c.set_source(g); c.arc(cx, yb - 20, wd * 1.9, 0, 2 * math.pi); c.fill()
    # coal bed
    c.save(); c.translate(cx, yb); c.scale(1, 0.22)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, wd * 0.95); g.add_color_stop_rgba(0, 1, 0.45, 0.1, 0.7 * min(1, k * 1.5)); g.add_color_stop_rgba(0.7, 0.6, 0.1, 0.02, 0.6 * min(1, k * 1.5)); g.add_color_stop_rgba(1, 0.3, 0.03, 0, 0)
    c.set_source(g); c.arc(0, 0, wd * 0.95, 0, 2 * math.pi); c.fill(); c.restore()
    rr = random.Random(seed * 7)
    for i in range(int(10 + 14 * k)):
        x = cx + rr.uniform(-0.8, 0.8) * wd; y = yb + rr.uniform(-6, 4); r = rr.uniform(4, 9)
        b = 0.6 + 0.4 * math.sin(t * rr.uniform(2, 5) + i)
        c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(0.9, 0.25 + 0.3 * b, 0.05, 0.75 * min(1, k * 2)); c.fill()
    FIRES[seed].draw(c, cx - wd * 1.05, cx + wd * 1.05, yb + 6, (150 + 260 * k) * (wd / 130), t + seed, max(0.75, k), 0.55 + 0.25 * k)
    # sparks: short hot streaks
    m = int(36 * k); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(m):
        x = rr.uniform(x0 + wd * 0.25, x1 - wd * 0.25); sp = rr.uniform(140, 360); ph = rr.random(); life = rr.uniform(1.0, 2.2); drift = rr.uniform(-70, 70); wob = rr.uniform(1.5, 4)
        u = ((t / life) + ph) % 1; uu = u - 0.03
        def pos(q): return x + drift * q + math.sin(q * wob * 6 + i) * 14 * q, yb - 40 - q * sp * (0.5 + k)
        (xa, ya), (xb, yb_) = pos(u), pos(max(0, uu))
        a = (1 - u) ** 1.6 * (0.6 + 0.4 * math.sin(t * 20 + i))
        c.new_path(); c.move_to(xa, ya); c.line_to(xb, yb_)
        c.set_source_rgba(1, lerp(0.85, 0.35, u), lerp(0.5, 0.08, u), a); c.set_line_width(lerp(2.6, 1.0, u)); c.stroke()

def heart(c, x, y, r, col, a):
    c.new_path(); c.move_to(x, y + r * 0.9)
    c.curve_to(x - r * 1.5, y - r * 0.1, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
    c.curve_to(x + r * 0.7, y - r * 1.3, x + r * 1.5, y - r * 0.1, x, y + r * 0.9); c.set_source_rgba(*col, a); c.fill()

DUST = [(random.Random(i).uniform(0, W), random.Random(i + 50).uniform(400, 1780), random.Random(i + 99).uniform(0.6, 2.2), random.Random(i + 7).uniform(0, 6.28)) for i in range(70)]
def dust(c, t):
    for x, y, r, ph in DUST:
        xx = (x + t * 9 * r) % W; yy = y + math.sin(t * 0.5 + ph) * 20
        c.new_path(); c.arc(xx, yy, r, 0, 2 * math.pi); c.set_source_rgba(1, 0.95, 0.85, 0.12 + 0.1 * math.sin(t * 1.7 + ph)); c.fill()

HILLS = [[(x, 560 + 70 * math.sin(x / 170 + k * 2) + 40 * math.sin(x / 63 + k)) for x in range(-40, 1130, 30)] for k in range(2)]
def hills(c, base_dy, a):
    for k, pts in enumerate(HILLS):
        c.new_path(); c.move_to(-40, 1100)
        for x, y in pts: c.line_to(x, y + base_dy + k * 70)
        c.line_to(1130, 1100); c.close_path(); c.set_source_rgba(0.028 + 0.012 * k, 0.03 + 0.012 * k, 0.04 + 0.012 * k, a); c.fill()

def smoke(c, x, yb, t, k, seed):
    if k <= 0: return
    rr = random.Random(seed)
    for i in range(14):
        ph = rr.random(); life = rr.uniform(2.5, 4); u = ((t / life) + ph) % 1
        xx = x + rr.uniform(-120, 120) + math.sin(t + i) * 30 * u; y = yb - 60 - u * 320; r = 30 + 70 * u
        c.new_path(); c.arc(xx, y, r, 0, 2 * math.pi); c.set_source_rgba(0.35, 0.33, 0.33, 0.07 * (1 - u) * k); c.fill()

# ------------------------------------------------------------------ figures
def fig(c, x, y, s, pose, col, face=1, mood=None, rot=0.0, alpha=1.0, glow=0.0):
    c.save()
    if rot: c.translate(x, y - 90 * s); c.rotate(rot); c.translate(-x, -(y - 90 * s))
    figure(c, x, y, s, pose, face=face, mood=mood, col=col, alpha=alpha, glow=glow)
    c.restore()

def comfort_state(t):
    if t < S[1]: return dict(x=150, y=TOPY, pose='stand', mood=0.5, rot=0)
    if t < BREAK:
        u = (t - S[1]) / (BREAK - S[1]); x = lerp(150, 640, u)
        if t > CRACK:   # stops, looks down at the cracks
            x = lerp(150, 640, (CRACK - S[1]) / (BREAK - S[1])); return dict(x=x, y=TOPY, pose=mix_pose('stand', 'think', seg(t, CRACK, CRACK + 0.3)), mood=-0.3, rot=0)
        return dict(x=x, y=TOPY, pose=walk_pose((t - S[1]) * 0.9, 20), mood=1.0, rot=0)
    x0 = lerp(150, 640, (CRACK - S[1]) / (BREAK - S[1]))
    u = seg(t, BREAK, BREAK + 0.85)
    if u < 1:
        x = lerp(x0, 745, eout(u)); y = TOPY - 70 * math.sin(min(1, u * 1.6) * math.pi * 0.5) * (1 - u) + (PBOT - TOPY) * ein(u)
        return dict(x=x, y=y, pose=mix_pose('cheer', 'stand', u * 0.5), mood=-1.0, rot=0.9 * math.sin(u * math.pi) * 0.7)
    sit = seg(t, BREAK + 0.85, BREAK + 1.4)
    return dict(x=745, y=PBOT, pose=mix_pose('stand', 'slump', ease(sit)) if sit < 1 else 'slump', mood=-1.0, rot=0)

def disc_state(t):
    if t < S[1]: return dict(x=at(BOTPATH, BL, 60)[0], y=at(BOTPATH, BL, 60)[1], pose='stand', mood=0.2, d=60)
    a = seg(t, S[1] + 0.2, S[3] - 0.2); b = seg(t, S[3] - 0.2, S[5] - 0.5)
    d = lerp(60, D_PIT, ease(a) * 0.15 + a * 0.85) + (D_END - D_PIT) * ease(b)
    x, y, ang = at(BOTPATH, BL, d)
    if t > S[5] - 0.5:
        return dict(x=x, y=y, pose=mix_pose('stand', 'cheer', ease(seg(t, S[5] - 0.2, S[5] + 0.3))), mood=1.0, d=d)
    inpit = 175 < x < 470
    sp = 0.65 if inpit else 1.2
    pose = climb_pose(t * sp) if ang < -0.2 else walk_pose(t * sp, 20)
    if inpit: pose = dict(pose); pose['lean'] = 16
    return dict(x=x, y=y, pose=pose, mood=(-0.5 if inpit else 0.7), d=d)

# ------------------------------------------------------------------ post fx
rng = np.random.default_rng(1)
GRAIN = []
for _ in range(6):
    g = (rng.normal(128, 40, (H // 2, W // 2))).clip(0, 255).astype(np.uint8)
    arr = np.zeros((H // 2, W // 2, 4), np.uint8); arr[..., 0] = arr[..., 1] = arr[..., 2] = g; arr[..., 3] = 255
    GRAIN.append(cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, W // 2, H // 2)); GRAIN[-1]._keep = arr
SM1 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); SM2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 12, H // 12)

def bloom(surf, c, k1=0.55, k2=0.8):
    for sm, f in ((SM1, 4), (SM2, 12)):
        cs = cairo.Context(sm); cs.set_operator(cairo.OPERATOR_SOURCE); cs.scale(1 / f, 1 / f); cs.set_source_surface(surf); cs.get_source().set_filter(cairo.FILTER_GOOD); cs.paint()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for sm, f, k in ((SM1, 4, k1), (SM2, 12, k2)):
        c.save(); c.scale(f, f); c.set_source_surface(sm); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint_with_alpha(k); c.restore()
    c.restore()

def vignette(c):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7); c.set_source(g); c.paint()

def grain(c, t):
    c.save(); c.scale(2, 2); c.set_source_surface(GRAIN[int(t * 24) % 6]); c.set_operator(cairo.OPERATOR_OVERLAY); c.paint_with_alpha(0.07); c.restore()

# ------------------------------------------------------------------ UI
def otext(c, s, x, y, size, col, a=1.0, name='Anton', lw=0, sc=1.0, track=0):
    if a <= 0: return
    font(c, name, size, name == 'Inter')
    if track: w = sum(c.text_extents(ch)[4] + track for ch in s) - track
    else: w = c.text_extents(s)[4]
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if track:
        xx = -w / 2
        for ch in s: c.move_to(xx, 0); c.text_path(ch); xx += c.text_extents(ch)[4] + track
    else: c.move_to(-w / 2, 0); c.text_path(s)
    if lw: c.set_source_rgba(0, 0, 0, 0.75 * a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill(); c.restore()

def label(c, s, x, y, col, a, size=30):
    """small glowing caps label with a hairline"""
    if a <= 0: return
    otext(c, s, x, y, size, col, a, 'Inter', track=4)

def tag(c, n, s, x, y, col, a):
    if a <= 0: return
    c.save(); c.translate(x + 20 * (1 - a), 0)
    c.arc(x + 20, y - 10, 20, 0, 2 * math.pi); c.set_source_rgba(*col, a); c.fill()
    font(c, 'Anton', 26); w = c.text_extents(n)[4]; c.move_to(x + 20 - w / 2, y); c.set_source_rgba(0.05, 0.05, 0.06, a); c.show_text(n)
    font(c, 'Inter', 26, True); xx = x + 54
    for ch in s: c.move_to(xx, y); c.set_source_rgba(*col, a); c.show_text(ch); xx += c.text_extents(ch)[4] + 4
    c.restore()


def ticker(c, t):
    ya = ease(seg(t, S[1] - 0.3, S[1]))
    if ya <= 0: return
    y = year(t); yi = min(N, int(y + 1e-6)); unit = up(EP.get('unit', 'MONTH'), 6)
    otext(c, unit, W / 2 - 46, 338, 26, (0.6, 0.62, 0.68), ya, 'Inter', track=5)
    otext(c, str(max(1, yi)), W / 2 + 40, 345, 46, WHITE, ya)
    bw = min(50, 600 / N)
    for j in range(N):
        on = clamp(y - j)
        rrect(c, W / 2 - N * bw / 2 + j * bw + 6, 362, bw - 12, 6, 3); c.set_source_rgba(0.22, 0.22, 0.26, ya); c.fill()
        if on > 0: rrect(c, W / 2 - N * bw / 2 + j * bw + 6, 362, (bw - 12) * on, 6, 3); c.set_source_rgba(*GOLD2, ya); c.fill()

# ------------------------------------------------------------------ scene
DEBRIS = [(PX0 + 20 + j * 52 + random.Random(j).uniform(-8, 8), random.Random(j + 9).uniform(-2, 2), random.Random(j + 3).uniform(0.0, 0.18)) for j in range(7)]
CRACK_PTS = [(PX0 + 10, TOPY), (600, TOPY + 14), (640, TOPY + 4), (690, TOPY + 22), (740, TOPY + 8), (790, TOPY + 26), (845, TOPY + 6), (890, TOPY + 20), (PX1 - 10, TOPY)]

def top_scene(c, t):
    br = seg(t, BREAK, BREAK + 0.45)
    if br <= 0:
        ground(c, [(-40, TOPY), (1120, TOPY)], 1090, COOL, draw=seg(t, 0.05, 0.9))
        ck = seg(t, CRACK, BREAK)
        if ck > 0:   # cracks grow along the road
            n = max(2, int(len(CRACK_PTS) * ck + 1))
            c.new_path(); c.move_to(*CRACK_PTS[0])
            for p in CRACK_PTS[1:n]: c.line_to(*p)
            c.set_source_rgba(1, 0.45, 0.2, 0.9); c.set_line_width(3); c.stroke()
            for p in CRACK_PTS[1:n:2]:
                c.new_path(); c.arc(p[0], p[1], 3, 0, 2 * math.pi); c.set_source_rgba(1, 0.7, 0.3, 0.8); c.fill()
    else:
        k = ease(br)
        pts = [(x, lerp(TOPY, y, k)) for x, y in TOP_BROKEN]
        ground(c, pts, 1090, COOL, rim=(740, PBOT, 330, (ease(seg(t, BREAK + 0.6, S[5])) * 0.9 + 0.1) * flick(t, 11)))
    # falling chunks
    if t > BREAK:
        for j, (x0, spin, dl) in enumerate(DEBRIS):
            u = seg(t, BREAK + dl, BREAK + dl + 0.9)
            if 0 < u < 1:
                y = TOPY + 260 * u * u; ang = spin * u
                c.save(); c.translate(x0 + 26, y); c.rotate(ang)
                c.new_path(); c.move_to(-26, 0); c.line_to(26, 0); c.line_to(18, 26); c.line_to(-20, 22); c.close_path()
                c.set_source_rgba(0.09, 0.09, 0.11, 1 - u); c.fill_preserve(); c.set_source_rgba(*COOL, 1 - u); c.set_line_width(3); c.stroke(); c.restore()
    big = ease(seg(t, BREAK + 0.6, S[5])) * 0.75 + 0.25 * ease(seg(t, S[5], S[5] + 1.2))
    if t > BREAK + 0.6:
        smoke(c, 740, PBOT, t, big, 21)
        fire(c, PX0 + 70, PX1 - 70, PBOT + 2, t, big, 11)
    st = comfort_state(t)
    land = seg(t, BREAK + 0.85, BREAK + 1.3)
    if 0 < land < 1:   # landing burst
        for j in range(16):
            a_ = -math.pi * (j + 0.5) / 16; r = 160 * eout(land)
            c.new_path(); c.arc(745 + math.cos(a_) * r, PBOT + math.sin(a_) * r * 0.6, 4 * (1 - land), 0, 2 * math.pi); c.set_source_rgba(1, 0.75, 0.3, 1 - land); c.fill()
    fa = ease(seg(t, 0.5, 0.9))
    if BREAK < t < BREAK + 0.85:   # motion trail
        for k_, al in ((0.12, 0.25), (0.06, 0.45)):
            sp = comfort_state(t - k_); fig(c, sp['x'], sp['y'], 0.66, sp['pose'], COOL, face=1, mood=None, rot=sp['rot'], alpha=al)
    fig(c, st['x'], st['y'], 0.66, st['pose'], COOL, face=1 if t < BREAK + 1 else 0, mood=st['mood'], rot=st['rot'], alpha=fa)
    heat = ease(seg(t, BREAK + 0.9, S[5]))
    if heat > 0: fig(c, st['x'], st['y'], 0.66, st['pose'], (1, 0.5, 0.2), face=0, mood=st['mood'], alpha=0.35 * heat)
    if S[1] < t < CRACK:   # carefree: phone glow + little likes popping up
        c.new_path(); rrect(c, st['x'] + 29, st['y'] - 166, 14, 24, 3); c.set_source_rgba(0.45, 0.75, 1, 0.9); c.fill()
        for j in range(8):
            t0 = S[1] + 0.4 + j * (CRACK - S[1] - 0.6) / 8; u = seg(t, t0, t0 + 1.3)
            if 0 < u < 1:
                hx = st['x'] + 45 + 30 * math.sin(j * 2.3) * u; hy = st['y'] - 185 - 120 * eout(u)
                heart(c, hx, hy, 16 * (0.6 + 0.4 * back(min(1, u * 3))), (1, 0.4, 0.5), 1 - ein(u))
    if CRACK < t < BREAK:
        otext(c, '!', st['x'], st['y'] - 230, 54, (1, 0.6, 0.3), seg(t, CRACK + 0.1, CRACK + 0.3))
    a = seg(t, BREAK + 1.0, BREAK + 1.5)
    label(c, up(EP['a'].get('pit') or 'PAIN OF REGRET', 20), 740, PBOT + 85, (1, 0.55, 0.3), a, 30)
    tag(c, '1', up(EP['a']['label'], 14), 70, 470, COOL, ease(seg(t, S[1] - 0.3, S[1] + 0.2)))

def bot_scene(c, t):
    ground(c, BOTPATH, 1780, GOLD2, draw=seg(t, 0.15, 1.0), rim=(320, BOT0 + 110, 220, 0.8 * (1 - 0.6 * ease(seg(t, BREAK, S[5]))) * flick(t, 5)))
    shrink = 1 - 0.7 * ease(seg(t, BREAK, S[5]))
    pitx0, pitx1, pity = 205, 435, BOT0 + 113
    fire(c, pitx0, pitx1, pity, t + 3, 0.6 * shrink * ease(seg(t, 0.2, 0.8)), 5)
    st = disc_state(t)
    # glowing footprints
    for d in range(80, int(st['d']) - 30, 34):
        x, y, _ = at(BOTPATH, BL, d)
        if 175 < x < 470: continue
        c.new_path(); c.arc(x, y - 2, 3.2, 0, 2 * math.pi); c.set_source_rgba(*GOLD2, 0.55); c.fill()
    top = seg(t, S[5] - 0.4, S[5] + 0.5)
    if top > 0:   # sunrise on the summit
        cx, cy = 1030, BOT0 - 200
        c.save(); c.translate(cx, cy - 40)
        for j in range(12):
            a_ = t * 0.25 + j * math.pi / 6
            c.new_path(); c.move_to(0, 0); c.arc(0, 0, 420, a_ - 0.06, a_ + 0.06); c.close_path(); c.set_source_rgba(*GOLD2, 0.035 * top); c.fill()
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 300); g.add_color_stop_rgba(0, *GOLD2, 0.22 * top); g.add_color_stop_rgba(1, *GOLD2, 0)
        c.set_source(g); c.arc(0, 0, 300, 0, 2 * math.pi); c.fill(); c.restore()
    fig(c, st['x'], st['y'], 0.66, st['pose'], GOLD2, face=1, mood=st['mood'], glow=0.5, alpha=ease(seg(t, 0.6, 1.0)))
    if 175 < st['x'] < 470 and S[1] < t:   # sweat
        for j in range(2):
            ph = (t * 2.2 + j * 0.5) % 1
            c.new_path(); c.arc(st['x'] + 28 + j * 14, st['y'] - 185 + ph * 50, 4.5, 0, 2 * math.pi); c.set_source_rgba(0.6, 0.85, 1, 1 - ph); c.fill()
    label(c, up(EP['b'].get('pit') or 'PAIN OF DISCIPLINE', 22), 320, BOT0 + 180, (1, 0.6, 0.3), seg(t, S[2] + 0.4, S[2] + 0.8) * lerp(1, 0.55, ease(seg(t, BREAK, S[5]))), 28)
    tag(c, '2', up(EP['b']['label'], 14), 70, 1180, GOLD2, ease(seg(t, S[2] - 0.3, S[2] + 0.2)))

def frame(c, t):
    surf = c.get_target()
    c.set_source_rgb(0, 0, 0); c.paint()
    # camera: slow push, punch-in on the break
    z = 1 + 0.025 * t / T + 0.07 * ease(seg(t, BREAK - 0.1, BREAK + 0.25)) * (1 - ease(seg(t, BREAK + 1.2, BREAK + 2.2)))
    fy = lerp(960, 820, ease(seg(t, BREAK - 0.1, BREAK + 0.25)) * (1 - ease(seg(t, BREAK + 1.2, BREAK + 2.2))))
    sh = 18 * math.exp(-max(0, t - BREAK) * 5) * (t > BREAK) + 9 * math.exp(-max(0, t - BREAK - 0.85) * 7) * (t > BREAK + 0.85)
    sh += 2.5 * seg(t, CRACK, BREAK) * (t < BREAK)
    c.save(); c.translate(W / 2 + math.sin(t * 91) * sh, fy + math.cos(t * 73) * sh); c.scale(z, z); c.translate(-W / 2, -fy)
    c.save(); c.rectangle(0, 390, W, 700); c.clip(); hills(c, 0, ease(seg(t, 0, 1))); top_scene(c, t); c.restore()
    c.save(); c.rectangle(0, 1100, W, 680); c.clip(); c.translate(0, 0); hills(c, 690, ease(seg(t, 0, 1))); bot_scene(c, t); c.restore()
    dust(c, t)
    c.restore()
    # divider
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.18); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.rectangle(60, 1094, W - 120, 2); c.fill()
    for y0, y1 in ((390, 430), (1060, 1100), (1100, 1140), (1740, 1780)):   # soft edges
        g = cairo.LinearGradient(0, y0, 0, y1)
        dark_top = y0 in (390, 1100)
        g.add_color_stop_rgba(0, 0, 0, 0, 1 if dark_top else 0); g.add_color_stop_rgba(1, 0, 0, 0, 0 if dark_top else 1)
        c.set_source(g); c.rectangle(0, y0, W, y1 - y0); c.fill()
    fl = 0.35 * (1 - seg(t, BREAK, BREAK + 0.3)) * (t >= BREAK)
    if fl > 0: c.set_source_rgba(1, 0.55, 0.25, fl); c.paint()
    surf.flush(); bloom(surf, c)
    vignette(c)
    # reveal tags
    if t > S[5]:
        for (s_, x, y, col, d) in ((up(EP['a'].get('result') or 'STUCK', 16), 740, 610, (1, 0.4, 0.35), 0.1), (up(EP['b'].get('result') or 'AT THE TOP', 16), 700, 1165, GOLD2, 0.45)):
            k = seg(t, S[5] + d, S[5] + d + 0.35)
            if k > 0:
                c.save(); c.translate(x, y); s = max(1e-3, back(k)); c.scale(s, s)
                font(c, 'Inter', 26, True); w = c.text_extents(s_)[4]
                rrect(c, -w / 2 - 18, -26, w + 36, 44, 22); c.set_source_rgba(*col, 0.95); c.fill()
                c.move_to(-w / 2, 6); c.set_source_rgb(0.05, 0.05, 0.06); c.show_text(s_); c.restore()
    if t > S[6]:
        a = seg(t, S[6], S[6] + 0.3)
        for (s_, x, col, w_) in (('1', W / 2 - 70, COOL, 'one'), ('2', W / 2 + 70, GOLD2, 'two')):
            tw_ = S[6] + D[6] * (0.62 if w_ == 'one' else 0.85); k = seg(t, tw_ - 0.1, tw_ + 0.25)
            if k > 0:
                c.save(); c.translate(x, 1096); s = max(1e-3, back(k)); c.scale(s, s)
                c.arc(0, 0, 42, 0, 2 * math.pi); c.set_source_rgba(*col, 1); c.fill()
                otext(c, s_, 0, 17, 50, (0.05, 0.05, 0.06), 1); c.restore()
    ticker(c, t)

