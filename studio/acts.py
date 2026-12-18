"""Ten Year Club activities: what each person does every step, what piles up, and how it looks after the twist.
Every activity draws inside a panel P (dict) and returns the figure pose."""
import math
import cairocffi as cairo
from kit import *

GREEN = (0.35, 0.78, 0.45)
BLUE = (0.35, 0.6, 0.95)

# ------------------------------------------------------------------ props
def couch(c, x, y, s=1.0):
    c.set_source_rgb(0.24, 0.22, 0.26); rrect(c, x - 110 * s, y - 70 * s, 220 * s, 50 * s, 12 * s); c.fill()
    c.set_source_rgb(0.2, 0.18, 0.22); rrect(c, x - 120 * s, y - 130 * s, 40 * s, 110 * s, 12 * s); c.fill()
    rrect(c, x - 125 * s, y - 25 * s, 250 * s, 25 * s, 6 * s); c.fill()

def chair(c, x, y, s=1.0):
    c.set_source_rgb(0.33, 0.27, 0.22); c.set_line_width(7 * s)
    c.move_to(x - 40 * s, y - 75 * s); c.line_to(x + 30 * s, y - 75 * s); c.stroke()
    c.move_to(x - 40 * s, y - 75 * s); c.line_to(x - 40 * s, y - 175 * s); c.stroke()
    for dx in (-36, 26): c.move_to(x + dx * s, y - 75 * s); c.line_to(x + dx * s, y); c.stroke()

def desk(c, x, y, s=1.0, screen=0.5):
    c.set_source_rgb(0.3, 0.25, 0.2); c.rectangle(x - 10 * s, y - 112 * s, 190 * s, 12 * s); c.fill()
    c.set_line_width(7 * s); c.move_to(x + 5 * s, y - 100 * s); c.line_to(x + 5 * s, y); c.move_to(x + 165 * s, y - 100 * s); c.line_to(x + 165 * s, y); c.stroke()
    c.set_source_rgb(0.5, 0.52, 0.57); c.move_to(x + 40 * s, y - 114 * s); c.line_to(x + 120 * s, y - 114 * s); c.line_to(x + 110 * s, y - 120 * s); c.line_to(x + 50 * s, y - 120 * s); c.fill()
    c.save(); c.translate(x + 110 * s, y - 118 * s); c.rotate(-1.35); rrect(c, 0, -2 * s, 70 * s, 6 * s, 2); c.set_source_rgb(0.5, 0.52, 0.57); c.fill(); c.restore()
    g = cairo.RadialGradient(x + 95 * s, y - 160 * s, 0, x + 95 * s, y - 160 * s, 90 * s)
    g.add_color_stop_rgba(0, *BLUE, 0.35 * screen); g.add_color_stop_rgba(1, *BLUE, 0)
    c.arc(x + 95 * s, y - 160 * s, 90 * s, 0, 2 * math.pi); c.set_source(g); c.fill()

def phone(c, x, y, s=1.0, glow=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, 70 * s)
    g.add_color_stop_rgba(0, *BLUE, 0.4 * glow); g.add_color_stop_rgba(1, *BLUE, 0)
    c.arc(x, y, 70 * s, 0, 2 * math.pi); c.set_source(g); c.fill()
    rrect(c, x - 9 * s, y - 16 * s, 18 * s, 32 * s, 4 * s); c.set_source_rgb(0.12, 0.13, 0.16); c.fill()
    rrect(c, x - 7 * s, y - 13 * s, 14 * s, 26 * s, 2 * s); c.set_source_rgba(0.55, 0.75, 1, 0.9 * glow); c.fill()

BOOK_COLS = [(0.85, 0.35, 0.3), (0.3, 0.55, 0.85), (0.9, 0.7, 0.3), (0.4, 0.7, 0.45), (0.65, 0.45, 0.8)]
def book(c, x, y, w=60, h=14, col=(0.85, 0.35, 0.3), a=1.0):
    rrect(c, x - w / 2, y - h, w, h, 3); c.set_source_rgba(*col, a); c.fill()
    c.rectangle(x - w / 2 + 4, y - h + 3, w - 8, 3); c.set_source_rgba(1, 1, 1, 0.35 * a); c.fill()

def open_book(c, x, y, s=1.0):
    c.set_source_rgb(0.92, 0.9, 0.85)
    c.move_to(x, y); c.curve_to(x - 14 * s, y - 6 * s, x - 26 * s, y - 4 * s, x - 34 * s, y); c.line_to(x - 34 * s, y + 18 * s); c.curve_to(x - 26 * s, y + 14 * s, x - 14 * s, y + 12 * s, x, y + 18 * s); c.close_path(); c.fill()
    c.move_to(x, y); c.curve_to(x + 14 * s, y - 6 * s, x + 26 * s, y - 4 * s, x + 34 * s, y); c.line_to(x + 34 * s, y + 18 * s); c.curve_to(x + 26 * s, y + 14 * s, x + 14 * s, y + 12 * s, x, y + 18 * s); c.close_path(); c.fill()

def dumbbell(c, x, y, s=1.0):
    c.set_source_rgb(0.55, 0.57, 0.62); c.set_line_width(5 * s); c.move_to(x - 18 * s, y); c.line_to(x + 18 * s, y); c.stroke()
    for dx in (-20, 20): rrect(c, x + dx * s - 6 * s, y - 13 * s, 12 * s, 26 * s, 3 * s); c.fill()

def burger(c, x, y, s=1.0):
    c.set_source_rgb(0.85, 0.6, 0.3); c.arc(x, y, 16 * s, math.pi, 0); c.fill()
    c.set_source_rgb(0.45, 0.25, 0.15); c.rectangle(x - 16 * s, y, 32 * s, 6 * s); c.fill()
    c.set_source_rgb(0.85, 0.6, 0.3); rrect(c, x - 16 * s, y + 6 * s, 32 * s, 7 * s, 3 * s); c.fill()

def bowl(c, x, y, s=1.0):
    c.set_source_rgb(0.4, 0.75, 0.4)
    for dx in (-8, 0, 8): c.arc(x + dx * s, y - 4 * s, 8 * s, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.9, 0.9, 0.88); c.arc(x, y - 2 * s, 18 * s, 0, math.pi); c.fill()

def food_box(c, x, y, a=1.0):
    c.set_source_rgba(0.75, 0.25, 0.22, a); c.rectangle(x - 30, y - 26, 60, 26); c.fill()
    c.set_source_rgba(0.95, 0.8, 0.3, a); c.rectangle(x - 30, y - 30, 60, 6); c.fill()

def sticky(c, x, y, txt='LATER', a=1.0, col=(0.95, 0.85, 0.35), rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.rectangle(-32, -26, 64, 52); c.set_source_rgba(*col, a); c.fill()
    text(c, txt, 0, 6, 15, (0.25, 0.2, 0.1), 'Inter', alpha=a, bold=True); c.restore()

def jar(c, x, y, fill, a=1.0):
    c.set_source_rgba(0.7, 0.8, 0.9, 0.18 * a); rrect(c, x - 55, y - 150, 110, 150, 16); c.fill()
    h = 140 * clamp(fill)
    if h > 1:
        c.save(); rrect(c, x - 50, y - 145, 100, 140, 12); c.clip()
        c.rectangle(x - 55, y - 5 - h, 110, h); c.set_source_rgba(*GOLD, 0.9 * a); c.fill()
        for i in range(int(h / 12)):
            for j in range(3): c.arc(x - 30 + j * 30 + (i % 2) * 12, y - 12 - i * 12, 9, 0, 2 * math.pi)
        c.set_source_rgba(*GOLD_D, 0.5 * a); c.fill(); c.restore()
    rrect(c, x - 55, y - 150, 110, 150, 16); c.set_source_rgba(0.75, 0.85, 0.95, 0.5 * a); c.set_line_width(3); c.stroke()
    c.rectangle(x - 40, y - 166, 80, 16); c.set_source_rgba(0.5, 0.45, 0.4, a); c.fill()

def vbar(c, x, y, h, v, col, label, a=1.0):
    """vertical meter standing at floor y"""
    rrect(c, x - 22, y - h, 44, h, 10); c.set_source_rgba(1, 1, 1, 0.08 * a); c.fill()
    vh = (h - 8) * clamp(v)
    if vh > 2: rrect(c, x - 18, y - 4 - vh, 36, vh, 8); c.set_source_rgba(*col, 0.95 * a); c.fill()
    text(c, label, x, y + 26, 16, (0.6, 0.62, 0.66), 'Inter', alpha=a, bold=True, track=2)

def bulb(c, x, y, on, a=1.0):
    if on > 0:
        g = cairo.RadialGradient(x, y, 0, x, y, 90); g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.55 * on * a); g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
        c.arc(x, y, 90, 0, 2 * math.pi); c.set_source(g); c.fill()
    c.arc(x, y, 20, 0, 2 * math.pi); c.set_source_rgba(lerp(0.4, 1, on), lerp(0.4, 0.92, on), lerp(0.42, 0.55, on), a); c.fill()
    c.rectangle(x - 9, y + 17, 18, 12); c.set_source_rgba(0.5, 0.5, 0.55, a); c.fill()

def cloud(c, x, y, s, a=1.0):
    for dx, dy, r in ((-40, 0, 30), (0, -14, 38), (42, 0, 30), (0, 12, 30)):
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    c.set_source_rgba(0.32, 0.33, 0.37, 0.95 * a); c.fill()

def trophy(c, x, y, a=1.0, s=1.0):
    c.set_source_rgba(*GOLD, a)
    c.move_to(x - 26 * s, y - 70 * s); c.line_to(x + 26 * s, y - 70 * s); c.curve_to(x + 26 * s, y - 30 * s, x + 10 * s, y - 26 * s, x, y - 24 * s)
    c.curve_to(x - 10 * s, y - 26 * s, x - 26 * s, y - 30 * s, x - 26 * s, y - 70 * s); c.fill()
    c.rectangle(x - 5 * s, y - 26 * s, 10 * s, 14 * s); c.fill(); rrect(c, x - 20 * s, y - 14 * s, 40 * s, 14 * s, 3); c.fill()

def clock_icon(c, x, y, r, t, a=1.0, fast=1.0):
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(0.85, 0.86, 0.9, a); c.set_line_width(4); c.stroke()
    for ang, ln in ((t * 6 * fast, r * 0.75), (t * 0.5 * fast, r * 0.5)):
        c.move_to(x, y); c.line_to(x + math.sin(ang) * ln, y - math.cos(ang) * ln); c.stroke()

# ------------------------------------------------------------------ poses
SIT = dict(lean=4, ua=(28, 22), la=(100, 96), th=(85, 80), sh=(-2, -4), sit=True)
SIT_PHONE = dict(lean=18, ua=(30, 24), la=(120, 115), th=(85, 80), sh=(-2, -4), sit=True)
LIE = dict(lean=40, ua=(150, 140), la=(-150, -140), th=(85, 85), sh=(-5, -5), sit=True)

def eat_pose(u):
    k = math.sin(u * 2 * math.pi * 2) * 0.5 + 0.5
    return dict(lean=4, ua=(lerp(30, 120, k), 20), la=(lerp(100, 175, k), 96), th=(85, 80), sh=(-2, -4), sit=True)

def curl_pose(u):
    k = math.sin(u * 2 * math.pi * 2) * 0.5 + 0.5
    return dict(lean=0, ua=(10, -10), la=(lerp(20, 165, k), lerp(-20, -165, k)), th=(10, -10), sh=(0, 0))

def type_pose(u):
    k = math.sin(u * 2 * math.pi * 6) * 0.5 + 0.5
    return dict(lean=10, ua=(40, 34), la=(lerp(92, 100, k), lerp(100, 92, k)), th=(85, 80), sh=(-2, -4), sit=True)

# ------------------------------------------------------------------ activities
def payday_coins(c, P, u, fig, target, t, a=1.0):
    """4 coins fall into the hands, then fly to target"""
    for j in range(4):
        if u < 0.5:
            fall = ease(seg(u, j * 0.03, 0.28 + j * 0.03))
            coin_face(c, fig['hip'][0] + (j - 1.5) * 18, lerp(P['y0'] + 40, fig['hip'][1] - 58, fall), 17, ease(seg(u, 0, 0.06)) * a, t * 9 + j)
        else:
            v = ease(seg(u, 0.5 + j * 0.04, 0.8 + j * 0.04)); sx, sy = fig['hip'][0] + (j - 1.5) * 18, fig['hip'][1] - 58
            coin_face(c, lerp(sx, target[0], v), lerp(sy, target[1], v) - math.sin(v * math.pi) * 110, 17, (1 - seg(v, 0.85, 1)) * a, t * 9 + j)

def hold_cycle(u):
    return mix_pose('stand', 'hold', ease(seg(u, 0.05, 0.3)) * (1 - ease(seg(u, 0.55, 0.8))))

class Act:
    """base: knows the panel, the step count and where the twist is"""
    meter = 'SCORE'
    def __init__(self, P, steps, twist_at, good):
        self.P, self.N, self.TW, self.good = P, steps, twist_at, good
    def frac(self, s): return clamp(s / self.N)
    def before(self, c, s, u, tw, t, end): pass          # drawn behind the figure
    def pose(self, s, u, tw, end): return 'stand'
    def after(self, c, s, u, tw, t, end, fig): pass       # drawn in front of the figure
    def sitting(self): return False

class Spend(Act):
    meter = 'NET WORTH'
    ITEMS = ['tv', 'game', 'shoe', 'bag', 'box', 'box']
    def spots(self):
        P = self.P; return [(P['x0'] + 120, P['floor'] - 300), (P['x0'] + 205, P['floor'] - 300), (P['x0'] + 95, P['floor'] - 165),
                            (P['x0'] + 170, P['floor'] - 165), (P['x0'] + 600, P['floor']), (P['x0'] + 690, P['floor'])]
    def before(self, c, s, u, tw, t, end):
        P = self.P
        for sy in (P['floor'] - 300, P['floor'] - 165):
            c.set_source_rgba(*GREY, 1); c.set_line_width(5); c.move_to(P['x0'] + 50, sy); c.line_to(P['x0'] + 245, sy); c.stroke()
        dim = lerp(1, 0.4, tw)
        for i, sp in enumerate(self.spots()):
            ya = 0.5 + i * (self.TW - 1) / 6
            if s >= ya:
                gadget(c, self.ITEMS[i], sp[0], sp[1], ease(seg(s, ya, ya + 0.15)) * dim)
                if s < ya + 0.6: chip(c, 'NEW', sp[0], sp[1] - 145, 16, GOLD, (0.06, 0.06, 0.06), 1 - seg(s, ya + 0.35, ya + 0.6))
        if tw > 0:
            k = clamp((s - self.TW + 1) / max(1, self.N - self.TW + 1))
            debt_bag(c, P['x0'] + 820, lerp(P['y0'] + 60, P['floor'], ease(clamp(tw * 3))), 0.6 + 0.6 * k, 1, math.sin(t * 5) * 0.4)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose(POSES['stand'], 'slump', end)
        if tw > 0: return mix_pose('stand', POSES['slump'] | {'sit': False, 'th': (4, -4), 'sh': (0, 0), 'lean': 16, 'ua': (8, -8), 'la': (4, -4)}, clamp(tw * 1.5))
        if 0 < s: return hold_cycle(u)
        return 'stand'
    def after(self, c, s, u, tw, t, end, fig):
        if 0 < s < self.N and end == 0 and u < 0.95:
            sp = self.spots()
            tgt = (self.P['x0'] + 820, self.P['floor'] - 90) if tw > 0 else (sp[min(int(s), 5)][0], sp[min(int(s), 5)][1] - 60)
            payday_coins(c, self.P, u, fig, tgt, t)
            if tw > 0 and u > 0.55: chip(c, '+22%', self.P['x0'] + 820, self.P['floor'] - 240 - u * 30, 20, RED, WHITE, 1 - seg(u, 0.8, 1))

class Invest(Act):
    meter = 'NET WORTH'
    def value(self, s): g = 1.12; return (g ** s - 1) / (g ** self.N - 1)
    def before(self, c, s, u, tw, t, end):
        P = self.P; n = 84 * self.value(s)
        coin_stacks(c, P['x0'] + 720, P['floor'], n, cols=6, per=14, dx=40, glow=end)
        c.set_source_rgba(*GREY, 1); c.set_line_width(5); c.move_to(P['x0'] + 560, P['floor'] - 330); c.line_to(P['x0'] + 760, P['floor'] - 330); c.stroke()
        if tw > 0: sprout(c, P['x0'] + 660, P['floor'] - 374, 0.55 * clamp((s - self.TW + 1) / (self.N - self.TW + 1)), 1, coins=int(clamp((s - self.TW) / (self.N - self.TW)) * 10), tt=t); pot(c, P['x0'] + 660, P['floor'] - 330)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose('stand', 'cheer', end)
        if 0 < s < self.N: return hold_cycle(u)
        return 'stand'
    def after(self, c, s, u, tw, t, end, fig):
        if 0 < s < self.N and end == 0 and u < 0.95:
            n = 84 * self.value(s); payday_coins(c, self.P, u, fig, (self.P['x0'] + 720, self.P['floor'] - 40 - min(14, n / 6) * 10), t)
            if tw > 0 and u > 0.55: chip(c, '+12%', self.P['x0'] + 720, self.P['floor'] - 250 - min(14, n / 6) * 10 - u * 30, 20, GOLD, (0.06, 0.06, 0.06), 1 - seg(u, 0.8, 1))

class Save(Invest):
    def value(self, s): return clamp(s / self.N) * 0.7
    def before(self, c, s, u, tw, t, end): jar(c, self.P['x0'] + 720, self.P['floor'], self.value(s))
    def after(self, c, s, u, tw, t, end, fig):
        if 0 < s < self.N and end == 0 and u < 0.95: payday_coins(c, self.P, u, fig, (self.P['x0'] + 720, self.P['floor'] - 160), t)

class Scroll(Act):
    meter = 'SKILLS'
    def sitting(self): return True
    def before(self, c, s, u, tw, t, end):
        P = self.P; couch(c, P['fx'] + 10, P['floor'])
        clock_icon(c, P['x0'] + 700, P['y0'] + 170, 42, t, 1, fast=4)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose(SIT_PHONE, LIE, end * 0.6)
        return mix_pose(SIT_PHONE, SIT_PHONE | {'lean': 30}, clamp(tw))
    def after(self, c, s, u, tw, t, end, fig):
        hx, hy = fig['hand']; phone(c, hx + 6, hy - 6, 1.0, 0.8 + 0.2 * math.sin(t * 7))
        if tw > 0:
            cloud(c, fig['head'][0] + 10, fig['head'][1] - 80, 0.8 + 0.3 * tw, clamp(tw * 2))
            text(c, 'z', fig['head'][0] + 70, fig['head'][1] - 120 - (t * 30 % 40), 30, WHITE, 'Inter', alpha=0.6 * clamp(tw * 2), bold=True)

class Read(Act):
    meter = 'BOOKS READ'
    def sitting(self): return True
    def before(self, c, s, u, tw, t, end):
        P = self.P; chair(c, P['fx'] - 10, P['floor'])
        n = int(1 + 23 * (s / self.N) ** 1.3) if s > 0 else 0
        for i in range(n):
            col = BOOK_COLS[i % len(BOOK_COLS)]; xo = (i // 12) * 90
            book(c, P['x0'] + 650 + xo + (i % 3) * 4 - 4, P['floor'] - (i % 12) * 15, 70, 14, col)
        bulb(c, P['fx'] + 20, P['y0'] + 110, clamp(tw * 1.2) if tw > 0 else 0.0)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose(SIT, 'cheer', end)
        return SIT
    def after(self, c, s, u, tw, t, end, fig):
        if end < 0.5: hx, hy = fig['hand']; open_book(c, hx + 8, hy - 14, 1.0)

class Train(Act):
    meter = 'STRENGTH'
    def before(self, c, s, u, tw, t, end):
        P = self.P; v = (s / self.N) ** 1.2
        vbar(c, P['x0'] + 760, P['floor'], 360, v, GOLD if self.good else GREEN, 'POWER')
        if tw > 0: trophy(c, P['x0'] + 640, P['floor'], ease(clamp(tw * 2)), 1.2)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose('stand', 'cheer', end)
        return curl_pose(s)
    def after(self, c, s, u, tw, t, end, fig):
        if end < 0.5:
            hx, hy = fig['hand']; dumbbell(c, hx, hy, 1.0)
            P = self.P; dumbbell(c, P['x0'] + 470, P['floor'] - 14, 1.2)

class Junk(Act):
    meter = 'ENERGY'
    def sitting(self): return True
    def before(self, c, s, u, tw, t, end):
        P = self.P; couch(c, P['fx'] + 10, P['floor'])
        n = int(12 * s / self.N)
        for i in range(n): food_box(c, P['x0'] + 600 + (i % 3) * 70 + (i // 3 % 2) * 20, P['floor'] - (i // 3) * 34)
        vbar(c, P['x0'] + 860, P['floor'], 300, 1 - 0.85 * clamp(tw * 1.1 + 0.15 * s / self.N), RED, 'ENERGY')
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose(SIT, LIE, end * 0.6)
        return eat_pose(s)
    def after(self, c, s, u, tw, t, end, fig):
        if end < 0.5: hx, hy = fig['hand']; burger(c, hx + 4, hy - 8, 1.0)
        if tw > 0:   # belly
            hip = fig['hip']; c.arc(hip[0] + 16, hip[1] - 42, 8 + 16 * tw, 0, 2 * math.pi); c.set_source_rgba(*WHITE, 1); c.fill()

class Healthy(Act):
    meter = 'ENERGY'
    def before(self, c, s, u, tw, t, end):
        P = self.P; vbar(c, P['x0'] + 860, P['floor'], 300, 0.3 + 0.7 * (s / self.N), GREEN, 'ENERGY')
        for i in range(int(10 * s / self.N)): bowl(c, P['x0'] + 600 + (i % 4) * 46, P['floor'] - (i // 4) * 26)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose('stand', 'cheer', end)
        return walk_pose(s * 2)
    def after(self, c, s, u, tw, t, end, fig):
        if tw > 0:
            hx, hy = fig['head']; c.save(); sc = 1 + 0.15 * math.sin(t * 8); c.translate(hx + 70, hy - 40); c.scale(sc, sc)
            c.move_to(0, 10); c.curve_to(-22, -6, -12, -24, 0, -12); c.curve_to(12, -24, 22, -6, 0, 10); c.set_source_rgba(*RED, clamp(tw * 2)); c.fill(); c.restore()

class Procrastinate(Act):
    meter = 'GOALS DONE'
    def sitting(self): return True
    def before(self, c, s, u, tw, t, end):
        P = self.P; couch(c, P['fx'] + 10, P['floor'])
        n = int(1 + 14 * s / self.N) if s > 0 else 0
        for i in range(n):
            x = P['x0'] + 560 + (i % 5) * 72; y = P['y0'] + 110 + (i // 5) * 66
            col = (0.95, 0.85, 0.35) if tw == 0 else (lerp(0.95, 0.9, tw), lerp(0.85, 0.35, tw), lerp(0.35, 0.3, tw))
            sticky(c, x, y + (ease(clamp(tw * 2 - i * 0.05)) * (P['floor'] - y - 30) if end > 0 else 0), 'LATER', 1, col, math.sin(i * 1.7) * 0.15)
    def pose(self, s, u, tw, end): return mix_pose(LIE, SIT, 0.3 * tw)

class Practice(Act):
    meter = 'SKILL LEVEL'
    def sitting(self): return True
    def before(self, c, s, u, tw, t, end):
        P = self.P; desk(c, P['fx'] + 40, P['floor'], 1.0, 0.8); chair(c, P['fx'] - 10, P['floor'])
        lv = 1 + int(9 * (s / self.N) ** 1.4)
        c.arc(P['x0'] + 800, P['y0'] + 170, 62, 0, 2 * math.pi); c.set_source_rgba(*(GOLD if tw > 0 else GREY), 1); c.fill()
        text(c, f'LV {lv}', P['x0'] + 800, P['y0'] + 186, 40, (0.08, 0.08, 0.08) if tw > 0 else WHITE, 'Anton')
        if tw > 0: trophy(c, P['x0'] + 800, P['floor'], ease(clamp(tw * 2)), 1.2)
    def pose(self, s, u, tw, end):
        if end > 0: return mix_pose(type_pose(s), 'cheer', end)
        return type_pose(s)

ACTS = {'spend': Spend, 'invest': Invest, 'save': Save, 'scroll': Scroll, 'read': Read, 'train': Train,
        'junk': Junk, 'healthy': Healthy, 'procrastinate': Procrastinate, 'practice': Practice}
