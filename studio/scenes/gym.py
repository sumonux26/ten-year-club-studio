"""MOTIVATION vs EGO vs DISCIPLINE - a year in the gym, told in clear shots.
Jan 1: three new members. Motivation goes all in for 2 hours and is thrown off the treadmill. Ego loads 140 kg on day 1
and hurts his back. Discipline lifts 40 kg slowly and adds 2.5 kg a week. Day 14-60: snooze / injured / still going.
Day 200 he is sick and misses a week, day 207 he is back. Day 365 he pulls the same 140 kg, no injury.
Twist: Jan 1 again, Motivation walks in with a new headband: 'this year for sure'."""
from st import *

META = dict(id='gym', cta='DO 20 MINUTES TODAY. LIGHT IS FINE.', topic='Motivation vs Ego vs Discipline: one year in the gym',
            yt_title='Motivation vs Ego vs Discipline: 1 Year in the Gym 🏋️',
            description='Three new members on January 1st. One went all in, one lifted too heavy, one went light and slow every week. Watch who walks in again next January. Comment 1, 2 or 3.',
            tags=['one year challenge', 'gym', 'motivation', 'discipline', 'stickman', 'animation', 'fitness'])
SH = [0.0, 3.0, 7.4, 11.8, 16.0, 20.4, 24.6, 29.6, 32.6]
T = 38.6; THUMB_T = 27.4
CM, CE, CD = (1.0, 0.62, 0.2), (1.0, 0.3, 0.35), (0.35, 0.95, 0.6)
COLS = {'M': CM, 'E': CE, 'D': CD, 'Y': (1, 0.85, 0.35)}
FY = 1350; S = 2.4
WALL = ((0.06, 0.07, 0.1), (0.02, 0.02, 0.035), (0.07, 0.07, 0.09))
PL_BIG = [(46, (0.9, 0.2, 0.22)), (46, (0.9, 0.2, 0.22)), (40, (0.2, 0.45, 0.95)), (34, (1, 0.8, 0.2))]   # 140 kg
PL_LIGHT = [(24, (0.2, 0.45, 0.95))]                                                                       # 40 kg
PL_MID = [(46, (0.9, 0.2, 0.22)), (40, (0.2, 0.45, 0.95)), (30, (0.35, 0.8, 0.4))]                         # 120 kg

def day_of(t):
    i, u = shot_of(SH, t)
    return [1, 1, 1, 1, int(lerp(14, 60, ease(clamp(u / 3.8)))), 200 if u < 2.0 else 207, 365, None, None][i]

# ------------------------------------------------------------------ props
def gym_room(c, fy=FY, x0=0, x1=W, deco=True):
    room(c, *WALL, fy, x0, x1)
    if not deco: return
    for q in range(6): c.rectangle(x0, fy - 40 - q * 3, x1 - x0, 2); c.set_source_rgba(1, 1, 1, 0.03); c.fill()
    # neon sign
    font(c, 'Anton', 90); c.move_to(830, 660); c.text_path('GYM'); c.set_source_rgba(1, 0.22, 0.25, 0.95); c.set_line_width(5); c.stroke()
    glow(c, 900, 620, 300, (1, 0.2, 0.25), 0.4)
    # plate rack on the left wall
    c.rectangle(60, 760, 16, fy - 760); c.set_source_rgb(0.2, 0.2, 0.24); c.fill()
    for q, (r, col) in enumerate([(52, (0.9, 0.2, 0.22)), (44, (0.2, 0.45, 0.95)), (36, (1, 0.8, 0.2)), (30, (0.35, 0.8, 0.4))]):
        c.new_path(); c.arc(68, 820 + q * 120, r, 0, TAU); c.set_source_rgb(*[v * 0.5 for v in col]); c.fill(); c.new_path(); c.arc(68, 820 + q * 120, 8, 0, TAU); c.set_source_rgb(0.15, 0.15, 0.18); c.fill()

def plates(c, x, y, pl, s=1.0, alpha=1.0):
    """the barbell seen end-on: plates as circles around the bar"""
    srt = sorted(pl, key=lambda p: p[0])
    for k, (r, col) in enumerate(srt):
        off = (len(srt) - 1 - k) * 6 * s
        c.new_path(); c.arc(x + off, y, r * s, 0, TAU); c.set_source_rgba(*[v * (0.7 + 0.3 * (k == len(srt) - 1)) for v in col], alpha); c.fill()
        c.new_path(); c.arc(x + off, y, r * s, 0, TAU); c.set_source_rgba(0, 0, 0, 0.5 * alpha); c.set_line_width(3); c.stroke()
    c.new_path(); c.arc(x, y, srt[-1][0] * s * 0.7, 0, TAU); c.set_source_rgba(0, 0, 0, 0.18 * alpha); c.set_line_width(4); c.stroke()
    c.new_path(); c.arc(x, y, 7 * s, 0, TAU); c.set_source_rgba(0.85, 0.85, 0.9, alpha); c.fill()

def lift_pose(x, fy, k, s, r):
    bot = ((x, fy - LEG * 0.62 * s), 0.85, [(x + 48 * s, fy - r * s), (x + 50 * s, fy - r * s)], [(x - 6 * s, fy), (x + 18 * s, fy)])
    hy = fy - LEG * 0.97 * s
    top = ((x, hy), 0.02, [(x + 20 * s, hy + 16 * s), (x + 22 * s, hy + 18 * s)], [(x - 6 * s, fy), (x + 18 * s, fy)])
    return blend(bot, top, clamp(k))

def lift_k(u, per=1.6):
    ph = (u / per) % 1; return eio(seg(ph, 0.05, 0.45)) * (1 - eio(seg(ph, 0.6, 0.95)))

def lifter(c, t, x, k, pl, s, seed, col, **kw):
    r = pl[0][0]; P = lift_pose(x, FY, k, s, r)
    bar = ((P[2][0][0] + P[2][1][0]) / 2, (P[2][0][1] + P[2][1][1]) / 2)
    rr_ = person(c, P, t, seed, s, col=col, face=1, **kw)
    plates(c, bar[0] + 6 * s, bar[1], pl, s); return rr_, bar

def treadmill(c, x0, x1, fy, t, speed):
    rbox(c, x0, fy - 70, x1 - x0, 50, 18); c.set_source_rgb(0.15, 0.15, 0.18); c.fill()
    for q in range(10):
        xx = x0 + 20 + ((q * 60 - t * speed * 60) % (x1 - x0 - 40)); c.rectangle(xx, fy - 66, 8, 6); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    line(c, [(x1 - 20, fy - 60), (x1 + 30, fy - 520)], (0.25, 0.25, 0.3), 16, outline=False)
    rbox(c, x1 - 40, fy - 600, 150, 90, 12); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
    font(c, 'Anton', 46); s_ = f'{speed:.0f} KM/H'; w = c.text_extents(s_)[4]
    c.move_to(x1 + 35 - w / 2, fy - 538); c.set_source_rgb(1, 0.3, 0.3) if speed > 12 else c.set_source_rgb(0.4, 1, 0.6); c.show_text(s_)
    for lx in (x0 + 20, x1 - 40): c.rectangle(lx, fy - 22, 20, 22); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()

def kg(c, s_, x, y, col, k): pop(c, s_, x, y, 54, col, k, lw=9)

def lying(x, y, s):
    return (x, y), -1.5, [(x - 20 * s, y + 10 * s), (x - 14 * s, y + 12 * s)], [(x + 104 * s, y + 2 * s), (x + 105 * s, y - 2 * s)]

# ------------------------------------------------------------------ shots
def s_hook(c, t, u):
    gym_room(c); heads = {}
    for k, x, seed, col in (('M', 230, 1, CM), ('E', 540, 3, CE), ('D', 850, 2, CD)):
        r = person(c, stand(x, FY, t, s=2.1), t, seed, 2.1, col=col, face=0 if k == 'E' else (1 if k == 'M' else -1),
                   brow={'M': 0.6, 'E': -0.6, 'D': 0.3}[k], mouth='smile' if k == 'M' else None); heads[k] = r['head']
    a = seg(u, 0.2, 0.5)
    for k, nm in (('M', 'MOTIVATION'), ('E', 'EGO'), ('D', 'DISCIPLINE')): name_tag(c, nm, heads[k][0], heads[k][1] - 70, COLS[k], a, 46)
    pop(c, 'JAN 1. NEW GYM.', W / 2, 470, 84, (1, 1, 1), seg(u, 0.4, 0.7)); pop(c, '3 NEW MEMBERS.', W / 2, 560, 70, (1, 0.85, 0.35), seg(u, 1.1, 1.4))

def s_motivation(c, t, u):
    gym_room(c)
    spd = 16 if u < 2.6 else lerp(16, 0, seg(u, 2.6, 3.4))
    treadmill(c, 330, 800, FY, t, spd)
    if u < 2.65:
        P = run(560, FY - 70, t, S, 1, 4.2); r = person(c, P, t, 1, S, col=CM, face=1, brow=0.6, mouth='o', sweat=t * 3 if u > 1.0 else None)
    else:
        k = seg(u, 2.65, 3.2); A = run(560, FY - 70, t, S, 1, 4.2); B = sit(220, FY, t, 'floor', S, 1)
        P = blend(A, B, k); P = (P[0], P[1] - 1.2 * math.sin(k * math.pi), P[2], P[3])
        r = person(c, P, t, 1, S, col=CM, face=1, brow=-0.6, mouth='o', sweat=t * 2)
    if u < 2.6:
        for q in range(5): c.move_to(250 - q * 10, FY - 500 + q * 60); c.line_to(130 - q * 10, FY - 500 + q * 60); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(5); c.stroke()

def s_ego(c, t, u):
    gym_room(c); x = 420
    if u < 2.0: k = eio(seg(u, 0.6, 1.8)) * 0.85
    else: k = 0.85
    crack = seg(u, 1.9, 2.0)
    if u < 2.15:
        r, bar = lifter(c, t, x, k, PL_BIG, S, 3, CE, brow=-0.7, mouth='o' if u > 0.6 else 'smile', sweat=t * 3 if u > 1.0 else None)
    else:   # drops the bar, holds his back
        drop = ein(seg(u, 2.15, 2.45)); r0 = PL_BIG[0][0] * S
        bx = x + 48 * S; by = lerp(FY - LEG * 0.97 * S + 16 * S, FY - r0, drop)
        hy = FY - LEG * 0.88 * S; P = ((x - 10, hy), 0.45, [(x - 40 * S, hy - 24 * S), (x + 30 * S, hy + 20 * S)], [(x - 10 * S, FY), (x + 20 * S, FY)])
        r = person(c, P, t, 3, S, col=CE, face=1, brow=0.9, mouth='o', sweat=t * 3)
        plates(c, bx + 40 * drop, by, PL_BIG, S)
    if 1.9 < u < 3.2:
        hp = r['hip']; e = math.exp(-(u - 1.95) * 3)
        glow(c, hp[0] - 10, hp[1] - 60, 160, (1, 0.15, 0.1), 0.9 * e)
        for q in range(4):
            a = q * 1.6 + 0.3; c.move_to(hp[0] - 10 + 40 * math.cos(a), hp[1] - 60 + 40 * math.sin(a)); c.line_to(hp[0] - 10 + 90 * math.cos(a), hp[1] - 60 + 90 * math.sin(a))
            c.set_source_rgba(1, 0.3, 0.2, e); c.set_line_width(6); c.stroke()
        pop(c, 'CRACK.', hp[0] - 150, hp[1] - 220, 90, (1, 0.25, 0.2), seg(u, 1.95, 2.1) * (1 - seg(u, 3.0, 3.2)))
    kg(c, '140 KG', x + 48 * S + 20, FY + 80, CE, seg(u, 0.2, 0.5))

def s_disc(c, t, u):
    gym_room(c); x = 430
    r, bar = lifter(c, t, x, lift_k(u, 1.7), PL_LIGHT, S, 2, CD, brow=0.3)
    kg(c, '40 KG', x + 48 * S + 20, FY + 80, CD, seg(u, 0.2, 0.5))
    if u > 2.6:   # the notebook: +2.5 kg next week
        k = seg(u, 2.6, 2.9); c.save(); c.translate(830, 900); c.rotate(0.06); sc = back(min(1, k * 1.5)); c.scale(sc, sc)
        rbox(c, -120, -150, 240, 300, 14); c.set_source_rgb(0.97, 0.95, 0.88); c.fill()
        for q in range(5): c.move_to(-95, -95 + q * 50); c.line_to(95, -95 + q * 50); c.set_source_rgba(0.3, 0.5, 0.9, 0.35); c.set_line_width(2); c.stroke()
        font(c, 'Anton', 40); c.set_source_rgb(0.15, 0.15, 0.2)
        for q, s_ in enumerate(['WK 1: 40', 'WK 2: 42.5', 'WK 3: 45']):
            if u > 2.8 + q * 0.3: c.move_to(-95, -60 + q * 62); c.show_text(s_)
        if u > 3.8: c.move_to(-95, 128); c.set_source_rgb(0.1, 0.6, 0.3); c.show_text('+2.5 KG/WEEK')
        c.restore()

def band(c, t, u, y0, h, who):
    c.save(); c.rectangle(0, y0, W, h); c.clip()
    fy = y0 + h - 50; s = 1.45
    if who == 'M':
        room(c, (0.06, 0.04, 0.1), (0.02, 0.015, 0.04), (0.05, 0.04, 0.07), fy)
        rbox(c, 200, fy - 90, 540, 60, 12); c.set_source_rgb(0.16, 0.14, 0.26); c.fill(); rbox(c, 190, fy - 170, 40, 170, 10); c.set_source_rgb(0.13, 0.11, 0.22); c.fill()
        rbox(c, 236, fy - 122, 110, 34, 14); c.set_source_rgb(0.45, 0.45, 0.55); c.fill()    # pillow
        P = lying(470, fy - 112, s); person(c, P, t, 1, s, col=CM, face=1, eyes=False, zz=t)
        rbox(c, 352, fy - 150, 410, 96, 26); c.set_source_rgb(0.5, 0.26, 0.12); c.fill()    # blanket
        sh = 6 * math.sin(t * 40) * (((t * 0.8) % 1) < 0.6)
        rbox(c, 780 + sh, fy - 130, 60, 36, 8); c.set_source_rgb(0.1, 0.1, 0.12); c.fill(); glow(c, 810, fy - 112, 90, (0.5, 0.7, 1), 0.5)
        pop(c, 'SNOOZE', 880, fy - 220, 56, CM, seg(u, 0.3, 0.6), lw=8)
    elif who == 'E':
        room(c, (0.1, 0.03, 0.04), (0.03, 0.01, 0.015), (0.07, 0.03, 0.035), fy)
        rbox(c, 300, fy - 80, 360, 60, 14); c.set_source_rgb(0.28, 0.1, 0.13); c.fill(); rbox(c, 290, fy - 200, 60, 200, 14); c.fill()
        P = sit(420, fy - 20, t, 'chair', s, 1); r = person(c, P, t, 3, s, col=CE, face=1, brow=0.8, mouth='sad')
        hp = r['hip']; rbox(c, hp[0] - 30, hp[1] - 80, 26, 60, 8); c.set_source_rgb(0.5, 0.85, 1); c.fill()   # ice pack
        pop(c, 'INJURED', 860, fy - 220, 56, CE, seg(u, 0.3, 0.6), lw=8)
    else:
        room(c, (0.03, 0.05, 0.09), (0.01, 0.02, 0.04), (0.04, 0.05, 0.08), fy)
        for q in range(40):
            r_ = rr(q); xx = r_.uniform(0, W); yy = y0 + ((t * 700 + r_.uniform(0, h)) % h)
            c.move_to(xx, yy); c.line_to(xx - 6, yy + 30); c.set_source_rgba(0.7, 0.8, 1, 0.45); c.set_line_width(2); c.stroke()
        x = 120 + (u * 150) % 700
        P = walk(x, fy, t, s, 1, 1.9); r = person(c, P, t, 2, s, col=CD, face=1, brow=0.4)
        h_ = r['hands'][1]; rbox(c, h_[0] - 30, h_[1], 60, 34, 8); c.set_source_rgb(0.2, 0.75, 0.5); c.fill()
        pop(c, 'STILL GOING', 860, fy - 220, 56, CD, seg(u, 0.3, 0.6), lw=8)
    nm = {'M': 'MOTIVATION', 'E': 'EGO', 'D': 'DISCIPLINE'}[who]
    font(c, 'Anton', 46); c.move_to(40, y0 + 70); c.text_path(nm); c.set_source_rgba(0, 0, 0, 0.8); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgb(*COLS[who]); c.fill()
    c.restore()
    c.rectangle(0, y0 + h - 2, W, 4); c.set_source_rgba(1, 1, 1, 0.3); c.fill()

def s_montage(c, t, u):
    c.set_source_rgb(0, 0, 0); c.paint()
    band(c, t, u, 380, 500, 'M'); band(c, t, u, 880, 500, 'E'); band(c, t, u, 1380, 540, 'D')

def s_sick_back(c, t, u):
    if u < 2.0:
        room(c, (0.04, 0.05, 0.09), (0.015, 0.02, 0.04), (0.05, 0.05, 0.08), FY)
        rbox(c, 250, FY - 200, 720, 120, 18); c.set_source_rgb(0.17, 0.19, 0.3); c.fill(); rbox(c, 220, FY - 360, 60, 360, 14); c.set_source_rgb(0.14, 0.15, 0.25); c.fill()
        rbox(c, 290, FY - 250, 150, 50, 20); c.set_source_rgb(0.45, 0.46, 0.55); c.fill()      # pillow
        P = lying(590, FY - 232, 2.2); r = person(c, P, t, 2, 2.2, col=CD, face=1, eyes=False, mouth='sad', sweat=t * 2)
        rbox(c, 420, FY - 290, 540, 160, 30); c.set_source_rgb(0.12, 0.36, 0.22); c.fill()     # blanket
        hd = r['head']; line(c, [(hd[0] + 12, hd[1] + 14), (hd[0] + 60, hd[1] - 40)], (0.9, 0.95, 1), 7, outline=False)
        c.new_path(); c.arc(hd[0] + 62, hd[1] - 42, 7, 0, TAU); c.set_source_rgb(1, 0.3, 0.3); c.fill()
        pop(c, '39°C', hd[0] + 160, hd[1] - 60, 70, (1, 0.4, 0.35), seg(u, 0.3, 0.6), lw=9)
    else:
        gym_room(c); uu = u - 2.0
        lifter(c, t, 430, lift_k(uu + 0.3, 1.5), PL_MID, S, 2, CD, brow=0.5)
        kg(c, '120 KG', 430 + 48 * S + 20, FY + 80, CD, seg(uu, 0.1, 0.4))

def s_final(c, t, u):
    z = lerp(1.0, 1.15, eio(seg(u, 1.2, 4.6))); fx = lerp(W / 2, 600, eio(seg(u, 1.2, 4.6)))
    c.save(); cam(c, z, fx, 1050, 0, t)
    gym_room(c)
    # Ego in the back, light dumbbells now, watching
    x = 170; P = stand(x, FY - 10, t, s=1.7); ph = (u * 0.9) % 1; kk = eio(seg(ph, 0.1, 0.4)) * (1 - eio(seg(ph, 0.6, 0.9)))
    hy = P[0][1]; P = with_hands(P, [(x + 30 * 1.7, lerp(hy + 10, hy - 70, kk)), (x - 20 * 1.7, hy)])
    r = person(c, P, t, 3, 1.7, col=CE, face=1, brow=0.9 if u > 1.5 else 0.2, mouth='o' if u > 1.5 else None)
    h_ = r['hands'][0]; rbox(c, h_[0] - 22, h_[1] - 10, 44, 20, 6); c.set_source_rgb(0.3, 0.6, 1); c.fill()
    name_tag(c, 'EGO', r['head'][0], r['head'][1] - 60, CE, seg(u, 0.2, 0.5) * (1 - seg(u, 2.4, 2.7)), 44)
    k = eio(seg(u, 0.8, 2.3))
    r, bar = lifter(c, t, 560, k, PL_BIG, S, 2, CD, brow=0.6, mouth='smile' if u > 2.3 else None)
    name_tag(c, 'DISCIPLINE', r['head'][0], r['head'][1] - 70, CD, seg(u, 0.2, 0.5) * (1 - seg(u, 2.4, 2.7)), 46)
    kg(c, '140 KG', 560 + 48 * S + 20, FY + 80, CD, seg(u, 0.2, 0.5))
    c.restore()

def s_again(c, t, u):
    gym_room(c)
    # Discipline in the back, lifting
    lifter(c, t, 780, lift_k(u, 1.6), PL_MID, 1.6, 2, CD, brow=0.3)
    if u < 1.6: P, x, face = walker(-120, 380, 0.0, 1.6, u, t, S, FY)
    else: x = 380; P = stand(x, FY, t, 'up', S); face = 0
    r = person(c, P, t, 1, S, col=CM, face=face, brow=0.7, mouth='smile')
    hd = r['head']; rbox(c, hd[0] - HR * S - 4, hd[1] - 30, 2 * HR * S + 8, 22, 8); c.set_source_rgb(1, 0.3, 0.3); c.fill()     # new headband
    name_tag(c, 'MOTIVATION', hd[0], hd[1] - 90, CM, seg(u, 0.2, 0.5), 50)

CAPS = [(1, 0.3, 2.5, "*MOTIVATION:* 2 HOURS. ALL IN.", 'M'), (1, 2.7, 4.4, "DAY 1. *TOO* *MUCH.*", 'M'),
        (2, 0.3, 1.9, "*EGO:* HEAVIEST WEIGHT. DAY 1.", 'E'), (2, 2.3, 4.4, "ONE BAD LIFT. *2* *MONTHS* *OFF.*", 'E'),
        (3, 0.3, 4.2, "*DISCIPLINE:* LIGHT. SLOW. *EVERY* *WEEK.*", 'D'),
        (5, 0.2, 1.95, "DAY 200. SICK. *MISSED* *A* *WEEK.*", 'D'), (5, 2.05, 4.2, "DAY 207. *BACK.*", 'D'),
        (6, 2.4, 5.0, "SAME 140 KG. *NO* *INJURY.*", 'D'),
        (7, 1.7, 3.0, "*MOTIVATION:* THIS YEAR FOR SURE!", 'M')]

def frame(c, t):
    i, u = shot_of(SH, t)
    sh = i if i < 8 else 7
    uu = u if i < 8 else t - SH[7]
    [s_hook, s_motivation, s_ego, s_disc, s_montage, s_sick_back, s_final, s_again][sh](c, t, uu)
    bloom(c.get_target(), c, 0.3, 0.42, 130)
    ha = 1 - seg(t, SH[8], SH[8] + 0.3)
    d = day_of(t)
    topbar(c, [('MOTIVATION', CM), (' vs ', (1, 1, 1)), ('EGO', CE), (' vs ', (1, 1, 1)), ('DISCIPLINE', CD)], d, k=ha)
    if i == 7: pop(c, 'JAN 1. AGAIN.', W / 2, 270, 76, (1, 0.85, 0.35), ha * seg(u, 0.1, 0.4), lw=10)
    captions(c, CAPS, i, u, 1580, COLS)
    if i == 8:
        message(c, u, [('MOTIVATION', CM, 800, 0.2), ('STARTS IT.', (1, 1, 1), 910, 0.4), ('DISCIPLINE', CD, 1090, 1.2), ('FINISHES IT.', (1, 1, 1), 1200, 1.4)])
    dips(c, t, SH[1:8])
    end_card(c, t, T, CD, cta=META['cta']); finish(c, t, T, 0.35)

def audio(path):
    mx = snd.Mixer(T)
    story_music(mx, T, SH[6], 'am')
    for s0 in SH[1:8]: mx.sfx(s0 - 0.05, 'whoosh', 0.4)
    for q in range(16): mx.sfx(SH[1] + 0.1 + q * 0.16, 'step', 0.22)
    mx.sfx(SH[1] + 2.8, 'screech', 0.3); mx.sfx(SH[1] + 3.2, 'thud', 0.6)
    mx.sfx(SH[2] + 0.7, 'clank', 0.5); mx.sfx(SH[2] + 1.95, 'hit', 0.9); mx.sfx(SH[2] + 2.45, 'clank', 0.8); mx.sfx(SH[2] + 2.5, 'thud', 0.8)
    for q in range(3): mx.sfx(SH[3] + 0.9 + q * 1.7, 'clink', 0.35)
    for q in range(3): mx.sfx(SH[3] + 2.8 + q * 0.3, 'paper', 0.3)
    for q in range(4): mx.sfx(SH[4] + 0.2 + q * 1.0, 'ding', 0.15)
    mx.sfx(SH[5] + 0.2, 'sadbone', 0.4); mx.sfx(SH[5] + 2.0, 'clank', 0.5)
    mx.sfx(SH[6] + 2.3, 'clank', 0.6); mx.sfx(SH[6] + 2.4, 'tada', 0.5)
    mx.sfx(SH[7] + 1.6, 'boing', 0.4)
    mx.sfx(SH[8] + 0.2, 'dundun', 0.6); mx.sfx(SH[8] + 1.2, 'shimmer', 0.5)
    mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    rain = bpf(snd.noise(n, 77), 800, 6000) * 0.035 * ((x > SH[4]) & (x < SH[5]))
    master(mx, path, T, 0.9, rain.astype(np.float32))
