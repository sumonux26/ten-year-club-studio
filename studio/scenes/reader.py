"""SCROLLER vs READER - same bedtime, different habit. Real numbers: 3 hours of scrolling a night = 1,095 hours a year
(45 full days); 10 pages a night = 3,650 pages = about 12 books. The reader is not perfect either: some nights only
2 pages. Day 365: the phone shows the year's screen time. Twist line: where did yours go?"""
from st import *

META = dict(id='reader', cta='READ 10 PAGES TONIGHT.', topic='Scroller vs Reader: 3 hours of reels vs 10 pages a night for 1 year',
            yt_title='Scroller vs Reader: 1 Year of Nights 📱📖',
            description='Same bedtime. One scrolled "just 5 minutes" every night, one read 10 pages. After 365 nights: 1,095 hours vs 12 books. Comment 1 or 2.',
            tags=['one year challenge', 'screen time', 'reading', 'habits', 'stickman', 'animation', 'self improvement'])
SH = [0.0, 3.0, 7.6, 12.0, 16.4, 20.6, 25.4, 29.0]
T = 35.0; THUMB_T = 23.4
CS, CR, CY = (1.0, 0.4, 0.65), (0.4, 0.85, 1.0), (1, 0.85, 0.35)
COLS = {'S': CS, 'R': CR, 'Y': CY}
FY = 1350; BED = FY - 190
NIGHT = ((0.06, 0.04, 0.11), (0.015, 0.01, 0.03), (0.06, 0.05, 0.09))
MORNING = ((0.1, 0.06, 0.05), (0.03, 0.02, 0.02), (0.09, 0.06, 0.06))
BOOKC = [(0.9, 0.3, 0.3), (0.3, 0.6, 0.95), (1, 0.75, 0.25), (0.4, 0.8, 0.45), (0.75, 0.45, 0.9), (1, 0.5, 0.3)]

def day_of(t):
    i, u = shot_of(SH, t)
    return [1, 1, 1, int(lerp(2, 180, ease(clamp(u / 3.8)))), 200, 365, 365, 365][i]

# ------------------------------------------------------------------ props
def bed(c, x0, x1, col=(0.4, 0.35, 0.7)):
    col = tuple(v * 0.45 for v in col)
    rbox(c, x0, BED, x1 - x0, 110, 16); c.set_source_rgb(*col); c.fill()
    rbox(c, x0 - 30, BED - 230, 50, 230 + 190, 14); c.set_source_rgb(*[v * 0.8 for v in col]); c.fill()
    for lx in (x0, x1 - 30): c.rectangle(lx, BED + 110, 26, FY - BED - 110); c.set_source_rgb(*[v * 0.6 for v in col]); c.fill()
    rbox(c, x0 + 10, BED - 50, 150, 54, 22); c.set_source_rgb(0.42, 0.42, 0.52); c.fill()

def phone(c, x, y, s, t, glow_k=1.0):
    glow(c, x, y - 20 * s, 170 * s, (0.4, 0.6, 1), 0.45 * glow_k)
    c.save(); c.translate(x, y); c.rotate(-0.25)
    rbox(c, -14 * s, -26 * s, 28 * s, 52 * s, 6 * s); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    col = BOOKC[int(t * 3.3) % len(BOOKC)]
    rbox(c, -11 * s, -22 * s, 22 * s, 44 * s, 4 * s); c.set_source_rgb(*mix(col, (1, 1, 1), 0.2)); c.fill()
    c.restore()

def book(c, x, y, s, flip=0.0, col=(0.3, 0.6, 0.95)):
    c.save(); c.translate(x, y)
    for sd in (-1, 1):
        c.new_path(); c.move_to(0, 0); c.line_to(sd * 34 * s, -8 * s); c.line_to(sd * 34 * s, 30 * s); c.line_to(0, 36 * s); c.close_path()
        c.set_source_rgb(0.98, 0.96, 0.9); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(3 * s); c.stroke()
    if 0 < flip < 1:   # a page turning over
        w = 34 * s * math.cos(flip * math.pi)
        c.new_path(); c.move_to(0, 0); c.line_to(w, -8 * s - 6 * s * math.sin(flip * math.pi)); c.line_to(w, 30 * s); c.line_to(0, 36 * s); c.close_path()
        c.set_source_rgb(0.92, 0.9, 0.84); c.fill()
    for q in range(4):
        for sd in (-1, 1): c.move_to(sd * 6 * s, (2 + q * 7) * s); c.line_to(sd * 28 * s, (q * 7) * s); c.set_source_rgba(0.4, 0.4, 0.45, 0.5); c.set_line_width(1.5 * s); c.stroke()
    c.restore()

def closed_book(c, x, y, w, h, col):
    rbox(c, x, y, w, h, 4); c.set_source_rgb(*col); c.fill(); c.rectangle(x + 4, y + 8, w - 8, 4); c.set_source_rgba(1, 1, 1, 0.5); c.fill()

def shelf(c, x0, y0, n, k=1.0, w=360):
    for row in range(3):
        y = y0 + row * 150; c.rectangle(x0, y + 120, w, 14); c.set_source_rgb(0.3, 0.19, 0.12); c.fill()
    for q in range(n):
        row, col = q // 6, q % 6; r_ = rr(q); hh = 90 + r_.uniform(0, 26); kq = 1 if q < n - 1 else k
        c.save(); c.translate(x0 + 20 + col * 56, y0 + row * 150 + 120); sc = back(min(1, kq * 1.4)); c.scale(1, sc)
        closed_book(c, 0, -hh, 44, hh, BOOKC[q % len(BOOKC)]); c.restore()

def nightstand(c, x, lamp_on):
    rbox(c, x - 60, FY - 170, 120, 170, 10); c.set_source_rgb(0.2, 0.14, 0.1); c.fill()
    line(c, [(x, FY - 170), (x, FY - 280)], (0.3, 0.3, 0.35), 6, outline=False)
    c.new_path(); c.move_to(x - 50, FY - 280); c.line_to(x + 50, FY - 280); c.line_to(x + 30, FY - 350); c.line_to(x - 30, FY - 350); c.close_path()
    c.set_source_rgb(*((1, 0.85, 0.55) if lamp_on else (0.4, 0.35, 0.3))); c.fill()
    if lamp_on: glow(c, x, FY - 300, 520, (1, 0.75, 0.4), 0.4 * lamp_on)

def sitter(c, t, x, s, seed, col, hands_fn, **kw):
    P = sit(x, BED, t, 'floor', s, 1); P = (P[0], -0.12, P[2], P[3])
    if hands_fn: P = with_hands(P, hands_fn(P))
    return person(c, P, t, seed, s, col=col, face=1, **kw)

def blanket(c, x0, x1, y, h, col): rbox(c, x0, y, x1 - x0, h, 24); c.set_source_rgb(*[v * 0.5 for v in col]); c.fill()

# ------------------------------------------------------------------ shots
def s_hook(c, t, u):
    room(c, *NIGHT, FY); wall_clock(c, 540, 700, 60, 11.0)
    heads = {}; s = 1.55
    for k, x0, x1, seed, col in (('S', 70, 500, 1, CS), ('R', 600, 1030, 2, CR)):
        bed(c, x0, x1, (0.45, 0.25, 0.55) if k == 'S' else (0.25, 0.35, 0.65))
        x = x0 + 90
        if k == 'S':
            r = sitter(c, t, x, s, seed, col, lambda P: [mouth_pt(P, s, 1, 3) , mouth_pt(P, s, 1, 3.4)], brow=-0.2)
            phone(c, r['hands'][0][0] + 6, r['hands'][0][1] + 6, s, t)
        else:
            r = sitter(c, t, x, s, seed, col, lambda P: [(head_of(P, s)[0] + 40 * s, head_of(P, s)[1] + 60 * s)] * 2, brow=0.3)
            book(c, r['hands'][0][0] + 10, r['hands'][0][1] - 20, s * 1.1)
            glow(c, r['hands'][0][0], r['hands'][0][1], 200, (1, 0.8, 0.5), 0.3)
        blanket(c, x + 20, x1 - 10, BED - 40, 70, (0.9, 0.5, 0.65) if k == 'S' else (0.45, 0.7, 0.95)); heads[k] = r['head']
    a = seg(u, 0.2, 0.5)
    name_tag(c, 'SCROLLER', heads['S'][0] + 40, heads['S'][1] - 80, CS, a, 46); name_tag(c, 'READER', heads['R'][0] + 40, heads['R'][1] - 80, CR, a, 46)
    pop(c, 'SAME BEDTIME.', W / 2, 470, 84, (1, 1, 1), seg(u, 0.4, 0.7)); pop(c, 'DIFFERENT HABIT.', W / 2, 570, 70, CY, seg(u, 1.1, 1.4))

def s_scroll(c, t, u):
    room(c, *NIGHT, FY)
    hrs = 11.07 + 3.1 * ease(seg(u, 1.6, 3.6))
    wall_clock(c, 820, 600, 90, hrs)
    hh = int(hrs) % 12 or 12; mm = int((hrs % 1) * 60); ap = 'PM' if hrs < 12 else 'AM'
    pop(c, f'{hh}:{mm:02d} {ap}', 820, 760, 64, (1, 0.45, 0.5) if hrs > 12 else (1, 1, 1), 1, name='Anton', lw=8)
    bed(c, 160, 1000, (0.45, 0.25, 0.55)); s = 2.3; x = 280
    tired = seg(u, 3.0, 3.6)
    r = sitter(c, t, x, s, 1, CS, lambda P: [mouth_pt(P, s, 1, 3), mouth_pt(P, s, 1, 3.4)], brow=-0.2 - 0.5 * tired, mouth='o' if tired > 0.5 else None)
    hx, hy = r['hands'][0]; phone(c, hx + 8, hy + 6, s, t * (1 + 2 * seg(u, 1.6, 2.0)))
    thumb = 6 * math.sin(t * 14); line(c, [(hx + 10, hy + 20 + thumb), (hx + 16, hy - 6 + thumb)], (1, 1, 1), 6, outline=False)
    blanket(c, x + 40, 990, BED - 46, 80, (0.9, 0.5, 0.65))

def s_read(c, t, u):
    lamp = 1 - seg(u, 2.9, 3.0)
    room(c, *[mix(v, (0.05, 0.04, 0.1), 0.5 * (1 - lamp)) for v in NIGHT], FY)
    nightstand(c, 100, lamp); bed(c, 220, 1000, (0.25, 0.35, 0.65)); s = 2.3; x = 340
    lie = eio(seg(u, 3.1, 3.6))
    if lie <= 0:
        r = sitter(c, t, x, s, 2, CR, lambda P: [(head_of(P, s)[0] + 40 * s, head_of(P, s)[1] + 62 * s)] * 2, brow=0.3)
        pg = min(10, 1 + int(u / 0.28)); fl = (u / 0.28) % 1 if u < 2.6 else 0
        book(c, r['hands'][0][0] + 10, r['hands'][0][1] - 22, s * 1.1, fl)
        pop(c, f'PAGE {pg}', r['head'][0] + 260, r['head'][1] - 40, 60, CR, seg(u, 0.2, 0.4) * (1 - seg(u, 2.7, 2.9)), lw=8)
        if u > 2.6: pop(c, 'DONE.', r['head'][0] + 260, r['head'][1] - 40, 70, CY, seg(u, 2.7, 2.9), lw=9)
    else:
        A = sit(x, BED, t, 'floor', s, 1); A = (A[0], -0.12, A[2], A[3]); B = lying(x + 140, BED - 22, s)
        P = blend(A, B, lie); r = person(c, P, t, 2, s, col=CR, face=1, eyes=lie < 0.8, zz=t if lie >= 1 else None)
    blanket(c, x + 40 + 60 * lie, 990, BED - 46 - 10 * lie, 80 + 10 * lie, (0.45, 0.7, 0.95))

def s_split(c, t, u):
    d = day_of(t)
    c.save(); c.rectangle(0, 0, 540, H); c.clip()
    room(c, *NIGHT, FY, 0, 540)
    bed(c, 80, 520, (0.45, 0.25, 0.55)); s = 1.6; x = 170
    r = sitter(c, t, x, s, 1, CS, lambda P: [mouth_pt(P, s, 1, 3), mouth_pt(P, s, 1, 3.4)], brow=-0.4)
    phone(c, r['hands'][0][0] + 6, r['hands'][0][1] + 6, s, t * 3); blanket(c, x + 30, 515, BED - 40, 70, (0.9, 0.5, 0.65))
    c.restore()
    c.save(); c.rectangle(540, 0, 540, H); c.clip()
    room(c, (0.03, 0.05, 0.1), (0.01, 0.02, 0.04), (0.04, 0.05, 0.08), FY, 540, W)
    nb = int(12 * (d - 1) / 364 + 0.5) if d > 1 else 0; nb = max(0, int(10 * (d - 1) / 300))
    shelf(c, 620, 620, nb, seg((10 * (d - 1) / 300) % 1, 0, 0.3))
    x = 700; P = stand(x, FY, t, s=1.6); P = with_hands(P, [(head_of(P, 1.6)[0] + 40 * 1.6, head_of(P, 1.6)[1] + 62 * 1.6)] * 2)
    r = person(c, P, t, 2, 1.6, col=CR, face=1, brow=0.3); book(c, r['hands'][0][0] + 8, r['hands'][0][1] - 18, 1.7, (t * 1.5) % 1)
    c.restore()
    c.rectangle(538, 380, 4, H - 380); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    a = seg(u, 0.2, 0.5)
    pop(c, 'SCROLLER', 270, 470, 56, CS, a, lw=9); pop(c, 'READER', 810, 470, 56, CR, a, lw=9)
    for x, lab, num, col in ((270, 'SCREEN TIME', f'{3 * (d - 1):,} H', CS), (810, 'BOOKS FINISHED', str(nb), CR)):
        font(c, 'Inter', 30); w = c.text_extents(lab)[4]; c.move_to(x - w / 2, 1470); c.set_source_rgba(1, 1, 1, 0.8 * a); c.show_text(lab)
        pop(c, num, x, 1575, 100, col, a, lw=10)

def s_tired(c, t, u):
    room(c, (0.03, 0.05, 0.1), (0.01, 0.02, 0.04), (0.05, 0.05, 0.09), FY)
    nightstand(c, 100, 0.7); bed(c, 220, 1000, (0.25, 0.35, 0.65)); s = 2.3; x = 340
    r = sitter(c, t, x, s, 2, CR, lambda P: [(head_of(P, s)[0] + 26 * s, head_of(P, s)[1] + 10 * s)] * 2, eyes=False, zz=t)
    hd = r['head']   # the open book has fallen on his face
    c.save(); c.translate(hd[0] + 12, hd[1] + 10); c.rotate(-0.4); book(c, 0, -10, s * 1.2, 0, (0.95, 0.4, 0.4)); c.restore()
    pop(c, 'PAGE 2', hd[0] + 280, hd[1] - 60, 64, CR, seg(u, 0.3, 0.6), lw=8)
    blanket(c, x + 40, 990, BED - 46, 80, (0.45, 0.7, 0.95))

def s_year(c, t, u):
    room(c, *MORNING, FY)
    rbox(c, 60, 560, 200, 260, 10); c.set_source_rgb(1, 0.85, 0.6); c.fill(); glow(c, 160, 690, 300, (1, 0.8, 0.5), 0.2)
    s = 2.5; x = 250; P = stand(x, FY, t, s=s); hd = head_of(P, s)
    shock = seg(u, 1.0, 1.2)
    ph = (hd[0] + 50 * s, hd[1] + 60 * s - 30 * shock)
    P = with_hands(P, [ph, (ph[0] - 6, ph[1] + 4)])
    r = person(c, P, t, 1, s, col=CS, face=1, brow=-0.3 + 1.2 * shock, mouth='o' if shock > 0.5 else None, sweat=t * 2 if u > 1.4 else None)
    phone(c, r['hands'][0][0] + 8, r['hands'][0][1], s, 0.0)
    k = seg(u, 0.7, 1.0)
    if k > 0:   # the year-in-review card
        c.save(); c.translate(740, 900); sc = back(min(1, k * 1.4)) * 0.9; c.scale(sc, sc)
        rbox(c, -320, -230, 640, 420, 40); c.set_source_rgba(0.08, 0.08, 0.12, 0.95); c.fill_preserve(); c.set_source_rgb(*CS); c.set_line_width(6); c.stroke()
        font(c, 'Inter', 34); s_ = 'YOUR SCREEN TIME THIS YEAR'; w = c.text_extents(s_)[4]; c.move_to(-w / 2, -140); c.set_source_rgb(0.8, 0.8, 0.85); c.show_text(s_)
        n = int(1095 * ease(seg(u, 1.0, 1.9)))
        font(c, 'Anton', 150); s_ = f'{n:,}'; w = c.text_extents(s_)[4]; c.move_to(-w / 2, 40); c.set_source_rgb(*CS); c.show_text(s_)
        font(c, 'Anton', 56); s_ = 'HOURS'; w = c.text_extents(s_)[4]; c.move_to(-w / 2, 130); c.set_source_rgb(1, 1, 1); c.show_text(s_)
        c.restore()
    pop(c, '= 45 FULL DAYS.', 740, 1190, 80, CY, seg(u, 2.2, 2.5), lw=10)

def s_shelf(c, t, u):
    z = lerp(1.0, 1.12, eio(seg(u, 0.5, 3.4)))
    c.save(); cam(c, z, 620, 1000, 0, t)
    room(c, (0.04, 0.06, 0.1), (0.015, 0.02, 0.04), (0.05, 0.06, 0.08), FY)
    rbox(c, 520, 560, 420, 520, 14); c.set_source_rgb(0.16, 0.1, 0.07); c.fill()
    shelf(c, 550, 580, 12, 1, 360)
    glow(c, 730, 800, 420, (1, 0.8, 0.5), 0.25)
    s = 2.4; x = 330; P = stand(x, FY, t, s=s)
    reach = eio(seg(u, 0.6, 1.2)) * (1 - eio(seg(u, 2.2, 2.6)))
    P = with_hands(P, [(lerp(x + 30 * s, 590, reach), lerp(P[0][1] - 4 * s, 720, reach)), rest_hand(P, s, -1)])
    r = person(c, P, t, 2, s, col=CR, face=1, brow=0.4, mouth='smile')
    pop(c, '12 BOOKS.', 730, 500, 90, CR, seg(u, 0.3, 0.6), lw=10)
    c.restore()

CAPS = [(1, 0.3, 1.8, "*SCROLLER:* JUST 5 MINUTES.", 'S'), (1, 2.0, 4.5, "*3* *HOURS* LATER.", 'S'),
        (2, 0.3, 2.8, "*READER:* 10 PAGES. THAT'S IT.", 'R'), (2, 3.0, 4.3, "11:30. *SLEEP.*", 'R'),
        (3, 0.2, 4.3, "EVERY NIGHT. *SAME* *CHOICE.*", 'Y'),
        (4, 0.3, 2.2, "DAY 200. SOME NIGHTS: *2* *PAGES.*", 'R'), (4, 2.3, 4.1, "*STILL* *COUNTS.*", 'R'),
        (5, 2.8, 4.7, "*SCROLLER:* WHERE DID IT GO?", 'S'),
        (6, 1.2, 3.5, "10 PAGES A NIGHT. *12* *BOOKS.*", 'R')]

def frame(c, t):
    i, u = shot_of(SH, t)
    sh = i if i < 7 else 6
    uu = u if i < 7 else t - SH[6]
    [s_hook, s_scroll, s_read, s_split, s_tired, s_year, s_shelf][sh](c, t, uu)
    bloom(c.get_target(), c, 0.3, 0.42, 130)
    ha = 1 - seg(t, SH[7], SH[7] + 0.3)
    sub = {0: '11:00 PM', 4: '11:10 PM', 5: '7:00 AM'}.get(i)
    topbar(c, [('SCROLLER', CS), (' vs ', (1, 1, 1)), ('READER', CR)], day_of(t), sub, k=ha, sub_k=seg(u, 0.1, 0.4))
    captions(c, CAPS, i, u, lambda k: 1790 if k == 3 else 1580, COLS)
    if i == 7:
        message(c, u, [('3 HOURS A NIGHT', CS, 800, 0.2), ('= 45 DAYS A YEAR.', (1, 1, 1), 910, 0.4), ('WHERE IS', CY, 1090, 1.2), ('YOURS GOING?', CY, 1200, 1.4)])
    dips(c, t, SH[1:7])
    end_card(c, t, T, CR, cta=META['cta']); finish(c, t, T, 0.35)

def audio(path):
    mx = snd.Mixer(T)
    story_music(mx, T, SH[5], 'f', calm='lofi', bpm_calm=74)
    for s0 in SH[1:7]: mx.sfx(s0 - 0.05, 'whoosh', 0.4)
    for q in range(18): mx.sfx(SH[1] + 0.3 + q * 0.24, 'tick' if False else 'clink', 0.06)
    for q in range(9): mx.sfx(SH[2] + 0.28 * (q + 1), 'paper', 0.25)
    mx.sfx(SH[2] + 2.9, 'clunk', 0.4)
    for q in range(5): mx.sfx(SH[3] + 0.4 + q * 0.8, 'pop', 0.3)
    mx.sfx(SH[4] + 0.3, 'paper', 0.4)
    mx.sfx(SH[5] + 0.7, 'ding', 0.6); mx.sfx(SH[5] + 1.1, 'gasp', 0.5); mx.sfx(SH[5] + 2.2, 'dundun', 0.5)
    mx.sfx(SH[6] + 0.3, 'tada', 0.4)
    mx.sfx(SH[7] + 0.2, 'dundun', 0.5); mx.sfx(SH[7] + 1.2, 'shimmer', 0.5)
    mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 0.9)
