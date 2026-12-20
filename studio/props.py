"""Prop-pattern templates for Ten Year Club: one object per video (candle, bridge, tree, iceberg, house, boat, balloon,
battery, hourglass, rocket), each with its own story, drawn in one of several layouts / worlds / figure looks.
#1 (ep['a'], loses) looks better before the twist; #2 (ep['b'], wins) pays early and wins after it.
A pattern = prop + layout + world; run.py never uses the same pattern twice."""
import math, random
import numpy as np
import cairocffi as cairo
from kit import W, H, FPS, WHITE, GOLD, RED, clamp, ease, back, lerp, seg, font, rrect, figure, walk_pose, climb_pose, mix_pose, POSES
from valley import otext, bloom, grain, flick, smoke, fire, heart

PROPS = ('candle', 'bridge', 'tree', 'iceberg', 'house', 'boat', 'balloon', 'battery', 'hourglass', 'rocket')
LAYOUTS = ('stack', 'side')
WORLDS = ('night', 'dusk', 'neon', 'room', 'dawn')
LOOKS = ('glow', 'solid', 'outline')

def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def up(s, n): return str(s or '').upper()[:n]

S = D = None; T = 30.0; N, TW = 10, 6; BREAK = 0.0; EP = {}; LK = {}
def setup(show):
    global S, D, T, N, TW, BREAK, EP, LK
    S, D, T, N, TW, EP = show.S, show.D, show.T, show.N, show.TW, show.ep
    BREAK = S[3] + D[3] * 0.6
    LK = dict(EP.get('look') or {})
    EP.setdefault('unit', 'MONTH'); LK.setdefault('layout', 'stack'); LK.setdefault('world', 'night'); LK.setdefault('fig', 'glow')
def year(t):
    keys = [(S[1], 0.0), (S[2], TW * 0.45), (S[3] - 0.1, TW - 1.0), (BREAK, float(TW)), (S[5], float(N))]
    if t <= keys[0][0]: return 0.0
    for (a, ya), (b, yb) in zip(keys, keys[1:]):
        if t <= b: return ya + (yb - ya) * (t - a) / max(1e-6, b - a)
    return float(N)
def tall(): return 1.0 if LK.get('layout') == 'side' else 0.3
def pre(t): return clamp(year(t) / max(1, TW))                       # 0..1 before the twist
def post(t): return clamp((year(t) - TW) / max(1, N - TW))           # 0..1 after the twist
def brk(t, d=0.6): return seg(t, BREAK, BREAK + d)                   # the break moment

# ------------------------------------------------------------------ worlds (palettes + backgrounds)
WCOL = {
    'night': dict(top=(0.02, 0.03, 0.06), bot=(0.06, 0.07, 0.11), line=(0.82, 0.86, 0.94), acc=(1.0, 0.74, 0.28), bad=(1.0, 0.42, 0.35), ground=(0.07, 0.075, 0.09)),
    'dusk':  dict(top=(0.16, 0.08, 0.22), bot=(0.95, 0.5, 0.3), line=(0.12, 0.06, 0.1), acc=(1.0, 0.86, 0.4), bad=(0.95, 0.25, 0.3), ground=(0.1, 0.05, 0.08)),
    'neon':  dict(top=(0.01, 0.0, 0.04), bot=(0.06, 0.01, 0.1), line=(0.3, 0.95, 1.0), acc=(0.35, 1.0, 0.55), bad=(1.0, 0.25, 0.6), ground=(0.03, 0.01, 0.06)),
    'room':  dict(top=(0.05, 0.05, 0.06), bot=(0.08, 0.08, 0.09), line=(0.92, 0.92, 0.9), acc=(0.93, 0.7, 0.29), bad=(0.9, 0.29, 0.3), ground=(0.1, 0.1, 0.11)),
    'dawn':  dict(top=(0.1, 0.2, 0.35), bot=(0.75, 0.82, 0.88), line=(0.1, 0.12, 0.16), acc=(1.0, 0.62, 0.15), bad=(0.85, 0.2, 0.2), ground=(0.18, 0.24, 0.2)),
}
def W_(): return WCOL[LK['world']]
STARS = [(random.Random(i).random(), random.Random(i + 77).random(), random.Random(i + 5).uniform(0.6, 2.0)) for i in range(90)]

def world_bg(c, cell, t):
    x0, y0, x1, y1 = cell; P = W_(); wd = LK['world']
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *P['top']); g.add_color_stop_rgb(1, *P['bot'])
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
    if wd in ('night', 'neon'):
        for sx, sy, r in STARS:
            c.new_path(); c.arc(x0 + sx * (x1 - x0), y0 + sy * (y1 - y0) * 0.7, r, 0, 2 * math.pi)
            c.set_source_rgba(1, 1, 1, 0.25 + 0.25 * math.sin(t * 1.3 + sx * 40)); c.fill()
    if wd == 'dusk':
        cx, cy = x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.55
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, 260); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.9); g.add_color_stop_rgba(0.3, 1, 0.7, 0.4, 0.4); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
        c.set_source(g); c.arc(cx, cy, 260, 0, 2 * math.pi); c.fill()
        c.new_path(); c.arc(cx, cy, 70, 0, 2 * math.pi); c.set_source_rgba(1, 0.92, 0.7, 0.95); c.fill()
    if wd == 'dawn':
        cx, cy = x0 + (x1 - x0) * 0.25, y0 + (y1 - y0) * 0.2
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, 300); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.8); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        c.set_source(g); c.arc(cx, cy, 300, 0, 2 * math.pi); c.fill()
        for k in range(3):
            cx2 = x0 + ((t * 12 + k * 380) % (x1 - x0 + 300)) - 150; cy2 = y0 + 90 + k * 60
            for dx, r in ((0, 34), (30, 26), (-30, 24)):
                c.new_path(); c.arc(cx2 + dx, cy2, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    if wd == 'room':
        cx = (x0 + x1) / 2
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, 1, 0.93, 0.78, 0.18); g.add_color_stop_rgba(1, 1, 0.93, 0.78, 0.04)
        c.move_to(cx - 20, y0); c.line_to(cx + 20, y0); c.line_to(cx + 330, y1); c.line_to(cx - 330, y1); c.close_path(); c.set_source(g); c.fill()

def ground_line(c, cell, gy, t, over=0.0):
    """floor / horizon for a cell; 'neon' gets a perspective grid"""
    x0, y0, x1, y1 = cell; P = W_()
    c.rectangle(x0, gy, x1 - x0, y1 - gy); c.set_source_rgb(*P['ground']); c.fill()
    if LK['world'] == 'neon':
        cx = (x0 + x1) / 2
        for k in range(-12, 13):
            c.move_to(cx + k * 40, gy); c.line_to(cx + k * 220, y1)
        for k in range(1, 9):
            yy = gy + (y1 - gy) * (k / 9) ** 1.8; c.move_to(x0, yy); c.line_to(x1, yy)
        c.set_source_rgba(*P['line'], 0.18); c.set_line_width(1.5); c.stroke()
    if LK['world'] == 'dusk':
        c.new_path(); c.move_to(x0, gy)
        for k in range(0, int(x1 - x0) + 41, 40): c.line_to(x0 + k, gy - 30 - 22 * math.sin(k / 90.0))
        c.line_to(x1, gy); c.close_path(); c.set_source_rgb(*P['ground']); c.fill()
    c.move_to(x0, gy); c.line_to(x1, gy); c.set_source_rgba(*P['line'], 0.55 if LK['world'] != 'dusk' else 0.0); c.set_line_width(3); c.stroke()

# ------------------------------------------------------------------ figures, labels
def side_col(side):
    P = W_(); return P['bad'] if side == 'a' else P['acc']

TAU = 2 * math.pi
def act(kind, t, sp=1.0):
    """activity poses: what the figure is DOING (kit.figure pose dicts; arm 0 is the working arm)"""
    ph = t * sp
    if kind == 'hammer':
        u = (math.sin(ph * TAU * 1.4) + 1) / 2; u = u ** 3
        return dict(lean=14, ua=(lerp(165, 65, u), 35), la=(lerp(175, 110, u), 85), th=(8, -8), sh=(0, 0))
    if kind == 'kneel_hammer':
        u = ((math.sin(ph * TAU * 1.4) + 1) / 2) ** 3
        return dict(lean=30, ua=(lerp(150, 60, u), 40), la=(lerp(170, 100, u), 90), th=(85, 30), sh=(-90, 0), sit=False)
    if kind == 'dig':
        u = (math.sin(ph * TAU * 0.9) + 1) / 2
        return dict(lean=lerp(10, 38, u), ua=(lerp(110, 40, u), lerp(80, 25, u)), la=(lerp(130, 60, u), lerp(110, 50, u)), th=(14, -10), sh=(0, 0))
    if kind == 'crank':
        a = ph * TAU * 1.2
        return dict(lean=8, ua=(70 + 30 * math.sin(a), 30), la=(100 + 55 * math.cos(a), 70), th=(6, -6), sh=(0, 0))
    if kind == 'pump':
        u = (math.sin(ph * TAU * 1.3) + 1) / 2
        return dict(lean=lerp(4, 26, u), ua=(lerp(120, 55, u), lerp(110, 50, u)), la=(lerp(150, 95, u), lerp(140, 90, u)), th=(10, -6), sh=(0, 0))
    if kind == 'water':
        return dict(lean=10, ua=(72, -20), la=(115 + 8 * math.sin(ph * 3), -10), th=(6, -6), sh=(0, 0))
    if kind == 'carry':
        return dict(walk_pose(ph * 0.9, 18), ua=(40, 40), la=(110, 110))
    if kind == 'throw':
        u = ((math.sin(ph * TAU * 0.8) + 1) / 2) ** 2
        return dict(lean=6, ua=(lerp(30, 150, u), -25), la=(lerp(60, 160, u), -15), th=(6, -6), sh=(0, 0))
    if kind == 'dance':
        a = math.sin(ph * TAU * 1.6)
        return dict(lean=8 * a, ua=(150 + 25 * a, -150 + 25 * a), la=(170 + 20 * a, -170 + 20 * a), th=(10 + 14 * a, -10 + 14 * a), sh=(-6, -6))
    if kind == 'selfie':
        return dict(lean=-4, ua=(150, -30), la=(165, 20 + 25 * math.sin(ph * 4)), th=(6, -6), sh=(0, 0))
    if kind == 'phone_sit':
        return dict(lean=18, ua=(35, 30), la=(150, 145), th=(80, 70), sh=(-5, -10), sit=True)
    if kind == 'reach':
        u = (math.sin(ph * TAU * 0.7) + 1) / 2
        return dict(lean=-6, ua=(lerp(140, 170, u), -20), la=(lerp(160, 178, u), -10), th=(6, -6), sh=(0, 0))
    if kind == 'run':
        p = walk_pose(ph * 1.7, 40); p['lean'] = 16; return p
    if kind == 'walk': return walk_pose(ph * 1.1, 24)
    return kind

def bob_of(kind, t, s):
    if kind == 'dance': return -abs(math.sin(t * TAU * 1.6)) * 14 * s
    if kind == 'run': return -abs(math.sin(t * TAU * 1.7)) * 10 * s
    return 0.0

def tool(c, kind, hand, ang, s, t, col=(0.85, 0.85, 0.88)):
    """draw what the working hand holds; ang = forearm angle (kit convention: 0 = down, sin->x, cos->y)"""
    if not kind: return
    hx, hy = hand; dx, dy = math.sin(math.radians(ang)), math.cos(math.radians(ang))
    nx, ny = -dy, dx
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind in ('hammer', 'shovel'):
        L = (46 if kind == 'hammer' else 90) * s; ex, ey = hx + dx * L, hy + dy * L
        c.move_to(hx - dx * 8 * s, hy - dy * 8 * s); c.line_to(ex, ey); c.set_source_rgb(0.55, 0.38, 0.22); c.set_line_width(7 * s); c.stroke()
        if kind == 'hammer':
            c.move_to(ex - nx * 16 * s, ey - ny * 16 * s); c.line_to(ex + nx * 16 * s, ey + ny * 16 * s); c.set_source_rgb(*col); c.set_line_width(13 * s); c.stroke()
        else:
            c.new_path(); c.arc(ex + dx * 10 * s, ey + dy * 10 * s, 15 * s, 0, TAU); c.set_source_rgb(*col); c.fill()
    elif kind == 'phone':
        c.save(); c.translate(hx, hy); c.rotate(-math.radians(ang) + math.pi)
        rrect(c, -9 * s, -16 * s, 18 * s, 32 * s, 4 * s); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
        rrect(c, -7 * s, -13 * s, 14 * s, 26 * s, 3 * s); c.set_source_rgba(0.45, 0.78, 1, 0.95); c.fill(); c.restore()
        g = cairo.RadialGradient(hx, hy, 0, hx, hy, 60 * s); g.add_color_stop_rgba(0, 0.45, 0.78, 1, 0.35); g.add_color_stop_rgba(1, 0.45, 0.78, 1, 0)
        c.set_source(g); c.arc(hx, hy, 60 * s, 0, TAU); c.fill()
    elif kind == 'can':
        c.save(); c.translate(hx, hy); c.rotate(0.5)
        rrect(c, -18 * s, -14 * s, 36 * s, 30 * s, 6 * s); c.set_source_rgb(0.3, 0.65, 0.85); c.fill()
        c.move_to(16 * s, -6 * s); c.line_to(46 * s, -22 * s); c.set_source_rgb(0.3, 0.65, 0.85); c.set_line_width(6 * s); c.stroke(); c.restore()
        for j in range(5):
            u = (t * 2.2 + j / 5) % 1; x0 = hx + 52 * s + 10 * s * u; y0 = hy - 10 * s + 90 * s * u
            c.new_path(); c.arc(x0, y0, 3.5 * s, 0, TAU); c.set_source_rgba(0.5, 0.8, 1, 1 - u); c.fill()
    elif kind == 'lighter':
        c.new_path(); c.move_to(hx - 4 * s, hy); c.curve_to(hx - 6 * s, hy - 14 * s, hx, hy - 22 * s, hx, hy - 26 * s); c.curve_to(hx, hy - 22 * s, hx + 6 * s, hy - 14 * s, hx + 4 * s, hy)
        c.set_source_rgba(1, 0.75, 0.3, 0.9 * flick(t, 9)); c.fill()
    elif kind == 'plank':
        c.move_to(hx - nx * 40 * s, hy - ny * 40 * s); c.line_to(hx + nx * 40 * s, hy + ny * 40 * s); c.set_source_rgb(0.62, 0.42, 0.24); c.set_line_width(12 * s); c.stroke()
    elif kind == 'bag':
        rrect(c, hx - 12 * s, hy - 6 * s, 24 * s, 30 * s, 5 * s); c.set_source_rgb(0.7, 0.6, 0.4); c.fill()
    elif kind == 'flowers':
        c.move_to(hx, hy); c.line_to(hx + dx * 30 * s, hy + dy * 30 * s); c.set_source_rgb(0.3, 0.6, 0.3); c.set_line_width(4 * s); c.stroke()
        for j in range(5):
            a_ = j * 1.26; c.new_path(); c.arc(hx + dx * 34 * s + math.cos(a_) * 9 * s, hy + dy * 34 * s + math.sin(a_) * 9 * s, 7 * s, 0, TAU); c.set_source_rgb(1, 0.45, 0.6); c.fill()

def person(c, x, y, s, pose, side, face=1, mood=None, rot=0.0, alpha=1.0, glow=0.0, t=0.0, hold=None):
    """pose may be an activity name (see act); hold = tool in the working hand"""
    look = LK['fig']; col = side_col(side)
    if LK['world'] in ('dusk', 'dawn') and look != 'glow': body = (0.08, 0.06, 0.08) if LK['world'] == 'dusk' else (0.12, 0.13, 0.16)
    else: body = WHITE if look == 'solid' else col
    bob = 0.0
    if isinstance(pose, str) and pose not in POSES:
        bob = bob_of(pose, t, s); pose = act(pose, t)
    c.save()
    if rot: c.translate(x, y - 90 * s); c.rotate(rot); c.translate(-x, -(y - 90 * s))
    if look == 'glow':
        figure(c, x, y, s * 1.04, pose, face=face, mood=None, col=col, alpha=0.25 * alpha, bob=bob)
    f = figure(c, x, y, s, pose, face=face, mood=mood, col=body, alpha=alpha, glow=glow, bob=bob)
    if hold and alpha > 0.5:
        P_ = POSES[pose] if isinstance(pose, str) else pose
        tool(c, hold, f['hand'], P_['la'][0] * (1 if face >= 0 else -1), s * 1.6, t)
    if look == 'outline':
        c.new_path(); c.arc(x + 0, y - 330 * s, 6 * s, 0, 2 * math.pi); c.set_source_rgba(*col, alpha); c.fill()
    c.restore()
    return f

def chip(c, n, s, x, y, col, a, size=26):
    if a <= 0: return
    font(c, 'Inter', size, True); w = sum(c.text_extents(ch)[4] + 3 for ch in s)
    c.save(); c.translate(x, y)
    rrect(c, -w / 2 - 46, -size - 4, w + 70, size + 22, (size + 22) / 2); c.set_source_rgba(0, 0, 0, 0.45 * a); c.fill()
    c.arc(-w / 2 - 22, -size / 2 + 6, size * 0.62, 0, 2 * math.pi); c.set_source_rgba(*col, a); c.fill()
    font(c, 'Anton', size); nw = c.text_extents(n)[4]; c.move_to(-w / 2 - 22 - nw / 2, 3); c.set_source_rgba(0.05, 0.05, 0.06, a); c.show_text(n)
    font(c, 'Inter', size, True); xx = -w / 2 + 6
    for ch in s: c.move_to(xx, 0); c.set_source_rgba(*col, a); c.show_text(ch); xx += c.text_extents(ch)[4] + 3
    c.restore()

def pill(c, s, x, y, col, k, size=28):
    if k <= 0: return
    c.save(); c.translate(x, y); sc = max(1e-3, back(k)); c.scale(sc, sc)
    font(c, 'Inter', size, True); w = c.text_extents(s)[4]
    rrect(c, -w / 2 - 18, -size, w + 36, size * 1.65, size * 0.8); c.set_source_rgba(*col, 0.95); c.fill()
    c.move_to(-w / 2, size * 0.25); c.set_source_rgb(0.05, 0.05, 0.06); c.show_text(s); c.restore()

def note(c, s, x, y, col, a, size=24):
    if a > 0: otext(c, s, x, y, size, col, a, 'Inter', lw=6, track=3)

# ------------------------------------------------------------------ the 10 props. Each draws one side in local units:
# a box 480 wide x 640 tall, ground at GY=400 (below = water / soil / underground), x centre 240.
GY = 400

def p_candle(c, side, t):
    P = W_(); y = year(t)
    if side == 'a':   # tall bright candle that burns fast and dies at the break
        h = lerp(300, 40, clamp(y / TW)); out = brk(t, 0.4)
        x = 260; flame = (1 - out) * (1.4 if y < TW else 0)
    else:             # short, steady flame that never stops; more candles light up after the twist
        h = lerp(150, 110, y / N); x = 260; flame = 0.8
    c.rectangle(x - 34, GY - h, 68, h); c.set_source_rgb(0.95, 0.92, 0.82); c.fill()
    c.rectangle(x - 34, GY - h, 68, 10); c.set_source_rgb(1, 0.97, 0.9); c.fill()
    for k in range(int(3 * (1 - clamp(h / 300)) + 1)):
        c.new_path(); c.arc(x - 30 + k * 18, GY - h + 22 + k * 30, 7, 0, math.pi); c.set_source_rgb(0.97, 0.94, 0.85); c.fill()
    c.move_to(x, GY - h); c.line_to(x, GY - h - 14); c.set_source_rgb(0.15, 0.12, 0.1); c.set_line_width(3); c.stroke()
    def flame_at(fx, fy, k):
        if k <= 0: return
        g = cairo.RadialGradient(fx, fy - 20 * k, 0, fx, fy - 20 * k, 170 * k); g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.35); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        c.set_source(g); c.arc(fx, fy - 20 * k, 170 * k, 0, 2 * math.pi); c.fill()
        fl = flick(t, fx)
        for sc_, col in ((1.0, (1, 0.55, 0.1, 0.9)), (0.6, (1, 0.85, 0.4, 1)), (0.3, (1, 1, 0.9, 1))):
            hh = 46 * k * sc_ * fl; ww = 13 * k * sc_
            c.new_path(); c.move_to(fx - ww, fy); c.curve_to(fx - ww, fy - hh * 0.6, fx + math.sin(t * 6) * 3, fy - hh * 0.8, fx, fy - hh)
            c.curve_to(fx + ww, fy - hh * 0.6, fx + ww, fy, fx - ww, fy); c.set_source_rgba(*col); c.fill()
    flame_at(x, GY - h - 12, flame)
    if side == 'a' and out > 0:
        smoke(c, x, GY - h - 10, t, out * (1 - seg(t, BREAK + 2.5, BREAK + 4)), 4)
        note(c, up(EP['a'].get('thing') or 'BURNED OUT', 18), 240, GY - h - 90, P['bad'], seg(t, BREAK + 0.3, BREAK + 0.7))
    if side == 'b':
        k = post(t)
        for j in range(5):   # the light spreads: more candles join
            kk = seg(k, j * 0.15, j * 0.15 + 0.3)
            if kk <= 0: continue
            cx = [90, 400, 150, 345, 40][j]; hh = 80 + 20 * (j % 2)
            c.rectangle(cx - 16, GY - hh, 32, hh); c.set_source_rgb(0.95, 0.92, 0.82); c.fill(); flame_at(cx, GY - hh - 4, 0.55 * kk)
        note(c, up(EP['b'].get('thing') or 'STEADY LIGHT', 18), 240, GY + 70, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    if side == 'a':   # parties next to the big flame, then sits in the dark
        if t < BREAK: person(c, 150, GY, 0.62, 'dance' if t > S[1] else 'stand', 'a', 1, 1.0, t=t)
        else: person(c, 150, GY, 0.62, 'slump', 'a', 1, -1.0, t=t)
    else:             # guards the small flame with both hands, then walks around lighting new candles
        k = post(t)
        if k <= 0: person(c, 205, GY, 0.62, 'hold', 'b', 1, 0.3, t=t)
        elif t < S[5]:
            stops = [90, 400, 150, 345, 40]; j = min(4, int(k / 0.2)); u = (k - j * 0.2) / 0.2
            px = lerp(stops[j - 1] if j else 205, stops[j], ease(min(1, u * 1.6))); fc = 1 if stops[j] >= (stops[j - 1] if j else 205) else -1
            person(c, px - 30 * fc, GY, 0.62, 'walk' if u < 0.6 else 'hold', 'b', fc, 0.8, t=t, hold='lighter')
        else: person(c, 205, GY, 0.62, 'cheer', 'b', 1, 1.0, t=t)

def p_bridge(c, side, t):
    P = W_(); y = year(t); L0, L1 = 70, 410; NP = 12; pw = (L1 - L0) / NP
    g = cairo.LinearGradient(0, GY, 0, GY + 420); g.add_color_stop_rgb(0, *P['bot']); g.add_color_stop_rgb(1, 0, 0, 0)
    c.rectangle(L0, GY + 2, L1 - L0, 420); c.set_source(g); c.fill()
    for xs in ((-1500, L0), (L1, 2000)):   # cliffs
        c.rectangle(xs[0], GY, xs[1] - xs[0], 420); c.set_source_rgb(*P['ground']); c.fill()
        c.move_to(xs[0], GY); c.line_to(xs[1], GY); c.set_source_rgba(*P['line'], 0.6); c.set_line_width(3); c.stroke()
    c.move_to(L0, GY); c.curve_to(L0 + 60, GY + 40, L1 - 60, GY + 40, L1, GY); c.set_source_rgba(*P['line'], 0.5); c.set_line_width(2.5); c.stroke()
    if side == 'a':
        laid = [k for k in range(NP) if k % 3 != 1][:int(clamp(y / TW * 1.15) * NP)]
        px = L0 + pw * (len(laid) * 1.45) if y < TW else 0
        broke = brk(t, 1.0)
    else:
        laid = list(range(int(clamp(y / N) * NP + 0.001))); px = L0 + pw * len(laid); broke = 0
    for k in laid:
        x = L0 + k * pw; dy = 0
        if side == 'a' and broke > 0 and k >= len(laid) // 2: dy = 600 * ein(broke) * (1 + 0.2 * (k % 3));
        c.save(); c.translate(x + pw / 2, GY + 6 + dy); c.rotate(dy / 300 * (1 if k % 2 else -1))
        rrect(c, -pw / 2 + 3, -6, pw - 6, 14, 3); c.set_source_rgb(0.62, 0.42, 0.24); c.fill(); c.restore()
    if side == 'a':
        if t < BREAK:
            x = L0 - 30 + (px - L0 + 30) * 1.0 if y > 0.2 else L0 - 30
            hop = -abs(math.sin(t * 6)) * 26 if y > 0.2 else 0
            person(c, min(x, L1 - 40), GY + hop, 0.55, 'run' if y > 0.2 else 'stand', 'a', 1, 1.0, t=t)
        else:
            fx = L0 + pw * NP * 0.6; fy = GY + 700 * ein(seg(t, BREAK + 0.15, BREAK + 1.1))
            if fy < GY + 600: person(c, fx, fy, 0.55, 'cheer', 'a', 1, -1.0, rot=2.5 * seg(t, BREAK, BREAK + 1.1))
            note(c, up(EP['a'].get('thing') or 'SHORTCUTS', 18), 240, GY - 170, P['bad'], seg(t, BREAK + 0.4, BREAK + 0.8))
    else:
        x = max(L0 - 30, px - 10) if y < N - 0.01 else L1 - 10
        if y < N - 0.01 and t > S[1]:   # carries a plank, then hammers it down
            fr = (y * 2.0) % 1
            if fr < 0.45: person(c, x - 40 * (1 - fr / 0.45), GY, 0.55, 'carry', 'b', 1, 0.4, t=t, hold='plank')
            else: person(c, x, GY, 0.55, 'kneel_hammer', 'b', 1, 0.4, t=t, hold='hammer')
        else: person(c, x, GY, 0.55, 'cheer' if t > S[5] else 'stand', 'b', 1, 1.0 if y >= N - 0.01 else 0.5, t=t)
        if y >= N - 0.01:   # flag on the far side
            c.move_to(L1 + 30, GY); c.line_to(L1 + 30, GY - 150); c.set_source_rgba(*P['line'], 0.9); c.set_line_width(4); c.stroke()
            c.move_to(L1 + 30, GY - 150); c.line_to(L1 + 80, GY - 135); c.line_to(L1 + 30, GY - 120); c.close_path(); c.set_source_rgb(*P['acc']); c.fill()
        note(c, up(EP['b'].get('thing') or 'EVERY PLANK', 18), 240, GY + 90, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))

def branch(c, x, y, ang, ln, w, depth, col, k, rng):
    if depth == 0 or k <= 0: return
    ex, ey = x + math.cos(ang) * ln * k, y + math.sin(ang) * ln * k
    c.move_to(x, y); c.line_to(ex, ey); c.set_source_rgba(*col); c.set_line_width(max(1, w * k)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for d in (-0.45, 0.4):
        branch(c, ex, ey, ang + d + rng.uniform(-0.15, 0.15), ln * 0.72, w * 0.68, depth - 1, col, clamp(k * 1.3 - 0.3), rng)

def p_tree(c, side, t):
    P = W_(); y = year(t)
    soil = (0.16, 0.1, 0.06) if LK['world'] != 'neon' else (0.05, 0.02, 0.08)
    c.rectangle(-1500, GY, 3500, 420); c.set_source_rgb(*soil); c.fill()
    if side == 'a':   # a bought bouquet: full bloom on day one, no roots; wilts after the twist
        wilt = ease(seg(t, BREAK - 0.4, S[5]))
        stem = (0.3, 0.6, 0.3) if wilt < 0.5 else (0.45, 0.4, 0.25)
        for k in range(7):
            ang = -math.pi / 2 + (k - 3) * 0.22 + wilt * (k - 3) * 0.25; ln = 210 - abs(k - 3) * 15
            ex, ey = 260 + math.cos(ang) * ln, GY + math.sin(ang) * ln * (1 - 0.55 * wilt)
            c.move_to(260, GY); c.curve_to(260, GY - 80, ex, ey + 60, ex, ey); c.set_source_rgb(*stem); c.set_line_width(4); c.stroke()
            pc = (1.0, 0.35, 0.5) if k % 2 else (1.0, 0.75, 0.3)
            pc = tuple(lerp(a, b, wilt) for a, b in zip(pc, (0.4, 0.35, 0.3)))
            for j in range(6):
                a_ = j * math.pi / 3 + k
                c.new_path(); c.arc(ex + math.cos(a_) * 14, ey + math.sin(a_) * 14 + wilt * 30, 12 * (1 - 0.4 * wilt), 0, 2 * math.pi); c.set_source_rgb(*pc); c.fill()
        for j in range(int(14 * wilt)):   # petals fall
            rr = random.Random(j); u = (t * 0.4 + rr.random()) % 1
            c.new_path(); c.arc(170 + rr.uniform(0, 180), GY - 220 + 220 * u, 6, 0, 2 * math.pi); c.set_source_rgba(0.6, 0.4, 0.35, 1 - u); c.fill()
        c.rectangle(235, GY - 30, 50, 30); c.set_source_rgb(0.6, 0.6, 0.62); c.fill()
        note(c, up(EP['a'].get('thing') or 'NO ROOTS', 18), 260, GY + 80, P['bad'], seg(t, BREAK, BREAK + 0.5))
    else:            # seed -> roots underground first -> tree shoots up after the twist
        rk = clamp(y / TW); tk = post(t)
        branch(c, 260, GY, math.pi / 2, 90, 10, 6, (0.75, 0.55, 0.3, 0.9), rk, random.Random(3))
        if tk <= 0:
            c.move_to(260, GY); c.line_to(260, GY - 30 * rk); c.set_source_rgb(0.3, 0.7, 0.35); c.set_line_width(5); c.stroke()
        branch(c, 260, GY, -math.pi / 2, 130, 26, 6, (0.4, 0.28, 0.16, 1), tk, random.Random(5))
        if tk > 0.4:
            rr = random.Random(9); kk = seg(tk, 0.4, 1.0)
            for j in range(26):
                lx = 260 + rr.uniform(-170, 170); ly = GY - 260 + rr.uniform(-140, 90)
                c.new_path(); c.arc(lx, ly, 34 * kk, 0, 2 * math.pi); c.set_source_rgba(0.25, 0.62, 0.32, 0.85); c.fill()
            for j in range(9):
                fx = 260 + rr.uniform(-140, 140); fy = GY - 250 + rr.uniform(-110, 80)
                c.new_path(); c.arc(fx, fy, 11 * seg(tk, 0.7, 1.0), 0, 2 * math.pi); c.set_source_rgb(*P['acc']); c.fill()
        note(c, up(EP['b'].get('thing') or 'ROOTS', 18), 330 if LK.get('layout') == 'side' else 400, GY + 60, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    if side == 'a':   # selfies with the bouquet, then sits by the dead flowers
        if t < BREAK - 0.4: person(c, 110, GY, 0.55, 'selfie' if t > S[1] else 'stand', 'a', 1, 1.0, t=t, hold='phone' if t > S[1] else None)
        else: person(c, 110, GY, 0.55, 'slump', 'a', 1, -1.0, t=t)
    else:             # waters the seed every day, then picks the fruit
        if y < TW: person(c, 150, GY, 0.55, 'water' if t > S[2] - 0.5 else 'stand', 'b', 1, 0.3, t=t, hold='can' if t > S[2] - 0.5 else None)
        elif t < S[5]: person(c, 170, GY, 0.55, 'reach', 'b', 1, 0.8, t=t)
        else: person(c, 150, GY, 0.55, 'cheer', 'b', 1, 1.0, t=t)

def p_iceberg(c, side, t):
    P = W_(); y = year(t); WL = GY + 10
    c.rectangle(-1500, WL, 3500, 420); c.set_source_rgba(0.05, 0.25, 0.4, 0.85); c.fill()
    if side == 'a':
        top, base = 300, 70; tilt = 1.7 * ein(brk(t, 1.2)); sink = 160 * ein(brk(t, 1.6))
    else:
        top = lerp(70, 250, post(t)); base = lerp(80, 250, clamp(y / N)); tilt = 0; sink = 0
    c.save(); c.translate(250, WL + sink); c.rotate(tilt)
    c.new_path(); c.move_to(-140, 0); c.line_to(-80, -top * 0.6); c.line_to(-30, -top); c.line_to(20, -top * 0.75); c.line_to(70, -top * 0.9); c.line_to(140, 0); c.close_path()
    g = cairo.LinearGradient(0, -top, 0, 0); g.add_color_stop_rgb(0, 0.97, 0.99, 1); g.add_color_stop_rgb(1, 0.7, 0.85, 0.95)
    c.set_source(g); c.fill()
    c.new_path(); c.move_to(-140, 0); c.line_to(-110 + 0.2 * base, base * 0.7); c.line_to(-20, base); c.line_to(60, base * 0.8); c.line_to(140, 0); c.close_path()
    c.set_source_rgba(0.6, 0.85, 1, 0.35); c.fill()
    fx, fy = (-30, -top) if side == 'a' else (0, -top * 0.9)
    if side == 'a' and t < BREAK + 0.3:     # poses for photos on top of the shiny tip
        person(c, fx, fy, 0.5, 'selfie' if t > S[1] else 'stand', 'a', 1, 1.0, t=t, hold='phone' if t > S[1] else None)
    elif side == 'b':                         # chips ice and adds it to the hidden base, every month
        if t < S[5] and t > S[2] - 0.5: person(c, fx, fy, 0.5, 'dig', 'b', 1, 0.3, t=t, hold='shovel')
        else: person(c, fx, fy, 0.5, 'cheer' if t > S[5] else 'stand', 'b', 1, 1.0 if t > S[5] else 0.3, t=t)
    c.restore()
    for k in range(3):   # waves
        c.new_path()
        for x in range(-1200, 1700, 14): c.line_to(x, WL + 4 * math.sin(x / 30 + t * 2 + k) + k * 30)
        c.set_source_rgba(0.6, 0.85, 1, 0.35 - k * 0.1); c.set_line_width(2); c.stroke()
    if side == 'a' and t > BREAK + 0.3:
        u = seg(t, BREAK + 0.3, BREAK + 1.2)
        for j in range(12):
            a_ = -math.pi * (j + 0.5) / 12; r = 120 * eout(u)
            c.new_path(); c.arc(250 + math.cos(a_) * r, WL + math.sin(a_) * r * 0.8, 6 * (1 - u), 0, 2 * math.pi); c.set_source_rgba(0.8, 0.95, 1, 1 - u); c.fill()
        person(c, 300, WL + 40, 0.5, 'slump', 'a', 1, -1.0, alpha=0.8)
        note(c, up(EP['a'].get('thing') or 'NOTHING BELOW', 18), 250, WL + 150, P['bad'], seg(t, BREAK + 0.5, BREAK + 0.9))
    if side == 'b': note(c, up(EP['b'].get('thing') or 'HIDDEN WORK', 18), 250, WL + 160, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))

def p_house(c, side, t):
    P = W_(); y = year(t)
    soil = (0.13, 0.09, 0.06) if LK['world'] != 'neon' else (0.05, 0.02, 0.08)
    c.rectangle(-1500, GY, 3500, 420); c.set_source_rgb(*soil); c.fill()
    def house(x, base, floors, col, lit, lean=0.0, drop=0.0, fancy=False):
        c.save(); c.translate(x, base); c.rotate(lean)
        fh = 70
        for f in range(floors):
            yy = -fh * (f + 1) + drop * (f * 0.6)
            c.rectangle(-110, yy, 220, fh - 4); c.set_source_rgb(*col); c.fill()
            for wx in (-75, -15, 45):
                c.rectangle(wx, yy + 18, 32, 30); c.set_source_rgba(1, 0.85, 0.45, lit); c.fill()
        if floors:
            yy = -fh * floors
            c.move_to(-130, yy); c.line_to(0, yy - 70); c.line_to(130, yy); c.close_path(); c.set_source_rgb(*(P['bad'] if fancy else (0.45, 0.3, 0.25))); c.fill()
            if fancy:
                for k in range(8):
                    c.new_path(); c.arc(-100 + k * 28, yy + 4, 5, 0, 2 * math.pi); c.set_source_rgb(*(1, 0.4, 0.7) if k % 2 else (0.4, 0.9, 1)); c.fill()
        c.restore()
    if side == 'a':
        floors = min(4, 1 + int(clamp(y / TW) * 4)); b = brk(t, 1.2)
        if b <= 0:
            house(250, GY, floors, (0.85, 0.55, 0.7), 0.9, fancy=True)
            if t > BREAK - 0.8:   # cracks
                k = seg(t, BREAK - 0.8, BREAK)
                c.move_to(250, GY); c.line_to(235, GY - 60 * k); c.line_to(262, GY - 120 * k); c.line_to(240, GY - 200 * k); c.set_source_rgba(0.1, 0.05, 0.05, 1); c.set_line_width(4); c.stroke()
        else:
            rr = random.Random(4)
            for j in range(16):   # rubble
                x = 250 + rr.uniform(-130, 130); yy = GY - 280 * (1 - ein(b)) * rr.random() - 14; r = rr.uniform(-1, 1) * b * 2
                c.save(); c.translate(x, min(GY - 12, yy + 280 * ein(b) * rr.random())); c.rotate(r); c.rectangle(-22, -12, 44, 24); c.set_source_rgb(0.75, 0.48, 0.6); c.fill(); c.restore()
            smoke(c, 250, GY, t, 1 - seg(t, BREAK + 2, BREAK + 4), 8)
            note(c, up(EP['a'].get('thing') or 'NO FOUNDATION', 18), 250, GY - 260, P['bad'], seg(t, BREAK + 0.5, BREAK + 0.9))
    else:
        fk = clamp(y / TW)   # foundation first, underground
        for r in range(4):
            for k in range(6):
                if (r * 6 + k) / 24 < fk:
                    c.rectangle(250 - 150 + k * 50 + (25 if r % 2 else 0) * 0, GY + 8 + r * 34, 46, 30); c.set_source_rgb(0.55, 0.52, 0.5); c.fill()
        house(250, GY, int(round(post(t) * 3)), (0.85, 0.82, 0.75), lerp(0.3, 1.0, post(t)))
        note(c, up(EP['b'].get('thing') or 'FOUNDATION', 18), 250, GY + 185, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    if side == 'a':   # house party, then sits by the rubble
        if t < BREAK - 0.3: person(c, 430, GY, 0.5, 'dance' if t > S[1] else 'stand', 'a', -1, 1.0, t=t)
        else: person(c, 430, GY, 0.5, 'slump', 'a', -1, -1.0, t=t)
    else:             # digs and lays the foundation, then hammers the walls up
        if t < S[1] or t > S[5]: person(c, 430, GY, 0.5, 'cheer' if t > S[5] else 'stand', 'b', -1, 1.0 if t > S[5] else 0.3, t=t)
        elif y < TW: person(c, 420, GY, 0.5, 'dig', 'b', -1, 0.2, t=t, hold='shovel')
        else: person(c, 405, GY, 0.5, 'hammer', 'b', -1, 0.6, t=t, hold='hammer')

def boat_shape(c, x, y, s, col, rot=0.0, fancy=False):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.new_path(); c.move_to(-120, -30); c.line_to(120, -30); c.line_to(90, 20); c.line_to(-90, 20); c.close_path(); c.set_source_rgb(*col); c.fill()
    c.move_to(0, -30); c.line_to(0, -170); c.set_source_rgb(0.3, 0.25, 0.2); c.set_line_width(5); c.stroke()
    c.new_path(); c.move_to(4, -165); c.line_to(4, -45); c.line_to(95, -45); c.close_path(); c.set_source_rgb(*((1, 0.45, 0.6) if fancy else (0.95, 0.93, 0.88))); c.fill()
    c.restore()

def p_boat(c, side, t):
    P = W_(); y = year(t); WL = GY + 20; storm = seg(t, BREAK - 0.6, BREAK) * (1 - seg(t, S[5], S[5] + 1))
    c.rectangle(-1500, WL, 3500, 420); c.set_source_rgba(0.04, 0.2 + 0.05 * (LK['world'] == 'dawn'), 0.35, 0.9); c.fill()
    if side == 'a':
        sink = ein(brk(t, 1.6)); tilt = 0.5 * sink + 0.08 * math.sin(t * 3) * (1 + 3 * storm)
        boat_shape(c, 250, WL + 6 + 190 * sink, 1.0, (0.85, 0.3, 0.45), tilt, fancy=True)
        if y > 1 and t < BREAK + 0.3:   # the small leak, water coming in
            k = clamp(y / TW)
            c.rectangle(170, WL - 22, 160 * k, 30 * k); c.set_source_rgba(0.3, 0.6, 1, 0.8); c.fill()
            note(c, up(EP['a'].get('thing') or 'SMALL LEAK', 18), 250, WL + 110, P['bad'], seg(t, S[2], S[2] + 0.5))
        if sink < 0.7: person(c, 220, WL - 24 + 190 * sink, 0.42, ('dance' if t > S[1] else 'stand') if t < BREAK else 'cheer', 'a', 1, 1.0 if t < BREAK else -1.0, rot=tilt, t=t)
        if t > BREAK + 1.2: person(c, 300, WL + 30, 0.42, 'cheer', 'a', 1, -1.0, alpha=0.7)
    else:
        bob = 6 * math.sin(t * 2.2) * (1 + 3 * storm); tilt = 0.05 * math.sin(t * 2.2) * (1 + 3 * storm)
        x = lerp(200, 300, post(t))
        boat_shape(c, x, WL + 6 + bob, 0.9, (0.55, 0.42, 0.3), tilt)
        for k in range(int(clamp(y / TW) * 5)):   # patches
            c.rectangle(x - 80 + k * 32, WL - 4 + bob, 22, 14); c.set_source_rgb(0.75, 0.62, 0.4); c.fill()
        if S[2] - 0.5 < t < BREAK: person(c, x - 40, WL - 22 + bob, 0.42, 'kneel_hammer', 'b', 1, 0.3, rot=tilt, t=t, hold='hammer')
        else: person(c, x - 40, WL - 22 + bob, 0.42, 'hold' if t < S[5] else 'cheer', 'b', 1, 0.6 if t < S[5] else 1.0, rot=tilt, t=t)
        note(c, up(EP['b'].get('thing') or 'FIXED EVERY CRACK', 18), 250, WL + 120, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    for k in range(3):
        c.new_path()
        for x in range(-1200, 1700, 12): c.line_to(x, WL + (5 + 18 * storm) * math.sin(x / (40 - 10 * storm) + t * (2 + 2 * storm) + k) + k * 30)
        c.set_source_rgba(0.6, 0.85, 1, 0.45 - k * 0.12); c.set_line_width(2.5); c.stroke()
    if storm > 0:
        rr = random.Random(int(t * 20))
        for j in range(30):
            x = rr.uniform(-600, 1100); y0 = rr.uniform(-400, GY)
            c.move_to(x, y0); c.line_to(x - 8, y0 + 30); c.set_source_rgba(0.7, 0.85, 1, 0.4 * storm); c.set_line_width(1.5); c.stroke()

def p_balloon(c, side, t):
    P = W_(); y = year(t)
    if side == 'a':
        hgt = lerp(0, 330 * tall(), eout(clamp(y / TW))); popped = brk(t, 0.15); fall = ein(seg(t, BREAK + 0.1, BREAK + 1.0))
        bx, by = 250, GY - 120 - hgt + (hgt + 0) * fall
        if popped < 1:
            c.new_path(); c.arc(bx, by - 120, 95 * (1 + 0.3 * popped), 0, 2 * math.pi); c.set_source_rgb(*P['bad']); c.fill()
            c.new_path(); c.arc(bx - 30, by - 150, 22, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
        else:
            for j in range(10):
                a_ = j * 0.63; r = 140 * eout(seg(t, BREAK, BREAK + 0.5))
                c.new_path(); c.arc(250 + math.cos(a_) * r, GY - 240 - hgt + math.sin(a_) * r, 9, 0, 2 * math.pi); c.set_source_rgba(*P['bad'], 1 - seg(t, BREAK, BREAK + 0.6)); c.fill()
        c.move_to(bx - 20, by - 30); c.line_to(bx - 30, by); c.move_to(bx + 20, by - 30); c.line_to(bx + 30, by); c.set_source_rgba(*P['line'], 0.8); c.set_line_width(2); c.stroke()
        c.rectangle(bx - 34, by, 68, 46); c.set_source_rgb(0.55, 0.38, 0.22); c.fill()
        person(c, bx, by + 10, 0.36, ('selfie' if t > S[1] else 'stand') if t < BREAK else 'cheer', 'a', 1, 1.0 if t < BREAK else -1.0, t=t, hold='phone' if S[1] < t < BREAK else None)
        note(c, up(EP['a'].get('thing') or 'HOT AIR', 18), 250, GY + 60, P['bad'], seg(t, BREAK + 0.3, BREAK + 0.7))
    else:
        hgt = (lerp(0, 120, clamp(y / TW)) + lerp(0, 330, ease(post(t)))) * (tall() + 0.15)
        bx, by = 250, GY - 120 - hgt
        c.new_path(); c.arc(bx, by - 120, 80, 0, 2 * math.pi); c.set_source_rgb(*P['acc']); c.fill()
        for k in range(5):
            c.new_path(); c.move_to(bx - 80 + k * 40, by - 120); c.curve_to(bx - 60 + k * 30, by - 60, bx - 20 + k * 10, by - 40, bx - 20 + k * 10, by - 30)
            c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); c.stroke()
        c.move_to(bx - 20, by - 50); c.line_to(bx - 30, by); c.move_to(bx + 20, by - 50); c.line_to(bx + 30, by); c.set_source_rgba(*P['line'], 0.8); c.set_line_width(2); c.stroke()
        c.rectangle(bx - 34, by, 68, 46); c.set_source_rgb(0.55, 0.38, 0.22); c.fill()
        nb = 4 - int(clamp(y / N) * 4)
        for k in range(nb):
            c.rectangle(bx - 30 + k * 16, by + 46, 12, 18); c.set_source_rgb(0.7, 0.6, 0.4); c.fill()
        if y > 0.5 and t < S[5]:
            u = (t * 0.8) % 1
            c.rectangle(bx + 40, by + 46 + u * 300, 12, 18); c.set_source_rgba(0.7, 0.6, 0.4, 1 - u); c.fill()
        if S[2] - 0.5 < t < S[5]: person(c, bx, by + 10, 0.36, 'throw', 'b', 1, 0.4, t=t, hold='bag' if ((t * 0.8) % 1) < 0.45 else None)
        else: person(c, bx, by + 10, 0.36, 'cheer' if t > S[5] else 'stand', 'b', 1, 1.0 if t > S[5] else 0.3, t=t)
        note(c, up(EP['b'].get('thing') or 'DROPPED THE WEIGHT', 18), 250, GY + 60, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))

def p_battery(c, side, t):
    P = W_(); y = year(t)
    lvl = (lerp(1.0, 0.25, clamp(y / TW)) * (1 - brk(t, 0.5))) if side == 'a' else lerp(0.2, 1.0, clamp(y / N))
    x0, y0, w, h = 150, GY - 330, 200, 320
    rrect(c, x0, y0, w, h, 22); c.set_source_rgba(*P['line'], 0.9); c.set_line_width(7); c.stroke()
    rrect(c, x0 + 65, y0 - 26, 70, 24, 6); c.set_source_rgba(*P['line'], 0.9); c.fill()
    colr = (0.3, 0.9, 0.45) if lvl > 0.5 else ((1, 0.8, 0.2) if lvl > 0.25 else P['bad'])
    segs = 5
    for k in range(segs):
        f = clamp(lvl * segs - k)
        if f <= 0: continue
        yy = y0 + h - 14 - (k + 1) * (h - 28) / segs
        rrect(c, x0 + 16, yy + 6 + (1 - f) * ((h - 28) / segs - 10), w - 32, ((h - 28) / segs - 10) * f, 6); c.set_source_rgb(*colr); c.fill()
    if side == 'b' and y < N:   # charging bolt
        a = 0.6 + 0.4 * math.sin(t * 6)
        c.new_path(); c.move_to(x0 + 110, y0 + 90); c.line_to(x0 + 80, y0 + 170); c.line_to(x0 + 105, y0 + 170); c.line_to(x0 + 90, y0 + 240); c.line_to(x0 + 130, y0 + 150); c.line_to(x0 + 105, y0 + 150); c.close_path()
        c.set_source_rgba(1, 1, 1, a); c.fill()
        c.move_to(x0 + w / 2, GY); c.curve_to(x0 + w / 2, GY + 60, 420, GY + 40, 440, GY + 120); c.set_source_rgba(*P['line'], 0.6); c.set_line_width(4); c.stroke()
    sd = LK.get('layout') == 'side'
    otext(c, f'{int(round(lvl * 100))}%', x0 + w / 2 + (0 if sd else 170), y0 - 50 if sd else y0 + 90, 54, colr, 1, 'Anton', lw=8)
    if side == 'a' and t > BREAK:
        k = seg(t, BREAK, BREAK + 0.3) * (0.5 + 0.5 * (math.sin(t * 10) > 0))
        note(c, up(EP['a'].get('thing') or 'LOW BATTERY', 18), 250, GY + 120, P['bad'], k)
    if side == 'b': note(c, up(EP['b'].get('thing') or 'RECHARGED DAILY', 18), 250, GY + 120, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    if side == 'a':   # scrolls on the couch the whole time, the battery drains
        c.rectangle(25, GY - 40, 110, 40); c.set_source_rgb(0.32, 0.26, 0.22); c.fill(); c.rectangle(20, GY - 75, 18, 75); c.fill()
        if t < BREAK: person(c, 80, GY - 30, 0.5, 'phone_sit' if t > S[1] else 'slump', 'a', 1, 1.0, t=t, hold='phone' if t > S[1] else None)
        else: person(c, 80, GY - 30, 0.5, 'slump', 'a', 1, -1.0, t=t)
    else:             # turns a hand crank every day: charge goes up
        cx_, cy_ = 120, GY - 70
        c.rectangle(cx_ - 26, cy_, 52, 70); c.set_source_rgb(0.4, 0.42, 0.46); c.fill()
        a_ = t * TAU * 1.2; c.move_to(cx_, cy_ + 20); c.line_to(cx_ + 22 * math.cos(a_), cy_ + 20 + 22 * math.sin(a_)); c.set_source_rgb(0.9, 0.9, 0.92); c.set_line_width(5); c.stroke()
        c.move_to(cx_ + 26, cy_ + 50); c.curve_to(150, cy_ + 50, 150, GY - 30, x0, GY - 30); c.set_source_rgba(*P['line'], 0.6); c.set_line_width(4); c.stroke()
        if S[1] < t < S[5]: person(c, 70, GY, 0.5, 'crank', 'b', 1, 0.3, t=t)
        else: person(c, 70, GY, 0.5, 'cheer' if t > S[5] else 'stand', 'b', 1, 1.0 if t > S[5] else 0.2, t=t)

def p_hourglass(c, side, t):
    P = W_(); y = year(t); cx, cy = 250, GY - 190
    k = clamp(y / N)
    c.save(); c.translate(cx, cy)
    for sgn in (-1, 1):
        c.move_to(-110, sgn * 170); c.line_to(110, sgn * 170); c.set_source_rgba(*P['line'], 0.9); c.set_line_width(8); c.stroke()
    c.new_path(); c.move_to(-95, -160); c.curve_to(-95, -40, -10, -20, -10, 0); c.curve_to(-10, 20, -95, 40, -95, 160)
    c.line_to(95, 160); c.curve_to(95, 40, 10, 20, 10, 0); c.curve_to(10, -20, 95, -40, 95, -160); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.08); c.fill_preserve(); c.set_source_rgba(*P['line'], 0.6); c.set_line_width(3); c.stroke()
    top = 1 - k; sand = (0.95, 0.8, 0.45)
    c.save(); c.rectangle(-95, -160 + 160 * (1 - top), 190, 160 * top); c.clip()
    c.new_path(); c.move_to(-95, -160); c.curve_to(-95, -40, -10, -20, -10, 0); c.line_to(10, 0); c.curve_to(10, -20, 95, -40, 95, -160); c.close_path(); c.set_source_rgb(*sand); c.fill(); c.restore()
    if k < 1:
        c.move_to(0, 0); c.line_to(0, 160 - 120 * k); c.set_source_rgb(*sand); c.set_line_width(3); c.stroke()
    if side == 'a':   # the sand just piles up grey: time gone
        c.new_path(); c.move_to(-95, 160); c.curve_to(-60, 160 - 140 * k, 60, 160 - 140 * k, 95, 160); c.close_path()
        c.set_source_rgb(*tuple(lerp(a, b, ease(seg(t, BREAK, BREAK + 1))) for a, b in zip(sand, (0.4, 0.4, 0.42)))); c.fill()
    else:             # every grain turns into a gold block stacked next to it
        c.new_path(); c.move_to(-95, 160); c.curve_to(-60, 160 - 140 * k, 60, 160 - 140 * k, 95, 160); c.close_path(); c.set_source_rgb(*sand); c.fill()
    c.restore()
    if side == 'b':
        nb = int(k * 12)
        for j in range(nb):
            col_, row = j % 3, j // 3
            rrect(c, 380 + col_ * 34 - 50, GY - 26 - row * 26, 30, 22, 4); c.set_source_rgb(*P['acc']); c.fill()
        note(c, up(EP['b'].get('thing') or 'TIME INVESTED', 18), 250, GY + 70, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    else:
        note(c, up(EP['a'].get('thing') or 'TIME WASTED', 18), 250, GY + 70, P['bad'], seg(t, BREAK, BREAK + 0.5))
    if side == 'a':   # watches other people on the phone while the sand runs out
        c.rectangle(25, GY - 34, 80, 34); c.set_source_rgb(0.32, 0.26, 0.22); c.fill()
        if t < BREAK: person(c, 65, GY - 26, 0.5, 'phone_sit' if t > S[1] else 'slump', 'a', 1, 0.8, t=t, hold='phone' if t > S[1] else None)
        else: person(c, 65, GY - 26, 0.5, 'slump', 'a', 1, -1.0, t=t)
    else:             # shovels every bit of time into gold blocks
        if S[1] < t < S[5]: person(c, 60, GY, 0.5, 'dig', 'b', 1, 0.3, t=t, hold='shovel')
        else: person(c, 60, GY, 0.5, 'cheer' if t > S[5] else 'stand', 'b', 1, 1.0 if t > S[5] else 0.3, t=t)

def p_rocket(c, side, t):
    P = W_(); y = year(t)
    if side == 'a':
        fuel = 0.3; launch = seg(t, S[1] + 0.3, S[1] + 2.0); alt = 360 * tall() * eout(launch) * (1 - ein(brk(t, 1.3)))
        rot = 2.6 * ein(brk(t, 1.3)); flame = 1.0 if t < BREAK else 0.0
    else:
        fuel = clamp(y / TW); launch = seg(t, BREAK, S[5]); alt = 650 * (tall() - 0.05) * ein(launch); rot = 0; flame = 1.0 if launch > 0 else 0.0
    # pad + fuel gauge
    c.rectangle(170, GY - 10, 160, 10); c.set_source_rgba(*P['line'], 0.6); c.fill()
    gx = 410; rrect(c, gx, GY - 220, 34, 200, 10); c.set_source_rgba(*P['line'], 0.7); c.set_line_width(3); c.stroke()
    rrect(c, gx + 5, GY - 25 - 190 * fuel, 24, 190 * fuel, 6); c.set_source_rgb(*(P['acc'] if fuel > 0.6 else P['bad'])); c.fill()
    otext(c, 'FUEL', gx + 17, GY + 26, 20, P['line'], 0.8, 'Inter', track=2)
    if side == 'a' and t > BREAK + 1.2:
        smoke(c, 250, GY, t, 1 - seg(t, BREAK + 3, BREAK + 5), 3)
        for j in range(8):
            rr = random.Random(j); c.save(); c.translate(200 + rr.uniform(0, 100), GY - 12); c.rotate(rr.uniform(-1, 1)); c.rectangle(-14, -6, 28, 12); c.set_source_rgb(0.85, 0.85, 0.88); c.fill(); c.restore()
        note(c, up(EP['a'].get('thing') or 'NO FUEL', 18), 250, GY - 150, P['bad'], seg(t, BREAK + 1.2, BREAK + 1.6))
    else:
        c.save(); c.translate(250, GY - 10 - alt); c.rotate(rot)
        if flame:
            fl = flick(t, 3)
            for sc_, col in ((1.0, (1, 0.5, 0.1, 0.9)), (0.6, (1, 0.85, 0.4, 1))):
                c.new_path(); c.move_to(-24 * sc_, 0); c.line_to(0, 110 * sc_ * fl); c.line_to(24 * sc_, 0); c.close_path(); c.set_source_rgba(*col); c.fill()
        c.new_path(); c.move_to(-34, 0); c.line_to(-34, -150); c.curve_to(-34, -210, 0, -250, 0, -250); c.curve_to(0, -250, 34, -210, 34, -150); c.line_to(34, 0); c.close_path()
        c.set_source_rgb(0.92, 0.92, 0.95); c.fill()
        c.new_path(); c.arc(0, -150, 16, 0, 2 * math.pi); c.set_source_rgb(*(P['bad'] if side == 'a' else P['acc'])); c.fill()
        for sgn in (-1, 1):
            c.new_path(); c.move_to(sgn * 34, -10); c.line_to(sgn * 64, 10); c.line_to(sgn * 34, -60); c.close_path(); c.set_source_rgb(*(P['bad'] if side == 'a' else P['acc'])); c.fill()
        c.restore()
        if side == 'b': note(c, up(EP['b'].get('thing') or 'FUEL FIRST', 18), 250, GY + 80, P['acc'], seg(t, S[2] + 0.3, S[2] + 0.8))
    if side == 'a':   # celebrates the early launch, then sits by the wreck
        if t < BREAK: person(c, 80, GY, 0.5, 'dance' if t > S[1] else 'stand', 'a', 1, 1.0, t=t)
        else: person(c, 80, GY, 0.5, 'slump', 'a', 1, -1.0, t=t)
    else:             # pumps fuel by hand every month, then watches it fly
        c.rectangle(345, GY - 90, 40, 90); c.set_source_rgb(0.45, 0.45, 0.5); c.fill()
        c.move_to(385, GY - 40); c.line_to(gx, GY - 40); c.set_source_rgba(*P['line'], 0.6); c.set_line_width(4); c.stroke()
        if S[1] < t < BREAK: person(c, 310, GY, 0.5, 'pump', 'b', 1, 0.3, t=t)
        else: person(c, 300, GY, 0.5, 'cheer' if t > BREAK + 0.5 else 'stand', 'b', -1, 1.0 if t > BREAK else 0.3, t=t)

DRAW = dict(candle=p_candle, bridge=p_bridge, tree=p_tree, iceberg=p_iceberg, house=p_house, boat=p_boat, balloon=p_balloon,
            battery=p_battery, hourglass=p_hourglass, rocket=p_rocket)

# ------------------------------------------------------------------ frame
def cells():
    if LK['layout'] == 'side': return [(0, 420, 540, 1735), (540, 420, 1080, 1735)]
    return [(0, 410, 1080, 1068), (0, 1077, 1080, 1735)]

def ticker(c, t):
    ya = ease(seg(t, S[1] - 0.3, S[1]))
    if ya <= 0: return
    y = year(t); yi = max(1, min(N, int(y + 1e-6))); unit = up(EP.get('unit', 'MONTH'), 6); P = W_()
    style = LK.get('ticker', 'bar')
    if style == 'big':
        otext(c, f'{unit} {yi}', W / 2, 372, 44, WHITE, ya, 'Anton', lw=8)
    elif style == 'dots':
        otext(c, unit, W / 2, 352, 22, (0.7, 0.72, 0.78), ya, 'Inter', track=6)
        for j in range(N):
            on = clamp(y - j); c.new_path(); c.arc(W / 2 + (j - (N - 1) / 2) * 30, 380, 8, 0, 2 * math.pi)
            c.set_source_rgba(*(P['acc'] if on > 0.5 else (0.3, 0.3, 0.34)), ya); c.fill()
    else:
        otext(c, unit, W / 2 - 46, 360, 26, (0.6, 0.62, 0.68), ya, 'Inter', track=5)
        otext(c, str(yi), W / 2 + 40, 367, 46, WHITE, ya)
        bw = min(50, 600 / N)
        for j in range(N):
            on = clamp(y - j)
            rrect(c, W / 2 - N * bw / 2 + j * bw + 6, 384, bw - 12, 6, 3); c.set_source_rgba(0.22, 0.22, 0.26, ya); c.fill()
            if on > 0: rrect(c, W / 2 - N * bw / 2 + j * bw + 6, 384, (bw - 12) * on, 6, 3); c.set_source_rgba(*P['acc'], ya); c.fill()

def frame(c, t):
    surf = c.get_target(); prop = EP.get('template'); P = W_()
    c.set_source_rgb(0, 0, 0); c.paint()
    z = 1 + 0.02 * t / T + 0.05 * ease(seg(t, BREAK - 0.1, BREAK + 0.25)) * (1 - ease(seg(t, BREAK + 1.2, BREAK + 2.2)))
    sh = 14 * math.exp(-max(0, t - BREAK) * 5) * (t > BREAK)
    c.save(); c.translate(W / 2 + math.sin(t * 91) * sh, 1000 + math.cos(t * 73) * sh); c.scale(z, z); c.translate(-W / 2, -1000)
    for side, cell in zip(('a', 'b'), cells()):
        x0, y0, x1, y1 = cell; cw, ch = x1 - x0, y1 - y0
        c.save(); rrect(c, x0 + 10, y0, cw - 20, ch, 26); c.clip()
        world_bg(c, cell, t + (3 if side == 'b' else 0))
        s = min(cw / 480 * (1.12 if LK['layout'] == 'side' else 1.0), ch / 640) * 0.98
        ox = (x0 + x1) / 2 - 240 * s; oy = y1 - 640 * s - 6
        ground_line(c, cell, oy + GY * s, t)
        c.save(); c.translate(ox, oy); c.scale(s, s); DRAW[prop](c, side, t); c.restore()
        c.restore()
        rrect(c, x0 + 10, y0, cw - 20, ch, 26); c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(2); c.stroke()
        lab = up(EP[side].get('label'), 14); col = P['bad'] if side == 'a' else P['acc']
        tx = (x0 + x1) / 2 if LK['layout'] == 'side' else x0 + 60 + 9 * len(lab) + 60
        chip(c, '1' if side == 'a' else '2', lab, tx, y0 + 62, col, ease(seg(t, S[1 if side == 'a' else 2] - 0.3, S[1 if side == 'a' else 2] + 0.2)), 24)
        if t > S[5]:
            k = seg(t, S[5] + (0.1 if side == 'a' else 0.45), S[5] + (0.45 if side == 'a' else 0.8))
            pill(c, up(EP[side].get('result') or ('STUCK' if side == 'a' else 'WINS'), 16), (x0 + x1) / 2 if LK['layout'] == 'side' else x1 - 170, y0 + (130 if LK['layout'] == 'side' else 66), col, k, 30)
    c.restore()
    fl = 0.3 * (1 - seg(t, BREAK, BREAK + 0.3)) * (t >= BREAK)
    if fl > 0: c.set_source_rgba(*P['bad'], fl); c.paint()
    surf.flush(); bloom(surf, c, 0.35, 0.5)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.6); c.set_source(g); c.paint()
    if t > S[6]:
        a = seg(t, S[6], S[6] + 0.3)
        for (s_, x, col, w_) in (('1', W / 2 - 70, P['bad'], 'one'), ('2', W / 2 + 70, P['acc'], 'two')):
            tw_ = S[6] + D[6] * (0.62 if w_ == 'one' else 0.85); k = seg(t, tw_ - 0.1, tw_ + 0.25)
            if k > 0:
                yy = 1072 if LK['layout'] == 'stack' else 1600
                c.save(); c.translate(x, yy); s = max(1e-3, back(k)); c.scale(s, s)
                c.arc(0, 0, 42, 0, 2 * math.pi); c.set_source_rgba(*col, 1); c.fill()
                otext(c, s_, 0, 17, 50, (0.05, 0.05, 0.06), 1); c.restore()
    ticker(c, t)

PROP_STORY = {
    'candle': '#1 is a tall, bright candle that burns fast and goes out at the twist ("a.thing" e.g. BURNED OUT). #2 is a small steady flame that never stops; after the twist more candles light up around it ("b.thing" e.g. STEADY LIGHT).',
    'bridge': 'Both build a bridge over a gap. #1 skips planks to cross fast and is ahead; at the twist a plank breaks and #1 falls ("a.thing" e.g. SHORTCUTS). #2 lays every plank, slower, and reaches the other side ("b.thing" e.g. EVERY PLANK).',
    'tree': '#1 gets a full bouquet of flowers on day one but it has no roots and wilts after the twist ("a.thing" e.g. NO ROOTS). #2 plants a seed: roots grow underground for months, then a big tree with golden fruit shoots up ("b.thing" e.g. ROOTS).',
    'iceberg': '#1 stands on a tall shiny iceberg tip with almost nothing below the water; at the twist it flips and sinks ("a.thing" e.g. NOTHING BELOW). #2 stands on a small tip but builds a huge hidden base underwater that lifts it up ("b.thing" e.g. HIDDEN WORK).',
    'house': '#1 builds a fancy house fast with no foundation; at the twist it cracks and collapses ("a.thing" e.g. NO FOUNDATION). #2 spends the first months laying a foundation underground, then builds a solid lit house ("b.thing" e.g. FOUNDATION).',
    'boat': '#1 sails a fancy boat with a small leak it ignores; in a storm at the twist it sinks ("a.thing" e.g. SMALL LEAK). #2 has a plain boat and patches every crack; it sails through the storm ("b.thing" e.g. FIXED EVERY CRACK).',
    'balloon': '#1 rises fast on a big balloon full of hot air; at the twist it pops and falls ("a.thing" e.g. HOT AIR). #2 rises slowly, dropping one heavy sandbag every month, and floats highest at the end ("b.thing" e.g. DROPPED THE WEIGHT).',
    'battery': '#1 starts at 100% and drains a little every month without charging; at the twist: 0%, LOW BATTERY ("a.thing" e.g. DRAINED). #2 starts low but charges a little every day and ends full ("b.thing" e.g. RECHARGED DAILY).',
    'hourglass': 'Both have the same hourglass of time. #1\'s sand just falls and turns grey: time gone ("a.thing" e.g. TIME WASTED). #2 turns every bit of time into gold blocks stacked beside it ("b.thing" e.g. TIME INVESTED).',
    'rocket': '#1 launches early with almost no fuel, flies a bit, then crashes at the twist ("a.thing" e.g. NO FUEL). #2 fills the fuel gauge month after month, launches after the twist and flies the highest ("b.thing" e.g. FUEL FIRST).',
}
