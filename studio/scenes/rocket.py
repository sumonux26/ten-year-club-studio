"""WHO REACHES SPACE IN 1 YEAR? Three launch pads in a night desert.
Genius draws the perfect plan and never builds it, Grinder adds one part at a time, Critic comments. At the end: countdown, launch, space."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='rocket', cta='BUILD ONE PART TODAY.', topic='Three launch pads: who reaches space in 1 year?', yt_title='Who reaches space in 1 year? 🚀',
            description='Three people, three launch pads, one year. Genius has the perfect plan, Grinder builds one part at a time, Critic leaves comments. Who reaches space after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'work ethic', 'consistency', 'stickman', 'animation', 'discipline', 'mindset'])
T = 29.0; THUMB_T = 18.0
DAYS = Days(1.2, 21.4, 0.55)
GY = 1660
CX = {'G': 190, 'R': 560, 'C': 920}
COL = {'G': (0.4, 0.9, 1.0), 'R': (1.0, 0.6, 0.25), 'C': (0.75, 0.6, 1.0)}
NAMES = {'G': 'GENIUS', 'R': 'GRINDER', 'C': 'CRITIC'}
SEG = 62; DONE = 335
PARTS = ['nozzle', 'fins', 'body', 'body', 'body', 'window', 'body', 'nose']
def parts_of(d): return len(PARTS) * clamp((d - 3) / (DONE - 25))

def world(c, t, lift):
    g = cairo.LinearGradient(0, -5200, 0, GY); g.add_color_stop_rgb(0, 0.0, 0.0, 0.02); g.add_color_stop_rgb(0.6, 0.02, 0.03, 0.1); g.add_color_stop_rgb(0.85, 0.08, 0.1, 0.25); g.add_color_stop_rgb(1, 0.3, 0.2, 0.35)
    c.rectangle(-100, -5200, W + 200, GY + 5300); c.set_source(g); c.fill()
    for k in range(260):   # stars, denser higher up
        r_ = rr(k); x = r_.uniform(0, W); y = r_.uniform(-5200, GY - 300); tw = 0.5 + 0.5 * math.sin(t * r_.uniform(2, 5) + k)
        c.new_path(); c.arc(x, y, r_.uniform(1, 2.6), 0, TAU); c.set_source_rgba(1, 1, 1, (0.4 + 0.6 * tw) * (0.5 if y > 600 else 1)); c.fill()
    c.new_path(); c.arc(760, 660, 70, 0, TAU); c.set_source_rgb(0.95, 0.93, 0.85); c.fill()
    c.new_path(); c.arc(790, 640, 64, 0, TAU); c.set_source_rgb(*mix((0.08, 0.1, 0.25), (0.02, 0.03, 0.1), 0.3)); c.fill()
    glow(c, 760, 660, 200, (0.9, 0.9, 1), 0.12)
    # earth curve far above (seen at the end)
    c.new_path(); c.arc(W / 2, -4200 + 3000, 3000, math.pi * 1.1, math.pi * 1.9); c.set_source_rgba(0.3, 0.6, 1, 0.0); c.fill()
    # desert
    for k, (y0, col) in enumerate(((1450, (0.2, 0.13, 0.18)), (1530, (0.27, 0.17, 0.2)))):
        c.new_path(); c.move_to(0, GY)
        for x in range(0, W + 1, 30): c.line_to(x, y0 + 40 * math.sin(x / 200 + k * 2) + 20 * math.sin(x / 70))
        c.line_to(W, GY); c.close_path(); c.set_source_rgb(*col); c.fill()
    c.rectangle(-100, GY, W + 200, H - GY + 400); c.set_source_rgb(0.33, 0.22, 0.22); c.fill()
    for x in CX.values():   # concrete pads
        c.rectangle(x - 130, GY - 14, 260, 24); c.set_source_rgb(0.5, 0.5, 0.55); c.fill_preserve(); c.set_source_rgb(0.15, 0.15, 0.18); c.set_line_width(3); c.stroke()

def rocket(c, x, base, n, t, flame=0.0, alpha=1.0):
    """stack the built parts from the pad up; returns the top y"""
    y = base; w = 96
    for k, kind in enumerate(PARTS):
        a = clamp(n - k)
        if a <= 0: break
        c.save(); c.translate(x, y); c.scale(1, max(0.01, eout(a)))
        if kind == 'nozzle':
            c.new_path(); c.move_to(-30, 0); c.line_to(-20, -40); c.line_to(20, -40); c.line_to(30, 0); c.close_path(); c.set_source_rgb(0.4, 0.42, 0.48); h = 40
        elif kind == 'fins':
            c.new_path(); c.move_to(-w / 2, -10); c.line_to(-w / 2 - 50, 40); c.line_to(-w / 2 - 50, -10); c.line_to(-w / 2, -SEG); c.close_path()
            c.move_to(w / 2, -10); c.line_to(w / 2 + 50, 40); c.line_to(w / 2 + 50, -10); c.line_to(w / 2, -SEG); c.close_path()
            c.set_source_rgb(0.85, 0.2, 0.2); c.fill_preserve(); c.set_source_rgb(0.1, 0.05, 0.05); c.set_line_width(4); c.stroke()
            c.rectangle(-w / 2, -SEG, w, SEG); c.set_source_rgb(0.92, 0.92, 0.95); h = SEG
        elif kind == 'nose':
            c.new_path(); c.move_to(-w / 2, 0); c.curve_to(-w / 2, -60, -10, -110, 0, -130); c.curve_to(10, -110, w / 2, -60, w / 2, 0); c.close_path(); c.set_source_rgb(0.85, 0.2, 0.2); h = 130
        else:
            c.rectangle(-w / 2, -SEG, w, SEG); c.set_source_rgb(0.92, 0.92, 0.95) if k % 2 else c.set_source_rgb(0.85, 0.86, 0.9); h = SEG
        c.fill_preserve(); c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(4); c.stroke()
        if kind == 'window':
            c.new_path(); c.arc(0, -SEG / 2, 20, 0, TAU); c.set_source_rgb(0.3, 0.7, 0.95); c.fill_preserve(); c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(5); c.stroke()
        c.restore()
        y -= h * eout(a) if kind != 'nozzle' else 40 * eout(a)
    if flame > 0:
        for k in range(3):
            L = (120 + 60 * math.sin(t * 40 + k)) * flame * (1 - k * 0.25)
            c.new_path(); c.move_to(x - 26 + k * 8, base); c.curve_to(x - 30, base + L * 0.5, x - 6, base + L, x, base + L); c.curve_to(x + 6, base + L, x + 30, base + L * 0.5, x + 26 - k * 8, base)
            c.set_source_rgba(*[(1, 0.6, 0.15), (1, 0.85, 0.3), (1, 1, 0.85)][k], 0.95); c.fill()
        glow(c, x, base + 60, 260, (1, 0.6, 0.2), 0.5 * flame)
    return y

def smoke(c, x, y, t, t0):
    u = t - t0
    if u <= 0: return
    for k in range(26):
        r_ = rr(k + 9); a = r_.uniform(0, math.pi); sp = r_.uniform(120, 380) * min(u, 2.5)
        px = x + math.cos(a) * sp * 1.6; py = y - math.sin(a) * sp * 0.25 + 10; rad = 30 + 50 * min(u, 2) * r_.uniform(0.6, 1.2)
        c.new_path(); c.arc(px, py, rad, 0, TAU); c.set_source_rgba(0.85, 0.82, 0.8, 0.55 * clamp(1.6 - u / 3)); c.fill()

def frame(c, t):
    d = DAYS(t); n = parts_of(d); heads = {}
    td = DAYS.t_of(DONE); tl = td + 3.2          # countdown, then lift off
    lift = 0.0 if t < tl else 2400 * ein(seg(t, tl, tl + 3.4)) ** 0.9
    flame = seg(t, tl - 0.6, tl) if t < tl + 4 else 1
    ze = eio(seg(t, td + 0.2, td + 1.2))
    shake = 7 * seg(t, tl - 0.6, tl) * (1 - seg(t, tl + 1.5, tl + 2.5))
    camz = lerp(1.22, 1.32, ze); fx = lerp(W / 2, CX["R"], ze); fy = lerp(1250, 1280, ze) - lift
    c.save(); cam(c, camz, fx, fy, shake, t, ymin=-5200)
    world(c, t, lift)
    # Genius: draws the plan on a big board, builds only a gold nose cone, then sleeps against it
    x = CX['G']
    c.rectangle(x - 150, GY - 330, 240, 170); c.set_source_rgb(0.12, 0.25, 0.45); c.fill_preserve(); c.set_source_rgb(0.85, 0.85, 0.9); c.set_line_width(5); c.stroke()
    line(c, [(x - 120, GY - 160), (x - 130, GY)], (0.5, 0.5, 0.55), 6); line(c, [(x + 60, GY - 160), (x + 70, GY)], (0.5, 0.5, 0.55), 6)
    wr = clamp(d / 40)
    c.save(); c.rectangle(x - 150, GY - 330, 240 * wr, 170); c.clip()
    for k in range(6):
        c.move_to(x - 135, GY - 305 + k * 26); c.line_to(x - 40 + 20 * math.sin(k * 3), GY - 305 + k * 26); c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(3); c.stroke()
    c.new_path(); c.move_to(x + 30, GY - 300); c.line_to(x + 60, GY - 250); c.line_to(x + 60, GY - 190); c.line_to(x, GY - 190); c.line_to(x, GY - 250); c.close_path(); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.stroke()
    c.restore()
    nose = clamp((d - 40) / 12)
    if nose > 0:
        c.save(); c.translate(x + 40, GY - 14); c.scale(0.8, 0.8 * eout(nose)); c.new_path(); c.move_to(-48, 0); c.curve_to(-48, -60, -10, -110, 0, -130); c.curve_to(10, -110, 48, -60, 48, 0); c.close_path()
        c.set_source_rgb(1, 0.8, 0.25); c.fill_preserve(); c.set_source_rgb(0.2, 0.12, 0.02); c.set_line_width(4); c.stroke(); c.restore()
        glow(c, x + 40, GY - 60, 90, (1, 0.85, 0.3), 0.25 * nose)
    if d < 40:
        P = stand(x - 40, GY - 14, t); hip = P[0]; hand = (x - 120 + 200 * wr + 15 * math.sin(t * 9), GY - 300 + 120 * ((t * 1.7) % 1))
        r = fig(c, (hip, -0.05, [hand, (hip[0] - 28, hip[1] - 4)], P[3]), face=-1, brow=0.5, mouth='smile', rim=(0.4, 0.6, 1, 0.4))
    elif d < 70: r = fig(c, stand(x - 40, GY - 14, t, 'hips'), face=1, mouth='smile', rim=(0.4, 0.6, 1, 0.4))
    else: r = fig(c, sit(x - 40, GY - 14, t, 'floor'), face=1, eyes=False, zz=t if t < tl else None, rim=(0.4, 0.6, 1, 0.4))
    heads['G'] = r['head']
    # Critic: camping chair + laptop, typing
    x = CX['C']
    line(c, [(x - 50, GY - 14), (x + 10, GY - 70), (x + 50, GY - 14)], (0.3, 0.55, 0.4), 7); line(c, [(x - 30, GY - 70), (x + 40, GY - 70)], (0.3, 0.55, 0.4), 9)
    P = sit(x - 10, GY - 30, t, 'chair', face=-1); hip = P[0]
    typ = [(x - 50 + 6 * math.sin(t * 22), hip[1] - 10), (x - 40 + 6 * math.cos(t * 25), hip[1] - 8)]
    look_up = seg(t, tl - 0.2, tl + 0.6)
    r = fig(c, (hip, -0.1 - 0.25 * look_up, typ, P[3]), face=-1, brow=-0.6 if look_up < 0.5 else 0, mouth='o' if look_up > 0.5 else None, rim=(0.4, 0.6, 1, 0.4))
    c.save(); c.translate(x - 62, hip[1] - 14); c.rotate(0.15); c.rectangle(-34, -4, 68, 8); c.set_source_rgb(0.25, 0.25, 0.3); c.fill()
    c.rotate(-1.5); c.rectangle(-4, -2, 50, 6); c.fill(); c.restore()
    glow(c, x - 60, hip[1] - 30, 70, (0.5, 0.7, 1), 0.3)
    heads['C'] = r['head']
    # Grinder: a scaffold, welds the next part
    x = CX['R']; base = GY - 14
    smoke(c, x, base, t, tl - 0.3)
    top = rocket(c, x, base - lift, n, t, flame)
    if t < td + 0.8:
        sc_top = min(GY - 14, top + 150); ladder_x = x + 110
        line(c, [(ladder_x, GY), (ladder_x, sc_top - 40)], (0.6, 0.6, 0.65), 6); line(c, [(ladder_x + 40, GY), (ladder_x + 40, sc_top - 40)], (0.6, 0.6, 0.65), 6)
        for yy in range(int(GY - 30), int(sc_top - 40), -40): line(c, [(ladder_x, yy), (ladder_x + 40, yy)], (0.6, 0.6, 0.65), 5, outline=False)
        line(c, [(x + 60, sc_top), (ladder_x + 70, sc_top)], (0.6, 0.6, 0.65), 9)
        a, strike, ph = swing_cycle(t, 1.6)
        P = stand(ladder_x + 10, sc_top, t, face=-1); hip = P[0]; sh = (hip[0], hip[1] - TOR * 0.88)
        tool = (x + 52 + 6 * math.sin(t * 30), top + 20 + 10 * math.sin(t * 3))
        r = fig(c, (hip, -0.12, [tool, (tool[0] + 10, tool[1] + 10)], P[3]), face=-1, brow=0.8, sweat=t if 120 < d < 220 else None, rim=(1, 0.7, 0.4, 0.5))
        glow(c, tool[0] - 8, tool[1], 60, (1, 0.8, 0.4), 0.5 + 0.3 * math.sin(t * 50))
        for k in range(8):
            r_ = rr(int(t * 20) * 10 + k); u = r_.random()
            c.new_path(); c.arc(tool[0] - 10 + r_.uniform(-40, 10) * u, tool[1] + r_.uniform(0, 80) * u, 2.5, 0, TAU); c.set_source_rgba(1, 0.9, 0.5, 1 - u); c.fill()
    else:   # he is inside: a face in the window
        wy = base - lift - 40 - SEG * 5 - SEG / 2 - 2
        c.save(); c.new_path(); c.arc(x, wy, 18, 0, TAU); c.clip()
        r = fig(c, stand(x, wy + 140 * 0.4, t, s=0.4), face=0, mouth='smile', scale=0.4, shadow=None); c.restore()
    heads['R'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.28, 0.4, 120)
    c.save(); cam(c, camz, fx, fy, shake, t, ymin=-5200)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in 'GRC': chip(c, NAMES[k], CX[k], GY + 80, COL[k], a, 28, 0.5)
    mono(c, f'PARTS {int(min(n, 8))}/8', CX['R'], GY + 150, 28, (1, 1, 1), a, 0.5)
    says(c, {'G': [('MY DESIGN IS PERFECT.', 3, 34), ("I'LL BUILD IT ALL AT ONCE.", 74, 120), ('THE TIMING IS WRONG.', 230, 280)],
             'R': [('ONE PART AT A TIME.', 36, 70), ('NOBODY CLAPS FOR DAY 200.', 190, 226), ('READY.', 330, 345)],
             'C': [('THAT WILL NEVER FLY.', 122, 150), ('LOL. SCAM.', 156, 186), ('...', 290, 326)]}, d, heads, COL)
    says_t(c, {'C': [('WAIT... WHAT?', tl + 0.4, tl + 2.0)]}, t, heads, COL)
    c.restore()
    # countdown
    for k, s_ in enumerate(('3', '2', '1')):
        tk = td + 0.8 + k * 0.8; e = seg(t, tk, tk + 0.25) * (1 - seg(t, tk + 0.6, tk + 0.8))
        if e > 0: pop(c, s_, W / 2, 900, 260, (1, 1, 1), e)
    hd = 1 - seg(t, tl + 0.5, tl + 1.0)
    if hd > 0:
        c.save(); c.push_group()
        header(c, t, d, [('WHO REACHES SPACE', (1, 1, 1)), ('IN 1 YEAR?', (1, 0.6, 0.25))], 'THREE LAUNCH PADS. ONE YEAR.', (1, 0.6, 0.25), 'left', seg(t, 0.9, 1.3))
        c.pop_group_to_source(); c.paint_with_alpha(hd); c.restore()
    e = seg(t, tl + 2.0, tl + 2.4) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'GRINDER REACHED SPACE.', W / 2, 600, 76, COL['R'], e)
    end_card(c, t, T, (1, 0.6, 0.25), cta=META['cta']); finish(c, t, T, 0.5)

def audio(path):
    mx = snd.Mixer(T); td = DAYS.t_of(DONE); tl = td + 3.2
    music(mx, T, 'epic', 'em', 80, stop=td + 0.6)
    n = mx.n; x = np.arange(n) / snd.SR
    weld = bpf(snd.noise(n, 12), 2000, 8000) * (0.5 + 0.5 * np.sign(np.sin(x * 9))) * np.clip((td + 0.8 - x) * 3, 0, 1) * np.clip((x - 1.2) * 3, 0, 1) * 0.12
    for k in range(3): mx.put(mx.fx, td + 0.8 + k * 0.8, bell(880 if k < 2 else 1320, 0.25), 0.5)
    m = int(7 * snd.SR); xx = np.arange(m) / snd.SR
    roar = (lpf(snd.noise(m, 3), 400) * 2.2 + bpf(snd.noise(m, 4), 400, 3000) * 0.6) * np.minimum(1, xx / 0.5) * np.exp(-np.maximum(0, xx - 3.5) * 0.8)
    mx.put(mx.fx, tl - 0.5, roar.astype(np.float32), 1.0)
    mx.sfx(tl + 2.0, 'shimmer', 0.8); mx.sfx(T - 3.4, 'thud', 0.6)
    music_late = snd.Mixer(T); music(music_late, T, 'epic', 'c', 80, start=tl + 1.5)
    mx.mus[int((tl + 1.5) * snd.SR):] += music_late.mus[int((tl + 1.5) * snd.SR):] * 0.8
    master(mx, path, T, 1.2, weld)
