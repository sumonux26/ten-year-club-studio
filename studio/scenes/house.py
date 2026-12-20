"""WHO HAS A HOME IN 1 YEAR? A field in perspective: three plots at different depths.
Big Talk starts a mansion and stops, Small Steps lays bricks every day, Waiting waits for prices to drop. A storm comes at the end."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='house', cta='LAY ONE BRICK TODAY.', topic='Three plots of land: who has a home in 1 year?', yt_title='Who has a home in 1 year? 🏠',
            description='Three plots, one year, and a storm coming. Big Talk plans a mansion, Small Steps lays bricks every day, Waiting waits for the right time. Who has a roof after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'small steps', 'consistency', 'stickman', 'animation', 'discipline', 'mindset'])
T = 28.5; THUMB_T = 20.0
DAYS = Days(1.2, 23.0, 0.6)
HZ = 1010                                     # horizon
COL = {'B': (1.0, 0.6, 0.3), 'S': (0.4, 0.85, 1.0), 'W': (0.75, 0.6, 1.0)}
NAMES = {'B': 'BIG TALK', 'S': 'SMALL STEPS', 'W': 'WAITING'}
# plots: (x, ground y, scale)
PB, PW, PS = (790, 1300, 0.76), (250, 1270, 0.72), (560, 1730, 1.05)
STORM = 345
BW, BH = 44, 22                              # brick size at scale 1

def stormy(d): return seg(d, STORM, STORM + 6)
def rainy(d): return max(seg(d, 100, 104) * (1 - seg(d, 126, 130)), stormy(d))

def world(c, d, t):
    st = stormy(d); rn = rainy(d)
    top = mix(mix((0.35, 0.62, 0.95), (0.45, 0.5, 0.6), rn * 0.7), (0.08, 0.09, 0.16), st)
    bot = mix(mix((0.85, 0.93, 1.0), (0.7, 0.72, 0.78), rn * 0.7), (0.2, 0.22, 0.3), st)
    g = cairo.LinearGradient(0, 0, 0, HZ); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.rectangle(0, 0, W, HZ + 2); c.set_source(g); c.fill()
    if st < 1:
        glow(c, 240, 520, 260, (1, 0.95, 0.75), 0.4 * (1 - st) * (1 - rn * 0.6))
    for k in range(6):
        r_ = rr(k + 3); x = (r_.uniform(0, W) + t * r_.uniform(12, 30)) % (W + 500) - 250; y = r_.uniform(420, 800)
        c.save(); c.translate(x, y); c.scale(1, 0.4)
        for q in range(5): c.new_path(); c.arc(q * 60 - 120, -abs(q - 2) * 26, 85 - abs(q - 2) * 14, 0, TAU)
        cc = mix((1, 1, 1), (0.35, 0.37, 0.45), max(rn * 0.8, st)); c.set_source_rgba(*cc, 0.8); c.fill(); c.restore()
    # distant town + hills
    c.new_path(); c.move_to(0, HZ)
    for x in range(0, W + 1, 30): c.line_to(x, HZ - 40 - 30 * math.sin(x / 140) - 15 * math.sin(x / 50))
    c.line_to(W, HZ); c.close_path(); c.set_source_rgb(*mix((0.45, 0.62, 0.5), (0.12, 0.16, 0.18), st)); c.fill()
    # ground with perspective rows
    gg = cairo.LinearGradient(0, HZ, 0, H); gg.add_color_stop_rgb(0, *mix((0.5, 0.72, 0.38), (0.15, 0.22, 0.17), st)); gg.add_color_stop_rgb(1, *mix((0.32, 0.58, 0.26), (0.08, 0.14, 0.1), st))
    c.rectangle(0, HZ, W, H - HZ); c.set_source(gg); c.fill()
    for k in range(1, 14):
        y = HZ + (H - HZ) * (k / 14) ** 1.8; c.move_to(0, y); c.line_to(W, y); c.set_source_rgba(0, 0, 0, 0.05); c.set_line_width(2); c.stroke()
    for k in range(-8, 9):
        c.move_to(W / 2 + k * 30, HZ); c.line_to(W / 2 + k * 260, H); c.set_source_rgba(0, 0, 0, 0.04); c.set_line_width(2); c.stroke()
    for (x, y, s) in (PB, PW, PS):   # dirt plots
        c.save(); c.translate(x, y + 6 * s); c.scale(1, 0.22); c.new_path(); c.arc(0, 0, 230 * s, 0, TAU); c.restore()
        c.set_source_rgba(*mix((0.5, 0.38, 0.25), (0.2, 0.15, 0.1), st), 0.9); c.fill()

def bricks(c, x, gy, s, n_rows, width_b, frac, col=(0.75, 0.35, 0.25), vines=0.0):
    """a front wall of bricks, centred on x; n_rows full rows + frac of the next"""
    bw, bh = BW * s, BH * s; x0 = x - width_b * bw / 2
    rows = int(n_rows) + (1 if frac > 0 else 0)
    for r in range(rows):
        n = width_b if r < int(n_rows) else int(width_b * frac)
        off = (bw / 2) if r % 2 else 0
        for k in range(n):
            bx = x0 + k * bw + off; by = gy - (r + 1) * bh
            if bx + bw > x0 + width_b * bw + 1: continue
            rr_ = rr(r * 31 + k); cc = tuple(v * rr_.uniform(0.85, 1.08) for v in col)
            c.rectangle(bx + 1, by + 1, bw - 2, bh - 2); c.set_source_rgb(*cc); c.fill_preserve(); c.set_source_rgba(0.2, 0.08, 0.05, 0.9); c.set_line_width(1.6 * s); c.stroke()
    if vines > 0:
        for k in range(6):
            r_ = rr(k + 70); vx = x0 + r_.uniform(0, width_b * bw); top = gy - rows * bh * vines
            pts = [(vx + 8 * math.sin(q), gy - q * 10 * s) for q in range(int((gy - top) / (10 * s)))]
            if len(pts) > 1: line(c, pts, (0.3, 0.6, 0.25), 4 * s, outline=False)

def house(c, d, t):
    x, gy, s = PS; width_b = 8; wall_rows = 11
    rows = clamp((d - 3) / 245) * wall_rows; full = int(rows); frac = rows - full
    bricks(c, x, gy, s, full, width_b, frac)
    bw, bh = BW * s, BH * s; x0 = x - width_b * bw / 2; x1 = x0 + width_b * bw; top = gy - wall_rows * bh
    # windows and door show up as the wall passes them
    lit = seg(d, 320, 326)
    for wx in (x0 + 1.2 * bw, x1 - 2.8 * bw):
        if rows > 7:
            c.rectangle(wx, gy - 7.5 * bh, 1.6 * bw, 3.5 * bh); c.set_source_rgb(*mix((0.2, 0.3, 0.4), (1.0, 0.82, 0.45), lit)); c.fill_preserve(); c.set_source_rgb(0.15, 0.1, 0.07); c.set_line_width(5); c.stroke()
            c.move_to(wx + 0.8 * bw, gy - 7.5 * bh); c.line_to(wx + 0.8 * bw, gy - 4 * bh); c.stroke()
            if lit: glow(c, wx + 0.8 * bw, gy - 5.7 * bh, 160, (1, 0.75, 0.4), 0.45 * lit)
    if rows > 5:
        c.rectangle(x - 0.8 * bw, gy - 5 * bh, 1.6 * bw, 5 * bh); c.set_source_rgb(0.45, 0.28, 0.16); c.fill_preserve(); c.set_source_rgb(0.15, 0.1, 0.07); c.set_line_width(5); c.stroke()
    # roof tiles row by row
    rf = clamp((d - 250) / 65)
    if rf > 0:
        nrows = 6
        for r in range(int(rf * nrows) + 1):
            u = min(1, rf * nrows - r)
            if u <= 0: break
            y = top - r * 26 * s; half = (x1 - x0) / 2 + 40 * s - r * ((x1 - x0) / 2 + 40 * s) / nrows
            c.rectangle(x - half * u, y - 26 * s, 2 * half * u, 26 * s); c.set_source_rgb(*mix((0.55, 0.2, 0.18), (0.4, 0.12, 0.12), r % 2)); c.fill_preserve()
            c.set_source_rgb(0.15, 0.06, 0.05); c.set_line_width(2.5); c.stroke()
        if rf >= 1:   # chimney with a little smoke
            c.rectangle(x1 - 60 * s, top - 150 * s, 34 * s, 70 * s); c.set_source_rgb(0.6, 0.3, 0.22); c.fill()
            for k in range(5):
                u = (t * 0.4 + k / 5) % 1; c.new_path(); c.arc(x1 - 43 * s + 20 * math.sin(u * 5), top - 160 * s - u * 200, 10 + 20 * u, 0, TAU); c.set_source_rgba(0.8, 0.8, 0.85, 0.4 * (1 - u)); c.fill()
    return rows, x0, x1, top

def frame(c, t):
    d = DAYS(t); heads = {}; st = stormy(d)
    t_st = DAYS.t_of(STORM)
    ze = eio(seg(t, t_st + 0.4, t_st + 1.6)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    flash = 0.0
    for tf in (t_st + 1.0, t_st + 2.6, t_st + 3.8):
        flash = max(flash, math.exp(-max(0, t - tf) * 10) * (t > tf))
    shake = 6 * flash
    camz = lerp(1.15, 1.35, ze); camx = lerp(W / 2, 580, ze); camy = lerp(1085, 1480, ze)
    c.save(); cam(c, camz, camx, camy, shake, t)
    world(c, d, t)
    # Waiting (back left): sits in an armchair with a newspaper
    x, gy, s = PW
    c.save(); c.translate(x - 6 * s, gy); rbox(c, -50 * s, -90 * s, 100 * s, 90 * s, 14 * s); c.set_source_rgb(0.45, 0.35, 0.55); c.fill(); c.restore()
    r = fig(c, sit(x - 20 * s, gy, t, 'chair', s=s), face=1, brow=-0.4, scale=s, shadow=None)
    hx, hy = r['hands'][0]; c.save(); c.translate(hx, hy - 40 * s); c.rotate(-0.1); c.rectangle(-30 * s, -40 * s, 60 * s, 44 * s); c.set_source_rgb(0.92, 0.92, 0.88); c.fill(); c.restore()
    if st > 0:   # a flimsy umbrella that flips in the storm
        flip = seg(d, STORM + 8, STORM + 12)
        line(c, [(x + 30 * s, gy - 30 * s), (x + 30 * s, gy - 200 * s)], (0.2, 0.2, 0.2), 4 * s)
        c.new_path(); c.save(); c.translate(x + 30 * s, gy - 200 * s); c.scale(1, 1 - 2 * flip); c.arc(0, 0, 80 * s, math.pi, TAU); c.restore(); c.close_path(); c.set_source_rgba(0.75, 0.6, 1.0, 0.95); c.fill()
    heads['W'] = r['head']
    # Big Talk (back right): starts a mansion, stops at two rows, vines grow over it
    x, gy, s = PB
    rows = clamp((d - 2) / 22) * 2.2
    bricks(c, x, gy, s, int(rows), 14, rows - int(rows), vines=seg(d, 120, 300))
    line(c, [(x + 190 * s, gy), (x + 190 * s, gy - 170 * s)], (0.5, 0.35, 0.2), 6 * s)
    c.save(); c.translate(x + 190 * s, gy - 220 * s); c.rotate(0.05 * math.sin(t)); rbox(c, -110 * s, -50 * s, 220 * s, 90 * s, 8 * s); c.set_source_rgb(0.2, 0.35, 0.65); c.fill()
    font(c, 'Anton', 40 * s); c.move_to(-90 * s, 12 * s); c.set_source_rgb(1, 1, 1); c.show_text('MANSION'); font(c, 'Inter', 16 * s); c.move_to(-90 * s, 34 * s); c.show_text('COMING SOON'); c.restore()
    if d < 26:
        a, strike, ph = swing_cycle(t, 2.2); P = stand(x - 140 * s, gy, t, s=s); hip = P[0]
        r = fig(c, (hip, 0.1, [(hip[0] + 60 * s, hip[1] - (60 + 30 * math.sin(t * 13)) * s), (hip[0] + 50 * s, hip[1] - 50 * s)], P[3]), face=1, mouth='smile', scale=s, shadow=None)
    else:
        u = seg(d, 26, 34)
        c.save(); c.translate(x - 150 * s, gy - 70 * s)       # a hammock between two posts
        line(c, [(-80 * s, 70 * s), (-80 * s, -40 * s)], (0.45, 0.3, 0.18), 6 * s); line(c, [(80 * s, 70 * s), (80 * s, -40 * s)], (0.45, 0.3, 0.18), 6 * s)
        c.new_path(); c.move_to(-80 * s, -30 * s); c.curve_to(-40 * s, 40 * s, 40 * s, 40 * s, 80 * s, -30 * s); c.set_source_rgb(0.95, 0.55, 0.3); c.set_line_width(10 * s); c.stroke(); c.restore()
        P = blend(stand(x - 140 * s, gy, t, s=s), sit(x - 175 * s, gy - 70 * s, t, 'phone', s=s), u)
        r = fig(c, P, face=1, brow=0.0 if st == 0 else -0.8, scale=s, shadow=None, eyes=not (60 < d < 340 and (t % 4) < 1.5))
        if u >= 1:
            hx, hy = r['hands'][0]; rbox(c, hx - 5 * s, hy - 20 * s, 14 * s, 26 * s, 3 * s); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    heads['B'] = r['head']
    # Small Steps (front): one brick at a time, then a home
    rows, x0, x1, top = house(c, d, t)
    x, gy, s = PS; bh = BH * s
    if d < 318:
        reach_y = gy - (min(rows, 11) + 0.5) * bh; crate = max(0, (gy - reach_y) - 190)
        if crate > 0:
            c.rectangle(x0 - 140, gy - crate, 90, crate); c.set_source_rgb(0.6, 0.45, 0.25); c.fill_preserve(); c.set_source_rgb(0.2, 0.12, 0.06); c.set_line_width(4); c.stroke()
        ph = (t * 0.9) % 1; fy = gy - crate; bx = x0 - 95
        pick = (bx - 10, fy - 30); place = (x0 + 10, reach_y)
        u = eio(clamp((ph - 0.15) / 0.5)) if ph < 0.65 else 1 - eio(clamp((ph - 0.65) / 0.35))
        hand = (lerp(pick[0], place[0], u), lerp(pick[1], place[1], u) - 40 * math.sin(u * math.pi))
        P = stand(bx, fy, t); hip = P[0]; P = (hip, 0.15 * u - 0.1 * (1 - u), [hand, (hand[0] - 10, hand[1] + 8)], P[3])
        r = fig(c, P, face=1, brow=0.6, sweat=t if 150 < d < 250 else None)
        if ph < 0.65: rbox(c, hand[0] - 20, hand[1] - 10, 40, 20, 3); c.set_source_rgb(0.75, 0.35, 0.25); c.fill_preserve(); c.set_source_rgb(0.2, 0.08, 0.05); c.set_line_width(2); c.stroke()
    else:   # inside, waving from the window
        u = seg(d, 318, 324); wx = x1 - 2.0 * 44
        bw = BW * s; wx0 = x1 - 2.8 * bw
        c.save(); c.rectangle(wx0 + 3, gy - 7.5 * bh + 3, 1.6 * bw - 6, 3.5 * bh - 6); c.clip()
        r = fig(c, stand(wx0 + 0.8 * bw, gy - 2.2 * bh, t, 'wave', s=0.5, face=0), face=0, mouth='smile', scale=0.5, shadow=None, alpha=u)
        c.restore()
    heads['S'] = r['head']
    # rain (spring shower, then the storm)
    rn = rainy(d)
    if rn > 0:
        for k in range(160):
            r_ = rr(k); x = (r_.uniform(0, W + 200) - t * 160) % (W + 200); y = (r_.uniform(0, H) + t * r_.uniform(1400, 1900)) % H
            c.move_to(x, y); c.line_to(x - 7, y + 34); c.set_source_rgba(0.75, 0.85, 1, 0.45 * rn); c.set_line_width(2.2); c.stroke()
    c.restore()
    if flash > 0:
        c.set_source_rgba(0.9, 0.92, 1, 0.55 * flash); c.paint()
    bloom(c.get_target(), c, 0.2, 0.3, 140)
    c.save(); cam(c, camz, camx, camy, shake, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    chip(c, NAMES['W'], PW[0], PW[1] + 50, COL['W'], a, 24, 0.5); chip(c, NAMES['B'], PB[0], PB[1] + 50, COL['B'], a, 24, 0.5); chip(c, NAMES['S'], PS[0], PS[1] + 90, COL['S'], a, 30, 0.5)
    mono(c, f'BRICKS {int(min(rows, 11) / 11 * 88)}/88' if d < 250 else ('ROOF ' + f'{int(clamp((d - 250) / 65) * 100)}%' if d < 316 else 'HOME ✓'), PS[0], PS[1] + 160, 28, (1, 1, 1), a, 0.5)
    says(c, {'B': [("I'M BUILDING A MANSION!", 2, 22), ("I'M IN THE PLANNING PHASE.", 60, 110), ('BIG THINGS TAKE TIME.', 200, 250), ("...I'M GETTING WET.", 350, 366)],
             'S': [('ONE BRICK. THEN ANOTHER.', 24, 58), ('NOT FAST. NOT STOPPING.', 150, 196), ('HOME.', 326, 344)],
             'W': [('PRICES WILL DROP.', 112, 148), ("I'LL START WHEN IT'S CHEAPER.", 252, 300), ('STILL WAITING...', 300, 330)]}, d, heads, COL)
    c.restore()
    header(c, t, d, [('WHO HAS A HOME ', (1, 1, 1)), ('IN 1 YEAR?', (0.45, 0.85, 1.0))], 'THREE PLOTS. A STORM IS COMING.', (0.45, 0.85, 1.0), 'ring', seg(t, 0.9, 1.3))
    e = seg(t, t_st + 2.0, t_st + 2.4) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'SMALL STEPS BUILT A HOME.', W / 2, 520, 70, COL['S'], e)
    end_card(c, t, T, (0.45, 0.85, 1.0), cta=META['cta']); finish(c, t, T, 0.5)

def audio(path):
    mx = snd.Mixer(T); t_st = DAYS.t_of(STORM)
    music(mx, T, 'lofi', 'dm', 78)
    tp = [1.2 + (k + 0.65) / 0.9 for k in range(40)]
    hits(mx, [tt for tt in tp if DAYS(tt) < 318], 'knock', 0.3)
    for tf in (t_st + 1.0, t_st + 2.6, t_st + 3.8):
        m = int(2.5 * snd.SR); x = np.arange(m) / snd.SR
        thunder = lpf(snd.noise(m, int(tf * 10)), 300) * (np.exp(-x * 1.8) * np.minimum(1, x / 0.05)) * 3
        mx.put(mx.fx, tf, thunder.astype(np.float32), 0.9)
    mx.sfx(DAYS.t_of(320), 'twinkle', 0.5); mx.sfx(t_st + 2.0, 'tada', 0.4); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; tt = np.arange(n) / snd.SR
    rain_env = np.array([rainy(DAYS(v)) for v in tt[::441]]).repeat(441)[:n]
    rain = bpf(snd.noise(n, 3), 800, 7000) * rain_env * 0.5
    master(mx, path, T, 1.0, rain)
