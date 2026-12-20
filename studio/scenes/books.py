"""WHO READS 52 BOOKS IN 1 YEAR? A dollhouse cut-away: three flats stacked, each with its own lamp and window.
Scroller scrolls (pizza boxes pile up), Too Busy watches TV while saying he has no time, Reader reads a book a week (the stack grows)."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='books', cta='READ 20 PAGES TODAY.', topic='Three flats: who reads 52 books in 1 year?', yt_title='Who reads 52 books in 1 year? 📚',
            description='Three neighbours, one year. Scroller scrolls, Too Busy has no time (but watches TV), Reader reads a book a week. Who is a different person after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'reading habit', 'books', 'stickman', 'animation', 'self improvement', 'mindset'])
T = 28.0; THUMB_T = 20.0
DAYS = Days(1.2, 23.0, 0.6)
FLOORS = [(420, 900), (920, 1400), (1420, 1900)]
WHO = ['S', 'B', 'R']
COL = {'S': (1.0, 0.5, 0.7), 'B': (0.75, 0.6, 1.0), 'R': (1.0, 0.85, 0.35)}
NAMES = {'S': 'SCROLLER', 'B': 'TOO BUSY', 'R': 'READER'}
WALL = [(0.32, 0.25, 0.35), (0.22, 0.28, 0.33), (0.36, 0.3, 0.22)]
BCOL = [(0.85, 0.25, 0.25), (0.25, 0.5, 0.85), (0.95, 0.75, 0.25), (0.3, 0.7, 0.4), (0.9, 0.5, 0.2), (0.6, 0.35, 0.75), (0.9, 0.9, 0.85)]
def floor_of(i): return FLOORS[i][1] - 40
def books_of(d): return 52 * clamp((d - 3) / 352)

def room(c, i, d, t):
    y0, y1 = FLOORS[i]
    c.rectangle(0, y0, W, y1 - y0); c.set_source_rgb(*WALL[i]); c.fill()
    for k in range(0, W, 60):   # wallpaper stripes
        c.rectangle(k, y0, 30, y1 - y0 - 40); c.set_source_rgba(1, 1, 1, 0.03); c.fill()
    c.rectangle(0, y1 - 40, W, 40); c.set_source_rgb(0.45, 0.3, 0.2); c.fill()
    for k in range(0, W, 90): c.move_to(k, y1 - 40); c.line_to(k, y1); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(2); c.stroke()
    # window with the season outside
    sn = season(d + 60); a = int(sn) % 4; b = (a + 1) % 4; u = ease(sn - int(sn))
    out = [(0.55, 0.8, 0.95), (0.4, 0.7, 1.0), (0.95, 0.7, 0.45), (0.75, 0.8, 0.9)]
    wx, wy, ww, wh = 60, y0 + 70, 170, 200
    g = cairo.LinearGradient(0, wy, 0, wy + wh); g.add_color_stop_rgb(0, *mix(out[a], out[b], u)); g.add_color_stop_rgb(1, *mix(out[a], out[b], u)[:2], 0.95)
    c.rectangle(wx, wy, ww, wh); c.set_source(g); c.fill()
    leaf = [(0.5, 0.85, 0.4), (0.25, 0.65, 0.3), (0.95, 0.55, 0.2), (0.95, 0.97, 1.0)]
    c.new_path(); c.arc(wx + 60, wy + wh, 70, math.pi, TAU); c.set_source_rgb(*mix(leaf[a], leaf[b], u)); c.fill()
    if 2.8 < sn < 3.9:
        for k in range(14):
            r_ = rr(k + i * 20); x = wx + r_.uniform(0, ww); yy = wy + (r_.uniform(0, wh) + t * 60) % wh
            c.new_path(); c.arc(x, yy, 3, 0, TAU); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    c.rectangle(wx, wy, ww, wh); c.set_source_rgb(0.9, 0.88, 0.82); c.set_line_width(10); c.stroke()
    c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2); c.set_line_width(6); c.stroke()

def lamp(c, x, y, on, i):
    line(c, [(x, y), (x, y + 90)], (0.2, 0.2, 0.22), 4, outline=False)
    c.new_path(); c.move_to(x - 40, y + 130); c.line_to(x - 22, y + 90); c.line_to(x + 22, y + 90); c.line_to(x + 40, y + 130); c.close_path(); c.set_source_rgb(0.95, 0.85, 0.6); c.fill()
    if on: glow(c, x, y + 160, 330, (1, 0.8, 0.5), 0.3 * on)

def frame(c, t):
    d = DAYS(t); heads = {}
    tend = DAYS.t_of(358)
    ze = eio(seg(t, tend, tend + 1.0)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    camz = lerp(1.0, 1.35, ze); fx = lerp(W / 2, 640, ze); fy = lerp(H / 2, 1140 + 400, ze)
    c.save(); cam(c, camz, fx, fy, 0, t)
    c.set_source_rgb(0.08, 0.07, 0.08); c.paint()
    # --- flat 1: Scroller on the couch; pizza boxes pile up
    i = 0; room(c, i, d, t); lamp(c, 760, FLOORS[i][0], 0.4, i); g = floor_of(i)
    rbox(c, 380, g - 90, 300, 90, 20); c.set_source_rgb(0.75, 0.3, 0.35); c.fill(); rbox(c, 380, g - 150, 60, 150, 18); c.fill()
    nbox = int(12 * clamp(d / 340))
    for k in range(nbox):
        c.save(); c.translate(780 + (k % 2) * 10, g - 14 - k * 22); c.rotate(0.03 * math.sin(k * 3)); c.rectangle(-70, -10, 140, 20); c.set_source_rgb(0.85, 0.75, 0.55); c.fill_preserve(); c.set_source_rgb(0.4, 0.3, 0.2); c.set_line_width(2); c.stroke(); c.restore()
    P = sit(470, g - 40, t, 'phone'); hip = P[0]; th = math.sin(t * 6) * 6
    P = (hip, -0.35 - 0.15 * clamp(d / 365), [(hip[0] + 40, hip[1] - 66 + th), (hip[0] + 36, hip[1] - 62)], P[3])
    r = fig(c, P, face=1, brow=-0.2 * clamp(d / 200), eyes=True, rim=(0.5, 0.7, 1, 0.5)); heads['S'] = r['head']
    px, py = r['hands'][0]; rbox(c, px - 6, py - 26, 18, 30, 4); c.set_source_rgb(0.05, 0.05, 0.08); c.fill(); glow(c, px + 3, py - 12, 90, (0.5, 0.7, 1), 0.45)
    # --- flat 2: Too Busy says he has no time, while the TV is on
    i = 1; room(c, i, d, t); lamp(c, 300, FLOORS[i][0], 0.2, i); g = floor_of(i)
    c.rectangle(820, g - 260, 180, 110); c.set_source_rgb(0.05, 0.05, 0.07); c.fill()
    tvc = mix((0.3, 0.6, 1), (1, 0.4, 0.5), 0.5 + 0.5 * math.sin(t * 3)); c.rectangle(830, g - 250, 160, 90); c.set_source_rgb(*tvc); c.fill()
    glow(c, 910, g - 205, 260, tvc, 0.35); line(c, [(860, g - 150), (840, g), (980, g), (960, g - 150)], (0.3, 0.2, 0.15), 6)
    # the shelf with one book that collects dust and a cobweb
    line(c, [(330, g - 300), (560, g - 300)], (0.5, 0.35, 0.2), 10)
    c.rectangle(380, g - 360, 26, 56); c.set_source_rgb(0.25, 0.5, 0.85); c.fill()
    dust = clamp(d / 300)
    for k in range(int(30 * dust)):
        r_ = rr(k + 5); c.new_path(); c.arc(375 + r_.uniform(0, 36), g - 362 + r_.uniform(-2, 4), 1.8, 0, TAU); c.set_source_rgba(0.85, 0.85, 0.8, 0.7); c.fill()
    if dust > 0.3:
        cw = (dust - 0.3) / 0.7; cx_, cy_ = 560, g - 300
        for k in range(5):
            a_ = math.pi / 2 + k * 0.35 + 0.4; c.move_to(cx_, cy_); c.line_to(cx_ - math.cos(a_ - 0.9) * 80 * cw, cy_ - math.sin(a_ - 0.9) * 80 * cw)
        for rr_ in (20, 40, 60):
            c.new_path(); c.arc(cx_, cy_, rr_ * cw, math.pi, math.pi * 1.5)
        c.set_source_rgba(0.9, 0.9, 0.9, 0.5); c.set_line_width(1.5); c.stroke()
    rbox(c, 520, g - 80, 170, 80, 14); c.set_source_rgb(0.3, 0.35, 0.5); c.fill(); rbox(c, 660, g - 140, 40, 140, 14); c.fill()
    P = sit(610, g - 30, t, 'chair', face=1); hip = P[0]
    P = (hip, -0.2, [(hip[0] + 55, hip[1] - 50), (hip[0] + 20, hip[1] - 20)], P[3])
    r = fig(c, P, face=1, brow=0.2, rim=tvc + (0.5,)); heads['B'] = r['head']
    hx, hy = r['hands'][0]; rbox(c, hx - 5, hy - 14, 12, 26, 4); c.set_source_rgb(0.15, 0.15, 0.18); c.fill()
    # --- flat 3: Reader in an armchair, one book a week; the stacks grow
    i = 2; room(c, i, d, t); g = floor_of(i)
    rd = 1 - ze * 0
    lamp(c, 600, FLOORS[i][0], 1.0, i)
    rbox(c, 420, g - 140, 70, 140, 16); c.set_source_rgb(0.6, 0.35, 0.2); c.fill(); rbox(c, 420, g - 80, 210, 80, 16); c.fill(); rbox(c, 600, g - 110, 50, 110, 14); c.fill()
    n = books_of(d); full = int(n)
    for k in range(full):
        s_, h_ = k // 18, k % 18; r_ = rr(k)
        x = 720 + s_ * 100 + r_.uniform(-6, 6); y = g - 16 - h_ * 17
        c.rectangle(x - 38, y - 8, 76, 16); c.set_source_rgb(*BCOL[k % 7]); c.fill_preserve(); c.set_source_rgb(0.1, 0.08, 0.06); c.set_line_width(2); c.stroke()
    P = sit(500, g - 50, t, 'chair'); hip = P[0]; bk = (hip[0] + 58, hip[1] - 66)
    fr = n - full; fly = fr < 0.18 and full > 0
    P = (hip, -0.05, [bk, (bk[0] + 12, bk[1] + 4)], P[3])
    r = fig(c, P, face=1, brow=0.3, mouth='smile' if d > 200 else None, rim=(1, 0.8, 0.5, 0.5)); heads['R'] = r['head']
    if not fly:   # open book, a page turning
        c.save(); c.translate(bk[0] + 6, bk[1] - 8); c.rotate(-0.35)
        c.rectangle(-36, -24, 36, 46); c.set_source_rgb(0.97, 0.95, 0.88); c.fill(); c.rectangle(0, -24, 36, 46); c.fill()
        c.rectangle(-38, -26, 76, 50); c.set_source_rgb(*BCOL[full % 7]); c.set_line_width(4); c.stroke()
        pg = (t * 1.6) % 1
        if pg < 0.4:
            w_ = 36 * math.cos(pg / 0.4 * math.pi); c.rectangle(0, -24, w_, 46); c.set_source_rgb(0.92, 0.9, 0.82); c.fill()
        c.restore()
    else:   # the finished book flies onto the stack
        k = full - 1; s_, h_ = k // 18, k % 18; tx_, ty_ = 720 + s_ * 100, g - 16 - h_ * 17; u = eio(fr / 0.18)
        x = lerp(bk[0], tx_, u); y = lerp(bk[1], ty_, u) - 120 * math.sin(u * math.pi)
        c.save(); c.translate(x, y); c.rotate(u * TAU); c.rectangle(-38, -8, 76, 16); c.set_source_rgb(*BCOL[k % 7]); c.fill(); c.restore()
    # floor slabs between the flats
    for y in (900, 1400): c.rectangle(0, y, W, 20); c.set_source_rgb(0.12, 0.1, 0.1); c.fill()
    c.restore()
    bloom(c.get_target(), c, 0.2, 0.3, 140)
    c.save(); cam(c, camz, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0) * (1 - ze)
    for i, k in enumerate(WHO): chip(c, NAMES[k], W - 40, FLOORS[i][0] + 54, COL[k], a, 28, 1.0)
    mono(c, f'SCREEN TIME {int(d * 5.2):,} h', W - 40, FLOORS[0][0] + 104, 24, (1, 1, 1), a)
    mono(c, 'BOOKS 0', W - 40, FLOORS[1][0] + 104, 24, (1, 1, 1), a)
    mono(c, f'BOOKS {int(books_of(d))}', W - 40, FLOORS[2][0] + 104, 24, (1, 1, 1), a)
    says(c, {'S': [('JUST 5 MORE MINUTES.', 2, 30), ('WAIT, WHAT DAY IS IT?', 150, 200), ('WHERE DID THE YEAR GO?', 320, 360)],
             'B': [("I'D READ, BUT I'M TOO BUSY.", 32, 80), ('ONE MORE EPISODE.', 210, 260)],
             'R': [('20 PAGES A DAY.', 82, 120), ("THAT'S A BOOK A WEEK.", 122, 148), ('52.', 340, 365)]}, d, heads, COL, dy=-50)
    c.restore()
    header(c, t, d, [('WHO READS 52 BOOKS', (1, 1, 1)), ('IN 1 YEAR?', (1, 0.85, 0.35))], 'THREE NEIGHBOURS. ONE YEAR.', (1, 0.85, 0.35), 'left', seg(t, 0.9, 1.3))
    e = seg(t, tend + 0.9, tend + 1.3) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'READER READ 52 BOOKS.', W / 2, 560, 76, COL['R'], e)
    end_card(c, t, T, (1, 0.85, 0.35), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'lofi', 'am', 74)
    for k in range(1, 53):   # a soft thump each time a book lands on the stack
        d = 3 + k / 52 * 352; tt = DAYS.t_of(d) + 0.15
        mx.put(mx.fx, tt, lpf(kick(70), 900) * 0.3)
    pages = [tt for tt in np.arange(1.3, T - 4, 1 / 1.6)]
    for k, tt in enumerate(pages):
        m = int(0.18 * snd.SR); x = np.arange(m) / snd.SR
        mx.put(mx.fx, tt, (bpf(snd.noise(m, k), 2000, 7000) * np.sin(np.pi * x / 0.18) * 0.12).astype(np.float32))
    tend = DAYS.t_of(358); mx.sfx(tend + 0.9, 'tada', 0.5); mx.sfx(T - 3.4, 'thud', 0.6)
    n = mx.n; x = np.arange(n) / snd.SR
    vinyl = hpf(snd.noise(n, 13), 3000) * 0.02 + (np.random.default_rng(1).random(n) > 0.9997) * 0.3
    master(mx, path, T, 0.8, vinyl.astype(np.float32))
