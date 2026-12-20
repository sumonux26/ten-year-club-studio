"""WHO REACHES THE TOP IN 1 YEAR? One huge snowy mountain seen whole, a zigzag trail, three climbers.
Sprinter races up and camps for good, Steady climbs a little every day through blizzards, Scared stays at base camp."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='mountain', cta='TAKE ONE STEP TODAY.', topic='One mountain: who reaches the top in 1 year?', yt_title='Who reaches the summit in 1 year? 🏔️',
            description='One mountain, one year, three climbers. Sprinter goes fast, Steady goes every day, Scared stays at base camp. Who stands on the top after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'slow and steady', 'consistency', 'stickman', 'animation', 'discipline', 'mindset'])
T = 28.5; THUMB_T = 16.0
DAYS = Days(1.2, 22.8, 0.6)
COL = {'R': (1.0, 0.45, 0.35), 'S': (0.4, 0.9, 1.0), 'F': (0.75, 0.6, 1.0)}
NAMES = {'R': 'SPRINTER', 'S': 'STEADY', 'F': 'SCARED'}
SUM = (600, 560); DONE = 346; SC = 0.66
TRAIL = [(250, 1700), (760, 1560), (330, 1390), (720, 1230), (420, 1080), (680, 930), (500, 800), (620, 680), (600, 575)]
LENS = [math.dist(TRAIL[i], TRAIL[i + 1]) for i in range(len(TRAIL) - 1)]; TOT = sum(LENS)
def at(p):
    s = clamp(p) * TOT
    for i, L in enumerate(LENS):
        if s <= L or i == len(LENS) - 1:
            u = clamp(s / L); a, b = TRAIL[i], TRAIL[i + 1]; return (lerp(a[0], b[0], u), lerp(a[1], b[1], u)), (1 if b[0] > a[0] else -1)
        s -= L
def steady_p(d):   # slow in the winter blizzard, but never zero
    return clamp((d - 2 - 0.35 * 60 * seg(d, 250, 310)) / (DONE - 2 - 21))
def blizzard(d): return seg(d, 245, 255) * (1 - seg(d, 300, 312))
def sprint_p(d): return 0.27 * eout(clamp((d - 1) / 26))

BG = None
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.2, 0.35, 0.62); g.add_color_stop_rgb(0.6, 0.62, 0.78, 0.95); g.add_color_stop_rgb(1, 0.85, 0.92, 1.0)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    for k, (cx_, top, hw, col) in enumerate(((180, 900, 420, (0.55, 0.62, 0.78)), (930, 820, 420, (0.5, 0.58, 0.75)))):
        c.new_path(); c.move_to(cx_ - hw, H); c.line_to(cx_ - 40, top + 30); c.line_to(cx_, top); c.line_to(cx_ + 50, top + 40); c.line_to(cx_ + hw, H); c.close_path(); c.set_source_rgb(*col); c.fill()
        c.new_path(); c.move_to(cx_ - 90, top + 110); c.line_to(cx_ - 40, top + 30); c.line_to(cx_, top); c.line_to(cx_ + 50, top + 40); c.line_to(cx_ + 100, top + 120); c.line_to(cx_ + 30, top + 90); c.line_to(cx_ - 20, top + 120); c.close_path(); c.set_source_rgb(0.92, 0.95, 1); c.fill()
    # the big mountain: lit left face, shadowed right face
    r_ = rr(5)
    left = [(-60, 1820)] + [(lerp(-60, SUM[0], u) + r_.uniform(-25, 25), lerp(1820, SUM[1], u)) for u in (0.2, 0.4, 0.55, 0.7, 0.85)] + [SUM]
    right = [SUM] + [(lerp(SUM[0], 1140, u) + r_.uniform(-25, 25), lerp(SUM[1], 1820, u)) for u in (0.15, 0.3, 0.45, 0.6, 0.8)] + [(1140, 1820)]
    c.new_path(); c.move_to(*left[0])
    for p in left[1:] + right[1:]: c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.42, 0.4, 0.45); c.fill()
    c.new_path(); c.move_to(*SUM)
    for p in right[1:]: c.line_to(*p)
    c.line_to(640, 1820); c.line_to(660, 1300); c.line_to(610, 900); c.close_path(); c.set_source_rgba(0.1, 0.1, 0.2, 0.35); c.fill()
    # snow cap with a ragged edge
    c.new_path(); c.move_to(*SUM)
    for p in right[1:3]: c.line_to(*p)
    x0 = right[2][0]; y0 = right[2][1]
    for k in range(12):
        u = k / 11; c.line_to(lerp(x0, left[3][0], u), lerp(y0, left[3][1], u) + (40 if k % 2 else -10))
    for p in left[3:]: c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.95, 0.97, 1.0); c.fill()
    # rocks
    tex = fbm((H, W), 60, 4)
    for k in range(70):
        x = r_.uniform(60, 1020); y = r_.uniform(900, 1780)
        c.new_path(); c.arc(x, y, r_.uniform(4, 14), math.pi, TAU); c.set_source_rgba(0.25, 0.23, 0.28, 0.6); c.fill()
    # trail
    c.set_dash([18, 14]); c.move_to(*TRAIL[0])
    for p in TRAIL[1:]: c.line_to(*p)
    c.set_source_rgba(0.5, 0.36, 0.25, 0.75); c.set_line_width(6); c.stroke(); c.set_dash([])
    # ground + base camp hut
    c.rectangle(0, 1760, W, H - 1760); c.set_source_rgb(0.85, 0.9, 0.97); c.fill()
    c.save(); c.translate(120, 1760); c.rectangle(-60, -70, 120, 70); c.set_source_rgb(0.55, 0.32, 0.2); c.fill()
    c.new_path(); c.move_to(-75, -66); c.line_to(0, -120); c.line_to(75, -66); c.close_path(); c.set_source_rgb(0.8, 0.25, 0.2); c.fill()
    c.rectangle(-14, -44, 28, 44); c.set_source_rgb(0.25, 0.15, 0.1); c.fill(); c.restore()
    font(c, 'Anton', 30); c.move_to(54, 1630); c.set_source_rgb(0.25, 0.2, 0.2); c.show_text('BASE CAMP')
    s.flush(); return s

def tent(c, x, y, t, zz):
    c.new_path(); c.move_to(x - 70, y); c.line_to(x, y - 80); c.line_to(x + 70, y); c.close_path(); c.set_source_rgb(0.95, 0.5, 0.2); c.fill_preserve(); c.set_source_rgb(0.2, 0.1, 0.05); c.set_line_width(4); c.stroke()
    c.new_path(); c.move_to(x - 18, y); c.line_to(x, y - 50); c.line_to(x + 18, y); c.close_path(); c.set_source_rgb(0.3, 0.15, 0.08); c.fill()

def frame(c, t):
    global BG
    if BG is None: BG = build_bg()
    d = DAYS(t); heads = {}; bz = blizzard(d)
    td = DAYS.t_of(DONE)
    ze = eio(seg(t, td - 0.3, td + 0.9)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    camz = lerp(1.04 + 0.04 * t / T, 1.75, ze); fx = lerp(W / 2, SUM[0], ze); fy = lerp(1180, SUM[1] + 40, ze)
    c.save(); cam(c, camz, fx, fy, 0, t)
    c.set_source_surface(BG); c.paint()
    # sun moves with the seasons
    sx = 860 - 120 * math.sin(d / 365 * TAU); glow(c, sx, 330, 260, (1, 0.95, 0.8), 0.35 * (1 - bz))
    # Scared: at base camp with a mug, never leaves
    r = fig(c, sit(220, 1760, t, 'hug', s=SC, shake=0.6 if d > 100 else 0.2), face=1, brow=-1, scale=SC, shadow=(6, 6)); heads['F'] = r['head']
    # Sprinter: races up, then camps for good
    sp = sprint_p(d); (x, y), face = at(sp)
    if d < 27:
        P = run(x, y, t, s=SC, face=face, speed=4.0); r = fig(c, P, face=face, brow=0.2, mouth='smile', scale=SC, shadow=(6, 6))
    else:
        tent(c, x + 70, y, t, True)
        if d < 150:   # by the campfire
            for k in range(3):
                L = 20 + 8 * math.sin(t * 15 + k); c.new_path(); c.move_to(x - 30 - 8 + k * 8, y); c.line_to(x - 30 + k * 4 - 4, y - L); c.line_to(x - 30 + k * 8 + 2, y)
                c.set_source_rgba(1, 0.6 + 0.15 * k, 0.2, 0.9); c.fill()
            glow(c, x - 28, y - 10, 70, (1, 0.6, 0.2), 0.5)
            r = fig(c, sit(x + 20, y, t, 'phone', s=SC, face=-1), face=-1, scale=SC, shadow=(6, 6))
        else:   # in the tent: just a sleeping head
            c.save(); c.new_path(); c.move_to(x + 52, y); c.line_to(x + 70, y - 50); c.line_to(x + 88, y); c.close_path(); c.clip()
            r = fig(c, sit(x + 72, y + 30, t, 'floor', s=SC), face=1, eyes=False, scale=SC, shadow=None); c.restore()
            fig_z = r['head']; [None for _ in ()]
            for k in range(3):
                u = (t * 0.6 + k / 3) % 1; font(c, 'Anton', 18 + 8 * u); c.move_to(x + 90 + 20 * u, y - 60 - 40 * u); c.set_source_rgba(1, 1, 1, 0.9 * (1 - u)); c.show_text('z')
    heads['R'] = r['head']
    # Steady: every day a little higher
    sp = steady_p(d); (x, y), face = at(sp)
    if d < DONE:
        P = walk(x, y, t, s=SC, face=face, speed=1.6, lean=0.18 + 0.25 * bz); hip = P[0]
        pole = (x + face * 34 * SC, y - 4); P = (hip, P[1], [(x + face * 30 * SC, hip[1] - 20 * SC), P[2][1]], P[3])
        r = fig(c, P, face=face, brow=0.7, scale=SC, shadow=(6, 6), sweat=t if 120 < d < 200 else None)
        line(c, [r['hands'][0], pole], (0.3, 0.3, 0.35), 3.5)
        # a small pack
        nx, ny = r['neck']; rbox(c, nx - face * 26 * SC - 12, ny + 4, 24, 36, 6); c.set_source_rgb(0.25, 0.55, 0.75); c.fill()
    else:
        fl = seg(t, td + 0.4, td + 0.9)
        line(c, [(SUM[0] + 30, SUM[1] + 15), (SUM[0] + 30, SUM[1] + 15 - 130 * eout(fl))], (0.9, 0.9, 0.95), 4)
        if fl > 0.5:
            c.new_path(); c.move_to(SUM[0] + 30, SUM[1] - 115); c.line_to(SUM[0] + 80 + 5 * math.sin(t * 9), SUM[1] - 100); c.line_to(SUM[0] + 30, SUM[1] - 85); c.close_path(); c.set_source_rgb(*COL['S']); c.fill()
        r = fig(c, stand(SUM[0] - 10, SUM[1] + 15, t, 'up', s=SC), face=0, mouth='smile', scale=SC, shadow=(6, 6))
        confetti(c, t, td + 1.0, SUM[0], SUM[1] - 60, 40, 5, 300)
    heads['S'] = r['head']
    # weather: light snow, winter blizzard
    for k in range(60 + int(160 * bz)):
        r_ = rr(k); spd = r_.uniform(60, 120) + 600 * bz
        x = (r_.uniform(0, W) + t * (20 + 700 * bz)) % (W + 100) - 50; y = (r_.uniform(0, H) + t * spd) % H
        if bz > 0.2: c.move_to(x, y); c.line_to(x - 30 * bz, y - 6); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(2.5); c.stroke()
        else: c.new_path(); c.arc(x, y, r_.uniform(1.5, 3.5), 0, TAU); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    if bz > 0: c.set_source_rgba(0.85, 0.9, 1, 0.25 * bz); c.paint()
    c.restore()
    bloom(c.get_target(), c, 0.15, 0.2, 170)
    c.save(); cam(c, camz, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['F'], 230, 1840, COL['F'], a, 26, 0.5)
    (xr, yr), _ = at(sprint_p(d)); chip(c, NAMES['R'], xr + 40, yr + 50, COL['R'], a, 22, 0.5)
    (xs, ys), _ = at(steady_p(d)); chip(c, NAMES['S'], xs, ys + 46, COL['S'], a, 22, 0.5)
    alt = 800 + steady_p(d) * 8048
    mono(c, f'{int(alt):,} m', W - 90, 1840, 30, (1, 1, 1), a)
    says(c, {'R': [("SEE YOU AT THE TOP, LOSERS!", 2, 24), ("I'LL REST A FEW DAYS.", 34, 70), ('THE VIEW IS FINE FROM HERE.', 160, 210)],
             'S': [('ONE STEP. THEN ONE MORE.', 74, 110), ("SLOW IS STILL MOVING.", 256, 296), ('ALMOST.', 330, 345)],
             'F': [('WHAT IF I FALL?', 112, 150), ("IT'S TOO HIGH FOR ME.", 212, 250), ("I'LL GO NEXT YEAR.", 300, 330)]}, d, heads, COL, dy=-40)
    c.restore()
    header(c, t, d, [('WHO REACHES THE TOP ', (1, 1, 1)), ('IN 1 YEAR?', (0.4, 0.9, 1.0))], 'ONE MOUNTAIN. 8,848 METRES.', (0.4, 0.9, 1.0), 'center', seg(t, 0.9, 1.3))
    if bz > 0.1: pop(c, 'BLIZZARD', W / 2, 470, 44, (1, 1, 1), bz, name='Inter', lw=6)
    e = seg(t, td + 1.0, td + 1.4) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'STEADY REACHED THE TOP.', W / 2, 1500, 74, COL['S'], e)
    end_card(c, t, T, (0.4, 0.9, 1.0), cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T); td = DAYS.t_of(DONE)
    music(mx, T, 'epic', 'dm', 72)
    steps = [tt for tt in np.arange(1.3, td, 1 / 1.6) if True]
    hits(mx, steps, 'step', 0.25)
    mx.sfx(td + 0.4, 'shimmer', 0.8); mx.sfx(td + 1.0, 'tada', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / snd.SR
    bz = np.array([blizzard(DAYS(v)) for v in x[::441]]).repeat(441)[:n]
    wind = bpf(snd.noise(n, 6), 300, 1500) * (0.25 + 1.4 * bz) * (0.6 + 0.4 * np.sin(x * 0.9))
    master(mx, path, T, 1.3, wind)
