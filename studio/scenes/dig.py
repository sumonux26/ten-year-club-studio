"""WHO DIGS OUT IN 1 YEAR? Trapped in a mine, three people dig a little every day (side-view tunnels stacked)."""
import math, random
import cairocffi as cairo
import numpy as np
from sk import *
from sk import TOR, UA, FA, THL, SHL, HR

META = dict(id='dig', cta='DIG A LITTLE TODAY.', topic='Trapped in a mine: who digs out in 1 year?', yt_title='Who digs out of the mine in 1 year? ⛏️',
            description='Three people are trapped in a collapsed mine. The only way out: dig. Motivation, Discipline or Fear, who gets out in 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'discipline', 'motivation', 'stickman', 'animation', 'mindset', 'self improvement'])
T = 28.5; THUMB_T = 12.0
STRIPS = [dict(name='MOTIVATION', col=(1.0, 0.62, 0.25), y0=372, y1=812), dict(name='DISCIPLINE', col=(1.0, 0.86, 0.45), y0=832, y1=1272),
          dict(name='FEAR', col=(0.72, 0.55, 1.0), y0=1292, y1=1732)]
X0, XEXIT = 70, 1030; L = XEXIT - X0; TH_ = 230      # tunnel start, exit, tunnel height
def floor_y(i): return STRIPS[i]['y1'] - 70
DAYS = Days(1.2, 23.4)
day_of = DAYS; t_of_day = DAYS.t_of

# dug length (px) per character as a function of the day
def dug(i, d):
    if i == 1: return 150 + (L - 150) * clamp(d / 352.0)                  # discipline: the same every day
    if i == 0:                                                           # motivation: big start, stops, one burst, stops
        a = 260 * eout(clamp((d - 1) / 38)); b = 70 * eout(clamp((d - 150) / 14)); return 150 + a + b
    return 150 + 40 * eout(clamp((d - 1) / 9))                            # fear: a few swings, then waits
BREAK_DAY = 352
def digging(i, d):
    if i == 1: return d < BREAK_DAY
    if i == 0: return d < 39 or 150 <= d < 164
    return d < 10

# ------------------------------------------------------------------ static rock + tunnel background (built once)
BG = None
def build_bg():
    s = surf_rgb(paint_rock(W, H, 13)); c = cairo.Context(s)
    for S_ in STRIPS:
        g = cairo.LinearGradient(0, S_['y0'], 0, S_['y1']); g.add_color_stop_rgba(0, 0, 0, 0, 0.55); g.add_color_stop_rgba(0.25, 0, 0, 0, 0.1); g.add_color_stop_rgba(0.75, 0, 0, 0, 0.1); g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
        c.rectangle(0, S_['y0'], W, S_['y1'] - S_['y0']); c.set_source(g); c.fill()
    for y in (812, 1272): c.rectangle(0, y, W, 20); c.set_source_rgb(0.04, 0.03, 0.025); c.fill()
    s.flush(); return s

def tunnel_path(c, i, d, t):
    fy = floor_y(i); top = fy - TH_; xe = X0 + d; rr = random.Random(i * 7)
    c.new_path(); c.move_to(X0, fy)
    c.line_to(X0, top + 30); c.curve_to(X0, top, X0 + 30, top, X0 + 40, top)
    x = X0 + 40
    while x < xe - 30:
        x = min(xe - 30, x + 40); c.line_to(x, top + rr.uniform(-8, 8))
    # ragged rock face where the pickaxe hits
    for k in range(9):
        yk = top + (k + 0.5) * TH_ / 9; c.line_to(xe + 10 * math.sin(k * 2.3 + d * 0.05) + rr.uniform(-6, 6), yk)
    c.line_to(xe, fy); c.close_path()

def draw_tunnel(c, i, d, t, light):
    fy = floor_y(i); top = fy - TH_
    tunnel_path(c, i, d, t)
    g = cairo.LinearGradient(0, top, 0, fy); g.add_color_stop_rgb(0, 0.05, 0.04, 0.035); g.add_color_stop_rgb(1, 0.09, 0.07, 0.055)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(0.55, 0.42, 0.3, 0.55); c.set_line_width(5); c.stroke()
    # lantern near the digger: warm pool of light
    lx = X0 + max(40, d - 150); f = 0.85 + 0.1 * math.sin(t * 9 + i) + 0.05 * math.sin(t * 21)
    c.save(); tunnel_path(c, i, d, t); c.clip()
    g = cairo.RadialGradient(lx, fy - 60, 0, lx, fy - 60, 330); g.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.45 * f * light); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
    c.set_operator(cairo.OPERATOR_ADD); c.set_source(g); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    # rubble along the floor and support beams where the tunnel is old enough
    rr = random.Random(i + 3)
    for k in range(int(d / 22)):
        x = X0 + 10 + k * 22 + rr.uniform(-6, 6); r = rr.uniform(5, 13)
        c.new_path(); c.arc(x, fy - r * 0.4, r, math.pi, TAU); c.set_source_rgb(0.2, 0.15, 0.11); c.fill()
    if i == 1:
        for bx in range(X0 + 180, int(X0 + d - 120), 190):
            c.rectangle(bx, top + 8, 14, TH_ - 8); c.rectangle(bx - 24, top + 4, 62, 14); c.set_source_rgb(0.38, 0.25, 0.14); c.fill()
    c.restore()
    c.rectangle(lx - 8, fy - 34, 16, 24); c.set_source_rgba(1, 0.85, 0.5, 0.95 * f * light); c.fill()
    c.move_to(lx, fy - 34); c.line_to(lx, fy - 44); c.set_source_rgb(0.3, 0.3, 0.32); c.set_line_width(3); c.stroke()

def draw_rig(c, hip, lean, hands, feet, face_dx=6, brow=0.0, alpha=1.0, sweat=None, zz=None, eyes=True):
    return fig(c, (hip, lean, hands, feet), face=1, brow=brow, alpha=alpha, sweat=sweat, zz=zz, eyes=eyes)

SWING_HZ = {0: 1.9, 1: 1.25, 2: 1.0}
def swing(i, t):
    """pickaxe swing phase: 0..0.62 raise (eased), 0.62..0.78 strike (fast), 0.78..1 recover. -> angle from shoulder (0 = forward)"""
    ph = (t * SWING_HZ[i] + i * 0.3) % 1
    if ph < 0.62: a = lerp(0.35, -2.35, eio(ph / 0.62))
    elif ph < 0.78: a = lerp(-2.35, 0.55, ein((ph - 0.62) / 0.16))
    else: a = lerp(0.55, 0.35, eio((ph - 0.78) / 0.22))
    return a, ph

def dig_pose(i, xe, t):
    fy = floor_y(i); x = xe - 118
    a, ph = swing(i, t)
    strike = clamp(1 - abs(ph - 0.74) / 0.12)
    lean = 0.18 + 0.12 * strike
    hip = (x, fy - (THL + SHL) * 0.9 + 6 * strike)
    sh = (hip[0] + math.sin(lean) * TOR * 0.88, hip[1] - math.cos(lean) * TOR * 0.88)
    r = 72; g1 = (sh[0] + r * math.cos(a), sh[1] + r * math.sin(a)); g2 = (sh[0] + (r - 22) * math.cos(a), sh[1] + (r - 22) * math.sin(a))
    feet = [(x - 26, fy), (x + 30, fy)]
    return (hip, lean, [g1, g2], feet), (g1, a)

def pickaxe(c, grip, a):
    gx, gy = grip; dx, dy = math.cos(a), math.sin(a); L1 = 92
    ex, ey = gx + dx * L1, gy + dy * L1; nx, ny = -dy, dx
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw in (((0.02, 0.02, 0.03), 13), ((0.55, 0.36, 0.2), 8)):
        c.move_to(gx - dx * 18, gy - dy * 18); c.line_to(ex, ey); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
    c.new_path(); c.move_to(ex - nx * 34 + dx * 4, ey - ny * 34 + dy * 4); c.curve_to(ex - nx * 10 + dx * 10, ey - ny * 10 + dy * 10, ex + nx * 10 + dx * 10, ey + ny * 10 + dy * 10, ex + nx * 34 + dx * 4, ey + ny * 34 + dy * 4)
    c.set_source_rgb(0.02, 0.02, 0.03); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(0.78, 0.8, 0.84); c.set_line_width(8); c.stroke()

def sit_pose(i, x, t, hug=False, shake=0.0):
    fy = floor_y(i); s_ = shake * math.sin(t * 36) * 2.5
    hip = (x + s_, fy - 20 + 1.5 * math.sin(t * 2))
    if hug: hands = [(x + 40 + s_, fy - 62), (x + 46 + s_, fy - 58)]; feet = [(x + 46, fy), (x + 54, fy)]
    else: hands = [(x + 36, fy - 30), (x + 44, fy - 28)]; feet = [(x + 78, fy), (x + 92, fy)]
    return hip, (0.35 if hug else -0.15), hands, feet

def stand_pose(i, x, fy, t, arms='side'):
    hip = (x, fy - (THL + SHL) * 0.97 + 2 * math.sin(t * 2.2))
    feet = [(x - 24, fy), (x + 24, fy)]
    if arms == 'up': hands = [(x - 44, hip[1] - TOR - 72 - 6 * math.sin(t * 6)), (x + 44, hip[1] - TOR - 72 - 6 * math.sin(t * 6 + 1))]
    else: hands = [(x - 30, hip[1] - 4), (x + 30, hip[1] - 4)]
    return hip, 0.0, hands, feet

T_BREAK = None
def actor(c, i, t, d):
    """draws one character; returns its head position for the speech bubble"""
    xe = X0 + dug(i, d); fy = floor_y(i)
    if i == 1 and d >= BREAK_DAY:           # walks out into the light and cheers
        u = seg(t, T_BREAK + 0.5, T_BREAK + 2.3); x = lerp(xe - 118, XEXIT - 60, eio(u))
        ph = t * 1.8
        if u < 1:
            hip = (x, fy - (THL + SHL) * 0.95 + 4 * abs(math.sin(ph * math.pi)))
            feet = [(x - 26 * math.cos(ph * math.pi), fy - 10 * max(0, math.sin(ph * math.pi))), (x + 26 * math.cos(ph * math.pi), fy - 10 * max(0, -math.sin(ph * math.pi)))]
            P = (hip, 0.05, [(x + 28 * math.cos(ph * math.pi), hip[1] - 10), (x - 28 * math.cos(ph * math.pi), hip[1] - 10)], feet)
            r = draw_rig(c, *P, face_dx=6)
        else:
            r = draw_rig(c, *stand_pose(i, XEXIT - 60, fy, t, 'up'), face_dx=0, brow=0)
        return r['head']
    if digging(i, d):
        P, (grip, a) = dig_pose(i, xe, t)
        # ease from sitting when motivation starts again
        if i == 0 and 150 <= d < 152: P = blend(sit_pose(i, xe - 170, t), P, (d - 150) / 2)
        tired = (i == 0 and d > 30) or i == 2
        r = draw_rig(c, *P, face_dx=7, brow=0.8 if i == 1 else (-0.6 if i == 2 else 0.3), sweat=t if tired else None)
        pickaxe(c, grip, a)
        return r['head']
    # not digging
    if i == 0:
        x = xe - 170; sleepy = d > 200
        P = sit_pose(i, x, t)
        if d < 41: P = blend(dig_pose(i, xe, t)[0], P, (d - 39) / 2)
        if 164 <= d < 166: P = blend(dig_pose(i, xe, t)[0], P, (d - 164) / 2)
        r = draw_rig(c, *P, face_dx=7, brow=-0.5, zz=t if sleepy else None, eyes=not sleepy)
        pickaxe(c, (xe - 28, fy - 4), -1.8)
        return r['head']
    x = X0 + 70
    P = sit_pose(i, x, t, hug=True, shake=1.0)
    if d < 12: P = blend(dig_pose(i, xe, t)[0], P, (d - 10) / 2)
    r = draw_rig(c, *P, face_dx=7, brow=-1.0, sweat=t)
    pickaxe(c, (xe - 28, fy - 4), -1.8)
    return r['head']

SAYS = {0: [('LET\'S GO!!', 1, 12), ('EASY!', 16, 28), ('I\'M TIRED...', 34, 52), ('I\'LL START MONDAY.', 78, 130), ('NEW YEAR, NEW ME!', 150, 166), ('WHAT\'S THE POINT...', 250, 310)],
        1: [('ONE SWING A DAY.', 4, 40), ('SAME AS YESTERDAY.', 120, 170), ('KEEP DIGGING.', 240, 290), ('I SEE LIGHT!', 336, 351)],
        2: [('WHAT IF IT COLLAPSES?', 6, 60), ('SOMEONE WILL COME...', 150, 220), ('IT\'S TOO LATE NOW.', 300, 352)]}

def debris(c, i, xe, t):
    """chips flying from the rock face after each strike"""
    hz = SWING_HZ[i]; n_back = 3
    ph = (t * hz + i * 0.3) % 1; base_t = t - (ph - 0.76) / hz if ph >= 0.76 else t - (ph + 0.24) / hz
    for k in range(n_back):
        ts_ = base_t - k / hz; age = t - ts_
        if age < 0 or age > 0.9: continue
        rr = random.Random(int(ts_ * 100) + i)
        for j in range(9):
            vx = -rr.uniform(80, 260); vy = -rr.uniform(120, 320); x = xe + vx * age; y = floor_y(i) - 120 + vy * age + 900 * age * age
            if y > floor_y(i): continue
            c.new_path(); c.arc(x, y, rr.uniform(2.5, 6), 0, TAU); c.set_source_rgba(0.6, 0.48, 0.36, 1 - age); c.fill()

def frame(c, t):
    global BG, T_BREAK
    if BG is None: BG = build_bg()
    if T_BREAK is None: T_BREAK = t_of_day(BREAK_DAY)
    d = day_of(t)
    zb = eio(seg(t, T_BREAK - 0.6, T_BREAK + 0.6)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    z = lerp(1.0 + 0.02 * t / T, 1.28, zb); fx = lerp(W / 2, XEXIT - 200, zb); fy = lerp(H / 2, (STRIPS[1]['y0'] + STRIPS[1]['y1']) / 2, zb)
    fx = clamp(fx, W / (2 * z), W - W / (2 * z)); fy = clamp(fy, H / (2 * z), H - H / (2 * z))
    shake = 9 * math.exp(-max(0, t - T_BREAK) * 4) * (t > T_BREAK)
    c.save(); c.translate(W / 2 + math.sin(t * 61) * shake, H / 2 + math.cos(t * 47) * shake); c.scale(z, z); c.translate(-fx, -fy)
    c.set_source_surface(BG); c.paint()
    heads = []
    for i, S_ in enumerate(STRIPS):
        xe = X0 + dug(i, d)
        c.save(); c.rectangle(0, S_['y0'], W, S_['y1'] - S_['y0']); c.clip()
        light = 1.0 if i != 0 or d < 200 else 0.55            # motivation's lantern is running low
        draw_tunnel(c, i, dug(i, d), t, light)
        if i == 1 and t > T_BREAK:                              # daylight floods in through the hole
            k = eout(seg(t, T_BREAK, T_BREAK + 1.2)); fyl = floor_y(i)
            c.new_path(); c.move_to(XEXIT - 40, fyl - TH_); c.line_to(W, fyl - TH_ - 40); c.line_to(W, fyl + 10); c.line_to(XEXIT - 40, fyl); c.close_path()
            c.set_source_rgba(1, 0.95, 0.8, k); c.fill()
            g = cairo.RadialGradient(W, fyl - 110, 10, W, fyl - 110, 900 * k + 1); g.add_color_stop_rgba(0, 1, 0.96, 0.82, 0.85 * k); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
            c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(g); c.paint(); c.restore()
            for j in range(14):   # the last wall bursting out
                rr = random.Random(j); u = seg(t, T_BREAK, T_BREAK + 1.0)
                if 0 < u < 1:
                    c.new_path(); c.arc(XEXIT - 20 + rr.uniform(40, 260) * u, fyl - rr.uniform(20, 200) + 500 * u * u, rr.uniform(6, 16), 0, TAU); c.set_source_rgba(0.45, 0.36, 0.28, 1 - u); c.fill()
        if digging(i, d): debris(c, i, xe, t)
        heads.append(actor(c, i, t, d))
        c.restore()
    c.restore()
    sf_ = c.get_target(); sf_.flush(); bloom(sf_, c)
    c.save(); c.translate(W / 2 + math.sin(t * 61) * shake, H / 2 + math.cos(t * 47) * shake); c.scale(z, z); c.translate(-fx, -fy)
    for i, S_ in enumerate(STRIPS):   # labels + meters dug, then speech
        a = seg(t, 0.5 + i * 0.12, 0.9 + i * 0.12)
        chip(c, S_['name'], 40, S_['y0'] + 42, S_['col'], a * (1 - zb))
        m = (dug(i, d) - 150) / (L - 150) * 40
        mono(c, f'{m:4.1f} m dug', W - 40, S_['y0'] + 52, 28, (0.92, 0.92, 0.94), a * (1 - zb))
        for s, d0, d1 in SAYS[i]:
            if d0 <= d <= d1:
                k = seg(d, d0, d0 + 3) * (1 - seg(d, d1 - 3, d1)); n = max(1, int(len(s) * clamp((d - d0) / 6)))
                hx, hy = heads[i]; bubble(c, s[:n], s, hx + 30, hy - 58, k, S_['col'])
    c.restore()
    header(c, t, d, [('WHO DIGS OUT ', (1, 1, 1)), ('IN 1 YEAR?', (0.95, 0.2, 0.18))], 'TRAPPED IN A MINE. NO WAY OUT BUT DIGGING.', (1, 0.86, 0.45), 'center', seg(t, 0.8, 1.2))
    e = seg(t, T_BREAK + 1.2, T_BREAK + 1.6)
    e *= 1 - seg(t, T - 3.6, T - 3.3)
    if e > 0: pop(c, 'DISCIPLINE GOT OUT.', W / 2, 1310 if zb < 0.5 else 1450, 70, (1, 0.86, 0.45), e)
    end_card(c, t, T, cta=META['cta'])
    finish(c, t, T)


def audio(path):
    tb = t_of_day(BREAK_DAY); mx = snd.Mixer(T)
    music(mx, T, 'trap', 'am', 75)
    for i in range(3):
        hits(mx, cycle_times(T, SWING_HZ[i], i * 0.3, lambda tt, i=i: tt > 0.5 and digging(i, day_of(tt))), 'clink', 0.25 if i == 1 else 0.18, 1900 + 300 * i, i * 1000)
    mx.sfx(tb, 'thud', 1.0); mx.sfx(tb + 0.05, 'creak', 0.6); mx.sfx(tb + 0.3, 'shimmer', 0.7); mx.sfx(T - 3.4, 'thud', 0.7)
    master(mx, path, T, 1.0, lpf(snd.noise(mx.n, 21), 140) * 0.6)
