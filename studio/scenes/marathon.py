"""WHO RUNS A MARATHON IN 1 YEAR? A night gym with three treadmills, then race day.
All-In sprints on day one and flies off the belt, Every Day runs a bit further each week, Never Started hangs clothes on his treadmill."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='marathon', cta='RUN 1 KM TODAY.', topic='Three treadmills: who runs a marathon in 1 year?', yt_title='Who runs a marathon in 1 year? 🏃',
            description='Three treadmills, one year, one race. All-In goes max on day one, Every Day runs a little more each week, Never Started... never starts. Who crosses the finish line? Comment 1, 2 or 3.',
            tags=['one year challenge', 'running', 'fitness', 'stickman', 'animation', 'consistency', 'marathon'])
T = 28.5; THUMB_T = 15.0
DAYS = Days(1.2, 20.6, 0.6)
GY = 1560
CX = {'A': 210, 'E': 545, 'N': 880}
COL = {'A': (1.0, 0.4, 0.35), 'E': (0.45, 1.0, 0.6), 'N': (0.75, 0.6, 1.0)}
NAMES = {'A': 'ALL-IN', 'E': 'EVERY DAY', 'N': 'NEVER STARTED'}
CRASH = 6
def km(d): return 1 + 41.2 * clamp((d - 2) / 330) ** 1.1
def race_t(): return DAYS.t_of(352)

def gym(c, d, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.07, 0.07, 0.11); g.add_color_stop_rgb(1, 0.13, 0.12, 0.17); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    # windows with a city skyline (the season shows in the sky)
    sn = season(d); out = [(0.25, 0.3, 0.55), (0.2, 0.35, 0.6), (0.4, 0.25, 0.35), (0.3, 0.33, 0.45)]
    a = int(sn) % 4; b = (a + 1) % 4; u = ease(sn - int(sn))
    for k in range(4):
        x0 = 30 + k * 260; c.rectangle(x0, 520, 240, 560); c.set_source_rgb(*mix(out[a], out[b], u)); c.fill()
        r_ = rr(k)
        for q in range(5):
            bw = r_.uniform(30, 60); bh = r_.uniform(120, 380); bx = x0 + q * 50
            c.rectangle(bx, 1080 - bh, bw, bh); c.set_source_rgb(0.08, 0.08, 0.14); c.fill()
            for wy in range(int(1080 - bh + 12), 1070, 26):
                if r_.random() < 0.4: c.rectangle(bx + 8, wy, 8, 10); c.set_source_rgba(1, 0.85, 0.5, 0.8); c.fill()
        if 2.9 < sn < 3.8:
            for q in range(10):
                rq = rr(q + k * 10); yy = 520 + (rq.uniform(0, 560) + t * 50) % 560
                c.new_path(); c.arc(x0 + rq.uniform(0, 240), yy, 2.5, 0, TAU); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
        c.rectangle(x0, 520, 240, 560); c.set_source_rgb(0.3, 0.3, 0.35); c.set_line_width(10); c.stroke()
    # neon sign
    font(c, 'Anton', 70); c.move_to(W / 2 - 50, 1250); c.text_path('GYM'); c.set_source_rgba(1, 0.3, 0.5, 0.9); c.set_line_width(4); c.stroke()
    glow(c, W / 2, 1225, 200, (1, 0.3, 0.5), 0.25 + 0.05 * math.sin(t * 20))
    c.rectangle(0, GY, W, H - GY); c.set_source_rgb(0.18, 0.17, 0.2); c.fill()
    for k in range(0, W, 120): c.rectangle(k, GY, 60, H - GY); c.set_source_rgba(1, 1, 1, 0.03); c.fill()

def treadmill(c, x, t, speed, clothes=0.0):
    c.save(); c.translate(x, GY); c.scale(0.82, 0.82)
    rbox(c, -150, -40, 300, 40, 12); c.set_source_rgb(0.25, 0.25, 0.3); c.fill()
    c.save(); c.rectangle(-140, -48, 280, 12); c.clip(); c.rectangle(-140, -48, 280, 12); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    off = (t * speed * 200) % 40
    for k in range(-1, 9): c.rectangle(-140 + k * 40 - off, -48, 6, 12); c.set_source_rgb(0.35, 0.35, 0.4); c.fill()
    c.restore()
    line(c, [(120, -40), (150, -260)], (0.5, 0.5, 0.55), 10); line(c, [(150, -260), (60, -250)], (0.5, 0.5, 0.55), 8)
    rbox(c, 100, -300, 90, 50, 8); c.set_source_rgb(0.12, 0.12, 0.15); c.fill()
    c.rectangle(110, -290, 70, 30); c.set_source_rgb(*mix((0.1, 0.3, 0.2), (0.3, 1, 0.5), clamp(speed))); c.fill()
    if clothes > 0:   # the clothes rack
        cols = [(0.9, 0.3, 0.3), (0.3, 0.5, 0.9), (0.95, 0.85, 0.3), (0.3, 0.75, 0.45), (0.85, 0.85, 0.9)]
        for k in range(int(9 * clothes)):
            r_ = rr(k + 3); px = 150 - 30 - k * 8 + r_.uniform(-6, 6)
            c.save(); c.translate(px, -250); c.rotate(r_.uniform(-0.2, 0.2)); c.new_path(); c.move_to(-26, 0); c.line_to(26, 0); c.line_to(20, 90 + r_.uniform(0, 40)); c.line_to(-20, 90 + r_.uniform(0, 40)); c.close_path()
            c.set_source_rgb(*cols[k % 5]); c.fill(); c.restore()
        for k in range(int(6 * clothes)):
            r_ = rr(k + 30); c.save(); c.translate(-100 + k * 40, -50 - (k % 2) * 12); c.scale(1, 0.4); c.new_path(); c.arc(0, 0, 30, 0, TAU); c.restore(); c.set_source_rgb(*cols[(k + 2) % 5]); c.fill()
    c.restore()

def race(c, t, tr):
    """race day: a street with a finish banner and a crowd"""
    u = t - tr
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.45, 0.7, 0.95); g.add_color_stop_rgb(1, 0.95, 0.85, 0.7); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    for k in range(8):
        r_ = rr(k + 70); bx = k * 140 - 20; bh = r_.uniform(300, 700); c.rectangle(bx, GY - 160 - bh, 130, bh); c.set_source_rgb(*mix((0.55, 0.6, 0.75), (0.75, 0.75, 0.85), r_.random())); c.fill()
    for k in range(40):   # crowd behind barriers
        r_ = rr(k); x = k * 28; y = GY - 170 + r_.uniform(-6, 6) - 10 * max(0, math.sin(u * 12 + k)) * (u > 1.4)
        c.new_path(); c.arc(x, y - 40, 16, 0, TAU); c.rectangle(x - 16, y - 26, 32, 50); c.set_source_rgb(*mix((0.2, 0.2, 0.3), (0.5, 0.3, 0.4), r_.random())); c.fill()
    c.rectangle(0, GY - 130, W, 30); c.set_source_rgb(0.9, 0.9, 0.95); c.fill()
    c.rectangle(0, GY - 100, W, H); c.set_source_rgb(0.35, 0.35, 0.4); c.fill()
    for k in range(0, W, 80): c.rectangle(k + (-u * 300) % 80, GY + 40, 40, 8); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
    fx_ = 760
    line(c, [(fx_ - 260, GY), (fx_ - 260, GY - 560)], (0.85, 0.85, 0.9), 12); line(c, [(fx_ + 200, GY), (fx_ + 200, GY - 560)], (0.85, 0.85, 0.9), 12)
    rbox(c, fx_ - 280, GY - 640, 500, 110, 10); c.set_source_rgb(0.85, 0.2, 0.25); c.fill()
    font(c, 'Anton', 70); w = c.text_extents('FINISH')[4]; c.move_to(fx_ - 30 - w / 2, GY - 560); c.set_source_rgb(1, 1, 1); c.show_text('FINISH')
    font(c, 'Inter', 22); c.move_to(fx_ - 120, GY - 538); c.set_source_rgb(1, 1, 1); c.show_text('42.2 KM')
    x = lerp(-80, fx_ + 40, eout(seg(u, 0, 1.6)))
    brk = u > 1.25
    if not brk: line(c, [(fx_ - 260, GY - 120), (fx_ + 200, GY - 120)], (1, 0.85, 0.3), 5, outline=False)
    else:
        k = seg(u, 1.25, 1.7)
        line(c, [(fx_ - 260, GY - 120), (fx_ - 60, GY - 120 + 120 * k)], (1, 0.85, 0.3), 5, outline=False); line(c, [(fx_ + 200, GY - 120), (fx_ + 20, GY - 120 + 120 * k)], (1, 0.85, 0.3), 5, outline=False)
    if u < 1.6: r = fig(c, run(x, GY, t, speed=3.4), face=1, brow=0.6, mouth='smile')
    else:
        r = fig(c, stand(x, GY, t, 'up'), face=0, mouth='smile')
        hx, hy = r['neck']; line(c, [(hx - 16, hy), (hx, hy + 50), (hx + 16, hy)], (0.2, 0.4, 0.9), 4, outline=False)
        c.new_path(); c.arc(hx, hy + 62, 14, 0, TAU); c.set_source_rgb(1, 0.82, 0.25); c.fill(); glow(c, hx, hy + 62, 50, (1, 0.8, 0.3), 0.5)
    confetti(c, t, tr + 1.3, x, GY - 500, 70, 11, 900)
    return r

def frame(c, t):
    d = DAYS(t); heads = {}; tr = race_t()
    wipe = seg(t, tr - 0.35, tr)
    c.save()
    if t < tr:
        cam(c, 1.12, W / 2, 1200, 0, t)
        gym(c, d, t)
        # All-In: max speed on day one, flies off the back, then a cast and crutches
        x = CX['A']
        if d < CRASH:
            treadmill(c, x, t, 2.2); r = fig(c, run(x - 20, GY - 40, t, speed=6.0), face=1, brow=0.5, mouth='o', sweat=t)
        elif d < CRASH + 4:
            treadmill(c, x, t, 2.2 * (1 - seg(d, CRASH, CRASH + 4))); u = seg(d, CRASH, CRASH + 3)
            hx = lerp(x - 20, x - 300, u); hy = lerp(GY - 40, GY, u) - 160 * math.sin(u * math.pi)
            P = (( hx, hy - LEG * 0.6), -1.2 * u, [(hx - 60, hy - 80), (hx + 60, hy - 120)], [(hx + 60, hy - 40), (hx + 90, hy - 10)])
            r = fig(c, P, face=1, mouth='o', brow=-1)
        else:
            treadmill(c, x, t, 0)
            line(c, [(x - 140, GY - 70), (x + 20, GY - 70)], (0.45, 0.32, 0.2), 12)
            P = sit(x - 70, GY - 70, t); r = fig(c, P, face=1, brow=-0.6, mouth='sad' if d < 120 else None)
            fx_, fy_ = P[3][1]; rbox(c, fx_ - 36, fy_ - 30, 52, 32, 8); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve(); c.set_source_rgb(0.2, 0.2, 0.25); c.set_line_width(3); c.stroke()
            line(c, [(x + 60, GY), (x + 30, GY - 170)], (0.7, 0.7, 0.75), 6)
        heads['A'] = r['head']
        # Every Day: a little further each week
        x = CX['E']; sp = 0.5 + 0.5 * clamp(d / 300)
        treadmill(c, x, t, sp)
        r = fig(c, run(x - 20, GY - 40, t, speed=2.4 + 1.2 * sp), face=1, brow=0.6, sweat=t if d < 150 else None)
        heads['E'] = r['head']
        # Never Started: shoes, then the treadmill becomes a clothes rack
        x = CX['N']; cl = seg(d, 40, 300)
        treadmill(c, x, t, 0, cl)
        if d < 40:
            P = stand(x - 160, GY, t, 'hips'); r = fig(c, P, face=1, mouth='smile')
            for k in (-1, 1): rbox(c, x - 160 + k * 24 - 16, GY - 12, 34, 14, 6); c.set_source_rgb(1, 0.3, 0.6); c.fill()
        else:
            P = stand(x - 150, GY, t, 'phone'); hip = P[0]; P = (hip, 0.12, P[2], P[3])
            r = fig(c, P, face=1, brow=0.0)
            px, py = r['hands'][0]; rbox(c, px - 6, py - 24, 16, 28, 4); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
        heads['N'] = r['head']
    else:
        cam(c, lerp(1.0, 1.3, eio(seg(t, tr, tr + 1.6))), lerp(W / 2, 700, eio(seg(t, tr, tr + 1.6))), 1300, 0, t)
        r = race(c, t, tr); heads['E'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.25, 0.35, 130)
    if t < tr:
        c.save(); cam(c, 1.12, W / 2, 1200, 0, t)
        a = seg(t, 0.6, 1.0)
        for k in 'AEN': chip(c, NAMES[k], CX[k], GY + 80, COL[k], a, 26, 0.5)
        mono(c, f'LONGEST RUN {km(d):4.1f} KM', CX['E'], GY + 140, 26, (1, 1, 1), a, 0.5)
        says(c, {'A': [("LET'S GOOO!!!", 1, CRASH), ('I OVERDID IT.', 14, 44), ("I'M A SPRINTER ANYWAY.", 150, 200)],
                 'E': [('ONE MORE KM THAN LAST WEEK.', 46, 90), ('NOT FAST. JUST EVERY DAY.', 210, 260)],
                 'N': [('NEW YEAR, NEW SHOES!', 1, 36), ("I'LL START WHEN IT'S WARMER.", 92, 146), ('GREAT CLOTHES RACK.', 262, 320)]}, d, heads, COL, dy=-50)
        c.restore()
        header(c, t, d, [('WHO RUNS A MARATHON ', (1, 1, 1)), ('IN 1 YEAR?', (0.45, 1.0, 0.6))], 'THREE TREADMILLS. ONE RACE DAY.', (0.45, 1.0, 0.6), 'calendar', seg(t, 0.9, 1.3))
    else:
        pop(c, 'RACE DAY', W / 2, 260, 96, (1, 1, 1), seg(t, tr, tr + 0.4) * (1 - seg(t, T - 3.6, T - 3.3)))
        e = seg(t, tr + 1.7, tr + 2.1) * (1 - seg(t, T - 3.6, T - 3.3))
        if e > 0: pop(c, 'EVERY DAY FINISHED.', W / 2, 420, 84, COL['E'], e)
    if 0 < wipe < 1 or (t >= tr and t < tr + 0.35):   # a white flash between the gym and race day
        k = wipe if t < tr else 1 - seg(t, tr, tr + 0.35); c.set_source_rgba(1, 1, 1, k); c.paint()
    end_card(c, t, T, (0.45, 1.0, 0.6), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T); tr = race_t()
    music(mx, T, 'trap', 'c', 92, stop=tr - 0.4)
    late = snd.Mixer(T); music(late, T, 'epic', 'c', 92, start=tr)
    s0 = int(tr * snd.SR); mx.mus[s0:] += late.mus[s0:]
    steps = [tt for tt in np.arange(1.2, tr, 1 / 3.4)]
    hits(mx, steps, 'step', 0.18)
    tc = DAYS.t_of(CRASH); mx.sfx(tc, 'boing', 0.5); mx.sfx(tc + 0.25, 'thud', 0.8)
    mx.sfx(tr - 0.35, 'whoosh', 0.7); mx.sfx(tr + 1.3, 'tada', 0.7)
    n = mx.n; x = np.arange(n) / snd.SR
    hum = (np.sin(TAU * 60 * x) * 0.05 + lpf(snd.noise(n, 2), 200) * 0.3) * (x < tr)
    crowd = bpf(snd.noise(n, 7), 300, 3000) * np.clip((x - tr - 1.2) * 2, 0, 1) * np.clip((T - 3.5 - x), 0, 1) * 0.6
    master(mx, path, T, 1.0, (hum + crowd).astype(np.float32))
