"""WHO SAVES $10,000 IN 1 YEAR? A game-show stage with three giant glass tubes under spotlights.
Saver flicks a coin in every day, Spender pours a lot in and then drains it into shopping bags, Later keeps tearing calendar pages."""
import math
import cairocffi as cairo
from sk import *

META = dict(id='savings', cta='SAVE $27 TODAY.', topic='Three money tubes: who saves $10,000 in 1 year?', yt_title='Who saves $10,000 in 1 year? 💰',
            description='Three giant money tubes, one year. Spender goes big then spends it, Saver adds a little every day, Later starts next month. Whose tube is full after 365 days? Comment 1, 2 or 3.',
            tags=['one year challenge', 'saving money', 'personal finance', 'stickman', 'animation', 'discipline', 'money'])
T = 28.0; THUMB_T = 21.0
DAYS = Days(1.2, 22.8, 0.6)
GY = 1660; TT, TB = 760, 1560; TW = 190
CX = {'S': 190, 'V': 540, 'L': 890}
COL = {'S': (1.0, 0.45, 0.65), 'V': (0.45, 1.0, 0.55), 'L': (0.75, 0.6, 1.0)}
NAMES = {'S': 'SPENDER', 'V': 'SAVER', 'L': 'LATER'}
def saver_amt(d): return 10000 * clamp((d - 2) / 355)
def spender_amt(d): return 2500 * eout(clamp((d - 1) / 6)) * (1 - ease(clamp((d - 20) / 200)))
def bags(d): return int(9 * ease(clamp((d - 20) / 200)))

def stage(c, t, d):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.04, 0.03, 0.1); g.add_color_stop_rgb(1, 0.1, 0.05, 0.18); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    for k in range(9):   # light bulbs around the stage
        x = 60 + k * 120; on = 0.5 + 0.5 * math.sin(t * 6 + k * 1.3)
        c.new_path(); c.arc(x, 520, 10, 0, TAU); c.set_source_rgba(1, 0.85, 0.4, 0.4 + 0.6 * on); c.fill(); glow(c, x, 520, 40, (1, 0.8, 0.4), 0.3 * on)
    # floor: glossy with a perspective grid
    c.rectangle(0, GY, W, H - GY); c.set_source_rgb(0.12, 0.08, 0.2); c.fill()
    for k in range(-10, 11): c.move_to(W / 2 + k * 60, GY); c.line_to(W / 2 + k * 160, H); c.set_source_rgba(0.6, 0.4, 1, 0.18); c.set_line_width(2); c.stroke()
    for k in range(1, 6): y = GY + (H - GY) * (k / 6) ** 1.6; c.move_to(0, y); c.line_to(W, y); c.stroke()
    for key, x in CX.items():   # spotlights
        c.save(); c.new_path(); c.move_to(x - 30, 420); c.line_to(x + 30, 420); c.line_to(x + 210, GY + 40); c.line_to(x - 210, GY + 40); c.close_path()
        g = cairo.LinearGradient(0, 420, 0, GY); g.add_color_stop_rgba(0, *COL[key], 0.0); g.add_color_stop_rgba(1, *COL[key], 0.12)
        c.set_source(g); c.fill(); c.restore()
        c.save(); c.translate(x, GY + 20); c.scale(1, 0.2); c.new_path(); c.arc(0, 0, 210, 0, TAU); c.restore(); c.set_source_rgba(*COL[key], 0.12); c.fill()

def tube(c, x, amt, t, cob=0.0):
    lvl = (TB - TT) * clamp(amt / 10000); top = TB - lvl
    c.save(); rbox(c, x - TW / 2, TT, TW, TB - TT, 24); c.clip()
    c.rectangle(x - TW / 2, TT, TW, TB - TT); c.set_source_rgba(0.6, 0.8, 1, 0.08); c.fill()
    if lvl > 1:
        g = cairo.LinearGradient(x - TW / 2, 0, x + TW / 2, 0); g.add_color_stop_rgb(0, 0.75, 0.55, 0.1); g.add_color_stop_rgb(0.4, 1, 0.85, 0.35); g.add_color_stop_rgb(1, 0.7, 0.5, 0.1)
        c.rectangle(x - TW / 2, top, TW, lvl); c.set_source(g); c.fill()
        for k in range(int(lvl / 12) + 1):   # coin edges
            yy = TB - k * 12; r_ = rr(k)
            c.save(); c.translate(x + r_.uniform(-6, 6), yy); c.scale(1, 0.22); c.new_path(); c.arc(0, 0, TW / 2 - 8, 0, TAU); c.restore()
            c.set_source_rgba(0.5, 0.35, 0.05, 0.35); c.set_line_width(2); c.stroke()
        c.save(); c.translate(x, top); c.scale(1, 0.22); c.new_path(); c.arc(0, 0, TW / 2 - 4, 0, TAU); c.restore(); c.set_source_rgb(1, 0.9, 0.5); c.fill()
        glow(c, x, top, 160, (1, 0.8, 0.3), 0.25)
    c.restore()
    rbox(c, x - TW / 2, TT, TW, TB - TT, 24); c.set_source_rgba(0.85, 0.95, 1, 0.75); c.set_line_width(6); c.stroke()
    c.rectangle(x - TW / 2 + 18, TT + 30, 14, TB - TT - 60); c.set_source_rgba(1, 1, 1, 0.18); c.fill()   # glass highlight
    c.rectangle(x - TW / 2 - 14, TB, TW + 28, 30); c.set_source_rgb(0.3, 0.3, 0.38); c.fill(); c.rectangle(x - TW / 2 - 10, TT - 24, TW + 20, 26); c.fill()
    if cob > 0:   # a cobweb in the empty tube
        cx_, cy_ = x - TW / 2 + 6, TT + 6
        for k in range(5):
            a = k * 0.35 + 0.05; c.move_to(cx_, cy_); c.line_to(cx_ + math.cos(a) * 120 * cob, cy_ + math.sin(a) * 120 * cob)
        for r in (30, 60, 90): c.new_path(); c.arc(cx_, cy_, r * cob, 0.05, 1.5)
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(1.5); c.stroke()
    return top

def coin(c, x, y, rot, a=1.0):
    c.save(); c.translate(x, y); c.scale(max(0.15, abs(math.cos(rot))), 1); c.new_path(); c.arc(0, 0, 16, 0, TAU); c.restore()
    c.set_source_rgba(1, 0.82, 0.3, a); c.fill_preserve(); c.set_source_rgba(0.55, 0.35, 0.05, a); c.set_line_width(3); c.stroke()

def bag(c, x, y, k):
    cols = [(1, 0.45, 0.65), (0.4, 0.8, 1), (1, 0.8, 0.3), (0.7, 0.5, 1)]
    rbox(c, x - 34, y - 70, 68, 70, 8); c.set_source_rgb(*cols[k % 4]); c.fill_preserve(); c.set_source_rgb(0.1, 0.08, 0.1); c.set_line_width(3); c.stroke()
    c.new_path(); c.arc(x, y - 70, 18, math.pi, TAU); c.set_line_width(5); c.stroke()
    font(c, 'Anton', 18); c.move_to(x - 18, y - 30); c.set_source_rgb(1, 1, 1); c.show_text('SALE' if k % 2 else 'NEW')

def frame(c, t):
    d = DAYS(t); heads = {}
    tend = DAYS.t_of(357)
    ze = eio(seg(t, tend, tend + 1.0)) * (1 - eio(seg(t, T - 4.0, T - 3.4)))
    camz = lerp(1.08, 1.3, ze); fx = lerp(W / 2, CX['V'], ze); fy = lerp(1170, 1180, ze)
    c.save(); cam(c, camz, fx, fy, 0, t)
    stage(c, t, d)
    # Spender
    x = CX['S']; amt = spender_amt(d)
    tube(c, x, amt, t)
    nb = bags(d)
    for k in range(nb): bag(c, x - 120 + (k % 3) * 60 + (k // 3) * 14, GY - (k // 3) * 48, k)
    if d < 8:
        P = stand(x + 175, GY, t, 'up'); r = fig(c, P, face=-1, mouth='smile')
        if (t * 1.5) % 1 < 0.5:
            u = (t * 1.5) % 1 / 0.5; bx = lerp(x + 175, x, u); by = lerp(GY - 300, TT - 40, u) - 200 * math.sin(u * math.pi)
            rbox(c, bx - 30, by - 14, 60, 28, 5); c.set_source_rgb(0.4, 0.75, 0.4); c.fill()
    elif d < 220:   # drains coins from the spout into a bag
        P = stand(x + 175, GY, t); hip = P[0]; hand = (x + 100, TB + 40)
        r = fig(c, (hip, -0.25, [hand, (hand[0] + 10, hand[1] - 4)], P[3]), face=-1, mouth='smile')
        for k in range(6):
            u = (t * 3 + k / 6) % 1; coin(c, x + 40 + 30 * u, TB + 20 + 40 * u, t * 9 + k, 1 - u)
    else:
        r = fig(c, stand(x + 175, GY, t, 'hips'), face=-1, brow=-0.6, mouth='sad' if d > 340 else None)
    heads['S'] = r['head']
    # Saver: flicks one coin in every day
    x = CX['V']; amt = saver_amt(d)
    top = tube(c, x, amt, t)
    if d < 357:
        ph = (t * 1.25) % 1; P = stand(x + 175, GY, t); hip = P[0]
        flick = clamp(1 - abs(ph - 0.1) / 0.1)
        hand = (hip[0] - 30 - 20 * flick, hip[1] - 70 - 40 * flick)
        r = fig(c, (hip, -0.05, [hand, (hip[0] + 30, hip[1] - 4)], P[3]), face=-1, brow=0.6)
        if ph > 0.1:
            u = (ph - 0.1) / 0.9; tx_ = x; ty_ = TT - 30
            if u < 0.6:
                v = u / 0.6; cx_ = lerp(hand[0], tx_, v); cy_ = lerp(hand[1], ty_, v) - 520 * math.sin(v * math.pi) * 0.9
            else:
                v = (u - 0.6) / 0.4; cx_ = tx_; cy_ = lerp(ty_, top - 10, ein(v))
            coin(c, cx_, cy_, t * 12)
    else:
        r = fig(c, stand(x + 175, GY, t, 'up'), face=0, mouth='smile')
        for k in range(30):
            r_ = rr(k); u = (t * r_.uniform(0.3, 0.6) + r_.random()) % 1
            coin(c, x + r_.uniform(-500, 500), lerp(300, GY, u), t * 10 + k, 0.9 * seg(t, tend, tend + 0.4))
    heads['V'] = r['head']
    # Later: tears off a calendar page each month
    x = CX['L']
    tube(c, x, 0, t, seg(d, 60, 200))
    P = sit(x - 50, GY, t, 'floor', face=1); hip = P[0]
    cal = (hip[0] + 60, hip[1] - 80)
    rip = ((d / 30.4) % 1)
    r = fig(c, (hip, 0.0, [cal, (cal[0] + 20 + 30 * clamp(1 - rip * 4), cal[1] - 10)], P[3]), face=1, brow=-0.3)
    c.rectangle(cal[0] - 30, cal[1] - 46, 60, 64); c.set_source_rgb(0.97, 0.96, 0.92); c.fill(); c.rectangle(cal[0] - 30, cal[1] - 46, 60, 16); c.set_source_rgb(0.8, 0.25, 0.25); c.fill()
    font(c, 'Anton', 26); s = MONTHS[(min(11, int(d / 30.4)) + 0) % 12]; w = c.text_extents(s)[4]; c.move_to(cal[0] - w / 2, cal[1] + 10); c.set_source_rgb(0.1, 0.1, 0.12); c.show_text(s)
    if rip < 0.25:
        u = rip / 0.25; c.save(); c.translate(cal[0] + 40 * u, cal[1] - 20 - 200 * u); c.rotate(u * 5); c.rectangle(-30, -32, 60, 64); c.set_source_rgba(0.97, 0.96, 0.92, 1 - u); c.fill(); c.restore()
    heads['L'] = r['head']
    c.restore()
    bloom(c.get_target(), c, 0.3, 0.45, 120)
    c.save(); cam(c, camz, fx, fy, 0, t)
    a = seg(t, 0.6, 1.0)
    for k in 'SVL': chip(c, NAMES[k], CX[k], GY + 90, COL[k], a * (1 - ze), 28, 0.5)
    for k, v in (('S', spender_amt(d)), ('V', saver_amt(d)), ('L', 0)):
        font(c, 'Anton', 46); s = f'${int(v):,}'; w = c.text_extents(s)[4]
        c.move_to(CX[k] - w / 2, TT - 50); c.text_path(s); c.set_source_rgba(0, 0, 0, 0.8 * a * (1 - ze)); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgba(*(COL[k] if v > 0 else (0.85, 0.85, 0.9)), a * (1 - ze)); c.fill()
    says(c, {'S': [('YOLO!', 2, 18), ('I DESERVE THIS.', 40, 90), ("IT WAS ON SALE!", 130, 180), ('WHERE DID IT ALL GO?', 300, 350)],
             'V': [('$27 A DAY.', 20, 56), ('BORING. WORKS.', 200, 250)],
             'L': [("I'LL START NEXT MONTH.", 60, 110), ('NEXT MONTH. FOR SURE.', 180, 230), ('NEXT YEAR, THEN.', 330, 360)]}, d, heads, COL, dy=-50)
    c.restore()
    header(c, t, d, [('WHO SAVES $10,000 ', (1, 1, 1)), ('IN 1 YEAR?', (0.45, 1.0, 0.55))], 'THREE TUBES. ONE YEAR.', (0.45, 1.0, 0.55), 'ring', seg(t, 0.9, 1.3))
    e = seg(t, tend + 0.9, tend + 1.3) * (1 - seg(t, T - 3.6, T - 3.3))
    if e > 0: pop(c, 'SAVER HAS $10,000.', W / 2, 560, 82, COL['V'], e)
    end_card(c, t, T, (0.45, 1.0, 0.55), cta=META['cta']); finish(c, t, T, 0.45)

def audio(path):
    mx = snd.Mixer(T); tend = DAYS.t_of(357)
    music(mx, T, 'trap', 'em', 82)
    hits(mx, [tt + 0.9 / 1.25 for tt in np.arange(1.2, tend, 1 / 1.25)], 'coin', 0.3)
    pour = [tt for tt in np.arange(DAYS.t_of(8), DAYS.t_of(220), 0.11)]
    hits(mx, pour, 'coin', 0.06, seed=50)
    mx.sfx(tend, 'tada', 0.7); mx.sfx(tend + 0.2, 'shimmer', 0.6); mx.sfx(T - 3.4, 'thud', 0.6)
    master(mx, path, T, 1.0)
