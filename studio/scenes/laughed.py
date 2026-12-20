"""THEY LAUGHED - a real 1-year couch-to-5K story. Day 1 he can run 40 seconds; his friend films him from the bench and
laughs. Day 30: run 1 min, walk 2 min, in the rain. Split: 1 km -> 5 km (the belly shrinks) vs the same bench.
Day 250: knee pain, so he walks instead. Day 365: he finishes a 5K without stopping. Twist: the laugher asks 'can you
teach me?' - 'tomorrow, 6 AM.'"""
from st import *

META = dict(id='laughed', cta='RUN 1 MINUTE TODAY. WALK THE REST.', topic='They laughed at day 1: a one year couch-to-5K story',
            yt_title='They Laughed at Day 1. Then Day 365 Happened 🏃',
            description='Day 1 he could run 40 seconds and his friend laughed. Run 1 minute, walk 2. Knee pain on day 250. Day 365: a 5K, no stops. Watch what the friend asks at the end. Comment DAY 1 if you are starting.',
            tags=['one year challenge', 'running', 'couch to 5k', 'they laughed', 'stickman', 'animation', 'motivation'])
SH = [0.0, 3.2, 7.6, 11.8, 16.4, 20.6, 25.6, 29.4]
T = 35.4; THUMB_T = 23.4
CR, CL, CY = (1.0, 0.62, 0.2), (0.75, 0.5, 1.0), (1, 0.9, 0.35)
COLS = {'R': CR, 'L': CL, 'Y': CY}
FY = 1350
PARK = ((0.02, 0.03, 0.07), (0.13, 0.06, 0.09), (0.04, 0.08, 0.05))
RAIN = ((0.02, 0.03, 0.05), (0.05, 0.06, 0.09), (0.03, 0.06, 0.04))

def day_of(t):
    i, u = shot_of(SH, t)
    return [1, 1, 30, int(lerp(31, 240, ease(clamp(u / 4.2)))), 250, 365, 366, 366][i]
def belly_of(d): return lerp(1.0, 0.2, clamp((d - 1) / 330))

# ------------------------------------------------------------------ props
def trees(c, fy, off=0.0, sc=1.0, col=(0.22, 0.55, 0.3)):
    for q in range(8):
        r_ = rr(q + 40); x = ((q * 190 + r_.uniform(0, 80) - off) % 1500) - 200; h = r_.uniform(160, 260) * sc
        c.rectangle(x - 10 * sc, fy - h, 20 * sc, h); c.set_source_rgb(0.06, 0.04, 0.03); c.fill()
        for k in range(3): c.new_path(); c.arc(x + (k - 1) * 40 * sc, fy - h - 30 * sc + abs(k - 1) * 25 * sc, 70 * sc, 0, TAU); c.set_source_rgb(*[v * (0.9 + 0.1 * k) for v in col]); c.fill()

def park(c, pal=PARK, off=0.0, fy=FY, x0=0, x1=W, glow_k=1.0):
    room(c, *pal, fy, x0, x1, 0.0)
    if glow_k: glow(c, x0 + (x1 - x0) * 0.72, fy - 170, 650, (1, 0.35, 0.25), 0.28 * glow_k)
    c.new_path(); c.move_to(x0, fy - 160);
    for q in range(12): c.line_to(x0 + (x1 - x0) * q / 11, fy - 160 - 50 * math.sin(q * 1.3 + 0.5))
    c.line_to(x1, fy); c.line_to(x0, fy); c.close_path(); c.set_source_rgb(*[v * 1.1 for v in pal[2]]); c.fill()
    trees(c, fy, off * 0.6, 1.0, mix(pal[2], (0, 0, 0), 0.35))
    c.rectangle(x0, fy + 40, x1 - x0, 70); c.set_source_rgb(0.12, 0.1, 0.09); c.fill()    # the path

def bench(c, x, fy=FY):
    c.rectangle(x - 150, fy - 112, 300, 22); c.set_source_rgb(0.25, 0.15, 0.1); c.fill()
    c.rectangle(x - 150, fy - 230, 300, 18); c.fill(); c.rectangle(x - 150, fy - 190, 300, 18); c.fill()
    for lx in (x - 130, x + 110): c.rectangle(lx, fy - 112, 18, 112); c.set_source_rgb(0.3, 0.3, 0.34); c.fill()

def laugher(c, t, x, s, laugh=1.0, fy=FY, face=-1):
    b = 5 * math.sin(t * 22) * laugh
    P = sit(x, fy, t, 'chair', s, face); P = ((P[0][0], P[0][1] + b), -0.1 * face - 0.15 * laugh * face, P[2], P[3])
    mp = mouth_pt(P, s, face, 3); P = with_hands(P, [mp, (mp[0] + 4 * face, mp[1] + 4)])
    r = person(c, P, t, 3, s, col=CL, face=face, brow=0.6 if laugh > 0.3 else 0.0, mouth='smile' if laugh > 0.3 else None, eyes=laugh < 0.3)
    h = r['hands'][0]; rbox(c, h[0] - 14 * s, h[1] - 26 * s, 28 * s, 46 * s, 6 * s); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
    rbox(c, h[0] - 11 * s, h[1] - 23 * s, 22 * s, 40 * s, 4 * s); c.set_source_rgb(0.55, 0.7, 1); c.fill(); glow(c, h[0], h[1] - 4 * s, 90 * s, (0.5, 0.65, 1), 0.35)
    if laugh > 0.3 and (t * 2) % 1 < 0.6: c.new_path(); c.arc(h[0] + 6 * s, h[1] - 18 * s, 5 * s, 0, TAU); c.set_source_rgb(1, 0.2, 0.2); c.fill()
    return r

def has(c, t, x, y, k):
    for q in range(3):
        ph = (t * 1.5 + q / 3) % 1
        pop(c, 'HA', x + q * 70 - 70 + 20 * math.sin(q * 2), y - ph * 120, 54, CL, k * (1 - ph) * min(1, ph * 6), lw=8)

def knees(P, s):
    hip = P[0]; return (hip[0] + 18 * s, hip[1] + THL * s * 0.92)

# ------------------------------------------------------------------ shots
def s_hook(c, t, u):
    park(c); bench(c, 800)
    r = person(c, stand(320, FY, t, s=2.3), t, 1, 2.3, col=CR, belly=1.0, face=1, brow=0.3)
    l = laugher(c, t, 800, 2.0, 0.0)
    a = seg(u, 0.2, 0.5)
    name_tag(c, 'RUNNER', r['head'][0], r['head'][1] - 80, CR, a); name_tag(c, 'LAUGHER', l['head'][0], l['head'][1] - 80, CL, a)
    pop(c, 'DAY 1.', W / 2, 480, 84, (1, 1, 1), seg(u, 0.4, 0.7)); pop(c, "HE COULDN'T RUN 1 MINUTE.", W / 2, 580, 64, CY, seg(u, 1.1, 1.4))

def s_laugh(c, t, u):
    park(c); bench(c, 850)
    s = 2.3
    if u < 1.7: P, x, face = walker(60, 420, 0.0, 1.7, u, t, s, FY, run_=True)
    else:
        x = 420; b = 3 * math.sin(t * 9)
        P = ((x, FY - LEG * 0.82 * s + b), 0.7, [(x + 40 * s, FY - 52 * s), (x + 48 * s, FY - 50 * s)], [(x - 22 * s, FY), (x + 26 * s, FY)])
    r = person(c, P, t, 1, s, col=CR, belly=1.0, face=1, brow=-0.5 if u > 1.7 else 0.2, mouth='o', sweat=t * 3 if u > 1.0 else None)
    if u < 1.7: pop(c, f'0:{int(u / 1.7 * 40):02d}', r['head'][0], r['head'][1] - 90, 60, (1, 1, 1), 1, lw=8)
    else: pop(c, '0:40', r['head'][0], r['head'][1] - 90, 60, (1, 0.35, 0.35), 1, lw=8)
    lk = seg(u, 1.8, 2.0)
    l = laugher(c, t, 850, 2.0, lk)
    if lk > 0: has(c, t, l['head'][0] - 30, l['head'][1] - 70, lk)

def s_plan(c, t, u):
    park(c, RAIN)
    for q in range(60):
        r_ = rr(q); xx = r_.uniform(0, W); yy = ((t * 900 + r_.uniform(0, H)) % H)
        c.move_to(xx, yy); c.line_to(xx - 8, yy + 40); c.set_source_rgba(0.8, 0.85, 1, 0.45); c.set_line_width(2.5); c.stroke()
    s = 2.2; ph = (u / 1.4) % 1; running = ph < 0.4
    x = 80 + (u / 4.2) * 840
    P = run(x, FY, t, s, 1, 2.6) if running else walk(x, FY, t, s, 1, 1.6)
    r = person(c, P, t, 1, s, col=CR, belly=belly_of(30), face=1, brow=0.4, sweat=t * 2)
    # the interval timer
    c.save(); c.translate(W / 2, 560)
    rbox(c, -230, -80, 460, 150, 30); c.set_source_rgba(0.06, 0.06, 0.08, 0.9); c.fill()
    lab, col = ('RUN 1:00', (1, 0.55, 0.25)) if running else ('WALK 2:00', (0.5, 0.85, 1))
    font(c, 'Anton', 84); w = c.text_extents(lab)[4]; c.move_to(-w / 2, 30); c.set_source_rgb(*col); c.show_text(lab)
    c.restore()

def s_split(c, t, u):
    d = day_of(t); km = 1 + 4 * clamp((d - 31) / 200)
    c.save(); c.rectangle(0, 380, W, 760); c.clip()
    park(c, PARK, off=t * 260, fy=1080)
    s = 1.8; P = run(460, 1080, t, s, 1, 3.0 + km * 0.2)
    person(c, P, t, 1, s, col=CR, belly=belly_of(d), face=1, brow=0.4)
    for q in range(4): c.move_to(260 - q * 8, 760 + q * 50); c.line_to(160 - q * 8, 760 + q * 50); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(5); c.stroke()
    pop(c, f'{km:.1f} KM', 830, 640, 90, CR, 1, lw=10)
    font(c, 'Anton', 46); c.move_to(40, 450); c.text_path('RUNNER'); c.set_source_rgba(0, 0, 0, 0.8); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgb(*CR); c.fill()
    c.restore()
    c.save(); c.rectangle(0, 1140, W, 780); c.clip()
    park(c, PARK, fy=1800)
    bench(c, 540, 1800); l = laugher(c, t, 540, 1.8, 0.0, 1800, 1)
    pop(c, 'SAME BENCH.', 540, 1330, 80, CL, seg(u, 0.4, 0.7), lw=10)
    font(c, 'Anton', 46); c.move_to(40, 1210); c.text_path('LAUGHER'); c.set_source_rgba(0, 0, 0, 0.8); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgb(*CL); c.fill()
    c.restore()
    c.rectangle(0, 1138, W, 4); c.set_source_rgba(1, 1, 1, 0.5); c.fill()

def s_knee(c, t, u):
    park(c, ((0.03, 0.02, 0.04), (0.2, 0.07, 0.05), (0.04, 0.06, 0.04)))
    s = 2.3; d = 250
    if u < 1.8:   # limping: one slow uneven step after another, hand on the knee
        x = lerp(200, 380, u / 1.8); P = walk(x, FY, t, s, 1, 0.9 + 0.6 * (math.sin(t * 6) > 0)); P = (P[0], 0.35, P[2], P[3])
        P = with_hands(P, [knees(P, s), P[2][1]])
        r = person(c, P, t, 1, s, col=CR, belly=belly_of(d), face=1, brow=0.9, mouth='o', sweat=t * 2)
        kp = knees(P, s); glow(c, kp[0], kp[1], 120, (1, 0.15, 0.1), 0.7 * (0.6 + 0.4 * math.sin(t * 8)))
    else:
        P, x, face = walker(380, 900, 1.8, 4.2, u, t, s, FY)
        person(c, P, t, 1, s, col=CR, belly=belly_of(d), face=1, brow=0.4, mouth='smile' if u > 2.6 else None)

def s_race(c, t, u):
    fx = lerp(W / 2, 700, eio(seg(u, 2.2, 4.0))); z = lerp(1.0, 1.15, eio(seg(u, 2.2, 4.0)))
    c.save(); cam(c, z, fx, 1050, 0, t)
    park(c, ((0.01, 0.01, 0.03), (0.04, 0.04, 0.08), (0.04, 0.08, 0.05)), glow_k=0)
    for gx in (120, 960): glow(c, gx, 420, 420, (1, 1, 0.95), 0.35); c.new_path(); c.arc(gx, 420, 26, 0, TAU); c.set_source_rgb(1, 1, 0.95); c.fill()
    # crowd behind a fence
    for q in range(16):
        r_ = rr(q + 9); x = 30 + q * 68; col = (0.08, 0.08, 0.1); bob = 6 * math.sin(t * 8 + q)
        rbox(c, x - 22, FY - 250 + bob, 44, 90, 18); c.set_source_rgb(*col); c.fill(); c.new_path(); c.arc(x, FY - 270 + bob, 20, 0, TAU); c.fill()
        if q % 3 == 0:
            px_, py_ = x + 30, FY - 300 + bob + 10 * math.sin(t * 10 + q); line(c, [(x + 10, FY - 240 + bob), (px_, py_)], col, 8, outline=False)
            if (t * 3 + q * 0.37) % 1 < 0.5: glow(c, px_, py_, 40, (1, 1, 1), 0.8); c.new_path(); c.arc(px_, py_, 5, 0, TAU); c.set_source_rgb(1, 1, 1); c.fill()
    c.rectangle(0, FY - 170, W, 14); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
    # finish gate
    for px in (470, 830): c.rectangle(px - 12, FY - 640, 24, 640); c.set_source_rgb(0.2, 0.2, 0.25); c.fill()
    rbox(c, 440, FY - 700, 420, 110, 14); c.set_source_rgb(0.9, 0.2, 0.25); c.fill()
    font(c, 'Anton', 80); s_ = 'FINISH 5K'; w = c.text_extents(s_)[4]; c.move_to(650 - w / 2, FY - 615); c.set_source_rgb(1, 1, 1); c.show_text(s_)
    s = 2.3; cross = 1.9
    if u < 2.3: P, x, face = walker(-140, 760, 0.0, 2.3, u, t, s, FY, run_=True)
    else: x = 760; P = stand(x, FY, t, 'up', s); face = 0
    r = person(c, P, t, 1, s, col=CR, belly=0.2, face=face, brow=0.5, mouth='smile' if u > 2.3 else 'o')
    # the ribbon
    if u < cross: line(c, [(470, FY - 330), (830, FY - 330)], (1, 0.85, 0.2), 8, outline=False)
    else:
        k = seg(u, cross, cross + 0.6)
        line(c, [(470, FY - 330), (520, FY - 330 + 160 * k)], (1, 0.85, 0.2), 8, outline=False); line(c, [(830, FY - 330), (780, FY - 330 + 160 * k)], (1, 0.85, 0.2), 8, outline=False)
    if u > 2.5:   # medal
        nk = r['neck']; ch = chest_of(P, s)
        line(c, [(nk[0] - 18, nk[1]), (ch[0], ch[1] + 10), (nk[0] + 18, nk[1])], (0.2, 0.45, 0.95), 6, outline=False)
        c.new_path(); c.arc(ch[0], ch[1] + 22, 22, 0, TAU); c.set_source_rgb(1, 0.8, 0.2); c.fill(); glow(c, ch[0], ch[1] + 22, 80, (1, 0.85, 0.3), 0.5)
    if u > 2.0: confetti(c, t, SH[5] + 2.0, 650, 500, 70, 5, 900)
    pop(c, '31:42', 650, FY - 760, 80, CY, seg(u, 2.0, 2.3), lw=10)
    c.restore()

BOOK = [(0.95, 0.3, 0.35), (0.3, 0.55, 0.95), (1, 0.75, 0.2), (0.45, 0.8, 0.45), (0.8, 0.45, 0.95), (1, 0.5, 0.3)]

def s_ask(c, t, u):
    park(c)
    s = 2.2
    P = stand(330, FY, t, 'point' if u > 2.3 else 'side', s, face=1)
    r = person(c, P, t, 1, s, col=CR, belly=0.2, face=1, brow=0.4, mouth='smile')
    ch = chest_of(P, s); c.new_path(); c.arc(ch[0], ch[1] + 22, 20, 0, TAU); c.set_source_rgb(1, 0.8, 0.2); c.fill()
    if u < 1.4: P, x, face = walker(1200, 740, 0.0, 1.4, u, t, s, FY)
    else: P = stand(740, FY, t, 'side', s, face=-1)
    l = person(c, P, t, 3, s, col=CL, face=-1, brow=0.9 if u > 1.4 else 0.2, mouth='o' if u > 1.4 else None)
    a = seg(u, 0.1, 0.4) * (1 - seg(u, 3.4, 3.7))
    name_tag(c, 'RUNNER', r['head'][0], r['head'][1] - 80, CR, a); name_tag(c, 'LAUGHER', l['head'][0], l['head'][1] - 80, CL, a)

CAPS = [(1, 0.3, 1.7, "*RUNNER:* DAY 1. 40 SECONDS.", 'R'), (1, 1.9, 4.4, "*LAUGHER:* HAHA. LOOK AT HIM.", 'L'),
        (2, 0.3, 4.1, "DAY 30. RUN 1 MIN. *WALK* *2.*", 'R'),
        (4, 0.3, 1.8, "DAY 250. *KNEE* *PAIN.*", 'R'), (4, 1.9, 4.1, "SO HE *WALKED* *INSTEAD.*", 'R'),
        (5, 2.4, 4.9, "DAY 365. *5K.* NO STOPS.", 'R'),
        (6, 1.5, 2.6, "*LAUGHER:* CAN YOU... *TEACH* *ME?*", 'L'), (6, 2.7, 3.8, "*RUNNER:* TOMORROW. *6* *AM.*", 'R')]

def frame(c, t):
    i, u = shot_of(SH, t)
    sh = i if i < 7 else 6
    uu = u if i < 7 else t - SH[6]
    [s_hook, s_laugh, s_plan, s_split, s_knee, s_race, s_ask][sh](c, t, uu)
    bloom(c.get_target(), c, 0.3, 0.42, 130)
    ha = 1 - seg(t, SH[7], SH[7] + 0.3)
    d = day_of(t)
    topbar(c, [('THEY ', (1, 1, 1)), ('LAUGHED.', CL)], d if d <= 365 else None, k=ha)
    if i == 6: pop(c, 'THE NEXT MORNING', W / 2, 270, 60, CY, ha * seg(u, 0.1, 0.4), lw=8)
    captions(c, CAPS, i, u, lambda k: 1800 if k == 3 else 1590, COLS)
    if i == 7:
        message(c, u, [('THEY LAUGH', CL, 800, 0.2), ('AT DAY 1.', (1, 1, 1), 910, 0.4), ('THEY ASK', CR, 1090, 1.2), ('AT DAY 365.', (1, 1, 1), 1200, 1.4)])
    dips(c, t, SH[1:7])
    end_card(c, t, T, CR, cta=META['cta']); finish(c, t, T, 0.3)

def audio(path):
    mx = snd.Mixer(T)
    story_music(mx, T, SH[5], 'f', calm='piano', bpm_calm=80)
    for s0 in SH[1:7]: mx.sfx(s0 - 0.05, 'whoosh', 0.4)
    for q in range(8): mx.sfx(SH[1] + 0.1 + q * 0.2, 'step', 0.3)
    mx.sfx(SH[1] + 1.75, 'gasp', 0.5)
    for q in range(6):   # laughs: short bouncy "ha"s
        tt = SH[1] + 1.9 + q * 0.3; m = int(0.14 * SR); x = np.arange(m) / SR
        mx.put(mx.fx, tt, (np.sin(TAU * (260 + 40 * (q % 2)) * x) * np.exp(-x * 18) * 0.3 * (1 + 0.5 * np.sin(TAU * 30 * x))).astype(np.float32))
    for q in range(4): mx.sfx(SH[2] + q * 1.4, 'ding', 0.3)
    mx.sfx(SH[4] + 0.2, 'sadbone', 0.4)
    for q in range(10): mx.sfx(SH[5] + 0.1 + q * 0.2, 'step', 0.3)
    mx.sfx(SH[5] + 1.9, 'tada', 0.6); mx.sfx(SH[5] + 2.0, 'shimmer', 0.5)
    mx.sfx(SH[6] + 2.7, 'pop', 0.4)
    mx.sfx(SH[7] + 0.2, 'dundun', 0.6); mx.sfx(SH[7] + 1.2, 'shimmer', 0.5)
    mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    rain = bpf(snd.noise(n, 78), 800, 6000) * 0.05 * ((x > SH[2]) & (x < SH[3]))
    crowd = bpf(snd.noise(n, 79), 300, 2500) * 0.06 * ((x > SH[5] + 1.6) & (x < SH[6])) * np.clip((x - SH[5] - 1.6) * 3, 0, 1)
    master(mx, path, T, 0.9, (rain + crowd).astype(np.float32))
