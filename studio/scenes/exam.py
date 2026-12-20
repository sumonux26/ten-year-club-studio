"""WHO TOPS THE FINAL EXAM IN 1 YEAR? Everything is drawn in chalk on a classroom blackboard (chalk texture + line boil).
A chalk graph tracks the monthly mock tests: Genius leads all year without studying, Steady climbs one hour a day,
Crammer parties and crams the last week. Twist: on the final, Genius blanks and Steady tops it."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='exam', cta='STUDY ONE HOUR TODAY.', topic='Genius vs Steady vs Crammer: who tops the final in 1 year?',
            yt_title='Genius vs Steady vs Crammer: Who Tops the Final? 📚',
            description='One year, one final exam. Genius never studies and leads every mock test, Steady studies one hour a day, Crammer starts the night before. Who tops the final? Comment 1, 2 or 3.',
            tags=['one year challenge', 'study habits', 'exam', 'stickman', 'animation', 'discipline', 'students'])
T = 30.0; THUMB_T = 23.6
DAYS = Days(1.2, 20.8, 0.55)
GY = 1560
CX = {'G': 200, 'S': 540, 'C': 880}
COL = {'G': (1.0, 0.92, 0.5), 'S': (0.55, 1.0, 0.75), 'C': (1.0, 0.6, 0.8)}
NAMES = {'G': 'GENIUS', 'S': 'STEADY', 'C': 'CRAMMER'}
FINAL = {'C': 41, 'G': 58, 'S': 96}
T_EXAM = DAYS.t_of(356); T_REV = T_EXAM + 0.9
def score(k, d):
    if k == 'G': return 88 - 7 * seg(d, 180, 340) + 2 * math.sin(d / 30)
    if k == 'S': return 34 + 56 * clamp(d / 340) ** 0.85
    return 30 + 4 * math.sin(d / 25) + 22 * seg(d, 330, 352)

BOARD = None; GRAIN = None
def build():
    h, w = H, W
    n = fbm((h, w), 300, 5) * 0.6 + fbm((h, w), 60, 6) * 0.4
    img = np.stack([0.09 + 0.06 * n, 0.17 + 0.08 * n, 0.14 + 0.06 * n], -1)
    sm = fbm((h, w), 120, 9, 3)                      # old eraser smudges
    img += ((sm > 0.62) * (sm - 0.62) * 0.5)[..., None]
    s = surf_rgb(img); c = cairo.Context(s)
    c.rectangle(0, GY + 120, W, H); c.set_source_rgb(0.42, 0.27, 0.15); c.fill()            # wooden tray
    c.rectangle(0, GY + 120, W, 14); c.set_source_rgb(0.3, 0.18, 0.1); c.fill()
    for x, L, col in ((160, 60, (0.95, 0.95, 0.92)), (240, 40, (1, 0.75, 0.85)), (300, 50, (0.7, 0.95, 0.8))):
        rbox(c, x, GY + 140, L, 14, 7); c.set_source_rgb(*col); c.fill()
    rbox(c, 760, GY + 132, 180, 40, 6); c.set_source_rgb(0.25, 0.25, 0.3); c.fill(); rbox(c, 760, GY + 160, 180, 12, 4); c.set_source_rgb(0.85, 0.85, 0.85); c.fill()
    s.flush()
    g = (np.random.default_rng(3).random((H // 3, W // 3)) > 0.78).astype(np.uint8) * 200      # chalk gaps
    a = np.zeros((H // 3, W // 3, 4), np.uint8); a[..., 3] = g
    gs = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W // 3, H // 3); gs._k = a
    return s, gs

def chalk_line(c, pts, col, lw=5, a=0.92):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(*col, a); c.set_line_width(lw); c.stroke()

def ctext(c, s, x, y, size, col, align=0.5, a=0.95, name='Anton'):
    font(c, name, size); w = c.text_extents(s)[4]; c.move_to(x - w * align, y); c.set_source_rgba(*col, a); c.show_text(s)

def graph(c, d, t):
    x0, x1, y0, y1 = 150, 960, 640, 1080
    chalk_line(c, [(x0, y0 - 20), (x0, y1), (x1 + 20, y1)], (1, 1, 1), 5)
    for v in (25, 50, 75, 100):
        y = lerp(y1, y0, v / 100); chalk_line(c, [(x0 - 10, y), (x0 + 10, y)], (1, 1, 1), 3); ctext(c, str(v), x0 - 18, y + 10, 26, (1, 1, 1), 1.0, 0.8)
        c.set_dash([6, 14]); chalk_line(c, [(x0 + 14, y), (x1, y)], (1, 1, 1), 1.5, 0.25); c.set_dash([])
    for m in range(12): ctext(c, MONTHS[m][0], lerp(x0 + 30, x1, m / 11), y1 + 36, 24, (1, 1, 1), 0.5, 0.8)
    ctext(c, 'MOCK TEST SCORE', x0 + 10, y0 - 34, 26, (1, 1, 1), 0.0, 0.7, 'Inter')
    for k in 'GSC':
        pts = []
        for m in range(12):
            dm = (m + 1) * 30.4
            if dm > d + 0.5: break
            pts.append((lerp(x0 + 30, x1, m / 11), lerp(y1, y0, score(k, dm) / 100)))
        if len(pts) >= 2: chalk_line(c, pts, COL[k], 6)
        for p in pts: c.new_path(); c.arc(*p, 7, 0, TAU); c.set_source_rgba(*COL[k], 0.95); c.fill()
        if pts: ctext(c, NAMES[k][0], pts[-1][0] + 16, pts[-1][1] + 9, 26, COL[k], 0.0)

def desk(c, x):
    chalk_line(c, [(x - 100, GY - 150), (x + 100, GY - 150)], (1, 1, 1), 6)
    chalk_line(c, [(x - 86, GY - 150), (x - 86, GY)], (1, 1, 1), 5); chalk_line(c, [(x + 86, GY - 150), (x + 86, GY)], (1, 1, 1), 5)

def chair(c, x):
    chalk_line(c, [(x - 40, GY), (x - 36, GY - 64), (x + 26, GY - 64), (x + 30, GY)], (1, 1, 1), 5); chalk_line(c, [(x - 36, GY - 64), (x - 46, GY - 170)], (1, 1, 1), 5)

def people(c, d, t, exam_on):
    heads = {}
    # GENIUS: feet on the desk, spinning a pencil all year
    x = CX['G']; desk(c, x + 30)
    if exam_on: chair(c, x - 50); r = writing(c, x, t, worried=True, k='G')
    else:
        chair(c, x - 60)
        hip = (x - 50, GY - 74); P = (hip, -0.45, [(hip[0] - 50, hip[1] - 120), (hip[0] + 40, hip[1] - 70)], [(x + 70, GY - 160), (x + 90, GY - 166)])
        r = fig(c, P, face=1, mouth='smile', brow=0.1, shadow=None)
        hx, hy = r['hands'][1]; a = t * 9
        chalk_line(c, [(hx - 22 * math.cos(a), hy - 22 * math.sin(a)), (hx + 22 * math.cos(a), hy + 22 * math.sin(a))], (1, 0.92, 0.5), 4)
    heads['G'] = r['head']
    # STEADY: writes every day; the pile of finished notebooks grows
    x = CX['S']; desk(c, x + 30); chair(c, x - 50)
    nb = int(14 * clamp(d / 350))
    for q in range(nb): rbox(c, x + 60 + (q % 2) * 4, GY - 166 - q * 13, 60, 11, 2); c.set_source_rgba(*COL['S'], 0.85); c.fill()
    r = writing(c, x, t, k='S'); heads['S'] = r['head']
    # CRAMMER: parties, then panics with coffee in the last weeks
    x = CX['C']; desk(c, x + 10)
    if exam_on or d > 330:
        chair(c, x - 70)
        cups = int(8 * seg(d, 330, 354)) if not exam_on else 8
        for q in range(cups): chalk_line(c, [(x + 70 + (q % 3) * 24, GY - 154), (x + 66 + (q % 3) * 24, GY - 186), (x + 88 + (q % 3) * 24, GY - 186), (x + 84 + (q % 3) * 24, GY - 154)], (1, 0.75, 0.55), 3)
        r = writing(c, x - 20, t, worried=True, k='C', fast=True)
    else:
        ph = t * 3.2; hip = (x - 40 + 20 * math.sin(ph / 2), GY - LEG * 0.92 - 10 * abs(math.sin(ph)))
        P = (hip, 0.15 * math.sin(ph), [(hip[0] - 60, hip[1] - 170 + 20 * math.sin(ph)), (hip[0] + 60, hip[1] - 170 - 20 * math.sin(ph))], [(hip[0] - 30, GY - 20 * max(0, math.sin(ph))), (hip[0] + 30, GY - 20 * max(0, -math.sin(ph)))])
        r = fig(c, P, face=0, mouth='smile', shadow=None)
        for q in range(3):
            u = (t * 0.8 + q / 3) % 1; ctext(c, '♪', hip[0] + 60 + 40 * u, hip[1] - 160 - 120 * u, 40, (1, 0.6, 0.8), 0.5, 1 - u, 'DejaVu Sans Mono')
    heads['C'] = r['head']
    return heads

def writing(c, x, t, worried=False, k='S', fast=False):
    hip = (x - 50, GY - 74); paper = (x + 10, GY - 158)
    pen = (paper[0] + 10 + 16 * math.sin(t * (16 if fast else 9)), paper[1] - 4 + 3 * math.cos(t * 23))
    P = (hip, 0.32, [pen, (paper[0] - 26, paper[1] - 2)], [(x - 10, GY), (x + 2, GY)])
    r = fig(c, P, face=1, brow=-0.8 if worried else 0.7, sweat=t if worried else None, shadow=None)
    chalk_line(c, [(paper[0] - 34, paper[1] - 4), (paper[0] + 36, paper[1] - 4)], (1, 1, 1), 4)
    return r

def frame(c, t):
    global BOARD, GRAIN
    if BOARD is None: BOARD, GRAIN = build()
    d = DAYS(t); exam_on = t >= T_EXAM - 0.2
    ze = eio(seg(t, T_REV + 2.2, T_REV + 3.0)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    z = lerp(1.1, 1.38, ze); fx = lerp(W / 2, CX['S'], ze); fy = lerp(1100, 1250, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    c.set_source_surface(BOARD); c.paint()
    # all chalk goes into one layer -> chalk texture -> a little boil (8 times a second)
    c.push_group()
    if not exam_on: graph(c, d, t)
    else:   # the final exam: papers, then the grades are stamped on
        ctext(c, 'FINAL EXAM', W / 2, 700, 110, (1, 1, 1))
        chalk_line(c, [(W / 2 - 260, 730), (W / 2 + 260, 730)], (1, 1, 1), 5)
        for i, k in enumerate('CGS'):
            tk = T_REV + i * 0.7; e = seg(t, tk, tk + 0.25)
            if e > 0:
                x = CX[k]; y = 980; sc_ = back(min(1, e * 1.3))
                c.save(); c.translate(x, y); c.scale(sc_, sc_); c.rotate(-0.08)
                c.new_path(); c.arc(0, 0, 110, 0, TAU); c.set_source_rgba(*COL[k], 0.95); c.set_line_width(7); c.stroke()
                ctext(c, str(FINAL[k]), 0, 30, 110, COL[k]); c.restore()
                ctext(c, {'C': 'FAIL', 'G': 'C', 'S': 'A+'}[k], x, y + 170, 56, COL[k], 0.5, e)
    heads = people(c, d, t, exam_on)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in 'GSC': ctext(c, NAMES[k], CX[k], GY + 90, 34, COL[k], 0.5, a, 'Inter')
    c.restore() if False else None
    c.set_operator(cairo.OPERATOR_DEST_OUT); c.save(); c.scale(3, 3); c.set_source_surface(GRAIN, (int(t * 8) % 3) * 0.7, 0); c.paint_with_alpha(0.55); c.restore()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.save(); bt = int(t * 8); r_ = rr(bt)
    c.translate(r_.uniform(-1.4, 1.4), r_.uniform(-1.4, 1.4)); c.paint(); c.restore()
    c.restore()
    c.save(); cam(c, z, fx, fy, 0, t)
    caps(c, {'G': [("I DON'T *NEED* TO STUDY.", 6, 50), ('STILL *TOP.* EASY.', 200, 250)],
             'S': [('ONE *HOUR.* EVERY DAY.', 54, 100), ('SLOWLY *CLIMBING.*', 260, 320)],
             'C': [("I'LL STUDY THE *NIGHT BEFORE.*", 104, 160), ('WHY DIDN\'T I *START EARLIER?!*', 332, 354)]}, d, heads, COL, dy=-60, size=36)
    caps_t(c, {'G': [("I'VE NEVER SEEN *THIS.*", T_EXAM - 0.1, T_REV + 0.1)]}, t, heads, COL, dy=-60, size=36)
    c.restore()
    # header in chalk style
    hd = 1 - ze
    if hd > 0:
        c.push_group()
        title_parts(c, [('WHO TOPS ', (1, 1, 1)), ('THE FINAL?', (1, 0.92, 0.5))], W / 2, 160, 100, seg(t, 0.1, 0.6))
        font(c, 'Anton', 40); parts = [('GENIUS', COL['G']), ('  vs  ', (0.8, 0.8, 0.8)), ('STEADY', COL['S']), ('  vs  ', (0.8, 0.8, 0.8)), ('CRAMMER', COL['C'])]
        tw = sum(c.text_extents(p)[4] for p, _ in parts); x = W / 2 - tw / 2
        for p, col in parts: c.move_to(x, 232); c.set_source_rgba(*col, seg(t, 0.4, 0.8)); c.show_text(p); x += c.text_extents(p)[4]
        if not exam_on:
            font(c, 'Anton', 64); s = f'DAY {int(d)}'; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, 330); c.set_source_rgba(1, 1, 1, seg(t, 0.9, 1.3)); c.show_text(s)
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_REV + 2.4, T_REV + 2.8) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0:
        pop(c, 'TALENT LED ALL YEAR.', W / 2, 1690, 70, (1, 1, 1), e); pop(c, 'HABIT WON THE DAY.', W / 2, 1800, 84, COL['S'], seg(t, T_REV + 2.7, T_REV + 3.1) * (1 - seg(t, T - 3.6, T - 3.3)))
    end_card(c, t, T, (0.55, 1.0, 0.75), cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'phonk', 'dm', 120, stop=T_EXAM - 0.3)
    late = snd.Mixer(T); music(late, T, 'phonk', 'dm', 120, start=T_REV + 2.3); s0 = int((T_REV + 2.3) * SR); mx.mus[s0:] += late.mus[s0:]
    tt = 1.2   # chalk scratches while the graph grows
    while tt < T_EXAM:
        m = int(0.09 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (bpf(snd.noise(m, int(tt * 40)), 3000, 9000) * np.sin(np.pi * x / 0.09) * 0.1).astype(np.float32)); tt += 0.37
    for m_ in range(12): mx.sfx(DAYS.t_of((m_ + 1) * 30.4), 'clink', 0.2)
    mx.sfx(T_EXAM - 0.2, 'whoosh', 0.7)
    m = int(1.0 * SR); x = np.arange(m) / SR; mx.put(mx.fx, T_EXAM, (np.sin(TAU * 1000 * x) * 0.25 * (x < 0.6)).astype(np.float32))   # the exam bell
    for i in range(3): mx.sfx(T_REV + i * 0.7, 'stamp', 0.8)
    mx.sfx(T_REV + 0.05, 'sadbone' if False else 'clunk', 0.3); mx.sfx(T_REV + 1.45, 'tada', 0.7); mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 0.9)
