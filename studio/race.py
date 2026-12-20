"""'race' template: two cars on one road, chase camera from behind, a stick-figure driver in each.
#1 (loser) leads early and stops at fun shops; after the twist it drags a heavy ball and falls back,
#2 (winner) keeps loading cargo, gets boosts and overtakes. Counters ride above the cars."""
import math, random, re
import cairocffi as cairo
from kit import W, H, FPS, WHITE, GOLD, RED, clamp, ease, back, lerp, seg, font, rrect

OUT = (0.08, 0.08, 0.1)
GREEN = (0.45, 0.95, 0.55); YEL = (1, 0.82, 0.2); COINC = (1, 0.78, 0.2)
HOR, F, CH = 560, 1400, 4.0
LX = (-1.85, 1.85)          # lane of #1, #2
ZC = 8.0
MPS = 15.0
CARGO = ('coins', 'books', 'weights', 'hearts', 'stars', 'bricks', 'apples', 'clocks')

def eout(u): u = clamp(u); return 1 - (1 - u) ** 3

def P(X, Z, Y=0.0):
    Z = max(Z, 0.5); k = F / Z
    return W / 2 + X * k, HOR + (CH - Y) * k, k

def fs(c, col, lw=6, a=1.0):
    c.set_source_rgba(*col, a); c.fill_preserve(); c.set_source_rgba(*OUT, a); c.set_line_width(lw); c.stroke()

def otext(c, s, x, y, size, col=WHITE, lw=12, a=1.0, name='Anton'):
    if a <= 0 or not s: return
    font(c, name, size); w = c.text_extents(s)[4]; c.new_path(); c.move_to(x - w / 2, y); c.text_path(s)
    c.set_source_rgba(0, 0, 0, a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgba(*col, a); c.fill()

def has_num(s): return bool(re.search(r'\d', s or ''))

class Race:
    def __init__(self, show):
        self.sh = show; ep = show.ep; S = show.S
        self.A, self.B = show.A, show.B
        for side, dflt in ((self.A, 'coins'), (self.B, 'coins')):
            if side.get('cargo') not in CARGO: side['cargo'] = dflt
        self.stops = [str(s).upper()[:9] for s in (self.A.get('stops') or ['PHONE', 'SHOES', 'TV', 'SNACKS']) if str(s).strip()][:4] or ['SHOP']
        self.drag = str(self.A.get('drag') or 'DEBT').upper()[:8]
        self.boost = str(self.B.get('boost') or '+1').upper()[:7]
        rr = random.Random(len(ep.get('title', '')) * 7 + 3)
        self.trees = [(s * rr.uniform(6.5, 9), i * 9.0 + rr.uniform(-2, 2), rr.uniform(0.9, 1.3)) for i in range(60) for s in (-1, 1)]
        self.bldg = [(rr.uniform(-1, 1) * 520 + W / 2, rr.uniform(60, 190), rr.uniform(40, 90)) for _ in range(26)]
        self.shops = [(30 + i * 34.0, self.stops[i % len(self.stops)]) for i in range(60)]
        # world scroll (metres), slows at the reveal
        self.sc = [0.0]
        for f in range(show.NF + 2):
            t = f / FPS; self.sc.append(self.sc[-1] + MPS * self.speed(t) / FPS)
        self.events = []
        for z0, name in self.shops:
            for f in range(show.NF):
                t = f / FPS
                if S[1] - 0.2 < t < S[3] - 0.2 and z0 - self.scroll(t) <= self.car_z(0, t):
                    self.events.append((t, name)); break
        self.steps = []
        for k in range(show.N):
            ts = next((f / FPS for f in range(show.NF) if show.step_at(f / FPS) >= k + 0.12), None)
            if ts is not None: self.steps.append(ts)

    def speed(self, t):
        S = self.sh.S
        return 1.0 - 0.85 * eout(seg(t, S[5], S[5] + 1.4))

    def scroll(self, t): return self.sc[min(len(self.sc) - 1, int(t * FPS))]

    def car_z(self, i, t):
        S = self.sh.S
        if i == 0: return ZC + 3.0 * eout(seg(t, S[1], S[1] + 1.4)) - 3.4 * ease(seg(t, S[3] + 0.3, S[5]))
        return ZC - 1.2 * ease(seg(t, S[1], S[1] + 1.4)) + 7.0 * ease(seg(t, S[3] + 0.3, S[5]))

    # ---------------------------------------------------------- world
    def sky(self, c):
        g = cairo.LinearGradient(0, 0, 0, HOR); g.add_color_stop_rgb(0, 0.30, 0.55, 0.92); g.add_color_stop_rgb(1, 0.85, 0.92, 1); c.set_source(g); c.rectangle(0, 0, W, HOR + 2); c.fill()
        for x, h, w in self.bldg:
            c.set_source_rgb(0.62, 0.7, 0.82); c.rectangle(x - w / 2, HOR - h, w, h + 2); c.fill()
        c.set_source_rgb(0.36, 0.6, 0.32); c.rectangle(0, HOR, W, H - HOR); c.fill()

    def road(self, c, t):
        sc = self.scroll(t); zf, zn = 400, 1.2
        def quad(x0, x1, z0, z1, col):
            a = P(x0, z1); b = P(x1, z1); d = P(x1, z0); e = P(x0, z0)
            c.move_to(a[0], a[1]); c.line_to(b[0], b[1]); c.line_to(d[0], d[1]); c.line_to(e[0], e[1]); c.close_path(); c.set_source_rgb(*col); c.fill()
        quad(-5.0, 5.0, zn, zf, (0.62, 0.62, 0.6)); quad(-4.0, 4.0, zn, zf, (0.22, 0.23, 0.27))
        for x in (-3.75, 3.75): quad(x - 0.12, x + 0.12, zn, zf, (0.95, 0.8, 0.25))
        z = 6 - (sc % 6)
        while z < 300:
            if z > 1.3: quad(-0.1, 0.1, z, z + 3, (1, 1, 1))
            z += 6

    def tree(self, c, X, Z, s):
        x, y, k = P(X, Z); r = 1.3 * s * k
        c.set_source_rgba(0, 0, 0, 0.22); c.save(); c.translate(x, y); c.scale(1, 0.3); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(0.45, 0.3, 0.18); c.rectangle(x - 0.15 * k, y - 1.6 * k, 0.3 * k, 1.6 * k); c.fill()
        c.new_path(); c.arc(x, y - 2.6 * s * k, r, 0, 2 * math.pi); fs(c, (0.2, 0.5, 0.26), max(2, 0.05 * k))
        c.new_path(); c.arc(x - r * 0.3, y - 2.6 * s * k - r * 0.3, r * 0.35, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.13); c.fill()

    def shop(self, c, Z, name):
        X0, X1, hgt = -11.0, -5.6, 3.2
        xa, ya, ka = P(X0, Z); xb, yb, kb = P(X1, Z); lw = max(2, 0.04 * ka)
        c.new_path(); c.rectangle(xa, ya - hgt * ka, xb - xa, hgt * ka); fs(c, (0.96, 0.92, 0.84), lw)
        x2, y2, k2 = P(X1, Z + 6)
        c.new_path(); c.move_to(xb, yb); c.line_to(x2, y2); c.line_to(x2, y2 - hgt * k2); c.line_to(xb, yb - hgt * kb); c.close_path(); fs(c, (0.8, 0.76, 0.68), lw)
        n = 6; aw = (xb - xa) / n
        for i in range(n):
            c.set_source_rgb(*((0.92, 0.25, 0.22) if i % 2 == 0 else WHITE)); c.rectangle(xa + i * aw, ya - hgt * ka, aw, 0.45 * ka); c.fill()
        c.new_path(); c.rectangle(xa + (xb - xa) * 0.3, ya - 1.9 * ka, (xb - xa) * 0.4, 1.9 * ka); c.set_source_rgb(0.35, 0.55, 0.75); c.fill()
        size = min(0.75 * ka, (xb - xa) * 0.9 / max(1, len(name) * 0.42))
        if size > 8:
            font(c, 'Anton', size); w = c.text_extents(name)[4]; c.move_to((xa + xb) / 2 - w / 2, ya - 2.2 * ka); c.set_source_rgb(0.15, 0.15, 0.2); c.show_text(name)

    # ---------------------------------------------------------- car + driver
    def driver(self, c, x, y, k, happy, t, ph):
        lw = max(4, 0.09 * k); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        sh = y - 1.25 * k; hd = y - 1.62 * k; hr = 0.24 * k
        def limb(pts):
            c.new_path(); c.move_to(*pts[0])
            for p in pts[1:]: c.line_to(*p)
            c.set_source_rgb(*OUT); c.set_line_width(lw * 1.9); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(lw); c.stroke()
        limb([(x, y - 0.75 * k), (x, sh)])
        if happy:
            for s in (-1, 1):
                wv = math.sin(t * 9 + ph + s) * 0.12
                limb([(x, sh + 0.05 * k), (x + s * 0.35 * k, sh - 0.25 * k), (x + s * (0.5 + wv) * k, sh - 0.62 * k)])
        else:
            for s in (-1, 1): limb([(x, sh + 0.05 * k), (x + s * 0.32 * k, sh + 0.2 * k), (x + s * 0.2 * k, y - 0.85 * k)])
        c.new_path(); c.arc(x, hd + (0 if happy else 0.08 * k), hr, 0, 2 * math.pi); fs(c, WHITE, lw * 0.9)

    def item(self, c, kind, cx, cy, r, lw):
        c.new_path()
        if kind == 'coins':
            c.save(); c.translate(cx, cy); c.scale(1, 0.75); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); fs(c, COINC, lw)
        elif kind == 'books':
            rrect(c, cx - r, cy - r * 0.45, 2 * r, r * 0.9, r * 0.15); fs(c, random.Random(int(cx * 7 + cy)).choice([(0.3, 0.55, 0.95), (0.95, 0.45, 0.3), (0.4, 0.8, 0.45), (0.95, 0.8, 0.3)]), lw)
        elif kind == 'weights':
            c.arc(cx, cy, r * 0.85, 0, 2 * math.pi); fs(c, (0.25, 0.25, 0.3), lw); c.new_path(); c.arc(cx, cy, r * 0.3, 0, 2 * math.pi); c.set_source_rgb(0.7, 0.7, 0.75); c.fill()
        elif kind == 'hearts':
            c.move_to(cx, cy + r * 0.8); c.curve_to(cx - r * 1.4, cy - r * 0.2, cx - r * 0.6, cy - r * 1.2, cx, cy - r * 0.4); c.curve_to(cx + r * 0.6, cy - r * 1.2, cx + r * 1.4, cy - r * 0.2, cx, cy + r * 0.8); fs(c, (0.95, 0.3, 0.4), lw)
        elif kind == 'stars':
            for j in range(10):
                a = -math.pi / 2 + j * math.pi / 5; rr_ = r if j % 2 == 0 else r * 0.45
                (c.move_to if j == 0 else c.line_to)(cx + rr_ * math.cos(a), cy + rr_ * math.sin(a))
            c.close_path(); fs(c, YEL, lw)
        elif kind == 'bricks':
            rrect(c, cx - r, cy - r * 0.5, 2 * r, r, r * 0.1); fs(c, (0.78, 0.38, 0.25), lw)
        elif kind == 'apples':
            c.arc(cx, cy, r * 0.85, 0, 2 * math.pi); fs(c, (0.9, 0.2, 0.2), lw); c.new_path(); c.move_to(cx, cy - r * 0.8); c.line_to(cx + r * 0.2, cy - r * 1.2); c.set_source_rgb(0.3, 0.6, 0.2); c.set_line_width(lw); c.stroke()
        elif kind == 'clocks':
            c.arc(cx, cy, r * 0.85, 0, 2 * math.pi); fs(c, WHITE, lw); c.move_to(cx, cy); c.line_to(cx, cy - r * 0.6); c.move_to(cx, cy); c.line_to(cx + r * 0.4, cy); c.set_source_rgb(*OUT); c.set_line_width(lw); c.stroke()
        else:
            rrect(c, cx - r, cy - r * 0.7, 2 * r, r * 1.4, r * 0.15); fs(c, (0.85, 0.55, 0.25), lw)

    def car(self, c, i, t, n_cargo, boxes, happy, debt):
        side = self.A if i == 0 else self.B
        Z = self.car_z(i, t); X = LX[i] + 0.06 * math.sin(t * 1.7 + 2 * i)
        x, y, k = P(X, Z); col = side['col']; dk = tuple(v * 0.72 for v in col); lw = max(3, 0.06 * k)
        bounce = abs(math.sin(t * 11 + 1.3 * i)) * 0.03 * k * self.speed(t); y -= bounce
        bx = by = r = 0
        if debt > 0:
            bx, by, bk = P(X, Z - 1.4); r = (0.22 + 0.28 * debt) * bk
            c.set_source_rgba(0, 0, 0, 0.3); c.save(); c.translate(bx, by); c.scale(1, 0.25); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(0.55, 0.55, 0.6); c.set_line_width(max(3, 0.05 * bk)); c.set_dash([10, 6]); c.move_to(x, y - 0.35 * k); c.line_to(bx, by - r); c.stroke(); c.set_dash([])
        hw = 1.0 * k
        c.set_source_rgba(0, 0, 0, 0.3); c.save(); c.translate(x, y + bounce); c.scale(1, 0.18); c.arc(0, 0, hw * 1.15, 0, 2 * math.pi); c.restore(); c.fill()
        c.new_path(); c.move_to(x - 0.8 * k, y - 0.95 * k); c.line_to(x - 0.7 * k, y - 1.55 * k); c.line_to(x + 0.7 * k, y - 1.55 * k); c.line_to(x + 0.8 * k, y - 0.95 * k)
        c.set_source_rgba(0.75, 0.9, 1, 0.5); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(lw); c.stroke()
        self.driver(c, x, y - 0.05 * k, k, happy, t, 1.5 * i)
        for s in (-1, 1):
            c.new_path(); rrect(c, x + s * hw - (0.28 * k if s > 0 else 0.02 * k), y - 0.55 * k, 0.3 * k, 0.6 * k, 0.08 * k); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
        c.new_path(); rrect(c, x - hw, y - 0.95 * k, 2 * hw, 0.85 * k, 0.18 * k); fs(c, col, lw)
        c.new_path(); rrect(c, x - hw * 0.92, y - 0.95 * k, 2 * hw * 0.92, 0.16 * k, 0.06 * k); c.set_source_rgb(*dk); c.fill()
        for s in (-1, 1):
            c.new_path(); rrect(c, x + s * 0.78 * k - 0.15 * k, y - 0.7 * k, 0.3 * k, 0.16 * k, 0.05 * k); fs(c, (1, 0.25, 0.2), lw * 0.6)
        c.new_path(); rrect(c, x - 0.42 * k, y - 0.56 * k, 0.84 * k, 0.24 * k, 0.04 * k); fs(c, (0.95, 0.95, 0.9), lw * 0.6)
        lab = side['label'].upper(); font(c, 'Anton', 0.17 * k); w = c.text_extents(lab)[4]
        if w > 0.78 * k: font(c, 'Anton', 0.17 * k * 0.78 * k / w); w = c.text_extents(lab)[4]
        c.move_to(x - w / 2, y - 0.37 * k); c.set_source_rgb(0.15, 0.15, 0.2); c.show_text(lab)
        c.new_path(); rrect(c, x - hw * 1.02, y - 0.22 * k, 2 * hw * 1.02, 0.16 * k, 0.06 * k); fs(c, (0.25, 0.25, 0.3), lw * 0.6)
        n = int(n_cargo); cr = 0.11 * k; j = 0
        for ri, m in enumerate([8, 7, 6, 5, 4, 3]):
            for q in range(m):
                if j >= n: break
                self.item(c, side['cargo'], x + (q - (m - 1) / 2) * cr * 2.05, y - 0.98 * k - ri * cr * 1.5, cr, max(2, lw * 0.5)); j += 1
        for q, it in enumerate(boxes[:3]):
            ix = x + (q - 1) * 0.58 * k; iy = y - 1.0 * k
            c.new_path(); rrect(c, ix - 0.27 * k, iy - 0.3 * k, 0.54 * k, 0.3 * k, 0.04 * k); fs(c, (0.85, 0.55, 0.25), lw * 0.6)
            s_ = it[:6]; font(c, 'Anton', 0.13 * k); w = c.text_extents(s_)[4]
            if w > 0.5 * k: font(c, 'Anton', 0.13 * k * 0.5 * k / w); w = c.text_extents(s_)[4]
            c.move_to(ix - w / 2, iy - 0.1 * k); c.set_source_rgb(0.25, 0.15, 0.08); c.show_text(s_)
        if debt > 0:
            c.new_path(); c.arc(bx, by - r, r, 0, 2 * math.pi); fs(c, (0.55, 0.08, 0.1), max(3, 0.06 * k))
            c.new_path(); c.arc(bx - r * 0.35, by - r * 1.35, r * 0.25, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
            fsz = min(r * 0.6, 1.6 * r / max(1, len(self.drag) * 0.45))
            font(c, 'Anton', fsz); w = c.text_extents(self.drag)[4]; c.move_to(bx - w / 2, by - r + fsz * 0.36); c.set_source_rgb(1, 1, 1); c.show_text(self.drag)
        return x, y - 2.0 * k

    # ---------------------------------------------------------- counters
    def value(self, i, t):
        sh = self.sh; S = sh.S; side = self.A if i == 0 else self.B; res = side.get('result', '')
        if not has_num(res): return '? ? ?' if t < S[5] else res
        s = sh.step_at(t) / max(1, sh.N)
        if i == 0: k = 0.18 * clamp(s / max(0.01, sh.TW / sh.N)) + 0.82 * clamp((s - sh.TW / sh.N) / max(0.01, 1 - sh.TW / sh.N)) ** 1.4
        else: k = (1.25 ** (s * 10) - 1) / (1.25 ** 10 - 1)
        if t >= S[5]: k = 1
        return sh.rolled_s(res, k)

    # ---------------------------------------------------------- frame
    def frame(self, c, t):
        sh = self.sh; S = sh.S; A, B = self.A, self.B
        TWt = S[3]
        shake = 14 * (1 - seg(t, TWt, TWt + 0.4)) if t > TWt else 0
        rq = random.Random(int(t * 60)); c.save(); c.translate(rq.uniform(-shake, shake), rq.uniform(-shake, shake))
        self.sky(c); self.road(c, t)
        sc = self.scroll(t); objs = []
        for X, z0, s in self.trees:
            Z = (z0 - sc) % 540.0
            if 1.5 < Z < 160: objs.append((Z, 'tree', (X, Z, s)))
        for z0, name in self.shops:
            Z = z0 - sc
            if 5.5 < Z < 200: objs.append((Z, 'shop', (Z, name)))
        for i in (0, 1): objs.append((self.car_z(i, t), 'car', i))
        boxes = [n for (te, n) in self.events if te + 0.6 < t] if t < S[4] else []
        stepped = sum(1 for ts in self.steps if ts + 0.5 < t)
        b_cargo = 3 + 30 * (1.25 ** (10 * stepped / max(1, sh.N)) - 1) / (1.25 ** 10 - 1)
        a_cargo = max(0, 4 - sum(1 for te, _ in self.events if te + 0.4 < t)) if A['cargo'] == 'coins' else (3 if t < S[3] else 1)
        debt = ease(seg(t, S[3], S[5] + 1))
        tops = {}
        for Z, kind, a in sorted(objs, key=lambda o: -o[0]):
            if kind == 'tree': self.tree(c, *a)
            elif kind == 'shop': self.shop(c, *a)
            else:
                happy = (a == 0 and t < S[3]) or (a == 1 and t > S[3] + 0.5)
                tops[a] = self.car(c, a, t, a_cargo if a == 0 else b_cargo, boxes if a == 0 else [], happy, debt if a == 0 else 0)
        # every step: cargo drops into #2's car
        for ts in self.steps:
            x, y = tops[1]
            for j in range(3):
                q = seg(t, ts + j * 0.06, ts + 0.45 + j * 0.06)
                if 0 < q < 1: self.item(c, B['cargo'], x + (j - 1) * 30, lerp(-40, y + 160, q * q), 18, 3)
        # #1 grabs fun stuff at the shops
        for te, name in self.events:
            q = seg(t, te, te + 0.6)
            x, y = tops[0]
            if 0 < q < 1:
                bx = lerp(60, x, q); by = y + 150 - 220 * math.sin(q * math.pi)
                c.new_path(); rrect(c, bx - 26, by - 18, 52, 36, 5); fs(c, (0.85, 0.55, 0.25), 3)
                if A['cargo'] == 'coins':
                    for j in range(5):
                        c.new_path(); c.arc(lerp(x, 60, q) + j * 7, y + 120 - 180 * math.sin(q * math.pi) + j * 9, 12, 0, 2 * math.pi); fs(c, COINC, 3)
            q2 = seg(t, te + 0.1, te + 1.0)
            if 0 < q2 < 1: otext(c, '+' + name, x - 30, y - 80 - 60 * q2, 54, YEL, 9, 1 - q2)
        if S[3] + 0.4 < t < S[5] + 1:
            x, y = tops[1]
            for j in range(3):
                ph = (t * 1.3 + j * 0.33) % 1
                otext(c, self.boost, x + (j - 1) * 60, y + 40 - 150 * ph, 40, GREEN, 7, (1 - ph) * 0.9)
        a = seg(t, S[1] - 0.3, S[1]) * (1 - seg(t, S[5], S[5] + 0.3))
        for i in (0, 1):
            v = self.value(i, t); bad = v.strip().startswith('-') or i == 0 and t > S[3]
            otext(c, v, tops[i][0], tops[i][1] - 10, 62, (1, 0.45, 0.4) if bad else (0.6, 1, 0.65), 11, a)
        c.restore()
        # top band so the header reads on the sky
        g = cairo.LinearGradient(0, 0, 0, 380); g.add_color_stop_rgba(0, 0, 0, 0, 0.7); g.add_color_stop_rgba(0.75, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.rectangle(0, 0, W, 380); c.fill()
        g = cairo.LinearGradient(0, 1640, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
        c.set_source(g); c.rectangle(0, 1640, W, H - 1640); c.fill()
        # twist card
        if TWt - 0.1 < t < S[4] + 0.2:
            a = seg(t, TWt - 0.1, TWt + 0.1) * (1 - seg(t, S[4] - 0.3, S[4] + 0.2))
            c.set_source_rgba(0, 0, 0, 0.4 * a); c.paint()
            s_ = 1 + 0.5 * (1 - eout(seg(t, TWt, TWt + 0.25)))
            c.save(); c.translate(W / 2, 920); c.scale(s_, s_)
            otext(c, f"{sh.ep.get('unit', 'MONTH').upper()} {sh.TW}", 0, 0, 170, YEL, 18, a); c.restore()
            otext(c, 'SOMETHING FLIPS', W / 2, 1030, 70, WHITE, 10, a * seg(t, TWt + 0.3, TWt + 0.5))
        # reveal cards
        if t > S[5]:
            for i, xx in ((0, 290), (1, 790)):
                side = A if i == 0 else B
                p = back(seg(t, S[5] + 0.1 + 0.3 * i, S[5] + 0.5 + 0.3 * i))
                if p <= 0: continue
                c.save(); c.translate(xx, 500); c.scale(p, p)
                c.new_path(); rrect(c, -220, -110, 440, 220, 24); c.set_source_rgba(0, 0, 0, 0.82); c.fill_preserve(); c.set_source_rgb(*side['col']); c.set_line_width(8); c.stroke()
                res = side.get('result', ''); font(c, 'Anton', 92); w = c.text_extents(res)[4]; sz = min(92, 92 * 400 / max(1, w))
                otext(c, res, 0, 22, sz, GOLD if side['good'] else RED, 10)
                otext(c, side['label'].upper(), 0, 82, 40, WHITE, 8); c.restore()
            if sh.ep.get('note'):
                font(c, 'Inter', 22, True); s_ = sh.ep['note'][:90]; w = c.text_extents(s_)[4]
                c.new_path(); rrect(c, W / 2 - w / 2 - 14, 1676, w + 28, 36, 10); c.set_source_rgba(0, 0, 0, 0.55 * seg(t, S[5], S[5] + 1)); c.fill()
                c.move_to(W / 2 - w / 2, 1701); c.set_source_rgba(0.85, 0.86, 0.9, seg(t, S[5], S[5] + 1)); c.show_text(s_)
        # unit counter + progress pips
        ya = ease(seg(t, S[1] - 0.3, S[1])); s = sh.step_at(t); n = sh.N; yi = min(n, int(s + 1e-6))
        if ya > 0:
            unit = sh.ep.get('unit', 'MONTH').upper()
            otext(c, f'{unit} {max(1, yi)}', W / 2, 330, 46, WHITE, 8, ya)
            pw = min(48, 640 / n)
            for j in range(n):
                c.new_path(); rrect(c, W / 2 - n * pw / 2 + j * pw + 4, 348, pw - 8, 12, 5)
                c.set_source_rgba(*(YEL if j < yi else (0.35, 0.35, 0.4)), ya); c.fill()
