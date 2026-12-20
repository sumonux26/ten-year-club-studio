"""story kit: shared helpers for the shot-based story scenes (big characters, one action per shot, colourful clean rooms)."""
import math
import cairocffi as cairo
from sk import *

def shot_of(SH, t):
    i = max(k for k in range(len(SH)) if SH[k] <= t); return i, t - SH[i]

def with_hands(P, hands): return (P[0], P[1], hands, P[3])
def head_of(P, s): hip, lean = P[0], P[1]; return (hip[0] + math.sin(lean) * (TOR + HR + 4) * s, hip[1] - math.cos(lean) * (TOR + HR + 4) * s)
def chest_of(P, s): hip, lean = P[0], P[1]; return (hip[0] + math.sin(lean) * TOR * 0.55 * s, hip[1] - math.cos(lean) * TOR * 0.55 * s)
def rest_hand(P, s, side=1): return (P[0][0] + 30 * side * s, P[0][1] - 4 * s)
def mouth_pt(P, s, face=1, k=1.0): hd = head_of(P, s); return (hd[0] + 26 * face * s, hd[1] + (16 + 8 * k) * s)
def blink(t, seed=0): return ((t + seed * 1.37) % 3.3) < 0.11

def gshadow(c, x, fy, s, a=0.5):
    g = cairo.RadialGradient(x, fy, 0, x, fy, 60 * s); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.translate(x, fy); c.scale(1, 0.16); c.translate(-x, -fy); c.set_source(g); c.arc(x, fy, 60 * s, 0, TAU); c.fill(); c.restore()

def walker(x0, x1, u0, u1, u, t, s, fy, run_=False):
    """walk (or run) from x0 to x1 between u0 and u1, step speed matched to the travel speed"""
    k = clamp((u - u0) / (u1 - u0)); x = lerp(x0, x1, eio(k)); face = 1 if x1 >= x0 else -1
    v = abs(x1 - x0) / max(1e-3, (u1 - u0))
    if run_: return run(x, fy, t, s, face, max(1.6, v / (80 * s))), x, face
    return walk(x, fy, t, s, face, max(0.9, v / (52 * s))), x, face

def person(c, P, t, seed, s, col=None, belly=0.0, **kw):
    """a white stickman with a floor shadow, blinking eyes and a soft aura in his colour (tells the characters apart)"""
    gshadow(c, P[0][0], max(f[1] for f in P[3]), s)
    if col: ch = chest_of(P, s); glow(c, ch[0], ch[1], 150 * s, col, 0.24)
    if belly > 0:
        ch = chest_of(P, s); bx = ch[0] + 14 * s * kw.get('face', 1); by = ch[1] + 16 * s
        for lw, cc in ((9 * s, (0.02, 0.02, 0.03)), (0, (1, 1, 1))):
            c.save(); c.translate(bx, by); c.scale(1, 1.15); c.new_path(); c.arc(0, 0, belly * 26 * s + lw / 2, 0, TAU); c.restore(); c.set_source_rgb(*cc); c.fill()
    eyes = kw.pop('eyes', True) and not blink(t, seed)
    return fig(c, P, eyes=eyes, scale=s, shadow=None, **kw)

def name_tag(c, s, x, y, col, k, size=52):
    font(c, 'Anton', size); w = c.text_extents(s)[4]; x = clamp(x, w / 2 + 20, W - w / 2 - 20); pop(c, s, x, y, size, col, k, lw=9)

def room(c, top, bot, floor, fy, x0=0, x1=W, line_a=0.12):
    g = cairo.LinearGradient(0, 0, 0, fy); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.rectangle(x0, 0, x1 - x0, fy); c.set_source(g); c.fill()
    g = cairo.LinearGradient(0, fy, 0, H); g.add_color_stop_rgb(0, *floor); g.add_color_stop_rgb(1, *[v * 0.6 for v in floor])
    c.rectangle(x0, fy, x1 - x0, H - fy); c.set_source(g); c.fill()
    c.move_to(x0, fy); c.line_to(x1, fy); c.set_source_rgba(1, 1, 1, line_a); c.set_line_width(3); c.stroke()

def topbar(c, parts, day, sub=None, sub_col=(1, 0.8, 0.45), k=1.0, sub_k=1.0):
    top = cairo.LinearGradient(0, 0, 0, 400); top.add_color_stop_rgba(0, 0, 0, 0, 0.7); top.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.rectangle(0, 0, W, 400); c.set_source(top); c.fill()
    title_parts(c, parts, W / 2, 150, 84, k)
    if day is not None: pop(c, f'DAY {day}', W / 2, 270, 76, (1, 1, 1), k, lw=10)
    if sub: pop(c, sub, W / 2, 340, 40, sub_col, k * sub_k, name='Inter', lw=6)

def captions(c, CAPS, i, u, y, cols, size=60):
    """CAPS = [(shot, u0, u1, text, colour_key)]; *word* = highlight; typewriter reveal"""
    for k, a, b, txt, ck in CAPS:
        if k == i and a <= u <= b:
            kk = seg(u, a, a + 0.15) * (1 - seg(u, b - 0.15, b)); n = int(len(txt) * clamp((u - a) / 0.45)) + 1
            yy = y(k) if callable(y) else y
            cap(c, txt, W / 2, yy, kk, cols[ck], size, n=n)

def dips(c, t, cuts, d=0.1):
    for s0 in cuts:
        if abs(t - s0) < d: c.set_source_rgba(0, 0, 0, 1 - abs(t - s0) / d); c.paint()

def message(c, u, lines):
    """lines = [(text, colour, y, t0)] on a dark veil"""
    c.set_source_rgba(0, 0, 0, 0.72 * seg(u, 0, 0.45)); c.paint()
    for s, col, y, t0 in lines: pop(c, s, W / 2, y, 92, col, seg(u, t0, t0 + 0.3))

def crunch(mx, t0, seed=0, g=0.35):
    m = int(0.25 * SR); x = np.arange(m) / SR; mx.put(mx.fx, t0, (bpf(snd.noise(m, seed), 1500, 5000) * np.exp(-x * 14) * g).astype(np.float32))

def story_music(mx, T, t_turn, key='am', calm='piano', bpm_calm=76, bpm_phonk=128):
    """calm music for the story, phonk from the turning point to the end card"""
    music(mx, T, calm, key, bpm_calm, start=0.0, stop=t_turn)
    late = snd.Mixer(T); phonk(late, T, key, bpm_phonk, start=t_turn, stop=T - 3.5); s0 = int(t_turn * SR); mx.mus[s0:] += late.mus[s0:]

def lying(x, y, s):
    """on his back, head to the left"""
    return (x, y), -1.5, [(x - 20 * s, y + 10 * s), (x - 14 * s, y + 12 * s)], [(x + 104 * s, y + 2 * s), (x + 105 * s, y - 2 * s)]

def wall_clock(c, x, y, r, hours):
    c.new_path(); c.arc(x, y, r, 0, TAU); c.set_source_rgb(0.95, 0.95, 0.97); c.fill_preserve(); c.set_source_rgb(0.15, 0.15, 0.2); c.set_line_width(6); c.stroke()
    for q in range(12):
        a = q / 12 * TAU; c.move_to(x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8); c.line_to(x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9); c.set_line_width(4); c.stroke()
    for frac, L, lw in ((hours / 12, 0.5, 8), (hours % 1, 0.75, 5)):
        a = frac * TAU; c.move_to(x, y); c.line_to(x + math.sin(a) * r * L, y - math.cos(a) * r * L); c.set_source_rgb(0.1, 0.1, 0.14); c.set_line_width(lw); c.stroke()
