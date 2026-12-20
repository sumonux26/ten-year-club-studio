"""WHO SPEAKS ENGLISH IN 1 YEAR? Three small rooms side by side, all on screen the whole year, then the camera focuses on the winner.
App Guy keeps a 7-day streak and quits, Daily learns 10 words a day (the wall fills with sticky notes), Shy reads but never speaks."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='english', cta='LEARN 10 WORDS TODAY.', topic='Three learners: who speaks English in 1 year?', yt_title='Who speaks English in 1 year? 🗣️',
            description='Three people, one language, one year. App Guy keeps a 7-day streak, Daily learns 10 words a day, Shy knows the words but never speaks. Who speaks English after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'learn english', 'consistency', 'stickman', 'animation', 'self improvement', 'discipline'])
T = 30.0; THUMB_T = 18.0
class _Days(Days):
    """the first 10 days slowly (so the app streak can be seen), then the year"""
    def __call__(self, t):
        if t < 4.0: return 1 + 9 * clamp((t - 1.2) / 2.8)
        u = clamp((t - 4.0) / (22.2 - 4.0)); return 10 + 355 * (0.5 * u + 0.5 * ease(u))
DAYS = _Days(1.2, 22.2)
FY = 1460; S = 1.3
LANES = {'A': (0, 360), 'D': (360, 720), 'S': (720, 1080)}
def cx(k): return sum(LANES[k]) / 2
COL = {'A': (1.0, 0.55, 0.35), 'D': (0.45, 1.0, 0.6), 'S': (0.75, 0.6, 1.0)}
NAMES = {'A': 'APP GUY', 'D': 'DAILY', 'S': 'SHY'}
WALL = {'A': ((0.2, 0.14, 0.24), (0.14, 0.1, 0.18)), 'D': ((0.26, 0.24, 0.2), (0.2, 0.18, 0.15)), 'S': ((0.16, 0.2, 0.26), (0.12, 0.15, 0.2))}
LV = ['A1', 'A2', 'B1', 'B2', 'C1']
def level(k, d):
    if k == 'D': return 0.05 + 0.95 * clamp((d - 3) / 345) ** 0.9
    if k == 'A': return 0.05 + 0.08 * clamp(d / 7) * (1 - 0.7 * seg(d, 20, 120))
    return 0.05 + 0.3 * clamp(d / 365) ** 0.7         # Shy: reads a bit, never speaks
T_END = DAYS.t_of(352)
NOTE_COLS = [(1, 0.9, 0.4), (1, 0.6, 0.75), (0.55, 0.9, 1), (0.6, 1, 0.6)]
WORDS = ['HELLO', 'WORK', 'TRAVEL', 'BECAUSE', 'ALTHOUGH', 'MEETING', 'FUTURE', 'CONFIDENT', 'SCHEDULE', 'IMPROVE', 'BRAVE', 'OPINION']

def room(c, k, d, t):
    x0, x1 = LANES[k]
    g = cairo.LinearGradient(0, 380, 0, FY); g.add_color_stop_rgb(0, *WALL[k][0]); g.add_color_stop_rgb(1, *WALL[k][1])
    c.rectangle(x0, 0, x1 - x0, FY); c.set_source(g); c.fill()
    c.rectangle(x0, FY, x1 - x0, H - FY); c.set_source_rgb(*{'A': (0.18, 0.13, 0.2), 'D': (0.4, 0.28, 0.18), 'S': (0.22, 0.24, 0.3)}[k]); c.fill()
    for q in range(int(x0), int(x1), 60): c.move_to(q, FY); c.line_to(q - 20, H); c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(2); c.stroke()
    # small window, the season outside
    sn = season(d); a = int(sn) % 4; b = (a + 1) % 4; u = ease(sn - int(sn))
    out = [(0.55, 0.8, 0.95), (0.4, 0.7, 1.0), (0.95, 0.65, 0.4), (0.8, 0.85, 0.92)]
    wx, wy = x0 + 30, 640
    c.rectangle(wx, wy, 110, 140); c.set_source_rgb(*mix(out[a], out[b], u)); c.fill()
    c.new_path(); c.arc(wx + 40, wy + 140, 50, math.pi, TAU); c.set_source_rgb(*mix([(0.5, 0.85, 0.4), (0.25, 0.65, 0.3), (0.95, 0.55, 0.2), (0.95, 0.97, 1)][a], [(0.5, 0.85, 0.4), (0.25, 0.65, 0.3), (0.95, 0.55, 0.2), (0.95, 0.97, 1)][b], u)); c.fill()
    c.rectangle(wx, wy, 110, 140); c.set_source_rgb(0.88, 0.85, 0.8); c.set_line_width(7); c.stroke()
    c.move_to(wx + 55, wy); c.line_to(wx + 55, wy + 140); c.set_line_width(4); c.stroke()

def desk(c, x, col=(0.5, 0.33, 0.2)):
    rbox(c, x - 90, FY - 150, 180, 16, 4); c.set_source_rgb(*col); c.fill()
    line(c, [(x - 78, FY - 136), (x - 78, FY)], col, 8); line(c, [(x + 78, FY - 136), (x + 78, FY)], col, 8)

def level_bar(c, k, d, a):
    x0, x1 = LANES[k]; v = level(k, d); li = min(4, int(v * 5)); y = 470
    rbox(c, x0 + 24, y, x1 - x0 - 48, 70, 16); c.set_source_rgba(0, 0, 0, 0.55 * a); c.fill()
    font(c, 'Inter', 20); c.move_to(x0 + 40, y + 28); c.set_source_rgba(*COL[k], a); c.show_text('SPEAKING' if k != 'S' else 'SPEAKING')
    font(c, 'Anton', 34); s = LV[li] if not (k == 'S') else 'A1'
    w = c.text_extents(s)[4]; c.move_to(x1 - 40 - w, y + 36); c.set_source_rgba(1, 1, 1, a); c.show_text(s)
    vv = v if k != 'S' else 0.05
    rbox(c, x0 + 40, y + 46, x1 - x0 - 80, 10, 5); c.set_source_rgba(1, 1, 1, 0.15 * a); c.fill()
    rbox(c, x0 + 40, y + 46, max(10, (x1 - x0 - 80) * vv), 10, 5); c.set_source_rgba(*COL[k], a); c.fill()

# ------------------------------------------------------------------ the three people
def app_guy(c, d, t):
    x = cx('A'); r = None
    # posters + a beanbag
    for q, (px, py, pc) in enumerate(((x - 60, 860, (0.9, 0.3, 0.4)), (x + 70, 900, (0.3, 0.6, 0.9)))):
        c.rectangle(px - 40, py, 80, 110); c.set_source_rgb(*pc); c.fill(); c.rectangle(px - 30, py + 10, 60, 60); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    c.save(); c.translate(x + 20, FY - 40); c.scale(1.4, 0.7); c.new_path(); c.arc(0, 0, 70, 0, TAU); c.restore(); c.set_source_rgb(0.85, 0.4, 0.25); c.fill()
    if d < 8:   # proud of the streak
        P = stand(x - 20, FY, t, 'phone', s=S, face=1); r = fig(c, P, face=1, scale=S, mouth='smile', brow=0.2)
    else:   # on the beanbag, playing a game; the app reminders pile up
        P = sit(x - 10, FY - 30, t, 'phone', s=S); hip = P[0]
        th = 5 * math.sin(t * 22)
        P = (hip, P[1], [(hip[0] + 40 * S, hip[1] - 60 * S + th), (hip[0] + 34 * S, hip[1] - 56 * S - th)], P[3])
        r = fig(c, P, face=1, scale=S, brow=0.1, eyes=True)
    hx, hy = r['hands'][0]
    rbox(c, hx - 8, hy - 30, 20, 34, 5); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
    glow(c, hx + 2, hy - 14, 80, (0.5, 0.8, 0.5) if d < 8 else (0.9, 0.4, 0.9), 0.4)
    # streak flame -> grey; a notification badge that keeps counting
    fx_, fy_ = x - 110, 930
    if d < 8:
        k = int(clamp(d, 1, 7))
        for q in range(min(k, 7)):
            c.save(); c.translate(fx_ + 10 + q * 30, fy_); fl = 0.8 + 0.1 * math.sin(t * 12 + q)
            c.scale(fl, fl); c.new_path(); c.move_to(0, 18); c.curve_to(-16, 4, -8, -10, 0, -22); c.curve_to(8, -10, 16, 4, 0, 18)
            c.set_source_rgb(1, 0.55, 0.15) if q < k else c.set_source_rgba(1, 1, 1, 0.15); c.fill(); c.restore()
        font(c, 'Anton', 26); c.move_to(fx_ - 14, fy_ + 50); c.set_source_rgb(1, 0.7, 0.3); c.show_text(f'{k} DAY STREAK')
    else:
        c.save(); c.translate(fx_ + 40, fy_); c.new_path(); c.move_to(0, 18); c.curve_to(-16, 4, -8, -10, 0, -22); c.curve_to(8, -10, 16, 4, 0, 18); c.set_source_rgb(0.4, 0.4, 0.45); c.fill(); c.restore()
        font(c, 'Anton', 26); c.move_to(fx_, fy_ + 50); c.set_source_rgb(0.6, 0.6, 0.65); c.show_text('STREAK LOST')
        n = min(99, int((d - 8) * 0.9)); bx, by = hx + 18, hy - 36
        c.new_path(); c.arc(bx, by, 16, 0, TAU); c.set_source_rgb(0.95, 0.2, 0.2); c.fill()
        font(c, 'Inter', 14); s = '99+' if n >= 99 else str(n); w = c.text_extents(s)[4]; c.move_to(bx - w / 2, by + 5); c.set_source_rgb(1, 1, 1); c.show_text(s)
        if (t * 0.8) % 1 < 0.12:   # a reminder pops, ignored
            rbox(c, x - 150, 1020, 240, 44, 10); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
            font(c, "Inter", 17); c.move_to(x - 138, 1048); c.set_source_rgb(0.1, 0.1, 0.12); c.show_text('TIME TO PRACTICE!')
    return r

def notes_pos(i, x0):
    r_ = rr(i * 7 + 3); col_, row = i % 6, i // 6
    return x0 + 24 + col_ * 52 + r_.uniform(-4, 4), 620 + row * 40 + r_.uniform(-4, 4), r_.uniform(-0.15, 0.15)

def daily(c, d, t):
    x0, x1 = LANES['D']; x = cx('D')
    # the sticky-note wall: about one note every 3 days
    n = int(min(72, d / 365 * 72 * 1.03)); ph = (t * 0.6) % 1
    for i in range(n):
        nx, ny, rot = notes_pos(i, x0)
        c.save(); c.translate(nx + 22, ny + 18); c.rotate(rot); c.rectangle(-22, -18, 44, 36); c.set_source_rgb(*NOTE_COLS[i % 4]); c.fill()
        c.set_source_rgba(0.2, 0.2, 0.25, 0.7); c.set_line_width(1.5)
        for q in range(2): c.move_to(-14, -6 + q * 10); c.line_to(-14 + rr(i + q).uniform(14, 28), -6 + q * 10); c.stroke()
        c.restore()
    desk(c, x + 40)
    c.new_path(); c.move_to(x + 100, FY - 150); c.line_to(x + 120, FY - 230); c.set_source_rgb(0.2, 0.2, 0.2); c.set_line_width(5); c.stroke()
    c.new_path(); c.move_to(x + 98, FY - 236); c.line_to(x + 150, FY - 250); c.line_to(x + 140, FY - 214); c.close_path(); c.set_source_rgb(0.98, 0.85, 0.55); c.fill()
    glow(c, x + 120, FY - 170, 160, (1, 0.8, 0.5), 0.35)
    book = (x + 10, FY - 158)
    if d < 352:
        # cycle: writes a word (head down), stands, sticks it on the wall, sits again; later also talks out loud (hand gestures)
        if ph < 0.55:   # writing
            P = sit(x - 40, FY - 30, t, 'chair', s=S); hip = P[0]
            pen = (book[0] + 20 + 14 * math.sin(t * 18), book[1] - 4 + 3 * math.cos(t * 23))
            P = (hip, 0.3, [pen, (book[0] - 10, book[1] - 2)], P[3])
            r = fig(c, P, face=1, scale=S, brow=0.7, mouth=None)
            rbox(c, book[0] - 26, book[1] - 6, 70, 8, 2); c.set_source_rgb(0.95, 0.95, 0.9); c.fill()
        else:   # sticks the new note up
            u = (ph - 0.55) / 0.45; nx, ny, rot = notes_pos(n, x0)
            reach = eio(clamp(u / 0.6)); back_ = eio(clamp((u - 0.6) / 0.4))
            P = blend(sit(x - 40, FY - 30, t, 'chair', s=S), stand(x - 60, FY, t, s=S), clamp(reach * 1.5) * (1 - back_))
            hip = P[0]; hand = (lerp(hip[0] + 30, nx + 20, reach * (1 - back_)), lerp(hip[1] - 50, ny + 18, reach * (1 - back_)))
            P = (hip, P[1] - 0.05, [hand, P[2][1]], P[3])
            r = fig(c, P, face=1 if hand[0] > hip[0] else -1, scale=S, brow=0.5, mouth='smile' if d > 150 else None)
            if reach * (1 - back_) > 0.05 and u < 0.62:
                c.save(); c.translate(hand[0], hand[1]); c.rectangle(-22, -18, 44, 36); c.set_source_rgb(*NOTE_COLS[n % 4]); c.fill(); c.restore()
            if 0.58 < u < 0.75:   # the word he just learned pops out
                k = seg(u, 0.58, 0.64) * (1 - seg(u, 0.7, 0.75)); pop(c, WORDS[n % len(WORDS)], nx + 22, ny - 14, 26, (1, 1, 1), k, name='Inter', lw=5)
        # chair
        line(c, [(x - 90, FY), (x - 80, FY - 70), (x - 20, FY - 70), (x - 10, FY)], (0.35, 0.22, 0.14), 7)
        line(c, [(x - 90, FY - 70), (x - 100, FY - 170)], (0.35, 0.22, 0.14), 7)
    else:   # the interview: a stranger walks in, they shake hands
        u = seg(t, T_END + 0.3, T_END + 1.4)
        ix = lerp(x1 + 120, x + 70, eout(u))
        P = walk(ix, FY, t, s=S, face=-1) if u < 1 else stand(ix, FY, t, s=S)
        hs = seg(t, T_END + 1.5, T_END + 1.9); shake = 8 * math.sin(t * 18) * hs
        if u >= 1: P = (P[0], 0.0, [(ix - 60 * S, P[0][1] - 40 * S + shake), (ix + 24 * S, P[0][1] - 4 * S)], P[3])
        ri = fig(c, P, face=-1, scale=S, mouth='smile', alpha=0.95)
        nx, ny = ri['neck']; line(c, [(nx, ny + 4), (nx - 4, ny + 46)], (0.3, 0.45, 0.85), 8, outline=False)   # a tie
        P = stand(x - 40, FY, t, s=S); hip = P[0]
        if u >= 1: P = (hip, 0.0, [(hip[0] + 60 * S, hip[1] - 40 * S + shake), (hip[0] - 26 * S, hip[1] - 4 * S)], P[3])
        r = fig(c, P, face=1, scale=S, mouth='smile', brow=0.2)
    return r

def shy(c, d, t):
    x0, x1 = LANES['S']; x = cx('S')
    # a shelf that fills with books she reads
    line(c, [(x0 + 170, 900), (x1 - 20, 900)], (0.45, 0.3, 0.2), 9); line(c, [(x0 + 170, 1050), (x1 - 20, 1050)], (0.45, 0.3, 0.2), 9)
    nb = int(18 * clamp(d / 340))
    for i in range(nb):
        row, k = i // 9, i % 9; r_ = rr(i + 40); h = r_.uniform(50, 80)
        c.rectangle(x0 + 180 + k * 17, (900 if row == 0 else 1050) - 4 - h, 14, h); c.set_source_rgb(*[(0.8, 0.3, 0.3), (0.3, 0.5, 0.8), (0.9, 0.75, 0.3), (0.35, 0.7, 0.45), (0.6, 0.4, 0.75)][i % 5]); c.fill()
    # an armchair
    rbox(c, x - 120, FY - 120, 150, 120, 20); c.set_source_rgb(0.45, 0.38, 0.6); c.fill(); rbox(c, x - 130, FY - 220, 50, 220, 20); c.fill()
    P = sit(x - 60, FY - 40, t, 'chair', s=S); hip = P[0]; bk = (hip[0] + 56 * S, hip[1] - 56 * S)
    P = (hip, -0.05, [bk, (bk[0] + 12, bk[1] + 4)], P[3])
    flinch = seg(t, T_END + 0.6, T_END + 1.0) * 0
    r = fig(c, P, face=1, scale=S, brow=-0.7, mouth=None, eyes=True)
    c.save(); c.translate(bk[0] + 6, bk[1] - 6); c.rotate(-0.3); c.rectangle(-30, -20, 30, 40); c.set_source_rgb(0.97, 0.95, 0.88); c.fill(); c.rectangle(0, -20, 30, 40); c.fill()
    c.rectangle(-32, -22, 64, 44); c.set_source_rgb(0.3, 0.5, 0.8); c.set_line_width(4); c.stroke(); c.restore()
    # zipped mouth
    hx, hy = r['head']; mx_ = hx + 7 * S; my_ = hy + 10 * S
    c.move_to(mx_ - 10, my_); c.line_to(mx_ + 10, my_); c.set_source_rgb(0.05, 0.05, 0.07); c.set_line_width(3); c.stroke()
    for q in range(5): c.move_to(mx_ - 8 + q * 4, my_ - 3); c.line_to(mx_ - 8 + q * 4, my_ + 3); c.set_line_width(1.5); c.stroke()
    return r

def thought(c, x, y, txt, k, col):
    if k <= 0: return
    font(c, 'Inter', 22); w = c.text_extents(txt)[4] + 40; x = clamp(x, w / 2 + 20, W - w / 2 - 20)
    c.save(); c.translate(x, y); c.scale(back(min(1, k * 2)), back(min(1, k * 2)))
    c.new_path(); c.save(); c.scale(w / 2, 34); c.arc(0, 0, 1, 0, TAU); c.restore(); c.set_source_rgba(1, 1, 1, 0.92 * min(1, k * 3)); c.fill()
    for q, rr_ in enumerate((10, 6)): c.new_path(); c.arc(-w * 0.2 + q * 14, 44 + q * 18, rr_, 0, TAU); c.fill()
    c.move_to(-w / 2 + 20, 8); c.set_source_rgba(0.1, 0.1, 0.15, min(1, k * 3)); c.show_text(txt); c.restore()

def frame(c, t):
    d = DAYS(t); heads = {}
    ze = eio(seg(t, T_END, T_END + 1.0)) * (1 - eio(seg(t, T - 3.9, T - 3.4)))
    z = lerp(1.0 + 0.02 * t / T, 1.6, ze); fx = lerp(W / 2, cx('D') + 20, ze); fy = lerp(H / 2 + 20, 1200, ze)
    c.save(); cam(c, z, fx, fy, 0, t)
    c.set_source_rgb(0.06, 0.05, 0.07); c.paint()
    for k in 'ADS': room(c, k, d, t)
    heads['A'] = app_guy(c, d, t)['head']
    heads['S'] = shy(c, d, t)['head']
    heads['D'] = daily(c, d, t)['head']
    for xw in (360, 720):
        g = cairo.LinearGradient(xw - 10, 0, xw + 10, 0); g.add_color_stop_rgb(0, 0.04, 0.03, 0.04); g.add_color_stop_rgb(0.5, 0.16, 0.14, 0.16); g.add_color_stop_rgb(1, 0.04, 0.03, 0.04)
        c.rectangle(xw - 10, 380, 20, H); c.set_source(g); c.fill()
    c.restore()
    bloom(c.get_target(), c, 0.2, 0.28, 150)
    c.save(); cam(c, z, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for k in 'ADS': level_bar(c, k, d, a); chip(c, NAMES[k], cx(k), FY + 90, COL[k], a, 28, 0.5)
    mono(c, f'{int(min(d, 352) * 10):,} WORDS', cx('D'), FY + 150, 24, (1, 1, 1), a, 0.5)
    says(c, {'A': [('7 DAY STREAK! EASY.', 2, 8), ("I'LL DO IT TOMORROW.", 70, 110), ('ENGLISH IS TOO HARD.', 250, 290)],
             'D': [('H-HELLO. MY NAME... IS?', 9, 40), ('I AM LEARNING ENGLISH.', 120, 160), ("I'VE PRACTICED EVERY DAY.", 300, 340)],
             'S': [('...', 44, 66), ('...', 200, 230)]}, d, heads, COL, dy=-70)
    if 44 <= d <= 66: thought(c, heads['S'][0] - 60, heads['S'][1] - 190, 'I KNOW THIS WORD...', seg(d, 44, 47) * (1 - seg(d, 63, 66)), COL['S'])
    if 170 <= d <= 196: thought(c, heads['S'][0] - 60, heads['S'][1] - 120, 'WHAT IF THEY LAUGH?', seg(d, 170, 173) * (1 - seg(d, 193, 196)), COL['S'])
    if 300 <= d <= 340: thought(c, heads['S'][0] - 60, heads['S'][1] - 120, 'MY ACCENT IS BAD.', seg(d, 300, 304) * (1 - seg(d, 336, 340)), COL['S'])
    says_t(c, {'D': [('NICE TO MEET YOU.', T_END + 1.9, T_END + 3.0), ("I'M READY FOR THIS JOB.", T_END + 3.1, T - 3.6)]}, t, heads, COL, dy=-70)
    c.restore()
    hd = 1 - ze
    if hd > 0:
        c.push_group(); header(c, t, d, [('WHO SPEAKS ENGLISH ', (1, 1, 1)), ('IN 1 YEAR?', (0.45, 1.0, 0.6))], 'THREE LEARNERS. ONE YEAR.', (0.45, 1.0, 0.6), 'calendar', seg(t, 0.9, 1.3))
        c.pop_group_to_source(); c.paint_with_alpha(hd)
    e = seg(t, T_END + 2.6, T_END + 3.0) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'DAILY GOT THE JOB.', W / 2, 520, 86, COL['D'], e)
    end_card(c, t, T, (0.45, 1.0, 0.6), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'lofi', 'f', 82)
    # Daily: pen scratches while writing, a pop when a note goes up
    tt = 0.0
    while tt < T_END:
        ph = (tt * 0.6) % 1
        if tt > 1.2 and ph < 0.5:
            m = int(0.12 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (bpf(snd.noise(m, int(tt * 50)), 2500, 7000) * np.sin(np.pi * x / 0.12) * 0.12).astype(np.float32))
        tt += 0.15
    k = 0
    while True:
        tt = (k + 0.55 + 0.6 * 0.45) / 0.6
        if tt > T_END: break
        if tt > 1.2: mx.put(mx.fx, tt, tick(k, 1800), 0.5); mx.put(mx.fx, tt + 0.05, lpf(bell(1046.5 if k % 2 else 1318.5, 0.3), 5000), 0.06)
        k += 1
    # App Guy: phone buzz for every ignored reminder; game blips
    for k in range(60):
        tt = (k + 0.02) / 0.8
        if DAYS.t_of(8) < tt < T_END:
            m = int(0.25 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (np.sign(np.sin(TAU * 170 * x)) * 0.05 * (np.sin(TAU * 20 * x) > 0)).astype(np.float32))
    for k in range(7): mx.sfx(DAYS.t_of(1 + k) + 0.05, 'ding', 0.2)
    mx.sfx(DAYS.t_of(8), 'clunk', 0.5)
    mx.sfx(T_END + 0.3, 'whoosh', 0.6); mx.sfx(T_END + 1.5, 'pop', 0.5); mx.sfx(T_END + 2.6, 'tada', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 0.9)
