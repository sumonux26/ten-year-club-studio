"""Scene kit for One Year Club: every video is its own hand-built world (scenes/*.py).
Shared parts only: white stick-figure rig, speech bubbles, DAY counter headers, end card, bloom, camera, music and the renderer."""
import os, sys, math, random, subprocess, importlib, json
import numpy as np, cv2, soundfile as sf
import cairocffi as cairo
from scipy.signal import lfilter, butter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snd

W, H, FPS = 1080, 1920, 30
TAU = 2 * math.pi
WHITE = (1.0, 1.0, 1.0)

# ------------------------------------------------------------------ easing / helpers
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eio(u): u = clamp(u); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def back(u):
    c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(lerp(a, b, u) for a, b in zip(c1, c2))
def rr(seed): return random.Random(seed)

class Days:
    """maps video time to DAY 1..365 (slow start, then faster)"""
    def __init__(self, t0, t1, lin=0.55):
        self.t0, self.t1, self.lin = t0, t1, lin
    def __call__(self, t):
        u = clamp((t - self.t0) / (self.t1 - self.t0)); return 1 + 364 * (self.lin * u + (1 - self.lin) * ease(u))
    def t_of(self, d):
        lo, hi = 0.0, self.t1 + 5
        for _ in range(40):
            m = (lo + hi) / 2
            if self(m) < d: lo = m
            else: hi = m
        return hi

MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
def season(d):
    """0 spring .. 3 winter, as a smooth float 0..4"""
    return (d / 365 * 4) % 4

# ------------------------------------------------------------------ textures
def fbm(shape, scale, seed, oct=5):
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        s = max(2, int(shape[0] / scale * 2 ** o)), max(2, int(shape[1] / scale * 2 ** o))
        n = rng.random(s).astype(np.float32); n = cv2.resize(n, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
        out += n * amp; tot += amp; amp *= 0.5
    return out / tot

def surf_rgb(img):
    """float RGB 0..1 (h,w,3) -> cairo surface"""
    h, w = img.shape[:2]; img = np.clip(img * 255, 0, 255).astype(np.uint8)
    arr = np.zeros((h, w, 4), np.uint8); arr[..., 0] = img[..., 2]; arr[..., 1] = img[..., 1]; arr[..., 2] = img[..., 0]; arr[..., 3] = 255
    s = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, w, h); s._k = arr; return s

def grain_surface(seed=1, k=0.05):
    """a light film-grain overlay (drawn with OVERLAY-ish alpha), built once"""
    n = (np.random.default_rng(seed).random((H // 2, W // 2)).astype(np.float32) - 0.5) * 2
    a = np.zeros((H // 2, W // 2, 4), np.uint8); v = np.clip(128 + n * 127, 0, 255).astype(np.uint8)
    a[..., 0] = a[..., 1] = a[..., 2] = v; a[..., 3] = 255
    s = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W // 2, H // 2); s._k = a; return s

def paint_rock(w, h, seed, tint=(0.15, 0.12, 0.1), amt=(0.2, 0.16, 0.12)):
    n1 = fbm((h, w), 240, seed); n2 = fbm((h, w), 55, seed + 2); n3 = fbm((h, w), 16, seed + 4, 3)
    rock = 0.55 * n1 + 0.3 * n2 + 0.15 * n3
    yy = np.arange(h, dtype=np.float32)[:, None]; rock += 0.07 * np.sin(yy / 19 + n1 * 10)
    base = np.stack([tint[k] + amt[k] * rock for k in range(3)], -1)
    cracks = np.abs(fbm((h, w), 80, seed + 6, 4) - 0.5) < 0.011; base[cracks] *= 0.35
    gx = cv2.Sobel(rock, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(rock, cv2.CV_32F, 0, 1, ksize=5)
    img = base * np.clip(0.5 + (-gx * 0.6 - gy * 0.8) * 0.9, 0.2, 1.4)[..., None]
    img8 = cv2.bilateralFilter(np.clip(img * 255, 0, 255).astype(np.uint8), 9, 40, 9)
    return img8.astype(np.float32) / 255

# ------------------------------------------------------------------ the rig (2-bone IK), always pure white
TOR, UA, FA, THL, SHL, HR = 80, 46, 44, 54, 52, 24
LEG = THL + SHL
def ik(a, tgt, l1, l2, bend):
    dx, dy = tgt[0] - a[0], tgt[1] - a[1]; d = math.hypot(dx, dy); d = clamp(d, 1e-3, l1 + l2 - 0.5)
    ang = math.atan2(dy, dx); A = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    j = (a[0] + l1 * math.cos(ang + bend * A), a[1] + l1 * math.sin(ang + bend * A))
    an2 = math.atan2(tgt[1] - j[1], tgt[0] - j[0]); return j, (j[0] + l2 * math.cos(an2), j[1] + l2 * math.sin(an2))

def fig(c, pose, face=1, brow=0.0, alpha=1.0, sweat=None, zz=None, eyes=True, shadow=(12, 12), scale=1.0, mouth=None, rim=None):
    """pose = (hip, lean, [hand targets], [foot targets]); face: +1 looks right, -1 left, 0 front. Returns joints."""
    hip, lean, hands, feet = pose; s = scale
    sx, sy = hip
    neck = (sx + math.sin(lean) * TOR * s, sy - math.cos(lean) * TOR * s)
    head = (sx + math.sin(lean) * (TOR + HR + 4) * s, sy - math.cos(lean) * (TOR + HR + 4) * s)
    sh = (sx + math.sin(lean) * TOR * 0.88 * s, sy - math.cos(lean) * TOR * 0.88 * s)
    segs = []
    for k, tg in enumerate(hands): j, e = ik(sh, tg, UA * s, FA * s, 1 if face >= 0 else -1); segs.append((sh, j, e))
    for k, tg in enumerate(feet): j, e = ik(hip, tg, THL * s, SHL * s, -1 if face >= 0 else 1); segs.append((hip, j, e))
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    LW = 17 * s
    passes = []
    if shadow: passes.append((0, 0, 0, 0.3 * alpha, LW + 2, shadow[0] * s, shadow[1] * s))
    passes += [(0.02, 0.02, 0.03, 0.8 * alpha, LW + 9 * s, 0, 0), (*WHITE, alpha, LW, 0, 0)]
    for r, g, b, a, lw, ox, oy in passes:
        c.save(); c.translate(ox, oy); c.set_source_rgba(r, g, b, a); c.set_line_width(lw)
        c.move_to(*hip); c.line_to(*neck); c.stroke()
        for p0, j, e in segs: c.move_to(*p0); c.line_to(*j); c.line_to(*e); c.stroke()
        c.new_path(); c.arc(head[0], head[1], HR * s + (lw - LW) / 2, 0, TAU); c.fill(); c.restore()
    if rim:   # coloured edge light from a lamp / sky
        c.set_source_rgba(*rim[:3], rim[3] * alpha); c.set_line_width(4 * s)
        c.move_to(hip[0] + 5, hip[1]); c.line_to(neck[0] + 5, neck[1]); c.stroke()
        c.new_path(); c.arc(head[0], head[1], HR * s - 2, -1.2, 0.6); c.stroke()
    fx = 7 * face * s
    if eyes:
        c.set_source_rgba(0.05, 0.05, 0.07, alpha)
        for k in (-1, 1): c.new_path(); c.arc(head[0] + fx + k * 6.5 * s, head[1] - 2 * s, 3.0 * s, 0, TAU); c.fill()
        if brow:
            c.set_line_width(2.8 * s)
            for k in (-1, 1):
                c.move_to(head[0] + fx + k * 10 * s, head[1] - (10 + brow * 2 * k) * s); c.line_to(head[0] + fx + k * 3 * s, head[1] - (9 - brow * 2 * k) * s); c.stroke()
        if mouth == 'smile':
            c.set_line_width(2.6 * s); c.new_path(); c.arc(head[0] + fx, head[1] + 4 * s, 7 * s, 0.3, math.pi - 0.3); c.stroke()
        elif mouth == 'o':
            c.new_path(); c.arc(head[0] + fx, head[1] + 9 * s, 3.5 * s, 0, TAU); c.fill()
        elif mouth == 'sad':
            c.set_line_width(2.6 * s); c.new_path(); c.arc(head[0] + fx, head[1] + 14 * s, 6 * s, math.pi + 0.5, TAU - 0.5); c.stroke()
    else:   # closed eyes
        c.set_source_rgba(0.05, 0.05, 0.07, alpha); c.set_line_width(2.6 * s)
        for k in (-1, 1): c.move_to(head[0] + fx + k * 6.5 * s - 4 * s, head[1] - 1 * s); c.line_to(head[0] + fx + k * 6.5 * s + 4 * s, head[1] - 1 * s); c.stroke()
    if sweat is not None:
        c.new_path(); c.arc(head[0] - 20 * face * s, head[1] - 4 * s + (sweat * 30) % 24, 4 * s, 0, TAU); c.set_source_rgba(0.6, 0.85, 1, 0.9 * alpha); c.fill()
    if zz is not None:
        for k in range(3):
            u = (zz * 0.6 + k / 3) % 1
            c.select_font_face('Anton'); c.set_font_size((22 + 10 * u) * s); c.move_to(head[0] + (20 + 30 * u) * s, head[1] - (30 + 60 * u) * s)
            c.set_source_rgba(1, 1, 1, 0.8 * (1 - u) * alpha); c.show_text('z')
    return dict(head=head, hip=hip, sh=sh, neck=neck, hands=[sg[2] for sg in segs[:len(hands)]])

# ---- poses (all return (hip, lean, hands, feet)); fy = ground line, s = scale
def stand(x, fy, t, arms='side', s=1.0, face=1, breathe=True):
    b = 2 * math.sin(t * 2.2) * s if breathe else 0
    hip = (x, fy - LEG * 0.97 * s + b); feet = [(x - 24 * s, fy), (x + 24 * s, fy)]
    hy = hip[1]
    if arms == 'up': hands = [(x - 44 * s, hy - (TOR + 72) * s - 6 * math.sin(t * 6) * s), (x + 44 * s, hy - (TOR + 72) * s - 6 * math.sin(t * 6 + 1) * s)]
    elif arms == 'hips': hands = [(x - 36 * s, hy - 8 * s), (x + 36 * s, hy - 8 * s)]
    elif arms == 'phone': hands = [(x + 30 * face * s, hy - TOR * 0.75 * s), (x + 26 * face * s, hy - TOR * 0.72 * s)]
    elif arms == 'wave': hands = [(x - 30 * s, hy - 4 * s), (x + (40 + 18 * math.sin(t * 9)) * face * s, hy - (TOR + 60) * s)]
    elif arms == 'point': hands = [(x - 28 * face * s, hy - 4 * s), (x + 92 * face * s, hy - TOR * 0.85 * s)]
    elif arms == 'hug': hands = [(x + 10 * s, hy - TOR * 0.6 * s), (x - 6 * s, hy - TOR * 0.62 * s)]
    else: hands = [(x - 30 * s, hy - 4 * s), (x + 30 * s, hy - 4 * s)]
    return hip, 0.0, hands, feet

def walk(x, fy, t, s=1.0, face=1, speed=1.8, carry=None, lean=0.05):
    ph = t * speed * math.pi; sw = math.cos(ph)
    hip = (x, fy - LEG * 0.95 * s + 4 * abs(math.sin(ph)) * s)
    # a lifted foot always swings forward (the way he faces); the planted one slides back under the body
    feet = [(x - face * 26 * sw * s, fy - 10 * max(0, math.sin(ph)) * s), (x + face * 26 * sw * s, fy - 10 * max(0, -math.sin(ph)) * s)]
    if carry: hands = carry
    else: hands = [(x + face * 28 * sw * s, hip[1] - 10 * s), (x - face * 28 * sw * s, hip[1] - 10 * s)]
    return hip, lean * face, hands, feet

def run(x, fy, t, s=1.0, face=1, speed=3.2):
    ph = t * speed * math.pi; sw = math.cos(ph)
    hip = (x, fy - LEG * 0.88 * s + 8 * abs(math.sin(ph)) * s)
    feet = [(x - face * 40 * sw * s, fy - 26 * max(0, math.sin(ph)) * s), (x + face * 40 * sw * s, fy - 26 * max(0, -math.sin(ph)) * s)]
    hands = [(x - face * 40 * sw * s, hip[1] - 40 * s), (x + face * 40 * sw * s, hip[1] - 40 * s)]
    return hip, 0.25 * face, hands, feet

def sit(x, fy, t, kind='chair', s=1.0, face=1, shake=0.0):
    j = shake * math.sin(t * 36) * 2.5 * s
    if kind == 'hug':
        hip = (x + j, fy - 20 * s + 1.5 * math.sin(t * 2) * s)
        return hip, 0.35 * face, [(x + 40 * face * s + j, fy - 62 * s), (x + 46 * face * s + j, fy - 58 * s)], [(x + 46 * face * s, fy), (x + 54 * face * s, fy)]
    if kind == 'floor':
        hip = (x, fy - 14 * s); return hip, -0.1 * face, [(x + 36 * face * s, fy - 24 * s), (x - 30 * face * s, fy - 6 * s)], [(x + 90 * face * s, fy), (x + 100 * face * s, fy)]
    if kind == 'phone':   # slumped on a seat looking at a phone
        hip = (x, fy - 54 * s + 1.5 * math.sin(t * 2) * s)
        return hip, -0.2 * face, [(x + 34 * face * s, hip[1] - 58 * s), (x + 30 * face * s, hip[1] - 55 * s)], [(x + 78 * face * s, fy), (x + 92 * face * s, fy)]
    hip = (x, fy - 54 * s + 1.5 * math.sin(t * 2) * s)    # chair / bench
    return hip, -0.15 * face, [(x + 36 * face * s, hip[1] + 24 * s), (x + 44 * face * s, hip[1] + 26 * s)], [(x + 78 * face * s, fy), (x + 92 * face * s, fy)]

def blend(A, B, u):
    u = eio(u); Lp = lambda p, q: (lerp(p[0], q[0], u), lerp(p[1], q[1], u))
    return Lp(A[0], B[0]), lerp(A[1], B[1], u), [Lp(a, b) for a, b in zip(A[2], B[2])], [Lp(a, b) for a, b in zip(A[3], B[3])]

def swing_cycle(t, hz, off=0.0):
    """tool swing 0..1 phase -> (angle from shoulder, strike amount); 0 rad = forward"""
    ph = (t * hz + off) % 1
    if ph < 0.62: a = lerp(0.35, -2.35, eio(ph / 0.62))
    elif ph < 0.78: a = lerp(-2.35, 0.55, ein((ph - 0.62) / 0.16))
    else: a = lerp(0.55, 0.35, eio((ph - 0.78) / 0.22))
    return a, clamp(1 - abs(ph - 0.74) / 0.12), ph

def line(c, pts, col, lw, outline=True, alpha=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for cc, w, a in ((((0.02, 0.02, 0.03), lw + 6, 0.9 * alpha),) if outline else ()) + ((col, lw, alpha),):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*cc, a); c.set_line_width(w); c.stroke()

def rbox(c, x, y, w, h, r):
    c.new_path(); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.arc(x + w - r, y + r, r, 1.5 * math.pi, 0)
    c.arc(x + w - r, y + h - r, r, 0, 0.5 * math.pi); c.arc(x + r, y + h - r, r, 0.5 * math.pi, math.pi); c.close_path()

def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(g); c.arc(x, y, r, 0, TAU); c.fill(); c.restore()

# ------------------------------------------------------------------ text
def font(c, name, size):
    c.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if name in ('Inter', 'DejaVu Sans Mono') else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)

def pop(c, s, x, y, size, col, k, name='Anton', lw=12, align=0.5):
    if k <= 0: return
    font(c, name, size); w = c.text_extents(s)[4]
    c.save(); c.translate(x, y); sc = max(1e-3, back(min(1, k * 2))); c.scale(sc, sc)
    c.move_to(-w * align, 0); c.text_path(s); c.set_source_rgba(0, 0, 0, 0.85 * min(1, k * 3)); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, min(1, k * 3)); c.fill(); c.restore()

def bubble(c, shown, full, x, y, k, col, size=30):
    if k <= 0: return
    font(c, 'Inter', size)
    w = c.text_extents(full)[4] + 34; h = size + 20
    m = c.get_matrix(); sc_ = m.xx; dx_, dy_ = c.user_to_device(x, y)          # keep the bubble on screen whatever the camera does
    dx_ = clamp(dx_, 18 + w / 2 * sc_, W - 18 - w / 2 * sc_); x = c.device_to_user(dx_, dy_)[0]
    c.save(); c.translate(x, y); sc = max(1e-3, back(min(1, k * 2.5))); c.scale(sc, sc)
    r = 16; c.new_path(); c.arc(-w / 2 + r, -h + r, r, math.pi, 1.5 * math.pi); c.arc(w / 2 - r, -h + r, r, 1.5 * math.pi, 0); c.arc(w / 2 - r, -r, r, 0, 0.5 * math.pi)
    c.line_to(10, 0); c.line_to(0, 14); c.line_to(-10, 0); c.arc(-w / 2 + r, -r, r, 0.5 * math.pi, math.pi); c.close_path()
    a = min(1, k * 3)
    c.set_source_rgba(0.04, 0.04, 0.05, 0.84 * a); c.fill_preserve(); c.set_source_rgba(*col, 0.95 * a); c.set_line_width(2.5); c.stroke()
    c.move_to(-w / 2 + 17, -h / 2 + size * 0.36); c.set_source_rgba(1, 1, 1, a); c.show_text(shown)
    c.restore()

def cap(c, text, x, y, k, hl=(1.0, 0.25, 0.25), size=34, col=(1, 1, 1), n=None):
    """a caption line in caps, no bubble; *words* get the highlight colour; typewriter via n characters"""
    if k <= 0: return
    font(c, 'Anton', size); words = text.split(' '); plain = text.replace('*', '')
    tw = c.text_extents(plain)[4]; m = c.get_matrix(); sc_ = m.xx; dx_, dy_ = c.user_to_device(x, y)
    dx_ = clamp(dx_, 20 + tw / 2 * sc_, W - 20 - tw / 2 * sc_); x = c.device_to_user(dx_, dy_)[0]
    c.save(); c.translate(x, y); s_ = lerp(0.8, 1.0, eout(min(1, k * 3))); c.scale(s_, s_)
    xx = -tw / 2; shown = 0; lim = len(plain) if n is None else n; a = min(1, k * 3)
    for w in words:
        h = w.startswith('*') and w.rstrip('.,!?').endswith('*'); ww = w.replace('*', '')
        part = ww[:max(0, lim - shown)]; shown += len(ww) + 1
        if part:
            c.move_to(xx, 0); c.text_path(part); c.set_source_rgba(0, 0, 0, 0.85 * a); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
            c.set_source_rgba(*(hl if h else col), a); c.fill()
        xx += c.text_extents(ww + ' ')[4]
    c.restore()

def caps(c, lines, d, heads, cols, dy=-70, size=32):
    """day-based captions above the heads; the highlight colour is the speaker's colour"""
    for who, ls in lines.items():
        if heads.get(who) is None: continue
        for s, d0, d1 in ls:
            if d0 <= d <= d1:
                k = seg(d, d0, d0 + 2) * (1 - seg(d, d1 - 2, d1)); n = int(len(s) * clamp((d - d0) / 5)) + 1
                hx, hy = heads[who]; cap(c, s, hx, hy + dy, k, cols[who], size, n=n)

def caps_t(c, lines, t, heads, cols, dy=-70, size=32):
    for who, ls in lines.items():
        if heads.get(who) is None: continue
        for s, a, b in ls:
            if a <= t <= b:
                k = seg(t, a, a + 0.12) * (1 - seg(t, b - 0.12, b)); n = int(len(s) * clamp((t - a) / 0.4)) + 1
                hx, hy = heads[who]; cap(c, s, hx, hy + dy, k, cols[who], size, n=n)

def says(c, lines, d, heads, cols, dy=-58, dx=30):
    """lines: {who: [(text, d0, d1), ...]} in DAY units; a typewriter reveal over ~6 days"""
    for who, ls in lines.items():
        if heads.get(who) is None: continue
        for s, d0, d1 in ls:
            if d0 <= d <= d1:
                k = seg(d, d0, d0 + 3) * (1 - seg(d, d1 - 3, d1)); n = max(1, int(len(s) * clamp((d - d0) / 6)))
                hx, hy = heads[who]; bubble(c, s[:n], s, hx + dx, hy + dy, k, cols[who])

def says_t(c, lines, t, heads, cols, dy=-58, dx=30):
    """the same, in seconds (for the moments outside the year)"""
    for who, ls in lines.items():
        if heads.get(who) is None: continue
        for s, a, b in ls:
            if a <= t <= b:
                k = seg(t, a, a + 0.15) * (1 - seg(t, b - 0.15, b)); n = max(1, int(len(s) * clamp((t - a) / 0.45)))
                hx, hy = heads[who]; bubble(c, s[:n], s, hx + dx, hy + dy, k, cols[who])

def chip(c, s, x, y, col, a, size=28, align=0.0):
    if a <= 0: return
    font(c, 'Inter', size); w = c.text_extents(s)[4]; x = x - (w + 28) * align
    r = size * 0.78; c.new_path(); c.arc(x + r, y - size * 0.28, r, 0.5 * math.pi, 1.5 * math.pi); c.arc(x + w + 28 - r, y - size * 0.28, r, 1.5 * math.pi, 0.5 * math.pi); c.close_path()
    c.set_source_rgba(0, 0, 0, 0.62 * a); c.fill()
    c.move_to(x + 14, y + size * 0.08); c.set_source_rgba(*col, a); c.show_text(s)

def mono(c, s, x, y, size, col, a, align=1.0):
    if a <= 0: return
    font(c, 'DejaVu Sans Mono', size); w = c.text_extents(s)[4]
    c.move_to(x - w * align, y); c.text_path(s); c.set_source_rgba(0, 0, 0, 0.8 * a); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgba(*col, a); c.fill()

def title_parts(c, parts, x, y, size, k, align=0.5, maxw=W - 70):
    font(c, 'Anton', size); ws = [c.text_extents(p)[4] for p, _ in parts]; tw = sum(ws)
    if tw > maxw:
        size *= maxw / tw; font(c, 'Anton', size); ws = [c.text_extents(p)[4] for p, _ in parts]; tw = sum(ws)
    c.save(); c.translate(x, y); s_ = lerp(1.25, 1, eout(k)); c.scale(s_, s_); xx = -tw * align
    for (p, col), w in zip(parts, ws):
        c.move_to(xx, 0); c.text_path(p); c.set_source_rgba(0, 0, 0, 0.7 * k); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgba(*col, k); c.fill(); xx += w
    c.restore()

def header(c, t, d, parts, sub, accent, style='center', day_on=1.0, top_shade=True, month0=0):
    """title + the DAY counter. Styles change per scene: center, left, ring, calendar"""
    if top_shade:
        g = cairo.LinearGradient(0, 0, 0, 380); g.add_color_stop_rgba(0, 0, 0, 0, 0.9); g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
        c.rectangle(0, 0, W, 380); c.set_source(g); c.fill()
    k = seg(t, 0.1, 0.6); a = day_on; dd = int(d)
    if style == 'center':
        title_parts(c, parts, W / 2, 150, 96, k)
        pop(c, sub, W / 2, 206, 28, (0.82, 0.84, 0.88), seg(t, 0.4, 0.8), name='Inter', lw=5)
        if a > 0:
            font(c, 'Anton', 76); s = f'DAY {dd}'; w = c.text_extents(s)[4]
            c.move_to(W / 2 - w / 2, 300); c.set_source_rgba(1, 1, 1, a); c.show_text(s)
            cx_, cy_ = W / 2 - w / 2 - 50, 274; dk = (math.sin(d * TAU) + 1) / 2
            c.new_path(); c.arc(cx_, cy_, 22, 0, TAU); c.set_source_rgba(0.2, 0.22, 0.3, a); c.fill()
            c.new_path(); c.arc(cx_, cy_, 16, 0, TAU); c.set_source_rgba(lerp(0.75, 1, dk), 0.8, lerp(0.95, 0.3, dk), a); c.fill()
            bw = 520; c.rectangle(W / 2 - bw / 2, 322, bw, 8); c.set_source_rgba(1, 1, 1, 0.15 * a); c.fill()
            c.rectangle(W / 2 - bw / 2, 322, bw * d / 365, 8); c.set_source_rgba(*accent, a); c.fill()
    elif style == 'left':
        title_parts(c, parts[:1], 60, 140, 92, k, align=0, maxw=W - 400); title_parts(c, parts[1:], 60, 236, 92, seg(t, 0.25, 0.75), align=0, maxw=W - 400)
        pop(c, sub, 62, 286, 26, (0.82, 0.84, 0.88), seg(t, 0.4, 0.8), name='Inter', lw=5, align=0)
        if a > 0:
            x0, y0 = W - 60, 120
            rbox(c, x0 - 250, y0 - 10, 250, 150, 26); c.set_source_rgba(0, 0, 0, 0.6 * a); c.fill_preserve(); c.set_source_rgba(*accent, a); c.set_line_width(4); c.stroke()
            font(c, 'Inter', 26); c.move_to(x0 - 226, y0 + 30); c.set_source_rgba(*accent, a); c.show_text('DAY')
            font(c, 'Anton', 84); s = str(dd); w = c.text_extents(s)[4]; c.move_to(x0 - 24 - w, y0 + 112); c.set_source_rgba(1, 1, 1, a); c.show_text(s)
            font(c, 'Inter', 22); c.move_to(x0 - 226, y0 + 118); c.set_source_rgba(1, 1, 1, 0.6 * a); c.show_text('/365')
    elif style == 'ring':
        title_parts(c, parts, W / 2, 140, 88, k)
        pop(c, sub, W / 2, 194, 26, (0.85, 0.87, 0.9), seg(t, 0.4, 0.8), name='Inter', lw=5)
        if a > 0:
            cx_, cy_, r = W / 2, 290, 62
            c.new_path(); c.arc(cx_, cy_, r + 14, 0, TAU); c.set_source_rgba(0, 0, 0, 0.55 * a); c.fill()
            c.new_path(); c.arc(cx_, cy_, r, 0, TAU); c.set_source_rgba(1, 1, 1, 0.15 * a); c.set_line_width(12); c.stroke()
            c.new_path(); c.arc(cx_, cy_, r, -math.pi / 2, -math.pi / 2 + TAU * d / 365); c.set_source_rgba(*accent, a); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            font(c, 'Anton', 44); s = str(dd); w = c.text_extents(s)[4]; c.move_to(cx_ - w / 2, cy_ + 22); c.set_source_rgba(1, 1, 1, a); c.show_text(s)
            font(c, 'Inter', 16); w = c.text_extents('DAY')[4]; c.move_to(cx_ - w / 2, cy_ - 22); c.set_source_rgba(1, 1, 1, 0.7 * a); c.show_text('DAY')
    else:  # calendar page that flips with the months
        title_parts(c, parts, W / 2, 140, 88, k)
        pop(c, sub, W / 2, 194, 26, (0.85, 0.87, 0.9), seg(t, 0.4, 0.8), name='Inter', lw=5)
        if a > 0:
            m = (min(11, int((d - 1) / 365 * 12)) + month0) % 12; x0, y0, w0, h0 = W / 2 - 80, 222, 160, 140
            rbox(c, x0, y0, w0, h0, 16); c.set_source_rgba(0.97, 0.96, 0.93, a); c.fill()
            c.save(); rbox(c, x0, y0, w0, h0, 16); c.clip(); c.rectangle(x0, y0, w0, 42); c.set_source_rgba(*accent, a); c.fill(); c.restore()
            font(c, 'Inter', 24); s = MONTHS[m]; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, y0 + 30); c.set_source_rgba(0.05, 0.05, 0.06, a); c.show_text(s)
            font(c, 'Anton', 62); s = str(dd); w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, y0 + 112); c.set_source_rgba(0.08, 0.08, 0.1, a); c.show_text(s)
            font(c, 'Inter', 14); s = 'DAY'; w = c.text_extents(s)[4]; c.move_to(W / 2 - w / 2, y0 + 132); c.set_source_rgba(0.3, 0.3, 0.32, a); c.show_text(s)
            for kx in (x0 + 34, x0 + w0 - 34):
                c.new_path(); c.arc(kx, y0 - 2, 7, 0, TAU); c.set_source_rgba(0.3, 0.3, 0.33, a); c.fill()

def end_card(c, t, T, col=(0.95, 0.2, 0.18), q=('WHICH ONE', 'ARE YOU?'), cta=None):
    """the last 3.4 s: which one are you -> the DAY counter flips back to DAY 1 -> start today + the one small action"""
    t0 = T - 3.4; e = seg(t, t0, t0 + 0.4)
    if e <= 0: return
    c.set_source_rgba(0, 0, 0, 0.72 * e); c.paint()
    pop(c, 'WHICH ONE ARE YOU?', W / 2, 700, 64, (1, 1, 1), seg(t, t0 + 0.1, t0 + 0.5), lw=10)
    # the counter spins from 365 back to 1
    k = seg(t, t0 + 0.6, t0 + 1.5); n = 1 if k >= 1 else max(1, int(365 * (1 - ease(k)) ** 2))
    a = seg(t, t0 + 0.5, t0 + 0.8)
    if a > 0:
        c.save(); c.translate(W / 2, 930); sc = back(min(1, a * 1.2)); c.scale(sc, sc)
        rbox(c, -230, -150, 460, 250, 36); c.set_source_rgba(0.06, 0.06, 0.08, 0.95); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(8); c.stroke()
        font(c, 'Inter', 40); w = c.text_extents('DAY')[4]; c.move_to(-w / 2, -88); c.set_source_rgb(*col); c.show_text('DAY')
        font(c, 'Anton', 170); s = str(n); w = c.text_extents(s)[4]; c.move_to(-w / 2, 70); c.set_source_rgb(1, 1, 1); c.show_text(s)
        c.restore()
        if k >= 1: glow(c, W / 2, 930, 380, col, 0.35 * math.exp(-(t - t0 - 1.5) * 3))
    pop(c, 'STARTS TODAY.', W / 2, 1180, 110, col, seg(t, t0 + 1.5, t0 + 1.85))
    if cta: pop(c, cta, W / 2, 1280, 50, (1, 1, 1), seg(t, t0 + 1.9, t0 + 2.2), name='Inter', lw=8)
    pop(c, "COMMENT 'DAY 1' IF YOU'RE IN", W / 2, 1370, 34, (0.85, 0.87, 0.9), seg(t, t0 + 2.3, t0 + 2.6), name='Inter', lw=6)

def finish(c, t, T, vig=0.5):
    vg = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.78); vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, vig)
    c.set_source(vg); c.paint()
    if t < 0.3: c.set_source_rgba(0, 0, 0, 1 - t / 0.3); c.paint()
    if t > T - 0.4: c.set_source_rgba(0, 0, 0, seg(t, T - 0.4, T)); c.paint()

SM1 = SM2 = None
def bloom(surf, c, k1=0.28, k2=0.42, thr=120):
    global SM1, SM2
    if SM1 is None: SM1 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); SM2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 12, H // 12)
    surf.flush()
    for sm, f in ((SM1, 4), (SM2, 12)):
        cs = cairo.Context(sm); cs.set_operator(cairo.OPERATOR_SOURCE); cs.scale(1 / f, 1 / f); cs.set_source_surface(surf); cs.get_source().set_filter(cairo.FILTER_GOOD); cs.paint()
        sm.flush(); a = np.frombuffer(sm.get_data(), np.uint8).reshape(sm.get_height(), sm.get_stride() // 4, 4)
        a[..., :3] = np.clip(a[..., :3].astype(np.int16) - thr, 0, 255).astype(np.uint8) * 2; sm.mark_dirty()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for sm, f, k in ((SM1, 4, k1), (SM2, 12, k2)):
        c.save(); c.scale(f, f); c.set_source_surface(sm); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint_with_alpha(k); c.restore()
    c.restore()

def cam(c, z, fx, fy, shake=0.0, t=0.0, xmax=W, ymin=0):
    z = max(z, 1.0); fx = clamp(fx, W / (2 * z), xmax - W / (2 * z)); fy = clamp(fy, ymin + H / (2 * z), H - H / (2 * z))
    c.translate(W / 2 + math.sin(t * 61) * shake, H / 2 + math.cos(t * 47) * shake); c.scale(z, z); c.translate(-fx, -fy)

def confetti(c, t, t0, x, y, n=60, seed=3, spread=700):
    u = t - t0
    if u <= 0 or u > 3.5: return
    cols = [(1, 0.85, 0.3), (0.4, 0.9, 1), (1, 0.45, 0.6), (0.6, 1, 0.5), (1, 1, 1)]
    for i in range(n):
        r_ = rr(seed * 100 + i); vx = r_.uniform(-1, 1) * spread * 0.6; vy = -r_.uniform(500, 1100)
        px = x + vx * u; py = y + vy * u + 700 * u * u
        if py > H + 20: continue
        c.save(); c.translate(px, py); c.rotate(u * r_.uniform(4, 12)); c.rectangle(-7, -4, 14, 8 * abs(math.cos(u * 9 + i)) + 1)
        c.set_source_rgba(*cols[i % 5], clamp(1.4 - u / 2.5)); c.fill(); c.restore()

# ------------------------------------------------------------------ sound
SR = snd.SR
def env(n, a, d): x = np.arange(n) / SR; return (np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)).astype(np.float32)
def bpf(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x).astype(np.float32)
def lpf(x, f): b, a = butter(2, f / (SR / 2), 'low'); return lfilter(b, a, x).astype(np.float32)
def hpf(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x).astype(np.float32)
def kick(f1=42):
    n = int(0.5 * SR); x = np.arange(n) / SR; f = f1 + 110 * np.exp(-x * 28)
    return (np.tanh(2.0 * np.sin(TAU * np.cumsum(f) / SR)) * np.exp(-x * 6)).astype(np.float32)
def clap():
    n = int(0.35 * SR); z = snd.noise(n, 2); e = np.zeros(n, np.float32)
    for o in (0, 0.012, 0.024): s0 = int(o * SR); e[s0:] += env(n - s0, 0.001, 0.06 if o < 0.02 else 0.16)
    return bpf(z * e, 800, 4500) * 1.4
def hat(d=0.04, seed=5): n = int(0.12 * SR); return hpf(snd.noise(n, seed) * env(n, 0.001, d), 7000)
def b808(f0, dur):
    n = int(dur * SR); x = np.arange(n) / SR
    s = np.sin(TAU * f0 * x) * np.exp(-x * 1.0) * np.minimum(1, x / 0.005); return np.tanh(2.4 * s).astype(np.float32) * 0.8
def bell(f, d=0.6):
    n = int(1.2 * SR); x = np.arange(n) / SR
    s = np.sin(TAU * f * x) + 0.5 * np.sin(TAU * f * 2.01 * x) + 0.25 * np.sin(TAU * f * 3.02 * x)
    return (s * env(n, 0.003, d)).astype(np.float32)
def keys(f, d=0.9):
    n = int(1.6 * SR); x = np.arange(n) / SR
    s = np.sin(TAU * f * x + 0.6 * np.sin(TAU * f * x) * np.exp(-x * 3)) * env(n, 0.004, d)
    return lpf(s.astype(np.float32), 2400)
def pad(freqs, dur, cut=600):
    n = int(dur * SR); x = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for f in freqs:
        for det in (-0.15, 0.15): s += snd.saw(f * (1 + det / 100), n)
    return lpf(s, cut) * np.minimum(1, x / 1.2) * np.clip((dur - x) / 1.0, 0, 1) * 0.06
def tom(f=90):
    n = int(0.6 * SR); x = np.arange(n) / SR; fr = f + 60 * np.exp(-x * 20)
    return (np.sin(TAU * np.cumsum(fr) / SR) * np.exp(-x * 5)).astype(np.float32)
def tick(seed=1, f=3000):
    n = int(0.05 * SR); x = np.arange(n) / SR
    return (bpf(snd.noise(n, seed), f * 0.7, min(f * 1.4, 20000)) * np.exp(-x * 120)).astype(np.float32)

KEYS = {   # chord sets (A minor-ish, F major-ish, D minor, C major-ish ...)
    'am': ([(110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (98.0, 116.5, 146.8), (82.4, 103.8, 123.5)], [659.3, 587.3, 523.3, 493.9, 523.3, 440.0, 493.9, 392.0]),
    'f': ([(87.3, 110.0, 130.8), (98.0, 123.5, 146.8), (110.0, 130.8, 164.8), (73.4, 87.3, 110.0)], [523.3, 587.3, 659.3, 698.5, 659.3, 587.3, 523.3, 440.0]),
    'dm': ([(73.4, 87.3, 110.0), (87.3, 110.0, 130.8), (65.4, 82.4, 98.0), (98.0, 116.5, 146.8)], [587.3, 698.5, 659.3, 587.3, 523.3, 587.3, 440.0, 523.3]),
    'c': ([(65.4, 82.4, 98.0), (98.0, 123.5, 146.8), (110.0, 130.8, 164.8), (87.3, 110.0, 130.8)], [523.3, 659.3, 784.0, 659.3, 587.3, 523.3, 587.3, 659.3]),
    'em': ([(82.4, 98.0, 123.5), (65.4, 82.4, 98.0), (73.4, 92.5, 110.0), (61.7, 73.4, 92.5)], [493.9, 587.3, 659.3, 587.3, 493.9, 440.0, 392.0, 440.0]),
}
def music(mx, T, style='trap', key='am', bpm=75, start=1.2, stop=None, lead_gain=0.12):
    """music beds that change per scene: trap (dark half-time), pluck (playful), lofi (soft), epic (toms + pads), piano (arpeggio)"""
    stop = T - 3.6 if stop is None else stop
    chords, mel = KEYS[key]; q = 60 / bpm; bar = 4 * q; t0 = 0.0; b = 0
    on = lambda tt: start <= tt < stop
    if style == 'pluck':
        mx.groove(0, T - 0.2, bpm=bpm * 1.4, chords=[tuple(f * 2 for f in ch) for ch in chords], level=0.9, drums=True); return
    if style == 'phonk':
        return phonk(mx, T, key, bpm, start, stop)
    while t0 < T:
        ch = chords[b % 4]
        mx.put(mx.mus, t0, pad(ch, bar + 0.6, 900 if style == 'epic' else 600), 1.0 if style != 'lofi' else 0.8)
        if style in ('trap', 'epic'):
            for k in range(4): mx.put(mx.mus, t0 + k * q, lpf(bell(mel[(b * 2 + k) % 8], 0.5), 3000), lead_gain)
        if style in ('lofi', 'piano'):
            arp = [ch[0] * 2, ch[1] * 2, ch[2] * 2, ch[1] * 4] if style == 'piano' else [ch[0] * 2, ch[2] * 2]
            for k in range(8 if style == 'piano' else 4):
                mx.put(mx.mus, t0 + k * bar / (8 if style == 'piano' else 4), keys(arp[k % len(arp)], 0.7), 0.16 if style == 'piano' else 0.2)
        if style == 'trap':
            for k in range(8):
                tt = t0 + k * q / 2
                if on(tt): mx.put(mx.mus, tt, hat(0.03 if k % 2 else 0.05), 0.13)
            for kk in (0, 2.5):
                tt = t0 + kk * q
                if on(tt): mx.put(mx.mus, tt, kick(), 0.9); mx.put(mx.mus, tt, b808(ch[0] / 2, 1.2), 0.7)
            if on(t0 + 2 * q): mx.put(mx.mus, t0 + 2 * q, clap(), 0.5)
        elif style == 'lofi':
            for kk in (0, 1.5, 2.5):
                tt = t0 + kk * q
                if on(tt): mx.put(mx.mus, tt, lpf(kick(48), 900), 0.6 if kk != 1.5 else 0.35)
            for k in (1, 3):
                tt = t0 + k * q
                if on(tt): mx.put(mx.mus, tt, lpf(clap(), 3000), 0.3)
            for k in range(8):
                tt = t0 + k * q / 2 + (0.04 if k % 2 else 0)
                if on(tt): mx.put(mx.mus, tt, hat(0.02, k), 0.08)
        elif style == 'epic':
            for kk, f in ((0, 70), (1.5, 90), (2, 70), (3, 110), (3.5, 90)):
                tt = t0 + kk * q
                if on(tt): mx.put(mx.mus, tt, tom(f), 0.5)
            if on(t0): mx.put(mx.mus, t0, kick(), 0.8)
        elif style == 'piano':
            if on(t0): mx.put(mx.mus, t0, lpf(kick(46), 1200), 0.5)
            if on(t0 + 2 * q): mx.put(mx.mus, t0 + 2 * q, lpf(clap(), 4000), 0.25)
        t0 += bar; b += 1

def cowbell(f, d=0.18):
    n = int(0.5 * SR); x = np.arange(n) / SR
    s = np.sign(np.sin(TAU * f * x)) * 0.5 + np.sign(np.sin(TAU * f * 1.48 * x)) * 0.5
    return bpf(s.astype(np.float32), 600, 6000) * env(n, 0.001, d)

def phonk(mx, T, key='am', bpm=130, start=1.2, stop=None):
    """drift-phonk feel, all synthesized (no samples, no copyright): punchy kick, clap on 3, 16th hats with rolls,
    a gliding distorted 808 and a cowbell riff"""
    stop = T - 3.6 if stop is None else stop
    chords, mel = KEYS[key]; st = 60 / bpm / 4; bar = 16 * st
    riff = [0, 0, 3, 0, 5, 0, 3, 2, 0, 0, 3, 0, 7, 5, 3, 2]
    scale = [1, 1.122, 1.189, 1.335, 1.498, 1.587, 1.782, 2.0]
    t0 = 0.0; b = 0
    on = lambda tt: start <= tt < stop
    while t0 < T:
        root = chords[b % 4][0] / 2
        mx.put(mx.mus, t0, pad(chords[b % 4], bar + 0.4, 500), 0.6)
        for k in range(16):
            tt = t0 + k * st
            if not on(tt): continue
            if k in (0, 6, 10) or (k == 14 and b % 2): mx.put(mx.mus, tt, kick(46), 1.0)
            if k in (4, 12): mx.put(mx.mus, tt, clap(), 0.6)
            roll = (b % 4 == 3 and k >= 12)
            mx.put(mx.mus, tt, hat(0.02 if k % 2 else 0.035, k + b), 0.12)
            if roll: mx.put(mx.mus, tt + st / 2, hat(0.015, k + 77), 0.1)
            f = root * 4 * scale[riff[k] % 8]
            if k % 2 == 0 or riff[k] != riff[k - 1]: mx.put(mx.mus, tt, cowbell(f, 0.12), 0.16)
        # the 808: long notes with a downward glide into the next one
        for k, dur in ((0, 6), (6, 4), (10, 6)):
            tt = t0 + k * st
            if not on(tt): continue
            n = int(dur * st * SR); x = np.arange(n) / SR
            f0 = root / 2 * (1.0 if k != 10 else 1.189); f1 = f0 * (0.94 if k == 10 else 1.0)
            fr = f0 + (f1 - f0) * np.clip(x / (dur * st), 0, 1)
            s = np.tanh(3 * np.sin(TAU * np.cumsum(fr) / SR)) * np.minimum(1, x / 0.004) * np.clip((dur * st - x) / 0.03, 0, 1)
            mx.put(mx.mus, tt, (s * 0.5).astype(np.float32), 0.9)
        t0 += bar; b += 1

def master(mx, path, T, room=1.0, ambience=None):
    n = mx.n; x = np.arange(n) / SR
    if ambience is not None: mx.fx += ambience[:n].astype(np.float32)
    mus = mx.mus / (np.max(np.abs(mx.mus)) + 1e-9) * 0.75
    fx = snd.reverb(mx.fx, room, 0.2); fx = fx / (np.max(np.abs(fx)) + 1e-9) * 0.5
    m = mus + fx; m *= np.clip((T - x) / 0.6, 0, 1) * np.clip(x / 0.3, 0, 1)
    out = np.tanh(m * 1.1); sf.write(path, (out * 0.9 / (np.max(np.abs(out)) + 1e-9)).astype(np.float32), SR, subtype='PCM_16')

def hits(mx, times, kind='clink', g=0.2, f=1900, seed=0):
    """short foley at each time: clink (metal on rock), knock (wood), tap (soft), coin"""
    for i, tt in enumerate(times):
        if tt < 0 or tt > mx.T: continue
        m = int(0.25 * SR); x = np.arange(m) / SR; nz = snd.noise(m, seed + i)
        if kind == 'clink': s = (np.sin(TAU * f * x) * 0.5 + bpf(nz, 1500, 6000) * 0.6) * np.exp(-x * 30)
        elif kind == 'knock': s = (np.sin(TAU * 180 * x) * 0.8 + bpf(nz, 300, 2000) * 0.5) * np.exp(-x * 40)
        elif kind == 'coin': s = (np.sin(TAU * 2600 * x) + 0.6 * np.sin(TAU * 3900 * x)) * np.exp(-x * 14) * 0.5
        elif kind == 'step': s = bpf(nz, 200, 1500) * np.exp(-x * 50) * 0.8
        else: s = bpf(nz, 600, 3000) * np.exp(-x * 60) * 0.6
        mx.put(mx.fx, tt, s.astype(np.float32), g)

def cycle_times(T, hz, off, active):
    """the strike times of a swing cycle, kept where active(t) is True"""
    out = []; tt = ((0.76 - off) % 1) / hz
    while tt < T:
        if active(tt): out.append(tt)
        tt += 1 / hz
    return out

# ------------------------------------------------------------------ render
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name): return importlib.import_module(name)

def part(name, f0, f1, out):
    S = load(name)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for fr in range(f0, f1):
        c.save(); S.frame(c, fr / FPS); c.restore(); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit(f'ffmpeg failed on {out}')
    os.replace(out + '.tmp.mp4', out)

def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames:format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(r.stdout or '{}'); return float(j.get('format', {}).get('duration', 0)), int((j.get('streams') or [{}])[0].get('nb_read_frames', 0))

def render(name, out_dir, parts=None):
    """-> {'voice': mp4, 'clean': mp4 (the same file: these scenes have no voice), 'seconds': T, 'thumb': png}"""
    S = load(name); os.makedirs(out_dir, exist_ok=True)
    NF = int(S.T * FPS); parts = parts or max(1, min(4, os.cpu_count() or 2))
    cuts = [NF * i // parts for i in range(parts + 1)]
    names = [os.path.join(out_dir, f'{name}_p{i}.mp4') for i in range(parts)]
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'part', name, str(cuts[i]), str(cuts[i + 1]), names[i]]) for i in range(parts)]
    wav = os.path.join(out_dir, f'{name}.wav'); S.audio(wav)
    for p in ps: p.wait()
    if any(p.returncode for p in ps): raise RuntimeError('a render part failed')
    lst = os.path.join(out_dir, f'{name}_list.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(n)}'\n" for n in names))
    out = os.path.join(out_dir, 'video_scene.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    os.replace(out + '.tmp.mp4', out)
    dur, nf = probe(out)
    if nf < NF - 3 or dur < S.T - 0.5: raise RuntimeError(f'video incomplete: {nf}/{NF} frames, {dur:.1f}/{S.T:.1f}s')
    for n in names: os.remove(n)
    thumb = os.path.join(out_dir, 'thumb.png')
    try:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); S.frame(c, getattr(S, 'THUMB_T', 4.0)); surf.write_to_png(thumb)
    except Exception: thumb = None
    return {'voice': out, 'clean': out, 'seconds': S.T, 'thumb': thumb}

def stills(name, times, prefix):
    S = load(name); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for v in times: c.save(); S.frame(c, float(v)); c.restore(); surf.write_to_png(f'{prefix}_{v}.png')

ORDER = json.load(open(os.path.join(HERE, 'order.json')))
def catalog():
    return {n: load(n).META for n in ORDER}

if __name__ == '__main__':
    if sys.argv[1] == 'part': part(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif sys.argv[1] == 'still': stills(sys.argv[2], sys.argv[4:], sys.argv[3])
    elif sys.argv[1] == 'render': print(render(sys.argv[2], sys.argv[3]))

# ------------------------------------------------------------------ YouTube covers: three looks, never one of the last two
def _frame(S, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.save(); S.frame(c, float(t)); c.restore(); return surf
def _title(S):
    s = S.META.get('yt_title', '')
    for sep in (':', '?', '!'):
        if sep in s: s = s.split(sep)[0] + (sep if sep != ':' else ''); break
    return ''.join(ch for ch in s if ord(ch) < 0x2000).strip().upper()
def _wrap(c, s, size, maxw):
    words, lines, cur = s.split(), [], ''
    for w in words:
        nxt = (cur + ' ' + w).strip(); font(c, 'Anton', size)
        if c.text_extents(nxt)[4] > maxw and cur: lines.append(cur); cur = w
        else: cur = nxt
    return lines + [cur] if cur else lines
def _outlined(c, s, x, y, size, col, lw=None):
    font(c, 'Anton', size); e = c.text_extents(s); c.new_path(); c.move_to(x - e[4] / 2 - e[0], y); c.text_path(s)
    c.set_source_rgb(0, 0, 0); c.set_line_width(lw or size * 0.16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
def _tag(c, s, x, y, size, bg, fg=(0, 0, 0), rot=0.0):
    font(c, 'Anton', size); w = c.text_extents(s)[4] + size * 0.9; c.save(); c.translate(x, y); c.rotate(rot)
    rbox(c, -w / 2, -size * 0.85, w, size * 1.5, size * 0.3); c.set_source_rgb(*bg); c.fill()
    e = c.text_extents(s); c.move_to(-e[4] / 2 - e[0], size * 0.32); c.set_source_rgb(*fg); c.show_text(s); c.restore()

def cover_frame(S, out):
    _frame(S, getattr(S, 'THUMB_T', 4.0)).write_to_png(out)

def cover_split(S, out):
    """day 1 on top, day 365 below: the same scene a year apart"""
    T = S.T; tt = getattr(S, 'THUMB_T', T * 0.6); t1 = (S.SH[1] + 1.0) if hasattr(S, 'SH') and len(S.SH) > 1 else T * 0.2
    t2 = tt if tt > T * 0.45 else T * 0.75
    A, B = _frame(S, t1), _frame(S, t2)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.set_source_rgb(0.04, 0.04, 0.06); c.paint()
    for img, y0 in ((A, 0), (B, H / 2)):
        c.save(); c.rectangle(0, y0, W, H / 2); c.clip(); c.translate(0, y0 - 380); c.set_source_surface(img, 0, 0); c.paint(); c.restore()
    c.rectangle(0, H / 2 - 70, W, 140); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
    _outlined(c, '1 YEAR LATER', W / 2, H / 2 + 34, 96, (1.0, 0.85, 0.2))
    _tag(c, 'DAY 1', 150, 120, 70, (1, 1, 1)); _tag(c, 'DAY 365', 190, H / 2 + 160, 70, (1.0, 0.85, 0.2))
    surf.write_to_png(out)

def cover_zoom(S, out):
    """the key moment, close up, with the question on top"""
    F = _frame(S, getattr(S, 'THUMB_T', 4.0))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    c.save(); c.translate(W / 2, 1150); c.scale(1.4, 1.4); c.translate(-W / 2, -1050); c.set_source_surface(F, 0, 0); c.paint(); c.restore()
    g = cairo.LinearGradient(0, 0, 0, 860); g.add_color_stop_rgba(0, 0.03, 0.03, 0.05, 1); g.add_color_stop_rgba(0.68, 0.03, 0.03, 0.05, 1); g.add_color_stop_rgba(1, 0.03, 0.03, 0.05, 0)
    c.rectangle(0, 0, W, 860); c.set_source(g); c.fill()
    g = cairo.LinearGradient(0, H - 420, 0, H); g.add_color_stop_rgba(0, 0.03, 0.03, 0.05, 0); g.add_color_stop_rgba(0.5, 0.03, 0.03, 0.05, 1); c.rectangle(0, H - 420, W, 420); c.set_source(g); c.fill()
    lines = _wrap(c, _title(S), 140, 960)[:3]; size = 140 if len(lines) <= 2 else 110
    for i, ln in enumerate(lines): _outlined(c, ln, W / 2, 230 + i * size * 1.1, size, (1, 1, 1) if i < len(lines) - 1 else (1.0, 0.85, 0.2))
    _tag(c, '365 DAYS', W / 2, H - 170, 70, (0.95, 0.25, 0.25), (1, 1, 1), rot=-0.04)
    surf.write_to_png(out)

COVERS = {'frame': cover_frame, 'split': cover_split, 'zoom': cover_zoom}
def thumbnail(name, out, recent=()):
    """-> the look used for this scene's YouTube cover (never one of the last two covers' looks)"""
    import hashlib
    S = load(name); free = [k for k in COVERS if k not in [r for r in recent if r][-2:]] or list(COVERS)
    look = free[int(hashlib.md5(name.encode()).hexdigest(), 16) % len(free)]
    COVERS[look](S, out); return look
