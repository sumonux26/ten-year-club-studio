"""WHO HAS THE BUSIEST SHOP IN 1 YEAR? A toy-like miniature street (tilt-shift blur, saturated colours, little cars).
Trendy repaints his sign for every new trend, Cheap keeps cutting prices until he closes, Care improves one small thing a day
and the queue grows past everyone. Twist: Cheap ends up working at Care's cafe; Care hired his rival."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='shops', cta='IMPROVE ONE SMALL THING TODAY.', topic='Trendy vs Cheap vs Care: who has the busiest shop in 1 year?',
            yt_title='Trendy vs Cheap vs Care: Who Has the Busiest Shop? 🏪',
            description='Three shops on one street, one year. Trendy follows every trend, Cheap keeps cutting prices, Care makes one small thing better every day. Whose queue goes round the block? Comment 1, 2 or 3.',
            tags=['one year challenge', 'small business', 'customer care', 'stickman', 'animation', 'consistency', 'business'])
T = 30.0; THUMB_T = 21.5
DAYS = Days(1.2, 21.8, 0.55)
SH = {'T': (0, 360), 'C': (360, 720), 'K': (720, 1080)}      # Trendy, Cheap, Care
def sx(k): return sum(SH[k]) / 2
COL = {'T': (1.0, 0.5, 0.8), 'C': (1.0, 0.62, 0.25), 'K': (0.45, 0.95, 0.6)}
NAMES = {'T': 'TRENDY', 'C': 'CHEAP', 'K': 'CARE'}
TOP, FRONT, WALK, ROAD = 780, 1420, 1500, 1720
TRENDS = ['SPINNERS', 'BUBBLE TEA', 'SLIME', 'PHONE CASES', 'CANDLES', 'CROCS', 'POKE BOWLS', 'NFT ART', 'MATCHA', 'PADEL', 'VAPES?', 'DUBAI CHOC']
SALES = [(0, 'SALE 20%'), (60, '50% OFF'), (140, '70% OFF'), (220, '90% OFF!!'), (290, 'CLOSED')]
UPGR = [(18, 'clean'), (45, 'plants'), (90, 'lights'), (140, 'tables'), (200, 'paint'), (255, 'bikes'), (300, 'award')]
T_HIRE = DAYS.t_of(345)
def queue_n(d): return int(16 * clamp((d - 25) / 300) ** 1.2)
def cheap_crowd(d): return int(7 * seg(d, 2, 10) * (1 - seg(d, 50, 160)))

def street(c, d, t):
    sn = season(d); a = int(sn) % 4; b = (a + 1) % 4; u = ease(sn - int(sn))
    skies = [((0.55, 0.8, 1.0), (0.85, 0.95, 1.0)), ((0.45, 0.75, 1.0), (0.8, 0.93, 1.0)), ((0.7, 0.65, 0.85), (1.0, 0.85, 0.7)), ((0.7, 0.78, 0.9), (0.92, 0.94, 0.98))]
    g = cairo.LinearGradient(0, 0, 0, TOP); g.add_color_stop_rgb(0, *mix(skies[a][0], skies[b][0], u)); g.add_color_stop_rgb(1, *mix(skies[a][1], skies[b][1], u))
    c.rectangle(0, 0, W, TOP + 40); c.set_source(g); c.fill()
    r_ = rr(4)   # toy town behind
    for q in range(12):
        x = q * 95 - 20; h = r_.uniform(120, 300); col = [(0.95, 0.75, 0.6), (0.7, 0.85, 0.95), (0.95, 0.9, 0.65), (0.8, 0.75, 0.95)][q % 4]
        c.rectangle(x, TOP - h, 90, h + 40); c.set_source_rgb(*col); c.fill()
        c.new_path(); c.move_to(x - 6, TOP - h); c.line_to(x + 45, TOP - h - 40); c.line_to(x + 96, TOP - h); c.close_path(); c.set_source_rgb(0.85, 0.4, 0.35); c.fill()
        for wy in range(int(TOP - h + 20), TOP, 50): c.rectangle(x + 18, wy, 20, 24); c.rectangle(x + 54, wy, 20, 24); c.set_source_rgb(0.35, 0.5, 0.7); c.fill()
    # sidewalk, road with lane marks, far sidewalk
    c.rectangle(0, FRONT, W, WALK - FRONT + 40); c.set_source_rgb(0.85, 0.82, 0.78); c.fill()
    for x in range(0, W, 60): c.move_to(x, FRONT); c.line_to(x - 20, WALK + 40); c.set_source_rgba(0, 0, 0, 0.08); c.set_line_width(2); c.stroke()
    c.rectangle(0, WALK + 40, W, ROAD - WALK); c.set_source_rgb(0.32, 0.33, 0.38); c.fill()
    for x in range(0, W + 80, 120): c.rectangle(x - (t * 30) % 120, WALK + 150, 60, 10); c.set_source_rgb(0.95, 0.9, 0.5); c.fill()
    c.rectangle(0, ROAD + 40, W, H); c.set_source_rgb(0.55, 0.75, 0.45); c.fill()
    if 2.9 < sn < 3.8:
        for q in range(70):
            rq = rr(q); x = (rq.uniform(0, W) + 20 * math.sin(t + q)) % W; y = (rq.uniform(0, H) + t * 80) % H
            c.new_path(); c.arc(x, y, 3, 0, TAU); c.set_source_rgba(1, 1, 1, 0.85); c.fill()

def car(c, x, y, col, face=1):
    c.save(); c.translate(x, y); c.scale(face, 1)
    rbox(c, -70, -40, 140, 40, 12); c.set_source_rgb(*col); c.fill(); rbox(c, -40, -68, 80, 32, 10); c.fill()
    rbox(c, -32, -62, 30, 22, 4); rbox(c, 4, -62, 28, 22, 4); c.set_source_rgb(0.75, 0.9, 1); c.fill()
    for wx in (-42, 42): c.new_path(); c.arc(wx, 0, 15, 0, TAU); c.set_source_rgb(0.12, 0.12, 0.14); c.fill(); c.new_path(); c.arc(wx, 0, 6, 0, TAU); c.set_source_rgb(0.8, 0.8, 0.8); c.fill()
    c.restore()

def facade(c, k, d, t):
    x0, x1 = SH[k]; w = x1 - x0
    base = {'T': (0.98, 0.8, 0.9), 'C': (1.0, 0.88, 0.7), 'K': (0.8, 0.95, 0.85)}[k]
    if k == 'K' and d > 200: base = (0.65, 0.88, 0.95)
    if k == 'C' and d > 290: base = (0.75, 0.72, 0.68)
    c.rectangle(x0 + 8, TOP, w - 16, FRONT - TOP); c.set_source_rgb(*base); c.fill()
    c.rectangle(x0 + 8, TOP, w - 16, FRONT - TOP); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.stroke()
    # roof edge
    c.rectangle(x0, TOP - 26, w, 30); c.set_source_rgb(*[v * 0.75 for v in base]); c.fill()
    # sign
    if k == 'T': txt = TRENDS[min(11, int(d / 30.4))]
    elif k == 'C': txt = [s for dd, s in SALES if d >= dd][-1]
    else: txt = 'CORNER CAFE'
    rbox(c, x0 + 26, TOP + 24, w - 52, 74, 10); c.set_source_rgb(0.15, 0.12, 0.14) if not (k == 'C' and d > 290) else c.set_source_rgb(0.4, 0.38, 0.36); c.fill()
    font(c, 'Anton', 40); tw = c.text_extents(txt)[4]; s_ = min(1, (w - 80) / tw)
    c.save(); c.translate(x0 + w / 2, TOP + 78); c.scale(s_, s_); c.move_to(-tw / 2, 0); c.set_source_rgb(*COL[k]); c.show_text(txt); c.restore()
    if k == 'K' and d > 90: glow(c, x0 + w / 2, TOP + 60, 140, (1, 0.9, 0.5), 0.25)
    # awning
    aw = (0.95, 0.4, 0.6) if k == 'T' else ((0.95, 0.55, 0.2) if k == 'C' else ((0.25, 0.7, 0.45) if d < 200 else (0.2, 0.5, 0.8)))
    for q in range(8):
        c.new_path(); xa = x0 + 16 + q * (w - 32) / 8; c.move_to(xa, TOP + 120); c.line_to(xa + (w - 32) / 8, TOP + 120); c.line_to(xa + (w - 32) / 8 + 6, TOP + 190); c.line_to(xa + 6, TOP + 190); c.close_path()
        c.set_source_rgb(*(aw if q % 2 == 0 else (1, 1, 1))); c.fill()
    # window + door
    wx, wy = x0 + 30, TOP + 230
    c.rectangle(wx, wy, 170, 200); c.set_source_rgb(0.6, 0.78, 0.9); c.fill()
    c.rectangle(x1 - 140, TOP + 250, 100, FRONT - TOP - 250); c.set_source_rgb(0.45, 0.3, 0.22); c.fill()
    c.new_path(); c.arc(x1 - 56, TOP + 480, 6, 0, TAU); c.set_source_rgb(0.9, 0.8, 0.3); c.fill()
    if k == 'C' and d > 290:   # boarded up
        for q in range(3):
            c.save(); c.translate(wx + 85, wy + 50 + q * 55); c.rotate(0.15 * (1 if q % 2 else -1)); c.rectangle(-100, -12, 200, 24); c.set_source_rgb(0.65, 0.5, 0.32); c.fill(); c.restore()
    if k == 'K':
        ups = [n for dd, n in UPGR if d >= dd]
        if 'clean' in ups and (t * 1.5) % 1 < 0.3: glow(c, wx + 140, wy + 30, 40, (1, 1, 1), 0.8)
        if 'plants' in ups:
            for px in (x0 + 20, x1 - 30):
                rbox(c, px - 16, FRONT - 40, 32, 36, 6); c.set_source_rgb(0.75, 0.45, 0.3); c.fill()
                for q in range(5): c.new_path(); c.arc(px + rr(q + px).uniform(-16, 16), FRONT - 60 + rr(q).uniform(-20, 8), 14, 0, TAU); c.set_source_rgb(0.3, 0.7, 0.35); c.fill()
        if 'lights' in ups:
            for q in range(12):
                lx = x0 + 20 + q * (w - 40) / 11; ly = TOP + 210 + 14 * math.sin(q / 11 * math.pi)
                on = 0.6 + 0.4 * math.sin(t * 4 + q); c.new_path(); c.arc(lx, ly, 6, 0, TAU); c.set_source_rgba(1, 0.9, 0.5, on); c.fill(); glow(c, lx, ly, 26, (1, 0.85, 0.4), 0.4 * on)
        if 'award' in ups:
            c.new_path(); c.arc(wx + 140, wy + 40, 26, 0, TAU); c.set_source_rgb(1, 0.8, 0.2); c.fill(); font(c, 'Anton', 14); c.move_to(wx + 124, wy + 46); c.set_source_rgb(0.4, 0.2, 0); c.show_text('BEST')
    if k == 'T':   # last month's trend still half-visible in the window
        font(c, 'Anton', 22); c.move_to(wx + 14, wy + 110); c.set_source_rgba(0.9, 0.3, 0.6, 0.6); c.show_text(TRENDS[max(0, min(11, int(d / 30.4)) - 1)])

def tiny(c, x, y, t, k, walking=True, s=0.55, face=1, alpha=1.0):
    P = walk(x, y, t + k * 0.37, s=s, face=face, speed=1.8) if walking else stand(x, y, t + k, s=s)
    return fig(c, P, face=face, scale=s, shadow=(3, 3), alpha=alpha, eyes=True)

TS1 = TS2 = None
def tilt_shift(surf, c):
    """blur the top and the bottom of the frame: the toy/miniature look"""
    global TS1
    if TS1 is None: TS1 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4)
    surf.flush(); cs = cairo.Context(TS1); cs.set_operator(cairo.OPERATOR_SOURCE); cs.scale(0.25, 0.25); cs.set_source_surface(surf); cs.paint()
    TS1.flush(); a = np.frombuffer(TS1.get_data(), np.uint8).reshape(H // 4, TS1.get_stride() // 4, 4)
    a[:] = cv2.GaussianBlur(a, (0, 0), 5); TS1.mark_dirty()
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, v in ((0, 1), (0.30, 0.0), (0.72, 0.0), (1.0, 1)): g.add_color_stop_rgba(p, 0, 0, 0, v)
    c.save(); c.scale(4, 4); c.set_source_surface(TS1); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.restore()
    c.save(); m = cairo.Matrix(); c.scale(4, 4); c.set_source_surface(TS1); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.identity_matrix() if False else None; c.restore()
    c.save(); c.scale(4, 4); c.set_source_surface(TS1); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.scale(0.25, 0.25); c.mask(g); c.restore()

def frame(c, t):
    d = DAYS(t); heads = {}
    ze = eio(seg(t, T_HIRE, T_HIRE + 1.0)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    z = lerp(1.04, 1.55, ze); fx = lerp(W / 2, sx('K') + 20, ze); fy = lerp(1180, FRONT - 230, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    street(c, d, t)
    for k in SH: facade(c, k, d, t)
    # queue for Care: grows to the left, past the other shops
    nq = queue_n(d)
    for q in range(nq):
        x = SH['K'][1] - 160 - q * 58; y = FRONT + 50 + (q % 2) * 18
        r = tiny(c, x, y, t, q, walking=False, face=1)
        if q % 3 == 0:   # a little cup
            hx, hy = r['hands'][0]; rbox(c, hx - 5, hy - 14, 12, 16, 2); c.set_source_rgb(0.95, 0.95, 0.9); c.fill()
    # Cheap's crowd in the first weeks
    for q in range(cheap_crowd(d)):
        x = sx('C') - 120 + q * 34 + 10 * math.sin(t * 3 + q); tiny(c, x, FRONT + 60 + (q % 2) * 16, t, q + 30, walking=True, face=-1 if q % 2 else 1)
    # Trendy: up a ladder, repainting the sign for the new trend
    x = sx('T'); ph = (d / 30.4) % 1
    line(c, [(x - 40, FRONT), (x - 10, TOP + 110)], (0.6, 0.45, 0.3), 6); line(c, [(x + 10, FRONT), (x + 40, TOP + 110)], (0.6, 0.45, 0.3), 6)
    for q in range(9): line(c, [(x - 38 + q * 3.2, FRONT - q * 58), (x + 38 - q * 3.2, FRONT - q * 58)], (0.6, 0.45, 0.3), 4, outline=False)
    hip = (x, TOP + 280); brush = (x + 70 * math.sin(t * 7), TOP + 70 + 10 * math.cos(t * 7))
    r = fig(c, (hip, 0.0, [brush, (x - 30, TOP + 180)], [(x - 18, TOP + 380), (x + 18, TOP + 440)]), face=0, mouth='smile' if ph < 0.6 else None, brow=0.2)
    line(c, [r['hands'][0], (brush[0] + 6, brush[1] - 24)], (0.5, 0.35, 0.2), 5); c.new_path(); c.arc(brush[0] + 6, brush[1] - 28, 7, 0, TAU); c.set_source_rgb(*COL['T']); c.fill()
    heads['T'] = r['head']
    # Cheap: spins a SALE sign, then sits on his steps, then works for Care
    x = sx('C')
    if d < 220:
        a = t * 6; P = stand(x - 20, FRONT + 20, t); hip = P[0]; hs = (hip[0] + 60, hip[1] - 70)
        r = fig(c, (hip, 0.0, [hs, (hip[0] + 50, hip[1] - 60)], P[3]), face=0, mouth='smile' if d < 100 else None, brow=0 if d < 100 else -0.5)
        c.save(); c.translate(hs[0], hs[1] - 60); c.rotate(math.sin(a) * 0.6); rbox(c, -70, -30, 140, 60, 8); c.set_source_rgb(1, 0.85, 0.2); c.fill()
        font(c, 'Anton', 30); c.move_to(-50, 12); c.set_source_rgb(0.85, 0.15, 0.1); c.show_text('SALE!'); c.restore()
    elif t < T_HIRE: r = fig(c, sit(x - 40, FRONT + 10, t, 'hug'), face=1, brow=-1)
    else:   # the twist: he works at Care's cafe
        u = seg(t, T_HIRE, T_HIRE + 1.0); xx = lerp(x - 40, SH['K'][0] + 110, eio(u))
        P = walk(xx, FRONT + 20, t) if u < 1 else stand(xx, FRONT + 20, t, 'wave')
        r = fig(c, P, face=1 if u < 1 else 0, mouth='smile' if u >= 1 else None)
        if u >= 1:
            nx, ny = r['neck']; rbox(c, nx - 22, ny + 12, 44, 60, 8); c.set_source_rgb(*COL['K']); c.fill()
    heads['C'] = r['head']
    # Care: wipes the table / hands out coffee, smiling more and more
    x = sx('K') + 40
    if d > 140:
        c.save(); c.translate(x - 130, FRONT + 10); rbox(c, -40, -60, 80, 12, 4); c.set_source_rgb(1, 1, 1); c.fill(); line(c, [(0, -50), (0, 0)], (0.4, 0.4, 0.45), 6); c.restore()
    P = stand(x, FRONT + 20, t); hip = P[0]; hand = (hip[0] - 60 + 24 * math.sin(t * 5), hip[1] - 30)
    r = fig(c, (hip, -0.05, [hand, (hip[0] - 20, hip[1] - 4)], P[3]), face=-1, mouth='smile', brow=0.3)
    nx, ny = r['neck']; rbox(c, nx - 22, ny + 12, 44, 60, 8); c.set_source_rgb(*COL['K']); c.fill()
    rbox(c, hand[0] - 7, hand[1] - 20, 16, 20, 3); c.set_source_rgb(0.95, 0.95, 0.9); c.fill()
    heads['K'] = r['head']
    # toy cars
    for q, (col, sp, face) in enumerate((((0.95, 0.3, 0.3), 160, 1), ((0.3, 0.55, 0.95), 120, -1), ((0.95, 0.8, 0.25), 200, 1))):
        xx = (q * 400 + t * sp * face) % (W + 400) - 200; car(c, xx, WALK + (110 if face > 0 else 200), col, face)
    c.restore()
    tilt_shift(c.get_target(), c)
    c.set_source_rgba(1, 0.95, 0.85, 0.06); c.paint()   # warm, toy-like colour
    c.save(); cam(c, z, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in SH: chip(c, NAMES[k], sx(k), TOP - 50, COL[k], a, 26, 0.5)
    mono(c, f'QUEUE {nq}', sx('K'), WALK + 20, 26, (1, 1, 1), a, 0.5)
    caps(c, {'T': [('*NEW* TREND, NEW SHOP!', 4, 40), ('WHAT\'S HOT *THIS* MONTH?', 120, 170), ('PEOPLE ARE SO *BORING.*', 280, 320)],
             'C': [('*CHEAPEST* IN TOWN!', 3, 36), ('...WHERE DID THEY *GO?*', 170, 215), ('I *LOST* EVERYTHING.', 300, 340)],
             'K': [('A LITTLE *BETTER* EVERY DAY.', 44, 100), ('THEY *COME BACK.*', 215, 270)]}, d, heads, COL, dy=-60, size=34)
    caps_t(c, {'K': [('NEED A *JOB?*', T_HIRE - 0.9, T_HIRE + 0.1)]}, t, heads, COL, dy=-60, size=38)
    c.restore()
    hd = 1 - ze
    if hd > 0:
        c.push_group(); header(c, t, d, [('WHO HAS THE BUSIEST ', (1, 1, 1)), ('SHOP?', (0.45, 0.95, 0.6))], 'TRENDY vs CHEAP vs CARE. ONE YEAR.', (0.45, 0.95, 0.6), 'ring', seg(t, 0.9, 1.3))
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_HIRE + 1.2, T_HIRE + 1.6) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'CARE WON.', W / 2, 470, 96, COL['K'], e); pop(c, 'THEN HE HIRED HIS RIVAL.', W / 2, 570, 62, (1, 1, 1), seg(t, T_HIRE + 1.5, T_HIRE + 1.9) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (0.45, 0.95, 0.6), cta=META['cta']); finish(c, t, T, 0.35)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'pluck', 'f', 96)
    for m_ in range(1, 12): mx.sfx(DAYS.t_of(m_ * 30.4), 'paper', 0.4)      # Trendy's new sign each month
    for dd, n in UPGR: mx.sfx(DAYS.t_of(dd), 'twinkle', 0.4)               # Care's upgrades
    for dd, s in SALES[1:]: mx.sfx(DAYS.t_of(dd), 'clunk' if s == 'CLOSED' else 'ding', 0.4)
    mx.sfx(T_HIRE - 0.9, 'pop', 0.4); mx.sfx(T_HIRE + 1.2, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / SR
    town = lpf(snd.noise(n, 41), 500) * 0.25 + bpf(snd.noise(n, 42), 1500, 4000) * 0.03 * (np.sin(x * 2.1) > 0.6)
    master(mx, path, T, 0.9, town.astype(np.float32))
