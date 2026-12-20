"""WHO FLIES IN 1 YEAR? A paper-cutout meadow. Doer sews one patch of a hot-air balloon a day,
Talker talks about flying, Watcher watches from the fence. At the end the balloon fills and rises into the clouds."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='balloon', cta='SEW ONE PATCH TODAY.', topic='A balloon made by hand: who flies in 1 year?', yt_title='Who flies in 1 year? 🎈',
            description='One meadow, one year. Talker talks about flying, Doer sews one patch a day, Watcher just watches. Who is in the sky after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'doers vs talkers', 'consistency', 'stickman', 'animation', 'discipline', 'mindset'])
T = 28.5; THUMB_T = 23.0
DAYS = Days(1.2, 21.8, 0.6)
GY = 1600
COL = {'T': (1.0, 0.6, 0.3), 'D': (0.4, 0.85, 1.0), 'W': (0.8, 0.6, 1.0)}
NAMES = {'T': 'TALKER', 'D': 'DOER', 'W': 'WATCHER'}
PATCH = 24; SEWN = 300; DONE = 330
PCOL = [(0.95, 0.35, 0.35), (1.0, 0.8, 0.3), (0.35, 0.75, 0.95), (0.5, 0.85, 0.5), (0.95, 0.55, 0.8), (1.0, 0.95, 0.85)]
BX = 560
GRAIN = None

def paper_shadow(c, draw, dx=8, dy=10, a=0.22):
    c.save(); c.translate(dx, dy); draw(); c.set_source_rgba(0, 0, 0, a); c.fill(); c.restore()
    draw()

def world(c, d, t, lift):
    sn = season(d); i = int(sn) % 4; j = (i + 1) % 4; u = ease(sn - int(sn))
    skies = [(0.62, 0.85, 0.95), (0.55, 0.8, 1.0), (0.98, 0.8, 0.62), (0.8, 0.86, 0.95)]
    g = cairo.LinearGradient(0, -3000, 0, GY); g.add_color_stop_rgb(0, 0.3, 0.5, 0.85); g.add_color_stop_rgb(0.7, *mix(skies[i], skies[j], u)); g.add_color_stop_rgb(1, 1, 0.97, 0.9)
    c.rectangle(-100, -3000, W + 200, GY + 3100); c.set_source(g); c.fill()
    c.new_path(); c.arc(220, 560, 70, 0, TAU); c.set_source_rgb(1, 0.9, 0.55); c.fill()
    for k in range(12):   # paper clouds at many heights (the balloon passes them)
        r_ = rr(k + 4); x = (r_.uniform(0, W) + t * r_.uniform(6, 16)) % (W + 400) - 200; y = r_.uniform(-2600, 900)
        def cl(x=x, y=y, r_=r_):
            c.new_path()
            for q in range(4): c.arc(x + q * 55 - 80, y - abs(q - 1.5) * 22, 55 - abs(q - 1.5) * 10, 0, TAU); c.new_sub_path()
            c.rectangle(x - 135, y - 10, 220, 40)
        paper_shadow(c, cl, 6, 8, 0.12); c.set_source_rgb(1, 1, 1); c.fill()
    grass = [(0.55, 0.82, 0.45), (0.42, 0.72, 0.35), (0.8, 0.7, 0.35), (0.92, 0.94, 0.97)]
    gc = mix(grass[i], grass[j], u)
    for k, (y0, dk) in enumerate(((1330, 0.8), (1440, 0.9))):
        def hill(y0=y0, k=k):
            c.new_path(); c.move_to(-50, H)
            for x in range(-50, W + 60, 40): c.line_to(x, y0 + 70 * math.sin(x / 220 + k * 2.4))
            c.line_to(W + 50, H); c.close_path()
        paper_shadow(c, hill, 0, -8, 0.1); c.set_source_rgb(*(v * dk for v in gc)); c.fill()
    def ground():
        c.rectangle(-50, GY, W + 100, H - GY + 50)
    paper_shadow(c, ground, 0, -10, 0.12); c.set_source_rgb(*gc); c.fill()
    # fence on the right for Watcher
    for k in range(5): line(c, [(730 + k * 60, GY + 4), (730 + k * 60, GY - 110)], (0.95, 0.92, 0.85), 10)
    line(c, [(710, GY - 90), (990, GY - 90)], (0.95, 0.92, 0.85), 9); line(c, [(710, GY - 45), (990, GY - 45)], (0.95, 0.92, 0.85), 9)
    # bench on the left for Talker
    line(c, [(150, GY - 60), (340, GY - 60)], (0.6, 0.4, 0.25), 12); line(c, [(170, GY), (170, GY - 60)], (0.6, 0.4, 0.25), 8); line(c, [(320, GY), (320, GY - 60)], (0.6, 0.4, 0.25), 8)

def quilt(c, n, t):
    """the patches laid flat on the grass, a few more each week"""
    for k in range(int(n) + 1):
        a = clamp(n - k)
        if a <= 0: break
        col_, row = k % 8, k // 8
        x = BX - 200 + col_ * 50; y = GY + 6 + row * 24
        c.save(); c.translate(x + 23, y + 11); c.scale(eout(a), eout(a))
        c.rectangle(-23, -11, 46, 22); c.set_source_rgb(*PCOL[k % 6]); c.fill_preserve(); c.set_source_rgba(0.2, 0.15, 0.1, 0.8); c.set_line_width(2); c.set_dash([5, 4]); c.stroke(); c.set_dash([])
        c.restore()

def balloon(c, x, base, inf, t, burn):
    """inf 0..1: from a heap to a full balloon above a basket at base"""
    R = 190 * (0.25 + 0.75 * ease(inf)); cy = base - 120 - R * 1.25 * ease(inf) - 40
    sq = lerp(0.35, 1.0, ease(inf))
    def env():
        c.new_path(); c.save(); c.translate(x, cy); c.scale(1, sq)
        c.move_to(0, R * 1.55); c.curve_to(-R * 0.35, R * 1.2, -R, R * 0.6, -R, 0); c.arc(0, 0, R, math.pi, TAU)
        c.curve_to(R, R * 0.6, R * 0.35, R * 1.2, 0, R * 1.55); c.restore(); c.close_path()
    paper_shadow(c, env, 10, 12, 0.22); c.save(); env(); c.clip()
    for k in range(-6, 7):
        c.rectangle(x + k * R / 3, cy - R - 20, R / 3, R * 3); c.set_source_rgb(*PCOL[(k + 6) % 6]); c.fill()
    c.restore(); env(); c.set_source_rgba(0.15, 0.1, 0.08, 0.9); c.set_line_width(4); c.stroke()
    if inf > 0.6:
        for k in (-1, 1): line(c, [(x + k * 18, cy + R * 1.55 * sq - 6), (x + k * 40, base - 80)], (0.4, 0.3, 0.2), 3, outline=False)
        if burn > 0:
            for k in range(3):
                L = (40 + 14 * math.sin(t * 30 + k)) * burn; c.new_path(); c.move_to(x - 12, base - 84); c.curve_to(x - 10, base - 84 - L * 0.6, x, base - 84 - L, x, base - 84 - L); c.curve_to(x, base - 84 - L, x + 10, base - 84 - L * 0.6, x + 12, base - 84)
                c.set_source_rgba(1, 0.6 + 0.15 * k, 0.2, 0.9); c.fill()
            glow(c, x, base - 110, 120, (1, 0.6, 0.2), 0.5 * burn)

def basket(c, x, base):
    def b(): rbox(c, x - 46, base - 80, 92, 70, 10)
    paper_shadow(c, b, 6, 8, 0.2); c.set_source_rgb(0.7, 0.5, 0.28); c.fill_preserve(); c.set_source_rgb(0.3, 0.2, 0.1); c.set_line_width(4); c.stroke()
    for k in range(3): c.move_to(x - 46, base - 60 + k * 18); c.line_to(x + 46, base - 60 + k * 18); c.set_line_width(2); c.stroke()

def frame(c, t):
    global GRAIN
    if GRAIN is None: GRAIN = grain_surface(7)
    d = DAYS(t); heads = {}
    td = DAYS.t_of(DONE); t_inf = DAYS.t_of(SEWN)
    rise = ein(seg(t, td + 0.6, td + 4.6)) * 2200
    ze = eio(seg(t, t_inf, t_inf + 1.2)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    camz = lerp(1.25, 1.3, ze); fx = lerp(W / 2, BX, ze); fy = lerp(1250, 1250, ze) - rise * 0.9
    c.save(); cam(c, camz, fx, fy, 0, t, ymin=-3000)
    world(c, d, t, rise)
    n = PATCH * clamp((d - 3) / (SEWN - 3))
    inf = seg(d, SEWN + 4, DONE - 2)
    if inf <= 0: quilt(c, n, t)
    # Talker: on the bench, talking big, a pilot hat, a phone
    P = sit(240, GY - 60, t, 'phone' if d > 60 else 'chair'); hip = P[0]
    if d < 60:
        g = 30 * math.sin(t * 5)
        P = (hip, P[1], [(hip[0] + 50, hip[1] - 70 - g), (hip[0] - 30, hip[1] - 60 + g)], P[3])
    r = fig(c, P, face=1, mouth='o' if d < 60 and (t * 3) % 1 < 0.5 else None, brow=0.2)
    hx, hy = r['head']
    if d > 120:   # a fancy pilot hat he bought instead
        c.new_path(); c.save(); c.translate(hx, hy - 16); c.scale(1, 0.55); c.arc(0, 0, 30, math.pi, TAU); c.restore(); c.close_path(); c.set_source_rgb(0.5, 0.32, 0.18); c.fill()
        c.rectangle(hx - 28, hy - 20, 56, 8); c.set_source_rgb(0.3, 0.6, 0.85); c.fill()
    if d > 60:
        px, py = r['hands'][0]; rbox(c, px - 6, py - 24, 16, 28, 4); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    heads['T'] = r['head']
    # Watcher: sits on the fence with binoculars
    P = sit(860, GY - 90, t, 'chair', face=-1); hip = P[0]; eye = (hip[0] - 30, hip[1] - TOR - 30)
    look = seg(t, td + 0.6, td + 1.8)
    eye = (eye[0], eye[1] - 30 * look)
    r = fig(c, (hip, -0.05 - 0.2 * look, [eye, (eye[0] + 10, eye[1] + 4)], [(hip[0] - 40, GY - 20), (hip[0] - 30, GY - 22)]), face=-1, brow=0.1, mouth='o' if look > 0.5 else None)
    for k in (0, 1):
        c.new_path(); c.arc(eye[0] - 8, eye[1] - 6 + k * 14, 8, 0, TAU); c.set_source_rgb(0.15, 0.15, 0.18); c.fill()
    heads['W'] = r['head']
    # Doer: sews (needle hand goes up and down), then inflates and flies
    if d < SEWN + 2:
        k = int(n) % 24; col_, row = k % 8, k // 8
        tx, ty = BX - 200 + col_ * 50 + 23, GY + 6 + row * 24
        P = sit(tx - 70, GY, t, 'floor'); hip = P[0]
        st = (t * 2.2) % 1; nd = (tx, ty - 10 - 50 * math.sin(st * math.pi))
        r = fig(c, (hip, 0.25, [nd, (tx - 10, ty - 6)], P[3]), face=1, brow=0.6, sweat=t if 150 < d < 230 else None)
        line(c, [nd, (tx, ty - 6)], (0.95, 0.3, 0.3), 2, outline=False)
        c.new_path(); c.move_to(nd[0], nd[1] - 2); c.line_to(nd[0] + 2, nd[1] - 18); c.set_source_rgb(0.7, 0.72, 0.78); c.set_line_width(3); c.stroke()
    else:
        base = GY - 4 - rise
        balloon(c, BX, base, max(0.02, inf), t, 1.0 if d > SEWN + 4 else 0)
        P = stand(BX - 6, base + 6, t, 'wave' if rise > 10 else 'side', face=0)
        r = fig(c, P, face=0, mouth='smile', shadow=None)
        basket(c, BX, base)
    heads['D'] = r['head']
    c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_SOFT_LIGHT); c.scale(2, 2); c.set_source_surface(GRAIN); c.paint_with_alpha(0.35); c.restore()
    bloom(c.get_target(), c, 0.12, 0.18, 170)
    c.save(); cam(c, camz, fx, fy, 0, t, ymin=-3000)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['T'], 250, GY + 120, COL['T'], a, 26, 0.5); chip(c, NAMES['D'], BX, GY + 120, COL['D'], a, 26, 0.5); chip(c, NAMES['W'], 850, GY + 120, COL['W'], a, 26, 0.5)
    mono(c, f'PATCHES {int(min(n, 24))}/24', BX, GY + 190, 28, (1, 1, 1), a, 0.5)
    says(c, {'T': [("I'M GONNA FLY ONE DAY!", 2, 28), ('WATCHING A VIDEO ON IT.', 62, 100), ('BOUGHT THE HAT. NEXT, THE BALLOON.', 124, 170), ('I COULD DO THAT TOO.', 300, 330)],
             'D': [('ONE PATCH A WEEK.', 30, 60), ('NO SHORTCUT FOR STITCHES.', 175, 215), ("LET'S GO.", 316, 334)],
             'W': [('INTERESTING...', 102, 122), ('LET ME KNOW HOW IT GOES.', 220, 270)]}, d, heads, COL)
    says_t(c, {'W': [('...WOW.', td + 1.4, td + 2.8)]}, t, heads, COL)
    c.restore()
    header(c, t, d, [('WHO FLIES ', (1, 1, 1)), ('IN 1 YEAR?', (0.4, 0.85, 1.0))], 'ONE MEADOW. ONE BALLOON TO SEW.', (0.4, 0.85, 1.0), 'calendar', seg(t, 0.9, 1.3), month0=3)
    e = seg(t, td + 2.6, td + 3.0) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'DOER IS FLYING.', W / 2, 1500, 86, COL['D'], e)
    end_card(c, t, T, (0.4, 0.85, 1.0), cta=META['cta']); finish(c, t, T, 0.35)

def audio(path):
    mx = snd.Mixer(T); td = DAYS.t_of(DONE); ti = DAYS.t_of(SEWN + 4)
    music(mx, T, 'pluck', 'f', 88)
    hits(mx, [tt for tt in np.arange(1.5, DAYS.t_of(SEWN), 1 / 2.2)], 'tap', 0.12)
    m = int((td - ti + 1) * snd.SR); x = np.arange(m) / snd.SR
    burner = bpf(snd.noise(m, 9), 200, 1800) * (0.6 + 0.4 * (np.sin(x * 7) > 0)) * 0.5
    mx.put(mx.fx, ti, burner.astype(np.float32), 0.8)
    mx.sfx(td + 0.6, 'whoosh', 0.6); mx.sfx(td + 2.6, 'tada', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; birds = np.zeros(n, np.float32)
    for k in range(10):
        r_ = rr(k + 3); t0 = r_.uniform(1, T - 4); m = int(0.16 * snd.SR); xx = np.arange(m) / snd.SR
        s0 = int(t0 * snd.SR); ch = np.sin(TAU * np.cumsum(2600 + 1200 * np.sin(xx * 70)) / snd.SR) * np.exp(-xx * 20) * 0.08
        birds[s0:s0 + m] += ch[:max(0, min(m, n - s0))].astype(np.float32)
    master(mx, path, T, 1.0, birds)
