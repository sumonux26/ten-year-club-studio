"""DISCIPLINE vs EXCUSES: 365 DAYS OF PUSH-UPS. Only two this time, big, on a rooftop at golden hour
(huge low sun, long shadows, lens flare). Discipline goes from 5 to 100 a day; Excuses has a new excuse every month.
Twist: on day 365, while Discipline hits 100, Excuses finally gets down and does his first shaky push-up: his day 1."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='pushups', cta='DO ONE PUSH-UP TODAY.', topic='Discipline vs Excuses: 365 days of push-ups',
            yt_title='Discipline vs Excuses: 365 Days of Push-Ups 💪',
            description='Two people, one rooftop, one year. Discipline starts with 5 push-ups a day. Excuses always has a reason. Watch what happens on day 365. Comment 1 or 2.',
            tags=['one year challenge', 'push ups', 'discipline vs excuses', 'stickman', 'animation', 'fitness', 'motivation'])
T = 30.0; THUMB_T = 20.0
DAYS = Days(1.2, 21.6, 0.55)
FY = 1480; S = 1.45
XD, XE = 360, 800
COL = {'D': (1.0, 0.82, 0.35), 'E': (0.75, 0.62, 1.0)}
NAMES = {'D': 'DISCIPLINE', 'E': 'EXCUSES'}
EXC = ['TOO TIRED.', 'TOO BUSY.', 'MONDAY.', 'TOO HOT.', 'MY BACK.', 'NO GYM.', 'BAD WEATHER.', 'AFTER EID.', 'TOO COLD.', 'NEW YEAR.', 'NEXT MONTH.', 'TOMORROW.']
T_END = DAYS.t_of(362)
def reps(d): return int(5 + 95 * clamp((d - 1) / 350) ** 0.9)

BG = None
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, 0.22, 0.12, 0.3); g.add_color_stop_rgb(0.45, 0.85, 0.38, 0.32); g.add_color_stop_rgb(0.75, 1.0, 0.68, 0.38); g.add_color_stop_rgb(1, 1.0, 0.85, 0.55)
    c.rectangle(0, 0, W, FY); c.set_source(g); c.fill()
    glow(c, 640, 1240, 700, (1, 0.75, 0.4), 0.55)
    c.new_path(); c.arc(640, 1240, 210, 0, TAU); c.set_source_rgb(1, 0.92, 0.7); c.fill()
    r_ = rr(8)
    for layer, (base, col, hmax) in enumerate(((1330, (0.6, 0.3, 0.35), 360), (1400, (0.35, 0.16, 0.22), 300))):
        x = -20
        while x < W:
            bw = r_.uniform(50, 120); bh = r_.uniform(80, hmax)
            c.rectangle(x, base - bh, bw, FY - base + bh); c.set_source_rgb(*col); c.fill()
            if r_.random() < 0.3: line(c, [(x + bw / 2, base - bh), (x + bw / 2, base - bh - 50)], col, 3, outline=False)
            x += bw + r_.uniform(0, 14)
    # rooftop floor + parapet + water tank
    g = cairo.LinearGradient(0, FY, 0, H); g.add_color_stop_rgb(0, 0.55, 0.36, 0.3); g.add_color_stop_rgb(1, 0.25, 0.14, 0.14)
    c.rectangle(0, FY, W, H - FY); c.set_source(g); c.fill()
    for y in range(FY + 40, H, 70): c.move_to(0, y); c.line_to(W, y); c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); c.stroke()
    c.rectangle(0, FY - 30, W, 30); c.set_source_rgb(0.32, 0.18, 0.18); c.fill()
    c.rectangle(930, FY - 330, 130, 160); c.set_source_rgb(0.22, 0.12, 0.14); c.fill()
    for lx in (945, 1045): line(c, [(lx, FY - 170), (lx, FY - 30)], (0.22, 0.12, 0.14), 8, outline=False)
    s.flush(); return s

def shadow_of(c, draw, k=0.55):
    """draw the figure again as a long shadow on the roof, stretched away from the low sun"""
    c.push_group(); draw(); pat = c.pop_group()
    c.save(); c.translate(0, FY); c.transform(cairo.Matrix(1, 0, -1.1, -0.22, 0, 0)); c.translate(0, -FY)
    c.set_source_rgba(0.05, 0.0, 0.02, k); c.mask(pat); c.restore()
    c.set_source(pat); c.paint()

def pushup(x, t, hz, shaky=0.0, s=S):
    ph = (t * hz) % 1; u = 0.5 - 0.5 * math.cos(ph * TAU)       # 0 up .. 1 down
    j = shaky * math.sin(t * 40) * 4
    hip = (x, FY - (72 - 34 * u) * s + j); lean = 1.2 + 0.24 * u
    sh = (hip[0] + math.sin(lean) * TOR * 0.88 * s, hip[1] - math.cos(lean) * TOR * 0.88 * s)
    hands = [(sh[0] + 6 * s, FY), (sh[0] + 14 * s, FY)]
    reach = math.sqrt(max(0.0, (LEG * s * 0.999) ** 2 - (FY - hip[1]) ** 2))
    feet = [(x - reach, FY), (x - reach + 6 * s, FY)]
    return (hip, lean, hands, feet), u, ph

def frame(c, t):
    global BG
    if BG is None: BG = build_bg()
    d = DAYS(t); heads = {}
    ze = eio(seg(t, T_END - 0.2, T_END + 0.8)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    z = lerp(1.22, 1.5, ze); fx = lerp(W / 2 + 20, XE - 60, ze); fy = lerp(1290, FY - 140, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    c.set_source_surface(BG); c.paint()
    # birds
    for q in range(5):
        r_ = rr(q); x = (r_.uniform(0, W) + t * 50) % (W + 200) - 100; y = r_.uniform(500, 900) + 10 * math.sin(t * 2 + q); f = 10 * math.sin(t * 8 + q)
        c.move_to(x - 16, y - f); c.curve_to(x - 8, y - 6, x - 3, y - 4, x, y); c.curve_to(x + 3, y - 4, x + 8, y - 6, x + 16, y - f); c.set_source_rgba(0.2, 0.08, 0.12, 0.7); c.set_line_width(2.5); c.stroke()
    rim = (1, 0.65, 0.3, 0.7)
    # DISCIPLINE: push-ups every day, more every week
    n = reps(d); hz = 0.9 + 0.5 * clamp(d / 365)
    P, u, ph = pushup(XD, t, hz)
    box = {}
    def drawD():
        box['r'] = fig(c, P, face=1, brow=0.8, sweat=t if 60 < d < 200 else None, shadow=None, scale=S, rim=rim, mouth='smile' if d > 340 else None)
    shadow_of(c, drawD); heads['D'] = box['r']['head']
    # EXCUSES: on a plastic chair with snacks, a new excuse every month ... then, on the last day, his first push-up
    if t < T_END:
        line(c, [(XE - 60, FY), (XE - 50, FY - 70 * S), (XE + 40, FY - 70 * S), (XE + 50, FY)], (0.95, 0.95, 0.95), 7); line(c, [(XE - 50, FY - 70 * S), (XE - 64, FY - 160 * S)], (0.95, 0.95, 0.95), 7)
        def drawE():
            hip = (XE - 10, FY - 80 * S); chip_hand = (hip[0] + 50 * S, hip[1] - (50 + 26 * max(0, math.sin(t * 3))) * S)
            box['r'] = fig(c, (hip, -0.2, [chip_hand, (hip[0] + 60 * S, hip[1] - 20 * S)], [(XE + 70 * S, FY), (XE + 84 * S, FY)]), face=1, scale=S, shadow=None, rim=rim, brow=0.1)
        shadow_of(c, drawE); heads['E'] = box['r']['head']
        bx, by = XE + 74 * S, FY - 104 * S
        rbox(c, bx - 26, by - 40, 52, 56, 6); c.set_source_rgb(0.95, 0.35, 0.3); c.fill(); font(c, 'Anton', 16); c.move_to(bx - 20, by - 6); c.set_source_rgb(1, 0.9, 0.4); c.show_text('CHIPS')
        # the excuse of the month on a little sign
        ex = EXC[min(11, int(d / 30.4))]
        c.save(); c.translate(XE + 105, FY - 260); c.rotate(0.06 * math.sin(t)); line(c, [(0, 60), (0, 250)], (0.45, 0.3, 0.2), 6)
        font(c, 'Anton', 28); w = c.text_extents(ex)[4] + 26; rbox(c, -w / 2, -10, w, 70, 8); c.set_source_rgb(0.97, 0.95, 0.9); c.fill()
        c.move_to(-w / 2 + 13, 36); c.set_source_rgb(0.5, 0.3, 0.8); c.show_text(ex); c.restore()
    else:
        k = seg(t, T_END + 0.2, T_END + 1.0)
        Pe, ue, _ = pushup(XE - 40, max(0.0, t - T_END - 1.0), 0.35, shaky=1.0)
        if k < 1: Pe = blend(stand(XE - 40, FY, t, s=S), Pe, k)
        def drawE(): box['r'] = fig(c, Pe, face=1, scale=S, shadow=None, rim=rim, brow=-0.6, sweat=t, mouth='o')
        shadow_of(c, drawE); heads['E'] = box['r']['head']
    c.restore()
    # lens flare from the low sun
    sx, sy = c.user_to_device(0, 0)
    for q, (f, r_, a) in enumerate(((0.3, 40, 0.15), (0.55, 24, 0.12), (0.8, 70, 0.08))):
        fx_ = lerp(640, W / 2 + 200, f); fy_ = lerp(1240, 700, f)
        glow(c, fx_, fy_, r_ * 2, (1, 0.8, 0.5), a)
    bloom(c.get_target(), c, 0.3, 0.45, 130)
    c.save(); cam(c, z, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['D'], XD, FY + 90, COL['D'], a, 32, 0.5); chip(c, NAMES['E'], XE, FY + 90, COL['E'], a, 32, 0.5)
    # the big daily counter above Discipline
    if t < T_END + 3:
        font(c, 'Anton', 30); s = 'PUSH-UPS TODAY'; w = c.text_extents(s)[4]; c.move_to(XD - w / 2, FY - 420); c.set_source_rgba(1, 1, 1, 0.85); c.show_text(s)
        pop(c, str(n if t < T_END else 100), XD, FY - 300, 120, COL['D'], 1.0)
        pop(c, '0' if t < T_END else '1', XE, FY - 420 if t < T_END else FY - 300, 120 if t >= T_END else 80, COL['E'], seg(t, 0.8, 1.2) if t < T_END else seg(t, T_END + 2.0, T_END + 2.3))
    caps(c, {'D': [('JUST *5* TODAY.', 2, 30), ('A FEW *MORE* EACH WEEK.', 110, 160), ('*100.*', 330, 360)],
             'E': [("I'LL START WHEN I'M *READY.*", 34, 90), ('*NEXT* MONTH. FOR REAL.', 200, 250)]}, d, heads, COL, dy=-70, size=40)
    caps_t(c, {'E': [('OKAY... *ONE.*', T_END + 1.2, T_END + 2.6)]}, t, heads, COL, dy=-80, size=46)
    c.restore()
    hd = 1 - ze
    if hd > 0:
        c.push_group()
        g = cairo.LinearGradient(0, 0, 0, 420); g.add_color_stop_rgba(0, 0, 0, 0, 0.85); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.rectangle(0, 0, W, 420); c.set_source(g); c.fill()
        font(c, 'Anton', 92); parts = [('DISCIPLINE', COL['D']), (' vs ', (1, 1, 1)), ('EXCUSES', COL['E'])]
        k = seg(t, 0.1, 0.6); tw = sum(c.text_extents(p)[4] for p, _ in parts); x = W / 2 - tw / 2
        for p, col in parts: c.move_to(x, 150); c.text_path(p); c.set_source_rgba(0, 0, 0, 0.7 * k); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgba(*col, k); c.fill(); x += c.text_extents(p)[4]
        pop(c, '365 DAYS OF PUSH-UPS', W / 2, 218, 36, (1, 1, 1), seg(t, 0.4, 0.8), name='Inter', lw=6)
        font(c, 'Anton', 70); s = f'DAY {int(d)}'; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, 320); c.set_source_rgba(1, 1, 1, seg(t, 0.9, 1.3)); c.show_text(s)
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_END + 2.6, T_END + 3.0) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'DAY 365 FOR ONE.', W / 2, 500, 76, COL['D'], e); pop(c, 'DAY 1 FOR THE OTHER.', W / 2, 600, 76, COL['E'], seg(t, T_END + 2.9, T_END + 3.3) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (1, 0.82, 0.35), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'phonk', 'dm', 132)
    tt = 1.2; k = 0
    while tt < T_END:   # a breath on every push-up
        d = DAYS(tt); hz = 0.9 + 0.5 * clamp(d / 365)
        m = int(0.25 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt + 0.5 / hz, (bpf(snd.noise(m, k), 500, 2500) * np.sin(np.pi * x / 0.25) * 0.12).astype(np.float32))
        tt += 1 / hz; k += 1
    for m_ in range(1, 12): mx.sfx(DAYS.t_of(m_ * 30.4), 'paper', 0.3)
    mx.sfx(T_END - 0.1, 'shimmer', 0.6); mx.sfx(T_END + 2.0, 'ding', 0.7); mx.sfx(T_END + 2.6, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    city = lpf(snd.noise(n, 61), 300) * 0.3
    master(mx, path, T, 1.0, city.astype(np.float32))
