"""DISCIPLINE vs CRAVING - a real-life story in clean shots.
Hook: same fridge, same 2 AM craving. Craving eats 'just one slice'. Discipline wants the cake too, hesitates, takes water.
Split screen: every night the same choice (slices eaten vs cravings skipped). Day 150: a bad day, Discipline breaks and
eats the cake. Day 151: he throws the box away and comes back. Day 365: the stairs - Craving stops, out of breath.
Message: discipline isn't never failing, it's coming back the next day."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='fridge', cta='SKIP ONE MIDNIGHT SNACK TODAY.', topic='Discipline vs Craving: 365 nights at the fridge',
            yt_title='Discipline vs Craving: 365 Nights at the Fridge 🍕',
            description='Same fridge. Same 2 AM craving. One ate "just one slice" every night, one took water. Even Discipline broke on day 150. What he did on day 151 is the whole point. Comment 1 or 2.',
            tags=['one year challenge', 'cravings', 'healthy habits', 'stickman', 'animation', 'discipline', 'motivation'])
SH = [0.0, 3.0, 7.4, 12.6, 16.8, 21.4, 24.8, 29.8]     # hook, craving, discipline, split, broke, came back, stairs, message
T = 36.0; THUMB_T = 9.6
CD, CC = (0.35, 0.95, 0.6), (1.0, 0.35, 0.3)
FY = 1350; S = 2.6
FR = (620, FY - 760, 300, 760)          # the fridge box in the kitchen shots

def shot(t):
    i = max(k for k in range(len(SH)) if SH[k] <= t); return i, t - SH[i]

def day_of(t):
    i, u = shot(t)
    return [1, 1, 1, int(lerp(2, 120, ease(clamp(u / 3.8)))), 150, 151, 365, 365][i]

# ------------------------------------------------------------------ helpers
def with_hands(P, hands): return (P[0], P[1], hands, P[3])
def head_of(P, s=S): hip, lean = P[0], P[1]; return (hip[0] + math.sin(lean) * (TOR + HR + 4) * s, hip[1] - math.cos(lean) * (TOR + HR + 4) * s)
def blink(t, seed=0): return ((t + seed * 1.37) % 3.3) < 0.11
def gshadow(c, x, fy, s, a=0.5):
    g = cairo.RadialGradient(x, fy, 0, x, fy, 60 * s); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.translate(x, fy); c.scale(1, 0.16); c.translate(-x, -fy); c.set_source(g); c.arc(x, fy, 60 * s, 0, TAU); c.fill(); c.restore()
def walker(x0, x1, u0, u1, u, t, s, fy=FY):
    """walk from x0 to x1 between u0 and u1 with the step speed matched to the travel speed (no foot sliding)"""
    k = clamp((u - u0) / (u1 - u0)); x = lerp(x0, x1, eio(k)); face = 1 if x1 > x0 else -1
    v = abs(x1 - x0) / (u1 - u0); return walk(x, fy, t, s, face, max(0.9, v / (52 * s))), x, face
def name_tag(c, s, x, y, col, k):
    font(c, 'Anton', 52); w = c.text_extents(s)[4]; x = clamp(x, w / 2 + 20, W - w / 2 - 20); pop(c, s, x, y, 52, col, k, lw=9)
def person(c, P, t, seed, s=S, **kw):
    gshadow(c, P[0][0], max(f[1] for f in P[3]), s)
    return fig(c, P, eyes=not blink(t, seed) and kw.pop('eyes', True), scale=s, shadow=None, **kw)

# ------------------------------------------------------------------ rooms and props
def room(c, x0=0, x1=W, fy=FY, mood='night'):
    top, bot = {'night': ((0.03, 0.03, 0.05), (0.07, 0.07, 0.1)), 'blue': ((0.02, 0.03, 0.06), (0.05, 0.07, 0.12)),
                'morning': ((0.12, 0.09, 0.07), (0.2, 0.15, 0.11))}[mood]
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.rectangle(x0, 0, x1 - x0, H); c.set_source(g); c.fill()
    c.rectangle(x0, fy, x1 - x0, H - fy); c.set_source_rgb(*[v * 1.25 + 0.02 for v in bot]); c.fill()
    c.move_to(x0, fy); c.line_to(x1, fy); c.set_source_rgba(1, 1, 1, 0.1); c.set_line_width(3); c.stroke()

def window(c, x, y, mood='night', t=0.0):
    w, h = 190, 230
    if mood == 'morning':
        c.rectangle(x, y, w, h); c.set_source_rgb(1, 0.88, 0.6); c.fill(); glow(c, x + w / 2, y + h / 2, 420, (1, 0.8, 0.5), 0.45)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.new_path(); c.move_to(x, y); c.line_to(x + w, y); c.line_to(x + w + 500, FY); c.line_to(x + 260, FY); c.close_path()
        c.set_source_rgba(1, 0.8, 0.5, 0.1); c.fill(); c.restore()
    else:
        c.rectangle(x, y, w, h); c.set_source_rgb(0.04, 0.06, 0.15); c.fill()
        if mood == 'rain':
            for q in range(14):
                r_ = rr(q); xx = x + r_.uniform(5, w - 5); yy = y + ((t * 900 + r_.uniform(0, 400)) % (h + 40)) - 30
                c.move_to(xx, max(y, yy)); c.line_to(xx - 4, min(y + h, yy + 30)); c.set_source_rgba(0.6, 0.7, 0.9, 0.5); c.set_line_width(2); c.stroke()
        else: c.new_path(); c.arc(x + w * 0.7, y + 65, 24, 0, TAU); c.set_source_rgb(0.9, 0.9, 0.85); c.fill()
    c.rectangle(x, y, w, h); c.set_source_rgb(0.22, 0.22, 0.27); c.set_line_width(8); c.stroke()
    c.move_to(x + w / 2, y); c.line_to(x + w / 2, y + h); c.stroke()

def fridge(c, opn, box=FR, cake_k=0.0, items=True, fy=FY):
    x0, y0, w, h = box; f = w / 300
    if opn > 0:
        g = cairo.LinearGradient(0, fy - 200, 0, H); g.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.3 * opn); g.add_color_stop_rgba(1, 0.75, 0.9, 1, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.new_path(); c.move_to(x0, fy); c.line_to(x0 + w, fy); c.line_to(x0 + w + 60, H); c.line_to(x0 - 500 * f, H); c.close_path(); c.set_source(g); c.fill(); c.restore()
        glow(c, x0 + w / 2, y0 + h / 2, 480 * f, (0.7, 0.85, 1), 0.22 * opn)
    c.rectangle(x0, y0, w, h); c.set_source_rgb(0.47, 0.5, 0.57); c.fill()
    if opn > 0:
        c.rectangle(x0 + 14 * f, y0 + 14 * f, w - 28 * f, h - 28 * f); c.set_source_rgb(0.92, 0.95, 1.0); c.fill()
        for q in range(3): c.rectangle(x0 + 18 * f, y0 + (200 + q * 180) * f, w - 36 * f, 8 * f); c.set_source_rgb(0.7, 0.75, 0.82); c.fill()
        if items:
            rbox(c, x0 + 26 * f, y0 + 120 * f, 140 * f, 78 * f, 8 * f); c.set_source_rgb(0.85, 0.25, 0.2); c.fill()      # pizza box
            rbox(c, x0 + 190 * f, y0 + 130 * f, 80 * f, 66 * f, 10 * f); c.set_source_rgb(0.4, 0.78, 0.45); c.fill()    # greens
            if cake_k > 0: glow(c, x0 + 90 * f, y0 + 340 * f, 160 * f, (1, 0.5, 0.7), 0.5 * cake_k)
            rbox(c, x0 + 30 * f, y0 + 300 * f, 120 * f, 78 * f, 10 * f); c.set_source_rgb(1.0, 0.55, 0.72); c.fill()     # cake
            rbox(c, x0 + 30 * f, y0 + 296 * f, 120 * f, 16 * f, 8 * f); c.set_source_rgb(1, 0.95, 0.97); c.fill()
            for q in range(2): rbox(c, x0 + (190 + q * 46) * f, y0 + 310 * f, 34 * f, 70 * f, 10 * f); c.set_source_rgb(0.45, 0.75, 1.0); c.fill()   # water
        c.new_path(); c.move_to(x0 + w, y0); c.line_to(x0 + w + 80 * f * opn, y0 - 26 * f * opn); c.line_to(x0 + w + 80 * f * opn, y0 + h + 26 * f * opn); c.line_to(x0 + w, y0 + h); c.close_path()
        c.set_source_rgb(0.4, 0.43, 0.5); c.fill()
    else:
        line(c, [(x0 + 26 * f, y0 + 200 * f), (x0 + 26 * f, y0 + 320 * f)], (0.3, 0.3, 0.35), 11 * f, outline=False)
        c.move_to(x0, y0 + 250 * f); c.line_to(x0 + w, y0 + 250 * f); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(4); c.stroke()

def pizza(c, x, y, s=3.2, bite=0.0):
    c.save(); c.translate(x, y); c.scale(s, s); b = 1 - 0.45 * bite
    c.new_path(); c.move_to(0, 0); c.line_to(40 * b, -14 * b); c.line_to(40 * b, 14 * b); c.close_path(); c.set_source_rgb(1.0, 0.75, 0.3); c.fill()
    for q in range(2): c.new_path(); c.arc(14 + q * 10 * b, (q - 0.5) * 6 * b, 3.5, 0, TAU); c.set_source_rgb(0.85, 0.2, 0.15); c.fill()
    c.restore()

def bottle(c, x, y, s=3.0, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    rbox(c, -8, -30, 16, 40, 5); c.set_source_rgba(0.45, 0.75, 1.0, 0.95); c.fill(); rbox(c, -4, -36, 8, 7, 2); c.set_source_rgb(0.9, 0.9, 1); c.fill()
    c.restore()

def cakebox(c, x, y, s=1.0, eaten=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rbox(c, -80, -60, 160, 60, 8); c.set_source_rgb(1.0, 0.55, 0.72); c.fill(); rbox(c, -80, -66, 160 * (1 - 0.6 * eaten), 16, 8); c.set_source_rgb(1, 0.95, 0.97); c.fill()
    if eaten > 0: c.rectangle(80 - 160 * 0.6 * eaten, -66, 160 * 0.6 * eaten, 66); c.set_source_rgb(0.95, 0.92, 0.9); c.fill()
    c.restore()

# ------------------------------------------------------------------ shots
def s_hook(c, t, u):
    room(c); window(c, 70, 560)
    fridge(c, 0, (390, FY - 760, 300, 760))
    glow(c, 540, FY - 380, 500, (0.6, 0.75, 1), 0.1)
    heads = {}
    for k, x, face, seed in (('C', 210, 1, 1), ('D', 870, -1, 2)):
        P = stand(x, FY, t, s=2.3, face=face)
        r = person(c, P, t, seed, s=2.3, face=face, brow=-0.3 if k == 'C' else 0.4); heads[k] = r['head']
    a = seg(u, 0.2, 0.5)
    name_tag(c, 'CRAVING', heads['C'][0], heads['C'][1] - 70, CC, a); name_tag(c, 'DISCIPLINE', heads['D'][0], heads['D'][1] - 70, CD, a)
    pop(c, 'SAME FRIDGE.', W / 2, 470, 84, (1, 1, 1), seg(u, 0.3, 0.6)); pop(c, 'SAME 2 AM CRAVING.', W / 2, 570, 70, (1, 0.45, 0.45), seg(u, 1.1, 1.4))

def s_kitchen(c, t, u, who):
    room(c); window(c, 70, 560)
    x = 540
    if who == 'C':
        opn = ease(seg(u, 1.4, 1.75))
        fridge(c, opn)
        if u < 1.5: P, x, face = walker(110, 540, 0.0, 1.5, u, t, S)
        else: P = stand(x, FY, t, s=S); face = 1
        hd = head_of(P); other = (x - 30 * S, P[0][1] - 4 * S); rest = (x + 30 * S, P[0][1] - 4 * S)
        grab = (690, FY - 600)
        if 1.6 <= u < 2.7:
            k = eio(seg(u, 1.7, 2.1)) * (1 - eio(seg(u, 2.35, 2.7))); P = with_hands(P, [(lerp(rest[0], grab[0], k), lerp(rest[1], grab[1], k)), other])
        elif u >= 2.7:
            bob = 0.5 + 0.5 * math.sin((u - 2.7) * 8); P = with_hands(P, [(hd[0] + 26 * S, hd[1] + (16 + 10 * bob) * S), other])
        r = person(c, P, t, 1, face=face, brow=-0.3, mouth='o' if u > 2.7 else None, rim=(0.7, 0.85, 1, 0.7 * opn))
        h = r['hands'][0]
        if u > 2.3: pizza(c, h[0] - 10, h[1], 3.2, clamp((u - 2.9) / 1.5))
        if u > 3.0:
            for q in range(6):
                v = ((u - 3.0) * 1.2 + q / 6) % 1; c.new_path(); c.arc(h[0] - 8 + q * 6, h[1] + 20 + v * 300, 5, 0, TAU); c.set_source_rgba(1, 0.75, 0.3, 1 - v); c.fill()
    else:
        opn = ease(seg(u, 1.4, 1.75)) * (1 - ease(seg(u, 3.4, 3.75)))
        fridge(c, opn, cake_k=seg(u, 1.8, 2.2) * (1 - seg(u, 2.9, 3.2)))
        if u < 1.5: P, x, face = walker(110, 540, 0.0, 1.5, u, t, S)
        elif u < 4.0: x = 540 + 40 * eio(seg(u, 2.8, 3.1)); P = stand(x, FY, t, s=S); face = 1
        else: P, x, face = walker(580, 380, 4.0, 5.2, u, t, S)
        hd = head_of(P); other = (x - 30 * S, P[0][1] - 4 * S); rest = (x + 30 * S, P[0][1] - 4 * S)
        cake = (700, FY - 430); water = (835, FY - 420)
        if 1.7 <= u < 3.3:
            k1 = eio(seg(u, 1.75, 2.15))
            tr = 7 * math.sin(t * 45) * seg(u, 2.1, 2.3) * (1 - seg(u, 2.8, 2.9))                   # the hand shakes over the cake
            tgt = (lerp(rest[0], cake[0], k1) + tr, lerp(rest[1], cake[1] - 40, k1))
            k2 = eio(seg(u, 2.9, 3.2)); tgt = (lerp(tgt[0], water[0], k2), lerp(tgt[1], water[1], k2))
            P = with_hands(P, [tgt, other])
        elif 3.3 <= u < 4.0:
            k = eio(seg(u, 3.3, 3.5)); P = with_hands(P, [(lerp(water[0], hd[0] + 22 * S, k), lerp(water[1], hd[1] + 14 * S, k)), other])
        r = person(c, P, t, 2, face=face, brow=0.5 if u < 2.9 else 0.2, mouth=None, rim=(0.7, 0.85, 1, 0.7 * opn))
        h = r['hands'][0]
        if 3.1 < u < 4.0: bottle(c, h[0], h[1] + 10, 3.0, -1.9 * ease(seg(u, 3.45, 3.6)))
        if u > 4.0:   # bottle in the walking hand
            bottle(c, r['hands'][0][0], r['hands'][0][1] + 10, 3.0, 0)

def s_split(c, t, u):
    d = day_of(t); n = d - 1
    # left: Craving at the open fridge, eating
    c.save(); c.rectangle(0, 0, 540, H); c.clip()
    room(c, 0, 540)
    fridge(c, 1, (300, FY - 560, 220, 560))
    x = 170; P = stand(x, FY, t, s=1.9); hd = head_of(P, 1.9); bob = 0.5 + 0.5 * math.sin(t * 9)
    P = with_hands(P, [(hd[0] + 26 * 1.9, hd[1] + (16 + 10 * bob) * 1.9), (x - 30 * 1.9, P[0][1] - 8)])
    r = person(c, P, t, 1, s=1.9, face=1, brow=-0.3, mouth='o', rim=(0.7, 0.85, 1, 0.7)); pizza(c, r['hands'][0][0] - 8, r['hands'][0][1], 2.4)
    c.restore()
    # right: Discipline, fridge closed, drinking water
    c.save(); c.rectangle(540, 0, 540, H); c.clip()
    room(c, 540, W)
    fridge(c, 0, (840, FY - 560, 220, 560))
    x = 700; P = stand(x, FY, t, s=1.9); hd = head_of(P, 1.9); ph = (t * 0.8) % 1; k = eio(seg(ph, 0.1, 0.3)) * (1 - eio(seg(ph, 0.75, 0.95)))
    P = with_hands(P, [(lerp(x + 30 * 1.9, hd[0] + 22 * 1.9, k), lerp(P[0][1] - 8, hd[1] + 14 * 1.9, k)), (x - 30 * 1.9, P[0][1] - 8)])
    r = person(c, P, t, 2, s=1.9, face=1, brow=0.3); bottle(c, r['hands'][0][0], r['hands'][0][1] + 8, 2.3, -1.8 * k)
    c.restore()
    c.rectangle(538, 380, 4, H - 380); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    a = seg(u, 0.2, 0.5)
    pop(c, 'CRAVING', 270, 520, 56, CC, a, lw=9); pop(c, 'DISCIPLINE', 810, 520, 56, CD, a, lw=9)
    mono_big(c, 'SLICES EATEN', str(n), 270, 1470, CC, a); mono_big(c, 'CRAVINGS SKIPPED', str(n), 810, 1470, CD, a)

def mono_big(c, label, num, x, y, col, a):
    font(c, 'Inter', 28); w = c.text_extents(label)[4]; c.move_to(x - w / 2, y); c.set_source_rgba(1, 1, 1, 0.75 * a); c.show_text(label)
    pop(c, num, x, y + 100, 96, col, a, lw=10)

def s_broke(c, t, u):
    room(c, mood='blue'); window(c, 70, 560, 'rain', t)
    glow(c, 640, FY - 420, 360, (1, 0.8, 0.55), 0.22)                                    # a small lamp over the table
    line(c, [(640, 0), (640, FY - 640)], (0.25, 0.25, 0.3), 4, outline=False); c.new_path(); c.arc(640, FY - 612, 34, math.pi, TAU); c.set_source_rgb(1, 0.85, 0.6); c.fill()
    c.rectangle(500, FY - 250, 420, 22); c.set_source_rgb(0.35, 0.25, 0.2); c.fill()
    for lx in (520, 884): c.rectangle(lx, FY - 228, 16, 228); c.set_source_rgb(0.28, 0.2, 0.16); c.fill()
    cakebox(c, 700, FY - 250, 1.2, clamp(u / 4.2))
    # chair + Discipline sitting, slumped, eating from the box
    c.rectangle(300, FY - 140, 150, 16); c.set_source_rgb(0.3, 0.22, 0.18); c.fill(); c.rectangle(300, FY - 330, 16, 330); c.fill(); c.rectangle(434, FY - 124, 14, 124); c.fill()
    x = 380; P = sit(x, FY, t, 'chair', S, 1); P = (P[0], 0.28, P[2], P[3])
    hd = head_of(P); ph = (u * 0.9) % 1; k = eio(seg(ph, 0.0, 0.3)) * (1 - eio(seg(ph, 0.55, 0.9)))
    hand = (lerp(660, hd[0] + 26 * S, k), lerp(FY - 300, hd[1] + 18 * S, k))
    P = with_hands(P, [hand, (x + 70 * S, FY - 260)])
    r = person(c, P, t, 2, face=1, brow=-0.6, mouth='sad', rim=(1, 0.8, 0.55, 0.4))
    h = r['hands'][0]; line(c, [(h[0], h[1]), (h[0] + 40, h[1] - 18)], (0.8, 0.8, 0.85), 6, outline=False)
    if k > 0.3: c.new_path(); c.arc(h[0] + 40, h[1] - 22, 9, 0, TAU); c.set_source_rgb(1, 0.55, 0.72); c.fill()

def s_back(c, t, u):
    room(c, mood='morning'); window(c, 70, 560, 'morning')
    # the bin
    rbox(c, 700, FY - 170, 130, 170, 10); c.set_source_rgb(0.3, 0.3, 0.34); c.fill(); rbox(c, 690, FY - 182, 150, 20, 8); c.set_source_rgb(0.4, 0.4, 0.45); c.fill()
    x = 470; P = stand(x, FY, t, s=S); hd = head_of(P); other = (x - 30 * S, P[0][1] - 4 * S)
    k = eio(seg(u, 0.5, 1.2)); drop = seg(u, 1.3, 1.6)
    hold = (lerp(x + 40 * S, 765, k), lerp(P[0][1] - 40 * S, FY - 330, k))
    if u < 1.9: P = with_hands(P, [hold, other])
    else: kd = eio(seg(u, 2.0, 2.3)); P = with_hands(P, [(lerp(x + 30 * S, hd[0] + 22 * S, kd), lerp(P[0][1] - 4 * S, hd[1] + 14 * S, kd)), other])
    r = person(c, P, t, 2, face=1, brow=0.5, mouth='smile' if u > 2.6 else None, rim=(1, 0.8, 0.5, 0.6))
    h = r['hands'][0]
    if u < 1.3: cakebox(c, h[0], h[1] + 30, 0.8, 0.6)
    elif u < 1.6: cakebox(c, 765, lerp(FY - 300, FY - 150, ein(drop)), 0.8, 0.6)
    if u > 1.9: bottle(c, h[0], h[1] + 10, 3.0, -1.9 * ease(seg(u, 2.3, 2.45)) * (1 - ease(seg(u, 3.0, 3.2))))

STEPS = 9; SX0, SY0, RUN, RISE = 40, 1650, 104, 82
def stair_y(x): k = clamp(math.floor((x - SX0) / RUN), 0, STEPS); return SY0 - k * RISE

def s_stairs(c, t, u):
    z = lerp(1.0, 1.18, eio(seg(u, 3.0, 4.6))); fx = lerp(W / 2, 760, eio(seg(u, 3.0, 4.6))); fyc = lerp(H / 2, 900, eio(seg(u, 3.0, 4.6)))
    c.save(); cam(c, z, fx, fyc, 0, t)
    room(c, fy=1650)
    for k in range(STEPS):
        x0 = SX0 + (k + 1) * RUN; y0 = SY0 - (k + 1) * RISE
        c.rectangle(x0, y0, W - x0, RISE + 2); c.set_source_rgb(0.12 + 0.012 * k, 0.12 + 0.012 * k, 0.16 + 0.012 * k); c.fill()
        c.move_to(x0, y0); c.line_to(W, y0); c.set_source_rgba(1, 1, 1, 0.14); c.set_line_width(3); c.stroke()
    s = 2.0; heads = {}
    xd = lerp(220, 930, eio(seg(u, 0.3, 2.9)))
    if u < 2.9: P = walk(xd, stair_y(xd), t, s, 1, 2.2)
    else: P = stand(930, stair_y(930), t, 'side', s, face=-1)
    r = person(c, P, t, 2, s=s, face=1 if u < 2.9 else -1, brow=0.3, mouth='smile' if u > 3.2 else None); heads['D'] = r['head']
    xc = lerp(90, 420, eout(seg(u, 0.3, 2.3))); fyc_ = stair_y(xc)
    if u < 2.3: P = walk(xc, fyc_, t, s, 1, 1.6 * (1 - 0.6 * seg(u, 1.4, 2.3)))
    else:
        b = 3 * math.sin(t * 9)
        P = ((xc, fyc_ - LEG * 0.82 * s + b), 0.75, [(xc + 40 * s, fyc_ - 52 * s), (xc + 48 * s, fyc_ - 50 * s)], [(xc - 22 * s, fyc_), (xc + 26 * s, fyc_)])
    r = person(c, P, t, 1, s=s, face=1, brow=-0.5, mouth='o' if u > 2.3 else None, sweat=(t * 2 if u > 1.8 else None)); heads['C'] = r['head']
    a = seg(u, 0.1, 0.4) * (1 - seg(u, 2.9, 3.2))
    name_tag(c, 'DISCIPLINE', heads['D'][0], heads['D'][1] - 70, CD, a); name_tag(c, 'CRAVING', heads['C'][0], heads['C'][1] - 70, CC, a)
    c.restore()

# ------------------------------------------------------------------ captions: one short line per shot, lower third
CAPS = [(1, 0.3, 4.3, "*CRAVING:* JUST ONE SLICE."),
        (2, 0.3, 2.8, "HE WANTED IT *TOO.*"),
        (2, 2.9, 5.1, "*DISCIPLINE:* WATER. THEN BED."),
        (3, 0.2, 4.1, "SAME 2 AM. *DIFFERENT* *CHOICE.*"),
        (4, 0.3, 4.5, "DAY 150. A BAD DAY. HE *BROKE.*"),
        (5, 0.3, 3.3, "DAY 151. HE *CAME* *BACK.*"),
        (6, 2.4, 4.9, "*CRAVING:* WHY AM I SO *TIRED?*")]

def frame(c, t):
    i, u = shot(t)
    sh = i if i < 7 else 6
    uu = u if i < 7 else t - SH[6]
    [lambda: s_hook(c, t, uu), lambda: s_kitchen(c, t, uu, 'C'), lambda: s_kitchen(c, t, uu, 'D'), lambda: s_split(c, t, uu),
     lambda: s_broke(c, t, uu), lambda: s_back(c, t, uu), lambda: s_stairs(c, t, uu)][sh]()
    bloom(c.get_target(), c, 0.22, 0.3, 140)
    top = cairo.LinearGradient(0, 0, 0, 380); top.add_color_stop_rgba(0, 0, 0, 0, 0.75); top.add_color_stop_rgba(1, 0, 0, 0, 0); c.rectangle(0, 0, W, 380); c.set_source(top); c.fill()
    ha = 1 - seg(t, SH[7], SH[7] + 0.3)
    title_parts(c, [('DISCIPLINE', CD), (' vs ', (1, 1, 1)), ('CRAVING', CC)], W / 2, 150, 84, ha)
    pop(c, f'DAY {day_of(t)}', W / 2, 270, 76, (1, 1, 1), ha, lw=10)
    if i in (0, 1, 2, 4): pop(c, '2:00 AM', W / 2, 340, 40, (1, 0.4, 0.4), ha * seg(u, 0.1, 0.4), name='Inter', lw=6)
    if i == 5: pop(c, '7:00 AM', W / 2, 340, 40, (1, 0.8, 0.45), seg(u, 0.1, 0.4), name='Inter', lw=6)
    for k, a, b, txt in CAPS:
        if k == i and a <= u <= b:
            kk = seg(u, a, a + 0.15) * (1 - seg(u, b - 0.15, b)); n = int(len(txt) * clamp((u - a) / 0.45)) + 1
            hl = CD if ('DISCIPLINE' in txt.split()[0] or k in (2, 5) and 'DISCIPLINE' not in txt and 'CRAVING' not in txt) else CC
            if k == 3: hl = (1, 0.85, 0.4)
            cap(c, txt, W / 2, 1790 if i in (3, 6) else 1580, kk, hl, 60, n=n)
    if i == 7:   # the message
        e = seg(u, 0.0, 0.5); c.set_source_rgba(0, 0, 0, 0.7 * e); c.paint()
        pop(c, "DISCIPLINE ISN'T", W / 2, 820, 92, (1, 1, 1), seg(u, 0.2, 0.5)); pop(c, 'NEVER FAILING.', W / 2, 930, 92, (1, 1, 1), seg(u, 0.4, 0.7))
        pop(c, "IT'S COMING BACK", W / 2, 1110, 92, CD, seg(u, 1.3, 1.6)); pop(c, 'THE NEXT DAY.', W / 2, 1220, 92, CD, seg(u, 1.5, 1.8))
    for s0 in SH[1:7]:
        if abs(t - s0) < 0.1: c.set_source_rgba(0, 0, 0, 1 - abs(t - s0) / 0.1); c.paint()
    end_card(c, t, T, CD, cta=META['cta']); finish(c, t, T, 0.4)

def audio(path):
    mx = snd.Mixer(T)
    music(mx, T, 'piano', 'am', 76, start=0.0, stop=SH[6])           # quiet, real-life feel for the story
    late = snd.Mixer(T); phonk(late, T, 'am', 128, start=SH[6], stop=T - 3.5); s0 = int(SH[6] * SR); mx.mus[s0:] += late.mus[s0:]
    for s0 in SH[1:7]: mx.sfx(s0 - 0.05, 'whoosh', 0.4)
    for s0 in (SH[1], SH[2]):
        for q in range(4): mx.sfx(s0 + 0.1 + q * 0.38, 'step', 0.3)
        mx.sfx(s0 + 1.4, 'clunk', 0.6)
    for q in range(6):
        tt = SH[1] + 2.9 + q * 0.75; m = int(0.25 * SR); x = np.arange(m) / SR; mx.put(mx.fx, tt, (bpf(snd.noise(m, q), 1500, 5000) * np.exp(-x * 14) * 0.35).astype(np.float32))
    for q in range(3): mx.put(mx.fx, SH[2] + 3.6 + q * 0.2, lpf(bell(180 - q * 15, 0.12), 900), 0.5)
    mx.sfx(SH[2] + 3.45, 'clunk', 0.5)
    n = mx.n; x = np.arange(n) / SR
    rain = bpf(snd.noise(n, 77), 800, 6000) * 0.05 * ((x > SH[4]) & (x < SH[5]))
    mx.sfx(SH[4] + 0.2, 'sadbone', 0.4)
    mx.sfx(SH[5] + 0.2, 'twinkle', 0.4); mx.sfx(SH[5] + 1.6, 'clank', 0.5)
    for q in range(12): mx.sfx(SH[6] + 0.3 + q * 0.22, 'step', 0.3)
    mx.sfx(SH[6] + 2.4, 'gasp', 0.6)
    mx.sfx(SH[7] + 0.2, 'dundun', 0.6); mx.sfx(SH[7] + 1.3, 'shimmer', 0.5)
    mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 0.9, rain.astype(np.float32))
