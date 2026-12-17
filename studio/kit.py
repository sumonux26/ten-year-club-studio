"""Shared drawing kit for the stick-figure mindset channel demo (dark room, spotlight, white figures)."""
import math, numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
WHITE = (0.95, 0.95, 0.93)
GOLD = (0.93, 0.70, 0.29)
GOLD_D = (0.62, 0.43, 0.13)
RED = (0.90, 0.29, 0.30)
GREY = (0.24, 0.25, 0.28)
BG = (0.055, 0.058, 0.066)

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u):
    u = clamp(u); s = 1.6; u -= 1; return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def font(c, name='Anton', size=80, bold=False):
    c.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col, name='Anton', anchor='c', alpha=1.0, bold=False, track=0):
    font(c, name, size, bold)
    if track:
        widths = [c.text_extents(ch)[4] + track for ch in s]; tw = sum(widths) - track
    else:
        tw = c.text_extents(s)[4]
    x0 = x - tw / 2 if anchor == 'c' else (x - tw if anchor == 'r' else x)
    c.set_source_rgba(*col, alpha)
    if track:
        xx = x0
        for ch, w in zip(s, widths): c.move_to(xx, y); c.show_text(ch); xx += w
    else:
        c.move_to(x0, y); c.show_text(s)
    return tw

def rich(c, parts, x, y, size, alpha=1.0, name='Anton', gap=22):
    """parts: [(text, col), ...] centred on x"""
    font(c, name, size)
    ws = [c.text_extents(p)[4] for p, _ in parts]; tw = sum(ws) + gap * (len(parts) - 1); xx = x - tw / 2
    for (p, col), w in zip(parts, ws):
        c.set_source_rgba(*col, alpha); c.move_to(xx, y); c.show_text(p); xx += w + gap

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def chip(c, s, x, y, size, bg, fg=(0.05, 0.05, 0.05), alpha=1.0, outline=False):
    font(c, 'Inter', size, True); tw = c.text_extents(s)[4]; pw, ph = tw + size * 1.3, size * 1.9
    rrect(c, x - pw / 2, y - ph / 2, pw, ph, 10)
    if outline: c.set_source_rgba(*bg, alpha); c.set_line_width(3); c.stroke()
    else: c.set_source_rgba(*bg, alpha); c.fill()
    c.set_source_rgba(*(bg if outline else fg), alpha); c.move_to(x - tw / 2, y + size * 0.36); c.show_text(s)

def background(c):
    c.set_source_rgb(*BG); c.paint()
    g = cairo.LinearGradient(0, H * 0.55, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()

def spotlight(c, x, top, bottom, spread, col=(1, 0.93, 0.78), a=0.16):
    """soft cone of light from (x, top) down to a floor ellipse"""
    g = cairo.LinearGradient(0, top, 0, bottom)
    g.add_color_stop_rgba(0, *col, a * 1.3); g.add_color_stop_rgba(1, *col, a * 0.35)
    c.move_to(x - 14, top); c.line_to(x + 14, top); c.line_to(x + spread, bottom); c.line_to(x - spread, bottom); c.close_path()
    c.set_source(g); c.fill()
    r = cairo.RadialGradient(x, bottom, 0, x, bottom, spread * 1.15)
    r.add_color_stop_rgba(0, *col, a * 1.4); r.add_color_stop_rgba(1, *col, 0)
    c.save(); c.translate(x, bottom); c.scale(1, 0.22); c.translate(-x, -bottom)
    c.arc(x, bottom, spread * 1.15, 0, 2 * math.pi); c.set_source(r); c.fill(); c.restore()

def lamp(c, x, y, on=1.0):
    c.set_source_rgba(0.35, 0.36, 0.4, 1); c.set_line_width(3); c.move_to(x, y - 70); c.line_to(x, y - 8); c.stroke()
    c.move_to(x - 22, y + 6); c.line_to(x + 22, y + 6); c.line_to(x + 12, y - 10); c.line_to(x - 12, y - 10); c.close_path()
    c.set_source_rgb(0.3, 0.31, 0.34); c.fill()
    r = cairo.RadialGradient(x, y + 8, 0, x, y + 8, 40)
    r.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.9 * on); r.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    c.arc(x, y + 8, 40, 0, 2 * math.pi); c.set_source(r); c.fill()

def vignette(c):
    r = cairo.RadialGradient(W / 2, H * 0.52, H * 0.25, W / 2, H * 0.52, H * 0.75)
    r.add_color_stop_rgba(0, 0, 0, 0, 0); r.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    c.set_source(r); c.paint()

# ------------------------------------------------------------------ figure
def _pt(p, ang, ln):
    a = math.radians(ang); return (p[0] + math.sin(a) * ln, p[1] + math.cos(a) * ln)

POSES = {
    'stand': dict(lean=0, ua=(14, -14), la=(6, -6), th=(4, -4), sh=(0, 0)),
    'hold': dict(lean=0, ua=(30, -30), la=(100, -100), th=(4, -4), sh=(0, 0)),
    'cheer': dict(lean=0, ua=(160, -160), la=(170, -170), th=(8, -8), sh=(0, 0)),
    'slump': dict(lean=28, ua=(25, 10), la=(60, 40), th=(80, 70), sh=(-5, -10), sit=True),
    'think': dict(lean=4, ua=(20, -150), la=(10, 150), th=(4, -4), sh=(0, 0)),
}

def mix_pose(a, b, u):
    A, B = POSES[a] if isinstance(a, str) else a, POSES[b] if isinstance(b, str) else b
    out = {}
    for k in ('lean', 'ua', 'la', 'th', 'sh'):
        if isinstance(A[k], tuple): out[k] = tuple(lerp(p, q, u) for p, q in zip(A[k], B[k]))
        else: out[k] = lerp(A[k], B[k], u)
    out['sit'] = (B if u > 0.5 else A).get('sit', False)
    return out

def walk_pose(ph, amp=26):
    s = math.sin(ph * 2 * math.pi)
    return dict(lean=4, ua=(-s * 24, s * 24), la=(-s * 24 + 20, s * 24 + 20), th=(s * amp, -s * amp),
                sh=(min(0, s) * 30 - 6, min(0, -s) * 30 - 6))

def climb_pose(ph):
    s = math.sin(ph * 2 * math.pi); u = (s + 1) / 2
    return dict(lean=10, ua=(-s * 30, s * 30), la=(-s * 30 + 30, s * 30 + 30), th=(lerp(0, 70, u), lerp(70, 0, u)),
                sh=(lerp(-10, -60, u), lerp(-60, -10, u)))

def figure(c, x, y, s=1.0, pose='stand', alpha=1.0, col=WHITE, face=0, label=None, label_col=WHITE, glow=0.0, bob=0.0, label_dy=0, mood=None):
    """x,y = point between the feet on the floor. face: 1 looks right, -1 left, 0 front."""
    P = POSES[pose] if isinstance(pose, str) else pose
    th_l, sh_l, tor, ua_l, la_l, hr, lw = 62 * s, 62 * s, 92 * s, 52 * s, 48 * s, 27 * s, 12.5 * s
    sit = P.get('sit', False)
    hip = (x, y - (th_l + sh_l) * (0.62 if sit else 0.985) + bob)
    # shadow
    c.save(); c.translate(x, y + 4); c.scale(1, 0.18); c.arc(0, 0, 58 * s, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.45 * alpha); c.fill()
    if glow > 0:
        r = cairo.RadialGradient(x, hip[1] - 40 * s, 0, x, hip[1] - 40 * s, 200 * s)
        r.add_color_stop_rgba(0, *GOLD, 0.25 * glow); r.add_color_stop_rgba(1, *GOLD, 0)
        c.arc(x, hip[1] - 40 * s, 200 * s, 0, 2 * math.pi); c.set_source(r); c.fill()
    neck = _pt(hip, 180 - P['lean'] * (1 if face >= 0 else -1), tor)
    head = _pt(neck, 180 - P['lean'] * 1.2 * (1 if face >= 0 else -1), hr + 4 * s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def limb(p0, a1, l1, a2, l2):
        p1 = _pt(p0, a1, l1); p2 = _pt(p1, a2, l2)
        c.move_to(*p0); c.line_to(*p1); c.line_to(*p2)
    sg = 1 if face >= 0 else -1
    for i in (0, 1):
        a1 = P['th'][i] * sg; a2 = (P['th'][i] + P['sh'][i]) * sg
        if sit: a2 = P['sh'][i] * sg
        limb(hip, a1, th_l, a2, sh_l)
    shoulder = _pt(hip, 180 - P['lean'] * sg, tor * 0.9)
    for i in (0, 1):
        limb(shoulder, P['ua'][i] * sg, ua_l, P['la'][i] * sg, la_l)
    c.move_to(*hip); c.line_to(*neck)
    c.set_source_rgba(*col, alpha); c.set_line_width(lw); c.stroke()
    c.arc(head[0], head[1], hr, 0, 2 * math.pi); c.set_source_rgba(*col, alpha); c.fill()
    ink = (0.1, 0.1, 0.1)
    if face:
        c.arc(head[0] + 11 * s * face, head[1] - 3 * s, 3.4 * s, 0, 2 * math.pi); c.set_source_rgba(*ink, alpha); c.fill()
    else:
        for ex in (-8, 8): c.arc(head[0] + ex * s, head[1] - 3 * s, 3.2 * s, 0, 2 * math.pi); c.set_source_rgba(*ink, alpha); c.fill()
    if mood is not None:
        mx = head[0] + (12 * s * face if face else 0); my = head[1] + 9 * s; w = 7 * s
        c.move_to(mx - w, my - mood * 2 * s); c.curve_to(mx - w * 0.4, my + mood * 5 * s, mx + w * 0.4, my + mood * 5 * s, mx + w, my - mood * 2 * s)
        c.set_source_rgba(*ink, alpha); c.set_line_width(2.4 * s); c.stroke()
    if label:
        font(c, 'Inter', 22 * s, True); tw = c.text_extents(label)[4]
        text(c, label, head[0], head[1] - hr - 26 * s - label_dy, 22 * s, label_col, 'Inter', alpha=alpha, bold=True, track=3 * s)
    return dict(head=head, hip=hip, hand=_pt(_pt(shoulder, P['ua'][0] * sg, ua_l), P['la'][0] * sg, la_l))

# ------------------------------------------------------------------ props
def coin(c, x, y, r=24, a=1.0, flat=True):
    c.save(); c.translate(x, y); c.scale(1, 0.32 if flat else 1)
    c.arc(0, 4 if flat else 0, r, 0, 2 * math.pi); c.set_source_rgba(*GOLD_D, a); c.fill()
    c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgba(*GOLD, a); c.fill()
    c.arc(0, 0, r * 0.62, 0, 2 * math.pi); c.set_source_rgba(1, 0.85, 0.5, 0.5 * a); c.set_line_width(3); c.stroke()
    c.restore()

def coin_face(c, x, y, r=22, a=1.0, spin=0.0):
    sx = abs(math.cos(spin)) * 0.85 + 0.15
    c.save(); c.translate(x, y); c.scale(sx, 1)
    c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgba(*GOLD, a); c.fill()
    c.arc(0, 0, r * 0.66, 0, 2 * math.pi); c.set_source_rgba(*GOLD_D, a); c.set_line_width(3); c.stroke()
    c.restore()

def coin_stacks(c, x, y, n, cols=5, per=12, dx=52, a=1.0, glow=0.0):
    """n coins as columns, centred at x, standing on floor y"""
    n = int(n)
    if n <= 0: return
    ncol = min(cols, (n + per - 1) // per)
    if glow > 0:
        r = cairo.RadialGradient(x, y - 60, 0, x, y - 60, 260)
        r.add_color_stop_rgba(0, *GOLD, 0.22 * glow); r.add_color_stop_rgba(1, *GOLD, 0)
        c.arc(x, y - 60, 260, 0, 2 * math.pi); c.set_source(r); c.fill()
    order = sorted(range(ncol), key=lambda i: abs(i - (ncol - 1) / 2))   # middle columns fill first -> pyramid
    heights = [0] * ncol; left = n; k = 0
    while left > 0 and k < 10000:
        i = order[k % ncol]
        cap = per + (ncol - 1) // 2 - abs(i - (ncol - 1) // 2) * 2 if ncol > 2 else per
        if heights[i] < max(4, cap): heights[i] += 1; left -= 1
        k += 1
        if k > ncol * 60: break
    for i in range(ncol):
        cx = x + (i - (ncol - 1) / 2) * dx
        for j in range(heights[i]): coin(c, cx, y - 6 - j * 10, 23, a)

def debt_bag(c, x, y, s=1.0, a=1.0, wob=0.0):
    c.save(); c.translate(x, y); c.rotate(wob * 0.05); c.scale(s, s)
    c.move_to(-60, 0); c.curve_to(-80, -50, -55, -105, -20, -112); c.line_to(-26, -126); c.line_to(26, -126); c.line_to(20, -112)
    c.curve_to(55, -105, 80, -50, 60, 0); c.close_path(); c.set_source_rgba(0.62, 0.12, 0.13, a); c.fill_preserve()
    c.set_source_rgba(*RED, a); c.set_line_width(3); c.stroke()
    c.move_to(-28, -122); c.line_to(28, -122); c.set_source_rgba(0.3, 0.05, 0.06, a); c.set_line_width(7); c.stroke()
    rrect(c, -44, -70, 88, 30, 6); c.set_source_rgba(0.98, 0.95, 0.92, a); c.fill()
    text(c, 'DEBT', 0, -47, 22, (0.6, 0.1, 0.12), 'Inter', alpha=a, bold=True, track=2)
    c.restore()

def gadget(c, kind, x, y, a=1.0):
    """cheap 'stuff' props, sitting on floor y"""
    c.set_line_width(4); c.set_source_rgba(0.55, 0.57, 0.62, a)
    if kind == 'tv':
        rrect(c, x - 70, y - 120, 140, 88, 6); c.stroke(); c.move_to(x, y - 32); c.line_to(x, y); c.move_to(x - 30, y); c.line_to(x + 30, y); c.stroke()
        c.rectangle(x - 62, y - 112, 124, 72); c.set_source_rgba(0.2, 0.45, 0.8, 0.35 * a); c.fill()
    elif kind == 'box':
        c.rectangle(x - 40, y - 60, 80, 60); c.stroke(); c.move_to(x - 40, y - 42); c.line_to(x + 40, y - 42); c.stroke()
    elif kind == 'shoe':
        c.move_to(x - 40, y); c.line_to(x - 40, y - 26); c.line_to(x - 4, y - 26); c.line_to(x + 40, y - 8); c.line_to(x + 40, y); c.close_path(); c.stroke()
    elif kind == 'game':
        rrect(c, x - 42, y - 34, 84, 34, 14); c.stroke()
        c.arc(x + 18, y - 18, 5, 0, 7); c.fill()
    elif kind == 'bag':
        c.rectangle(x - 32, y - 56, 64, 56); c.stroke(); c.arc(x, y - 56, 16, math.pi, 0); c.stroke()

def tag(c, s, x, y, col, a=1.0, size=20):
    chip(c, s, x, y, size, col, (0.06, 0.06, 0.06), a)

def sprout(c, x, y, g, a=1.0, coins=0, tt=0.0):
    """money tree growing from soil at (x,y), g in 0..1"""
    if g <= 0: return
    h = 40 + 230 * g
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.curve_to(x - 6, y - h * 0.4, x + 8, y - h * 0.7, x, y - h)
    c.set_source_rgba(0.45, 0.33, 0.2, a); c.set_line_width(6 + 10 * g); c.stroke()
    rr = 30 + 110 * g
    for dx, dy, k in ((0, 0, 1.0), (-0.55, 0.25, 0.75), (0.55, 0.25, 0.75), (0, -0.45, 0.7)):
        c.arc(x + dx * rr, y - h + dy * rr, rr * k * 0.62, 0, 2 * math.pi)
    c.set_source_rgba(0.23, 0.52, 0.32, a); c.fill()
    for i in range(int(coins)):
        ang = i * 2.39996; rad = rr * 0.55 * math.sqrt((i + 0.5) / max(1, coins))
        coin_face(c, x + math.cos(ang) * rad, y - h + math.sin(ang) * rad * 0.8 - 6, 11, a, tt * 3 + i)

def pot(c, x, y, a=1.0):
    c.move_to(x - 34, y - 48); c.line_to(x + 34, y - 48); c.line_to(x + 26, y); c.line_to(x - 26, y); c.close_path()
    c.set_source_rgba(0.42, 0.25, 0.18, a); c.fill()
