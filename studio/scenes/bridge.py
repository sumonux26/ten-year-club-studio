"""WHO CROSSES THE CANYON IN 1 YEAR? Talent keeps trying to jump it, Practice nails one plank a day, Excuses holds up a new sign.
One shared world: a dusk canyon with parallax mesas; the bridge grows plank by plank."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='bridge', cta='ADD ONE PLANK TODAY.', topic='A canyon in the way: who crosses it in 1 year?', yt_title='Who crosses the canyon in 1 year? 🌉',
            description='A canyon between you and the other side. Talent tries to jump it, Practice adds one plank a day, Excuses waits for a better day. Who crosses in 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'talent vs practice', 'discipline', 'stickman', 'animation', 'consistency', 'mindset'])
T = 28.0; THUMB_T = 13.0
DAYS = Days(1.3, 22.8)
GY = 1250; EDGE = 520; FAR = 880; GAP = FAR - EDGE
COL = {'T': (1.0, 0.55, 0.3), 'P': (0.55, 1.0, 0.6), 'E': (0.75, 0.6, 1.0)}
NAMES = {'T': 'TALENT', 'P': 'PRACTICE', 'E': 'EXCUSES'}
DONE = 338
def blen(d): return 80 + (GAP - 80) * clamp((d - 2) / (DONE - 2))
T_DONE = None

def sky(c, d, t):
    sn = season(d)                       # spring warm, summer gold, autumn red, winter blue
    tops = [(0.25, 0.2, 0.45), (0.2, 0.3, 0.55), (0.3, 0.15, 0.35), (0.12, 0.16, 0.32)]
    bots = [(1.0, 0.6, 0.45), (1.0, 0.75, 0.4), (1.0, 0.45, 0.3), (0.7, 0.75, 0.9)]
    i = int(sn) % 4; j = (i + 1) % 4; u = ease(sn - int(sn))
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgb(0, *mix(tops[i], tops[j], u)); g.add_color_stop_rgb(1, *mix(bots[i], bots[j], u))
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    sx, sy = 700 + 60 * math.sin(d / 365 * TAU), 820 + 40 * math.cos(d / 365 * TAU)
    glow(c, sx, sy, 420, (1, 0.8, 0.5), 0.35); c.new_path(); c.arc(sx, sy, 70, 0, TAU); c.set_source_rgba(1, 0.92, 0.7, 0.95); c.fill()
    for k in range(5):   # drifting clouds
        r_ = rr(k + 40); x = (r_.uniform(0, W) + t * r_.uniform(8, 20)) % (W + 400) - 200; y = r_.uniform(420, 760)
        c.save(); c.translate(x, y); c.scale(1, 0.32)
        for q in range(4): c.new_path(); c.arc(q * 60 - 90, -abs(q - 1.5) * 20, 70 - abs(q - 1.5) * 10, 0, TAU)
        c.set_source_rgba(1, 0.95, 0.9, 0.25); c.fill(); c.restore()
    snow = seg(sn, 2.8, 3.1) * (1 - seg(sn, 3.85, 4.0))
    if snow > 0:
        for k in range(70):
            r_ = rr(k); x = (r_.uniform(0, W) + 30 * math.sin(t + k)) % W; y = (r_.uniform(0, H) + t * r_.uniform(60, 120)) % H
            c.new_path(); c.arc(x, y, r_.uniform(2, 4), 0, TAU); c.set_source_rgba(1, 1, 1, 0.7 * snow); c.fill()

def mesas(c, t):
    for layer, (y0, col, sp) in enumerate(((1000, (0.42, 0.22, 0.26), 4), (1080, (0.32, 0.15, 0.2), 9))):
        r_ = rr(layer + 5); c.new_path(); c.move_to(-50, GY + 50); x = -50 - (t * sp) % 300
        while x < W + 300:
            w = r_.uniform(160, 300); h = r_.uniform(60, 180)
            c.line_to(x, y0); c.line_to(x + 30, y0 - h); c.line_to(x + w - 30, y0 - h); c.line_to(x + w, y0); x += w + r_.uniform(20, 80)
        c.line_to(W + 50, GY + 50); c.close_path(); c.set_source_rgb(*col); c.fill()

BG = None
def cliffs_surface():
    tex = paint_rock(W, H, 31, (0.36, 0.17, 0.12), (0.3, 0.14, 0.09))
    s = surf_rgb(tex); out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(out)
    def left(c):
        c.new_path(); c.move_to(0, GY); c.line_to(EDGE, GY); c.line_to(EDGE + 10, GY + 120); c.line_to(EDGE - 30, GY + 300); c.line_to(EDGE + 20, GY + 520); c.line_to(EDGE - 40, H); c.line_to(0, H); c.close_path()
    def right(c):
        c.new_path(); c.move_to(W, GY); c.line_to(FAR, GY); c.line_to(FAR - 20, GY + 160); c.line_to(FAR + 30, GY + 360); c.line_to(FAR - 10, GY + 560); c.line_to(FAR + 40, H); c.line_to(W, H); c.close_path()
    # far canyon wall + river
    g = cairo.LinearGradient(0, GY, 0, H); g.add_color_stop_rgb(0, 0.3, 0.12, 0.12); g.add_color_stop_rgb(1, 0.08, 0.04, 0.06)
    c.rectangle(EDGE - 60, GY - 4, GAP + 120, H); c.set_source(g); c.fill()
    c.rectangle(EDGE - 60, H - 90, GAP + 120, 90); c.set_source_rgba(0.25, 0.55, 0.75, 0.8); c.fill()
    for f in (left, right):
        f(c); c.set_source_surface(s); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
        f(c); c.set_source_rgba(0.1, 0.04, 0.03, 0.9); c.set_line_width(5); c.stroke()
    # grass on top; the far side is greener (the goal)
    c.rectangle(0, GY - 10, EDGE + 4, 18); c.set_source_rgb(0.42, 0.34, 0.18); c.fill()
    c.rectangle(FAR - 4, GY - 12, W - FAR + 4, 20); c.set_source_rgb(0.35, 0.62, 0.3); c.fill()
    for k in range(18):
        r_ = rr(k + 70); x = FAR + r_.uniform(10, W - FAR - 10); h = r_.uniform(14, 30)
        c.move_to(x, GY - 8); c.line_to(x + r_.uniform(-6, 6), GY - 8 - h); c.set_source_rgb(0.4, 0.75, 0.35); c.set_line_width(4); c.stroke()
    # a rock for Excuses to sit on
    c.new_path(); c.save(); c.translate(318, GY - 26); c.scale(1.6, 0.8); c.arc(0, 0, 34, math.pi, TAU); c.restore(); c.close_path(); c.set_source_rgb(0.35, 0.28, 0.24); c.fill()
    out.flush(); return out

def bridge_y(x, L):
    if L <= 0: return GY
    u = clamp((x - EDGE) / GAP); sag = 30 * clamp(L / GAP)
    return GY + sag * math.sin(math.pi * u) * clamp((L - (x - EDGE)) / 60 + 0.3) if x - EDGE <= L else GY

def draw_bridge(c, L, t):
    for px in (EDGE - 4, FAR + 4):   # posts
        if px > EDGE + L + 10: continue
        line(c, [(px, GY + 4), (px, GY - 70)], (0.45, 0.28, 0.15), 10)
    n = int(L / 22)
    for k in range(n):
        x = EDGE + k * 22 + 2; y = bridge_y(x + 9, L) + 1.5 * math.sin(t * 2 + k * 0.4)
        rbox(c, x, y - 6, 18, 16, 3); c.set_source_rgb(0.62, 0.42, 0.24); c.fill_preserve(); c.set_source_rgb(0.15, 0.08, 0.04); c.set_line_width(2.5); c.stroke()
    if L > 10:
        for dy in (-56, -2):
            pts = [(EDGE + k, bridge_y(EDGE + k, L) + dy + (0 if dy > -10 else 12 * math.sin(math.pi * k / max(L, 1)))) for k in range(0, int(L) + 1, 12)]
            line(c, pts, (0.85, 0.72, 0.5), 3.5)

def hammer(c, grip, a):
    dx, dy = math.cos(a), math.sin(a); ex, ey = grip[0] + dx * 52, grip[1] + dy * 52; nx, ny = -dy, dx
    line(c, [(grip[0] - dx * 10, grip[1] - dy * 10), (ex, ey)], (0.55, 0.36, 0.2), 7)
    line(c, [(ex - nx * 14, ey - ny * 14), (ex + nx * 14, ey + ny * 14)], (0.75, 0.77, 0.82), 11)

def kneel_hammer(x, fy, t, hz=1.4):
    a, strike, ph = swing_cycle(t, hz)
    a = lerp(-1.9, 0.9, (a + 2.35) / 2.9)     # a shorter, downward swing
    lean = 0.35 + 0.1 * strike; hip = (x, fy - 58 + 3 * strike)
    sh = (hip[0] + math.sin(lean) * TOR * 0.88, hip[1] - math.cos(lean) * TOR * 0.88)
    g = (sh[0] + 62 * math.cos(a), sh[1] + 62 * math.sin(a))
    return (hip, lean, [g, (hip[0] + 44, fy - 6)], [(x + 34, fy), (x - 52, fy)]), g, a, strike

SIGNS = [('TOO WINDY.', 1, 70), ('TOO HOT.', 70, 160), ('TOO COLD.', 160, 260), ('NEXT YEAR.', 260, 400)]
def sign(c, x, y, txt, k):
    line(c, [(x, y + 40), (x, y - 70)], (0.5, 0.33, 0.18), 8)
    font(c, 'Anton', 28); w = c.text_extents(txt)[4] + 26
    c.save(); c.translate(x, y - 100); c.rotate(0.04 * math.sin(k)); rbox(c, -w / 2, -34, w, 60, 8)
    c.set_source_rgb(0.95, 0.9, 0.78); c.fill_preserve(); c.set_source_rgb(0.15, 0.1, 0.05); c.set_line_width(4); c.stroke()
    c.move_to(-w / 2 + 13, 8); c.set_source_rgb(0.75, 0.15, 0.12); c.show_text(txt); c.restore()

def talent(c, t, d):
    if d < 72:
        cyc = 3.2; u = (t % cyc) / cyc
        if u < 0.3: P = run(lerp(410, 470, u / 0.3), GY, t, speed=3.4); face = 1
        elif u < 0.45:
            v = (u - 0.3) / 0.15; x = lerp(470, 498, v); y = GY - 90 * math.sin(math.pi * v)
            P = run(x, y, 0.2, speed=0); face = 1
        elif u < 0.65:   # teetering on the edge, arms windmilling
            x = 498; k = (u - 0.45) / 0.2; hip = (x - 6 * math.sin(k * 20), GY - LEG * 0.95)
            P = (hip, 0.3 * math.sin(k * 14), [(x - 50 * math.cos(t * 18), hip[1] - 110 + 40 * math.sin(t * 18)), (x + 50 * math.cos(t * 18), hip[1] - 110 - 40 * math.sin(t * 18))], [(x - 18, GY), (x + 16, GY)])
            face = 1
        else: P = walk(lerp(498, 410, (u - 0.65) / 0.35), GY, t, face=-1); face = -1
        if d > 66: P = blend(P, sit(430, GY, t, 'phone'), (d - 66) / 6); face = 1
        return fig(c, P, face=face, brow=0.3, mouth='o' if 0.45 < (t % 3.2) / 3.2 < 0.65 else None, rim=(1, 0.7, 0.4, 0.4))
    P = sit(430, GY, t, 'phone')
    r = fig(c, P, face=1, brow=-0.3, rim=(1, 0.7, 0.4, 0.4))
    hx, hy = r['hands'][0]; rbox(c, hx - 6, hy - 22, 16, 28, 4); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    glow(c, hx + 2, hy - 8, 40, (0.5, 0.7, 1), 0.3)
    return r

def frame(c, t):
    global BG, T_DONE
    if BG is None: BG = cliffs_surface(); T_DONE = DAYS.t_of(DONE)
    d = DAYS(t); L = blen(d)
    ze = eio(seg(t, T_DONE + 0.2, T_DONE + 1.2)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    c.save(); cam(c, lerp(1.22 + 0.04 * t / T, 1.5, ze), lerp(620, 760, ze), lerp(GY - 150, GY - 140, ze), 0, t)
    sky(c, d, t); mesas(c, t)
    c.set_source_surface(BG); c.paint()
    draw_bridge(c, L, t)
    heads = {}
    # Excuses: sits on the rock and holds up a new excuse every season
    txt = next(s for s, a, b in SIGNS if a <= d < b)
    sign(c, 268, GY - 40, txt, t * 2)
    r = fig(c, sit(320, GY - 22, t), face=1, brow=-0.6, rim=(1, 0.7, 0.4, 0.3)); heads['E'] = r['head']
    heads['T'] = talent(c, t, d)['head']
    # Practice: kneels at the tip of the bridge and nails the next plank, then walks across
    tip = EDGE + L
    if d < DONE:
        P, g, a, strike = kneel_hammer(tip - 40, bridge_y(tip - 40, L), t)
        r = fig(c, P, face=1, brow=0.8, sweat=t if d > 200 else None, rim=(1, 0.7, 0.4, 0.4)); hammer(c, g, a)
        if strike > 0.6:
            for k in range(5):
                r_ = rr(int(t * 7) * 10 + k); c.new_path(); c.arc(tip + r_.uniform(-6, 10), bridge_y(tip, L) - r_.uniform(0, 30), 3, 0, TAU); c.set_source_rgba(1, 0.9, 0.6, 0.8); c.fill()
    else:
        u = seg(t, T_DONE + 0.3, T_DONE + 2.4); x = lerp(tip - 40, 950, eio(u))
        if u < 1: r = fig(c, walk(x, bridge_y(x, L) if x < FAR else GY, t), face=1, mouth='smile', rim=(1, 0.7, 0.4, 0.4))
        else:
            line(c, [(995, GY), (995, GY - 210)], (0.85, 0.85, 0.9), 6)
            c.new_path(); c.move_to(995, GY - 210); c.line_to(995 + 60 + 6 * math.sin(t * 8), GY - 190); c.line_to(995, GY - 165); c.close_path(); c.set_source_rgb(*COL['P']); c.fill()
            r = fig(c, stand(940, GY, t, 'up'), face=0, mouth='smile', rim=(1, 0.7, 0.4, 0.4))
            confetti(c, t, T_DONE + 2.4, 940, GY - 200)
    heads['P'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.22, 0.3, 140)
    c.save(); cam(c, lerp(1.22 + 0.04 * t / T, 1.5, ze), lerp(620, 760, ze), lerp(GY - 150, GY - 140, ze), 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['E'], 230, GY + 64, COL['E'], a, 24); chip(c, NAMES['T'], 390, GY + 64, COL['T'], a, 24); chip(c, NAMES['P'], EDGE + 40, GY + 130, COL['P'], a, 24)
    mono(c, f'BRIDGE {L / GAP * 100:3.0f}%', 1010, GY + 70, 26, (1, 1, 1), a)
    says(c, {'T': [("I'LL JUST JUMP IT!", 2, 24), ('ALMOST!', 52, 68), ("I'M A NATURAL. LATER.", 115, 150), ('PRACTICE IS FOR LOSERS.', 250, 290)],
             'P': [('ONE PLANK A DAY.', 26, 50), ('SAME AS YESTERDAY.', 155, 200), ('ALMOST THERE.', 300, 336)],
             'E': [("I'LL START WHEN IT'S RIGHT.", 72, 110), ('ONE DAY...', 205, 245)]}, d, heads, COL)
    c.restore()
    header(c, t, d, [('WHO CROSSES', (1, 1, 1)), ('IN 1 YEAR?', (1, 0.85, 0.35))], 'ONE CANYON. THREE WAYS TO TRY.', COL['P'], 'left', seg(t, 0.9, 1.3))
    e = seg(t, T_DONE + 2.4, T_DONE + 2.8) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'PRACTICE CROSSED.', W / 2, 760, 84, COL['P'], e)
    end_card(c, t, T, (1, 0.85, 0.35), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T); td = DAYS.t_of(DONE)
    music(mx, T, 'pluck', 'f', 92)
    hits(mx, cycle_times(T, 1.4, 0, lambda tt: 1.0 < tt < td), 'knock', 0.35)
    for k in range(9):
        tt = 1.3 + k * 3.2 + 0.3 * 3.2
        if DAYS(tt) < 66: mx.sfx(tt, 'whoosh', 0.4); mx.sfx(tt + 0.15 * 3.2, 'boing', 0.15)
    mx.sfx(td + 0.2, 'shimmer', 0.6); mx.sfx(td + 2.4, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; wind = bpf(snd.noise(n, 8), 200, 900) * (0.5 + 0.5 * np.sin(np.arange(n) / snd.SR * 0.7)) * 0.5
    master(mx, path, T, 1.2, wind)

import numpy as np
