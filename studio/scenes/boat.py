"""WHO ESCAPES THE ISLAND IN 1 YEAR? Three castaways on one small island.
Wishing throws bottles and naps, Building carries one log a day to a raft, Panic runs in circles. At the end the raft sails off at sunrise."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='boat', cta='CARRY ONE LOG TODAY.', topic='Stranded on an island: who escapes in 1 year?', yt_title='Who escapes the island in 1 year? 🏝️',
            description='Three castaways, one island, 365 days. Wishing waits to be rescued, Building carries one log a day, Panic panics. Who leaves the island? Comment 1, 2 or 3.',
            tags=['one year challenge', 'stranded', 'discipline', 'stickman', 'animation', 'hard work', 'mindset'])
T = 29.0; THUMB_T = 15.0
DAYS = Days(1.2, 22.6, 0.55)
SEA = 1560
COL = {'W': (1.0, 0.85, 0.35), 'B': (1.0, 0.55, 0.25), 'P': (1.0, 0.4, 0.45)}
NAMES = {'W': 'WISHING', 'B': 'BUILDING', 'P': 'PANIC'}
RAFT_X = 650; LOGS = 11; PILE_X = 190
DONE = 340
def sand_y(x): return SEA - 70 * math.exp(-((x - 530) / 380) ** 4)

def logs_of(d): return LOGS * clamp((d - 2) / 250)
def sky(c, d, t, sail):
    dawn = sail
    top = mix((0.15, 0.45, 0.8), (0.25, 0.2, 0.45), dawn); bot = mix((0.65, 0.9, 1.0), (1.0, 0.65, 0.45), dawn)
    g = cairo.LinearGradient(0, 0, 0, SEA); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.rectangle(-200, 0, W + 1600, SEA + 2); c.set_source(g); c.fill()
    sx, sy = lerp(860, 1250, dawn), lerp(520, 1250, dawn)
    glow(c, sx, sy, 380, (1, 0.85, 0.55), 0.45); c.new_path(); c.arc(sx, sy, 64 + 30 * dawn, 0, TAU); c.set_source_rgba(1, 0.95, 0.75, 0.95); c.fill()
    for k in range(5):
        r_ = rr(k + 21); x = (r_.uniform(0, W) + t * r_.uniform(10, 26)) % (W + 900) - 300; y = r_.uniform(450, 900)
        c.save(); c.translate(x, y); c.scale(1, 0.35)
        for q in range(5): c.new_path(); c.arc(q * 60 - 120, -abs(q - 2) * 24, 80 - abs(q - 2) * 14, 0, TAU)
        c.set_source_rgba(1, mix((1, 1, 1), (1, 0.8, 0.75), dawn)[1], mix((1, 1, 1), (1, 0.8, 0.75), dawn)[2], 0.7); c.fill(); c.restore()
    for k in range(4):   # gulls
        r_ = rr(k + 50); x = (r_.uniform(0, W) + t * 60) % (W + 600) - 200; y = r_.uniform(500, 800) + 20 * math.sin(t * 2 + k); f = 14 * math.sin(t * 9 + k)
        c.move_to(x - 22, y - f); c.curve_to(x - 10, y - 10, x - 4, y - 6, x, y); c.curve_to(x + 4, y - 6, x + 10, y - 10, x + 22, y - f)
        c.set_source_rgba(0.1, 0.1, 0.15, 0.7); c.set_line_width(3); c.stroke()

def sea(c, t, front=False, dawn=0.0):
    if not front:
        g = cairo.LinearGradient(0, SEA, 0, H); g.add_color_stop_rgb(0, *mix((0.2, 0.6, 0.8), (0.45, 0.4, 0.55), dawn)); g.add_color_stop_rgb(1, *mix((0.03, 0.2, 0.38), (0.1, 0.1, 0.25), dawn))
        c.rectangle(-200, SEA, W + 1600, H - SEA); c.set_source(g); c.fill()
        for k in range(28):   # glints
            r_ = rr(k); x = (r_.uniform(-200, W + 1400) + t * 30) % (W + 1600) - 200; y = SEA + 20 + r_.uniform(0, 500) ** 1.1
            c.move_to(x, y); c.line_to(x + 30 + 20 * math.sin(t * 3 + k), y); c.set_source_rgba(1, 1, 1, 0.35 * (0.5 + 0.5 * math.sin(t * 4 + k))); c.set_line_width(3); c.stroke()
        return
    for layer, (y0, a, sp, amp) in enumerate(((SEA + 40, 0.55, 1.4, 10), (SEA + 110, 0.75, 1.9, 14))):
        c.new_path(); c.move_to(-200, H)
        for x in range(-200, W + 1401, 20): c.line_to(x, y0 + amp * math.sin(x / 70 + t * sp + layer) + 5 * math.sin(x / 23 - t * 2.3))
        c.line_to(W + 1400, H); c.close_path(); c.set_source_rgba(*mix((0.12, 0.5, 0.72), (0.3, 0.3, 0.5), dawn), a); c.fill()

BG = None
def island(c, t, d):
    c.new_path(); c.move_to(100, SEA + 30)
    for x in range(100, 961, 10): c.line_to(x, sand_y(x))
    c.line_to(960, SEA + 30); c.close_path()
    g = cairo.LinearGradient(0, SEA - 80, 0, SEA + 30); g.add_color_stop_rgb(0, 0.98, 0.88, 0.62); g.add_color_stop_rgb(1, 0.85, 0.7, 0.45)
    c.set_source(g); c.fill()
    # foam ring
    for x in range(110, 960, 24):
        c.new_path(); c.arc(x + 6 * math.sin(t * 2 + x), SEA + 22, 9, 0, TAU); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    # palm tree (Wishing's hammock hangs from it)
    px = 470; base = sand_y(px)
    pts = [(px + 30 * math.sin(q / 12 * 1.4) + q * 4, base - q * 30) for q in range(13)]
    line(c, pts, (0.55, 0.38, 0.22), 22)
    tx, ty = pts[-1]
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.5 + 0.06 * math.sin(t * 1.5 + k); L = 190
        c.new_path(); c.move_to(tx, ty)
        c.curve_to(tx + math.cos(a - 0.4) * L * 0.5, ty + math.sin(a - 0.4) * L * 0.5 - 30, tx + math.cos(a) * L * 0.9, ty + math.sin(a) * L * 0.9, tx + math.cos(a + 0.35) * L, ty + math.sin(a + 0.35) * L + 60)
        c.set_source_rgb(0.2, 0.55, 0.25); c.set_line_width(26); c.stroke()
    for k in range(3): c.new_path(); c.arc(tx - 14 + k * 14, ty + 14, 12, 0, TAU); c.set_source_rgb(0.45, 0.3, 0.15); c.fill()
    # driftwood pile, shrinking never (the sea keeps bringing more)
    for k in range(5):
        c.save(); c.translate(PILE_X - 40 + k * 18, sand_y(PILE_X) - 8 - (k % 2) * 16); c.rotate(-0.15 + 0.1 * k)
        rbox(c, -50, -9, 100, 18, 9); c.set_source_rgb(0.62, 0.48, 0.32); c.fill_preserve(); c.set_source_rgb(0.25, 0.15, 0.08); c.set_line_width(3); c.stroke(); c.restore()

def raft(c, n, d, x, y, t, sail):
    """log ends in a row, then a mast and a sail"""
    full = int(n); fr = n - full
    for k in range(full + (1 if fr > 0.05 else 0)):
        a = 1 if k < full else fr
        cx_ = x + k * 24 + 12; c.new_path(); c.arc(cx_, y - 12 * a, 12 * a, 0, TAU)
        c.set_source_rgb(0.68, 0.5, 0.3); c.fill_preserve(); c.set_source_rgb(0.25, 0.15, 0.08); c.set_line_width(3); c.stroke()
        c.new_path(); c.arc(cx_, y - 12 * a, 5.5 * a, 0, TAU); c.set_source_rgba(0.4, 0.25, 0.12, 0.6); c.set_line_width(2); c.stroke()
    if n >= LOGS - 0.01:
        line(c, [(x - 6, y - 24), (x + LOGS * 24 + 6, y - 24)], (0.6, 0.44, 0.28), 8)
    m = clamp((d - 262) / 30)
    mx_ = x + LOGS * 12
    if m > 0: line(c, [(mx_, y - 28), (mx_, y - 28 - 300 * m)], (0.55, 0.38, 0.22), 10)
    sl = clamp((d - 300) / 30)
    if sl > 0:
        top = y - 28 - 290; bil = 20 * math.sin(t * 3) * sail
        c.new_path(); c.move_to(mx_ + 6, top + 10); c.curve_to(mx_ + 120 * sl + bil, top + 80, mx_ + 130 * sl + bil, top + 200, mx_ + 6, top + 250 * sl)
        c.close_path(); c.set_source_rgb(0.97, 0.95, 0.88); c.fill_preserve(); c.set_source_rgb(0.3, 0.25, 0.2); c.set_line_width(3); c.stroke()

def builder(c, t, d, n):
    """carries one log from the pile to the raft and back (a 3.4 s loop)"""
    cyc = 3.4; u = (t % cyc) / cyc; rx = RAFT_X + min(n, LOGS - 1) * 24 + 12
    if u < 0.08: x = PILE_X + 40; P = blend(stand(x, sand_y(x), t), (stand(x, sand_y(x), t)[0][0] if False else stand(x, sand_y(x), t)), 0); carry = u > 0.04
    if u < 0.42:
        x = lerp(PILE_X + 40, rx - 50, eio(u / 0.42)); y = sand_y(x); hip = (x, y - LEG * 0.95)
        hands = [(x + 18, hip[1] - TOR - 10), (x - 18, hip[1] - TOR - 6)]
        P = walk(x, y, t, carry=hands, speed=2.2); log = (x, hip[1] - TOR - 20)
    elif u < 0.55:
        x = rx - 50; y = sand_y(x); k = (u - 0.42) / 0.13
        P = blend(walk(x, y, t, carry=[(x + 18, y - LEG - TOR - 10), (x - 18, y - LEG - TOR - 6)]), stand(x, y, t, 'point'), k); log = None
    else:
        x = lerp(rx - 50, PILE_X + 40, eio((u - 0.55) / 0.45)); y = sand_y(x); P = walk(x, y, t, face=-1, speed=2.2); log = None
    face = -1 if u >= 0.55 else 1
    r = fig(c, P, face=face, brow=0.6, sweat=t if 120 < d < 220 else None)
    if log:
        c.save(); c.translate(*log); c.rotate(-0.08); rbox(c, -60, -10, 120, 20, 10); c.set_source_rgb(0.62, 0.48, 0.32); c.fill_preserve(); c.set_source_rgb(0.25, 0.15, 0.08); c.set_line_width(3); c.stroke(); c.restore()
    return r

def frame(c, t):
    d = DAYS(t); n = logs_of(d); heads = {}
    td = DAYS.t_of(DONE); sail = seg(t, td + 0.6, td + 4.5)
    ze = eio(seg(t, td + 0.3, td + 1.6)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    sx = RAFT_X + 760 * eio(sail)
    camz = lerp(1.3, 1.4, ze); fx = lerp(560, sx + 130, ze); fy = lerp(1300, 1300, ze)
    c.save(); cam(c, camz, fx, fy, 0, t, xmax=W + 900)
    sky(c, d, t, sail); sea(c, t, False, sail)
    island(c, t, d)
    # Wishing: SOS in the sand, bottles into the sea, then naps in a hammock
    wx = 360
    if d < 90:
        cyc = 2.6; u = (t % cyc) / cyc; y = sand_y(wx)
        if u < 0.5:
            a = -1.6 + 2.6 * eio(u / 0.5); P = stand(wx, y, t); hip = P[0]; sh = (hip[0] + 4, hip[1] - TOR * 0.88)
            hand = (sh[0] + 70 * math.cos(a), sh[1] + 70 * math.sin(a)); P = (hip, 0.0, [hand, (hip[0] - 30, hip[1] - 4)], P[3])
        else: P = stand(wx, y, t, 'point')
        r = fig(c, P, face=1, mouth='smile' if u < 0.5 else 'o')
        if u < 0.5: c.new_path(); c.arc(r['hands'][0][0], r['hands'][0][1], 9, 0, TAU); c.set_source_rgba(0.6, 0.9, 0.7, 0.9); c.fill()
        else:
            k = (u - 0.5) / 0.5; bx = lerp(wx + 60, wx + 900, k); by = sand_y(wx) - 160 - 400 * k + 700 * k * k
            if by < SEA + 20: c.save(); c.translate(bx, by); c.rotate(k * 12); rbox(c, -8, -18, 16, 36, 6); c.set_source_rgba(0.6, 0.9, 0.7, 0.9); c.fill(); c.restore()
    else:
        hy = sand_y(wx) - 110
        c.new_path(); c.move_to(478, hy - 40); c.curve_to(430, hy + 50, 330, hy + 50, 290, hy - 30); c.set_source_rgb(0.95, 0.8, 0.3); c.set_line_width(12); c.stroke()
        line(c, [(290, sand_y(290)), (290, hy - 50)], (0.55, 0.38, 0.22), 9)
        sway = 6 * math.sin(t * 1.3)
        r = fig(c, sit(360 + sway, hy + 30, t, 'phone'), face=1, eyes=False, zz=t)
    heads['W'] = r['head']
    # SOS letters in the sand
    font(c, 'Anton', 50); c.move_to(250, sand_y(300) + 46); c.set_source_rgba(0.55, 0.42, 0.25, 0.8 * seg(d, 3, 10) * (1 - seg(d, 120, 200))); c.show_text('SOS')
    # Panic: runs in circles, then sits shaking
    px = 560
    if d < 120:
        ang = t * 2.6; x = px + 55 * math.sin(ang); face = 1 if math.cos(ang) > 0 else -1
        P = run(x, sand_y(x), t, face=face, speed=4.0); hip = P[0]
        P = (hip, P[1], [(hip[0] - 30, hip[1] - TOR - 70 - 10 * math.sin(t * 20)), (hip[0] + 30, hip[1] - TOR - 70 - 10 * math.cos(t * 20))], P[3])
        r = fig(c, P, face=face, brow=-1, mouth='o', sweat=t)
    else:
        r = fig(c, sit(px, sand_y(px), t, 'hug', shake=1.0), face=1, brow=-1, sweat=t)
    heads['P'] = r['head']
    # the raft (it sails at the end)
    ry = SEA + 18 + 6 * math.sin(t * 2.2) if sail > 0 else sand_y(RAFT_X + 100) + 8
    if sail > 0: ry = lerp(sand_y(RAFT_X + 100) + 8, SEA + 18 + 6 * math.sin(t * 2.2), seg(sail, 0, 0.15))
    raft(c, n, d, sx, ry, t, sail)
    if d < DONE:
        r = builder(c, t, d, n)
    else:
        u = seg(t, td, td + 0.6); x = sx + LOGS * 12 - 70
        r = fig(c, blend(stand(RAFT_X - 40, sand_y(RAFT_X - 40), t), stand(x, ry - 26, t, 'wave'), u), face=1, mouth='smile')
    heads['B'] = r['head']
    sea(c, t, True, sail)
    c.restore()
    bloom(c.get_target(), c, 0.2, 0.3, 140)
    c.save(); cam(c, camz, fx, fy, 0, t, xmax=W + 900)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['W'], 340, SEA + 70, COL['W'], a, 24, 0.5); chip(c, NAMES['P'], 560, SEA + 70, COL['P'], a, 24, 0.5); chip(c, NAMES['B'], 790, SEA + 70, COL['B'], a, 24, 0.5)
    mono(c, f'RAFT {int(min(n, LOGS))}/{LOGS} LOGS' if d < 262 else ('MAST + SAIL' if d < DONE else 'READY'), 790, SEA + 125, 24, (1, 1, 1), a, 0.5)
    says(c, {'W': [('SOMEONE WILL SAVE US.', 2, 26), ('ANY DAY NOW...', 130, 175), ("I'LL WAKE UP WHEN THEY COME.", 250, 300)],
             'P': [("WE'RE DOOMED!!", 28, 58), ('THE SHARKS! THE SHARKS!', 92, 118), ("IT'S HOPELESS.", 200, 240)],
             'B': [('ONE LOG A DAY.', 60, 90), ("IT'S NOT MUCH. IT'S PROGRESS.", 176, 198), ('TIME TO GO.', 328, 345)]}, d, heads, COL)
    c.restore()
    header(c, t, d, [('WHO ESCAPES ', (1, 1, 1)), ('IN 1 YEAR?', (1, 0.6, 0.3))], 'THREE CASTAWAYS. ONE SMALL ISLAND.', (1, 0.6, 0.3), 'center', seg(t, 0.9, 1.3))
    e = seg(t, td + 2.2, td + 2.6) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'BUILDING LEFT THE ISLAND.', W / 2, 520, 70, COL['B'], e)
    end_card(c, t, T, (1, 0.6, 0.3), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T); td = DAYS.t_of(DONE)
    music(mx, T, 'pluck', 'c', 96)
    drops = [1.2 + k * 3.4 + 0.5 * 3.4 for k in range(9)]
    hits(mx, [tt for tt in drops if DAYS(tt) < DONE], 'knock', 0.4)
    mx.sfx(td + 0.6, 'whoosh', 0.6); mx.sfx(td + 2.2, 'tada', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / snd.SR
    waves = lpf(snd.noise(n, 4), 700) * (0.6 + 0.4 * np.sin(x * 1.3)) * 0.9 + bpf(snd.noise(n, 5), 2000, 6000) * (0.5 + 0.5 * np.sin(x * 1.3 + 1)) * 0.08
    master(mx, path, T, 1.1, waves)
