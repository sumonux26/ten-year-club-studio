"""Ten Year Club video engine. ep (from writer.py) -> two vertical Shorts: with narration + captions, and without voice (big banners).
Templates: 'split' (two lives, top and bottom, over the years; twist; reveal) and 'stairs' (labelled figures race up a staircase)."""
import json, math, os, re, subprocess, sys, wave
import numpy as np, soundfile as sf
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import acts
import race as racemod
import valley as valleymod
import props as propmod

SR = 44100; LEAD, GAP, TAIL = 0.3, 0.22, 1.4
COLS = {'gold': GOLD, 'red': RED, 'orange': (0.98, 0.55, 0.3), 'grey': (0.6, 0.61, 0.66), 'blue': (0.4, 0.65, 0.98),
        'green': (0.4, 0.8, 0.5), 'white': WHITE}

def col(name, default=WHITE): return COLS.get(str(name).lower(), default)
def eout_(u): u = clamp(u); return 1 - (1 - u) ** 3

def lines_of(ep): return [l for l in ep['lines']]

def timeline(ep, vo_dir):
    durs = []
    for i in range(len(ep['lines'])):
        p = os.path.join(vo_dir, f'{i:02d}.wav')
        if os.path.exists(p): info = sf.info(p); durs.append(info.frames / info.samplerate)
        else: durs.append(max(1.4, len(ep['lines'][i].split()) / 2.7))
    S = []; t = LEAD
    for i, d in enumerate(durs):
        if i == 3: t += 0.35
        S.append(t); t += d + GAP
    return S, durs, t - GAP + TAIL

def money_parts(s):
    m = re.search(r'([-+]?)\s*([$€£৳]?)\s*([\d,]+(?:\.\d+)?)([KkMm%]?)', s or '')
    if not m: return None
    return m.group(1), m.group(2), float(m.group(3).replace(',', '')), m.group(4), m.start(), m.end()

def rolled(s, k):
    """'-$35,525' shown while counting up (k 0..1)"""
    p = money_parts(s)
    if not p or k >= 1: return s
    sign, cur, val, suf, a, b = p; v = val * k
    num = f'{v:,.0f}' if val >= 100 or float(val).is_integer() else f'{v:.1f}'
    return s[:a] + sign + cur + num + suf + s[b:]

class Show:
    def __init__(self, ep, vo_dir, voice=True):
        self.ep, self.voice = ep, voice
        self.S, self.D, self.T = timeline(ep, vo_dir)
        self.NF = int(self.T * FPS)
        self.tpl = ep.get('template', 'split')
        if self.tpl in ('split', 'race', 'valley') or self.tpl in propmod.PROPS: self._split_init()
        else: self._stairs_init()
        if self.tpl == 'race': self.race = racemod.Race(self)
        if self.tpl == 'valley': valleymod.setup(self)
        if self.tpl in propmod.PROPS: propmod.setup(self)
        self.look = dict(ep.get('look') or {})

    def rolled_s(self, s, k): return rolled(s, k)

    # ================================================================ shared UI
    def header(self, c, t):
        ep = self.ep; lk = getattr(self, 'look', {}) or {}; style = lk.get('header', 'classic')
        acc = tuple(lk.get('accent') or GOLD)
        a1 = ease(seg(t, 0.05, 0.4)); a2 = ease(seg(t, 0.45, 0.85))
        title = ep['title'].upper(); q = ep.get('question', '').upper().split()
        if style == 'left':
            if ep.get('chip'): text(c, ep['chip'].upper(), 70, 70, 22, acc, 'Inter', anchor='l', alpha=ease(seg(t, 0, 0.3)), bold=True, track=5)
            c.rectangle(70, 88, 90 * a1, 5); c.set_source_rgba(*acc, a1); c.fill()
            size = 96 if len(title) <= 16 else 76
            text(c, title, 70 + 40 * (1 - a1), 190, size, WHITE, anchor='l', alpha=a1)
            text(c, ' '.join(q), 72 + 40 * (1 - a2), 262, 46, acc, anchor='l', alpha=a2)
            return
        if style == 'box':
            font(c, 'Anton', 92); size = 92 if c.text_extents(title)[4] < 860 else 70
            font(c, 'Anton', size); w = c.text_extents(title)[4]
            k = back(seg(t, 0.05, 0.45))
            c.save(); c.translate(W / 2, 150); c.scale(max(1e-3, k), 1)
            rrect(c, -w / 2 - 40, -size * 0.85, w + 80, size * 1.3, 18); c.set_source_rgba(*acc, 0.95 * a1); c.fill(); c.restore()
            text(c, title, W / 2, 150 + size * 0.3, size, (0.06, 0.06, 0.07), alpha=a1)
            text(c, ' '.join(q), W / 2, 285, 34, WHITE, 'Inter', alpha=a2, bold=True, track=4)
            if ep.get('chip'): text(c, ep['chip'].upper(), W / 2, 40, 20, (0.6, 0.62, 0.68), 'Inter', alpha=a1, bold=True, track=6)
            return
        if style == 'stack':
            if q:
                font(c, 'Anton', 92); size = 92 if c.text_extents(' '.join(q))[4] < 980 else 70
                c.save(); c.translate(W / 2, 170); s1 = lerp(1.3, 1, eout_(seg(t, 0.05, 0.35))); c.scale(s1, s1)
                text(c, ' '.join(q), 0, 0, size, acc, alpha=a1); c.restore()
            text(c, title, W / 2, 262, 50, WHITE, alpha=a2)
            if ep.get('chip'): chip(c, ep['chip'].upper(), W / 2, 50, 18, acc, (0.05, 0.05, 0.06), ease(seg(t, 0, 0.3)))
            return
        if ep.get('chip'): chip(c, ep['chip'].upper(), W / 2, 46, 20, GREY, WHITE, ease(seg(t, 0, 0.3)))
        c.save(); s1 = lerp(0.7, 1, back(seg(t, 0.05, 0.4))); c.translate(W / 2, 172); c.scale(s1, s1)
        size = 104 if len(title) <= 16 else 84
        text(c, title, 0, 0, size, WHITE, alpha=a1); c.restore()
        if q:
            k = max(1, len(q) - 2); parts = [(' '.join(q[:k]), WHITE), (' '.join(q[k:]), acc)] if len(q) > 2 else [(' '.join(q), acc)]
            c.save(); s2 = lerp(0.7, 1, back(seg(t, 0.45, 0.85))); c.translate(W / 2, 255); c.scale(s2, s2)
            font(c, 'Anton', 60); size = 60 if c.text_extents(' '.join(q))[4] < 980 else 48
            rich(c, parts, 0, 0, size, a2, gap=14); c.restore()

    def captions(self, c, t):
        for i, l in enumerate(self.ep['lines']):
            if self.S[i] - 0.05 <= t < self.S[i] + self.D[i] + 0.15:
                words = l.split(); lens = [len(w) + 1 for w in words]; tot = sum(lens); ts = []; acc = 0
                for ln in lens: ts.append(self.S[i] + self.D[i] * acc / tot); acc += ln
                k = max([j for j in range(len(words)) if ts[j] <= t] or [0])
                c0 = (k // 3) * 3; chunk = [w.upper() for w in words[c0:c0 + 3]]
                font(c, 'Anton', 76); ws = [c.text_extents(w + ' ')[4] for w in chunk]; tw = sum(ws)
                sc = min(1.0, 980 / max(1, tw)); c.save(); c.translate(W / 2, 1800); c.scale(sc, sc); x = -tw / 2
                for j, w in enumerate(chunk):
                    c.move_to(x + 3, 4); c.set_source_rgba(0, 0, 0, 0.6); c.show_text(w)
                    c.move_to(x, 0); c.set_source_rgba(*(GOLD if c0 + j == k else WHITE), 1); c.show_text(w); x += ws[j]
                c.restore(); return

    def banners(self, c, t):
        bs = self.ep.get('banners') or []
        for i, b in enumerate(bs):
            if not b or i >= len(self.S): continue
            end = self.S[i + 1] - 0.1 if i + 1 < len(self.S) else self.T
            if self.S[i] - 0.1 <= t < end:
                u = ease(seg(t, self.S[i] - 0.1, self.S[i] + 0.2)); sc = lerp(0.8, 1, back(seg(t, self.S[i] - 0.1, self.S[i] + 0.25)))
                parts = []
                for w in b.upper().split():
                    cc = WHITE
                    sp = self.tpl in ('split', 'race', 'valley') or self.tpl in propmod.PROPS
                    if sp and (w.startswith('#1') or w.strip('.,!?:') == self.A['label'].upper()): cc = self.A['col']
                    elif sp and (w.startswith('#2') or w.strip('.,!?:') == self.B['label'].upper()): cc = self.B['col']
                    elif re.search(r'[\d$%]', w): cc = GOLD
                    parts.append((w, cc))
                font(c, 'Anton', 64); tw = sum(c.text_extents(p)[4] for p, _ in parts) + 14 * (len(parts) - 1)
                fit = min(1.0, 1000 / max(1, tw))
                c.save(); c.translate(W / 2, 1800); c.scale(sc * fit, sc * fit); rich(c, parts, 0, 0, 64, u, gap=14); c.restore()

    # ================================================================ split template
    def _split_init(self):
        ep = self.ep; self.N = int(ep.get('steps', 10)); self.TW = int(min(self.N - 1, max(2, ep.get('twist_at', round(self.N * 0.6)))))
        self.P = [dict(x0=40, x1=1040, y0=345, y1=990), dict(x0=40, x1=1040, y0=1015, y1=1660)]
        for P in self.P: P['floor'] = P['y1'] - 55; P['fx'] = P['x0'] + 290
        self.A = dict(ep['a']); self.B = dict(ep['b'])
        self.A['col'] = col(self.A.get('color', 'red'), RED); self.B['col'] = col(self.B.get('color', 'gold'), GOLD)
        self.A['good'] = bool(self.A.get('wins', False)); self.B['good'] = not self.A['good']
        self.actA = acts.ACTS.get(self.A.get('activity'), acts.Spend)(self.P[0], self.N, self.TW, self.A['good'])
        self.actB = acts.ACTS.get(self.B.get('activity'), acts.Invest)(self.P[1], self.N, self.TW, self.B['good'])

    def step_at(self, t):
        S, N, TW = self.S, self.N, self.TW
        a = TW * 0.5; b = max(a, TW - 1)
        keys = [(S[1], 0.0), (S[2], a), (S[3], b), (S[4], float(TW)), (S[5], float(N))]
        if t <= keys[0][0]: return 0.0
        for (ta, ya), (tb, yb) in zip(keys, keys[1:]):
            if t <= tb: return ya + (yb - ya) * (t - ta) / max(1e-6, tb - ta)
        return float(N)

    def panel(self, c, P, side, act, s, u, tw, end, t):
        x0, y0, x1, y1 = P['x0'], P['y0'], P['x1'], P['y1']
        c.save(); rrect(c, x0, y0, x1 - x0, y1 - y0, 22); c.clip()
        c.set_source_rgb(0.07, 0.072, 0.08); c.paint()
        lit = 1.0
        if tw > 0: lit = lerp(1.0, 0.45, tw) if not side['good'] else lerp(1.0, 1.35, tw)
        spotlight(c, P['fx'] + 40, y0 + 40, P['floor'], 230, a=0.14 * lit, col=(1, 0.9, 0.72) if side['good'] else (1, 0.93, 0.8))
        lamp(c, P['fx'] + 40, y0 + 34, min(1.2, lit))
        c.set_source_rgba(*GREY, 1); c.set_line_width(4); c.move_to(x0, P['floor']); c.line_to(x1, P['floor']); c.stroke()
        act.before(c, s, u, tw, t, end)
        mood = 1.0 if (not side['good'] and tw == 0 and side.get('early', True)) else 0.0
        if tw > 0: mood = 1.0 if side['good'] else -1.0
        pose = act.pose(s, u, tw, end)
        if isinstance(pose, dict) and pose.get('sit') and not act.sitting():
            c.set_source_rgba(0.36, 0.3, 0.24, 1); c.rectangle(P['fx'] - 40, P['floor'] - 66, 80, 66); c.fill()
        fig = figure(c, P['fx'], P['floor'], 1.05, pose, face=1, mood=mood, glow=end * 0.8 if side['good'] else 0)
        act.after(c, s, u, tw, t, end, fig)
        c.restore()
        # frame + labels
        rrect(c, x0, y0, x1 - x0, y1 - y0, 22); c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(2); c.stroke()
        num = '1' if side is self.A else '2'
        c.arc(x0 + 44, y0 + 44, 24, 0, 2 * math.pi); c.set_source_rgba(*side['col'], 1); c.fill()
        text(c, num, x0 + 44, y0 + 58, 34, (0.06, 0.06, 0.06), 'Anton')
        text(c, side['label'].upper(), x0 + 82, y0 + 56, 30, side['col'], 'Anton', anchor='l')
        # meter: ??? until the reveal
        mx = x1 - 30
        text(c, (side.get('meter') or act.meter).upper(), mx, y0 + 46, 18, (0.55, 0.56, 0.6), 'Inter', anchor='r', bold=True, track=3)
        if end <= 0: text(c, '? ? ?', mx, y0 + 100, 50, (0.4, 0.41, 0.45), 'Anton', anchor='r')
        else:
            k = ease(seg(t, self.S[5], self.S[5] + 1.3)); pop = 1 + 0.14 * math.sin(seg(t, self.S[5] + 1.2, self.S[5] + 1.5) * math.pi)
            c.save(); c.translate(mx, y0 + 104); c.scale(pop, pop)
            text(c, rolled(side.get('result', ''), k), 0, 0, 58, GOLD if side['good'] else RED, 'Anton', anchor='r'); c.restore()

    def split_frame(self, c, t):
        S = self.S; s = self.step_at(t); si = int(s); u = s - si
        if s >= self.N: u = 0.0
        tw = 0.0
        if t >= S[3]: tw = clamp(0.3 * ease(seg(t, S[3], S[3] + 0.4)) + 0.7 * clamp((s - self.TW) / max(1, self.N - self.TW)))
        end = ease(seg(t, S[5], S[5] + 1.0))
        z = 1 + 0.06 * ease(seg(t, S[3], S[3] + 0.4)) * (1 - ease(seg(t, S[4] + 0.3, S[4] + 1.2)))
        sh = 12 * math.exp(-max(0, t - S[3]) * 6) * (t >= S[3])
        c.save(); c.translate(W / 2 + math.sin(t * 90) * sh, 1000 + math.cos(t * 77) * sh); c.scale(z, z); c.translate(-W / 2, -1000)
        self.A['early'] = True; self.B['early'] = False
        self.panel(c, self.P[0], self.A, self.actA, s, u, tw, end, t)
        self.panel(c, self.P[1], self.B, self.actB, s, u, tw, end, t)
        c.restore()
        fl = 0.32 * (1 - seg(t, S[3], S[3] + 0.25)) * (t >= S[3])
        if fl > 0: c.set_source_rgba(1, 1, 1, fl); c.paint()
        # unit counter
        ya = ease(seg(t, S[1] - 0.3, S[1])); unit = self.ep.get('unit', 'MONTH').upper()
        text(c, f'{unit} {min(self.N, int(s + 1e-6))}', W / 2, 318, 30, (0.75, 0.76, 0.8), 'Inter', bold=True, track=6, alpha=ya)
        if end > 0 and self.ep.get('note'):
            text(c, self.ep['note'][:90], W / 2, 1700, 19, (0.45, 0.46, 0.5), 'Inter', alpha=end)

    # ================================================================ stairs template
    def _stairs_init(self):
        ep = self.ep; st = ep.get('stairs', {}); self.NS = int(st.get('steps', 8))
        self.figs = st.get('figures') or [{'label': 'MOTIVATION', 'behavior': 'sprint_stop', 'color': 'orange'},
                                          {'label': 'DISCIPLINE', 'behavior': 'steady', 'color': 'gold'},
                                          {'label': 'EXCUSES', 'behavior': 'never_start', 'color': 'grey'}]
        self.figs = self.figs[:3]
        R = 98 if self.NS <= 8 else int(98 * 8 / self.NS); U = 104 if self.NS <= 8 else int(104 * 8 / self.NS)
        self.B0, self.R, self.U, self.DEP = (215, 1600), R, U, (-150, -62)
        depths = [0.18, 0.5, 0.82]
        climbers = [f for f in self.figs if f.get('behavior') != 'never_start']
        for i, f in enumerate(climbers): f['d'] = depths[i] if len(climbers) == 3 else (0.28, 0.68)[min(i, 1)]

    def spot_on(self, i, d):
        B, R, U, D = self.B0, self.R, self.U, self.DEP
        if i <= 0: return (B[0] - 25 - 140 * d, B[1] + D[1] * d * 1.5)
        return (B[0] + (i - 0.5) * R + D[0] * d, B[1] - i * U + D[1] * d)

    def plan(self, f):
        """-> list of (t0, t1, from_step, to_step)"""
        S, N = self.S, self.NS; a, b = S[1] + 0.2, S[5] - 0.3; L = b - a
        beh = f.get('behavior', 'steady')
        if beh == 'sprint_stop': return [(a, a + L * 0.2, 0, max(2, N // 2))]
        if beh == 'rush_fall': return [(a, a + L * 0.3, 0, max(3, N - 3)), (S[3], S[3] + 0.6, max(3, N - 3), 1)]
        if beh == 'late_start': return [(S[3], b, 0, N - 2)]
        if beh == 'slow': return [(a, b, 0, max(2, N // 2))]
        return [(a, b, 0, N)]          # steady

    def pos(self, f, t):
        d = f['d']; plan = self.plan(f); step = plan[0][2]
        for (a, b, s0, s1) in plan:
            if t < a: return (*self.spot_on(step, d), None, step)
            if t <= b:
                n = abs(s1 - s0); u = (t - a) / (b - a)
                if s1 < s0:   # falling down
                    v = ease(u); st = s0 + (s1 - s0) * v; p = self.spot_on(st, d)
                    return (p[0], p[1] - math.sin(u * math.pi) * 40, 'fall', int(round(st)))
                k = min(n - 1, int(u * n)); v = u * n - k
                p0 = self.spot_on(s0 + k, d); p1 = self.spot_on(s0 + k + 1, d); ve = ease(v)
                return (lerp(p0[0], p1[0], ve), lerp(p0[1], p1[1], ve) - math.sin(v * math.pi) * 18, u * n, s0 + k + (1 if v > 0.5 else 0))
            step = s1
        return (*self.spot_on(step, d), None, step)

    def stairs_draw(self, c, glow):
        B, R, U, D, NS = self.B0, self.R, self.U, self.DEP, self.NS
        def quad(pts, cc):
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.set_source_rgb(*cc); c.fill()
        for i in range(1, NS + 1):
            x0 = B[0] + (i - 1) * R; ylo = B[1] - (i - 1) * U; yhi = B[1] - i * U
            quad([(x0, ylo), (x0, yhi), (x0 + D[0], yhi + D[1]), (x0 + D[0], ylo + D[1])], (0.20, 0.205, 0.215))
            g = glow.get(i, 0)
            quad([(x0, yhi), (x0 + R, yhi), (x0 + R + D[0], yhi + D[1]), (x0 + D[0], yhi + D[1])],
                 (lerp(0.30, 0.95, g * 0.6), lerp(0.305, 0.85, g * 0.6), lerp(0.315, 0.62, g * 0.6)))
            if g > 0:
                c.move_to(x0 + 4, yhi + 2); c.line_to(x0 + D[0] + 4, yhi + D[1] + 2); c.set_source_rgba(1, 0.92, 0.7, 0.8 * g); c.set_line_width(5); c.stroke()
            text(c, str(i), x0 + D[0] * 0.15 - 2, ylo - U * 0.32 + D[1] * 0.15, 20, (0.55, 0.56, 0.6), 'Inter', alpha=0.5, bold=True)
        c.move_to(B[0], B[1])
        for i in range(1, NS + 1): c.line_to(B[0] + (i - 1) * R, B[1] - i * U); c.line_to(B[0] + i * R, B[1] - i * U)
        c.line_to(B[0] + NS * R, B[1]); c.close_path()
        g = cairo.LinearGradient(0, B[1] - NS * U, 0, B[1]); g.add_color_stop_rgb(0, 0.17, 0.175, 0.185); g.add_color_stop_rgb(1, 0.11, 0.115, 0.125)
        c.set_source(g); c.fill()

    def stairs_frame(self, c, t):
        S = self.S; top = (self.B0[0] + self.NS * self.R, self.B0[1] - self.NS * self.U)
        win = ease(seg(t, S[5] - 0.3, S[5] + 0.4))
        lx = top[0] - 40 + self.DEP[0] * 0.5
        spotlight(c, lx, 520, top[1] + self.DEP[1] * 0.5, 120, a=0.05 + 0.2 * win, col=(1, 0.88, 0.6))
        glow = {}; info = []
        for f in self.figs:
            if f.get('behavior') == 'never_start': info.append((f, None)); continue
            x, y, ph, st = self.pos(f, t); info.append((f, (x, y, ph, st)))
            if f.get('behavior') == 'steady':
                for i in range(1, st + 1): glow[i] = max(glow.get(i, 0), 0.55 + 0.45 * win)
            elif st > 0: glow[st] = max(glow.get(st, 0), 0.3)
        self.stairs_draw(c, glow); lamp(c, lx, 520, 0.2 + 0.8 * win)
        order = sorted(info, key=lambda fi: -(fi[0].get('d', 0)))
        for f, p in order:
            cc = col(f.get('color', 'white')); lab = f['label'].upper()
            if p is None:   # never starts: sits in front, scrolling
                ex, ey = 640, 1735
                c.set_source_rgba(0.32, 0.6, 0.95, 0.5 + 0.3 * math.sin(t * 5)); rrect(c, ex + 44, ey - 150, 24, 40, 5); c.fill()
                figure(c, ex, ey, 0.78, POSES['slump'] | {'ua': (40, 50), 'la': (150, 140)}, face=1, label=lab, label_col=cc,
                       alpha=ease(seg(t, 0.8, 1.2)) * 0.9, col=(0.78, 0.79, 0.8)); continue
            x, y, ph, st = p; beh = f.get('behavior')
            stopped = beh in ('sprint_stop', 'rush_fall', 'slow') and ph is None and t > self.S[1] + 1
            if ph == 'fall': pose = mix_pose('stand', 'cheer', 0.6)
            elif ph is not None: pose = climb_pose(ph)
            elif beh == 'steady' and t > S[5] - 0.3: pose = mix_pose('stand', 'cheer', ease(seg(t, S[5] - 0.2, S[5] + 0.3)))
            elif stopped: pose = mix_pose('stand', 'slump', ease(seg(t, self.plan(f)[-1][1], self.plan(f)[-1][1] + 0.8)))
            else: pose = 'stand'
            a = ease(seg(t, 0.8, 1.2)) * (lerp(1, 0.55, ease(seg(t, S[4], S[5]))) if stopped else 1)
            figure(c, x, y, 0.78, pose, face=1, label=lab, label_col=cc, alpha=a, glow=win if beh == 'steady' else 0, mood=1.0 if beh == 'steady' and win > 0.5 else (-1.0 if stopped else None))
            if stopped and t > S[3]:
                for j in range(3):
                    aa = clamp(math.sin((t * 2 - j * 0.35) * math.pi)) * 0.8
                    c.arc(x + 48 + j * 18, y - 190 - j * 7, 4.5, 0, 2 * math.pi); c.set_source_rgba(*WHITE, aa); c.fill()

    # ================================================================ frame
    def frame(self, c, f):
        t = f / FPS
        if self.tpl == 'valley':
            valleymod.setup(self); valleymod.frame(c, t); self.header(c, t)
            if self.voice: self.captions(c, t)
            else: self.banners(c, t)
            valleymod.grain(c, t)
            return
        if self.tpl in propmod.PROPS:
            propmod.setup(self); propmod.frame(c, t); self.header(c, t)
            if self.voice: self.captions(c, t)
            else: self.banners(c, t)
            valleymod.grain(c, t)
            return
        if self.tpl == 'race':
            self.race.frame(c, t); self.header(c, t)
            if self.voice: self.captions(c, t)
            else: self.banners(c, t)
            return
        background(c)
        if self.tpl == 'split': self.split_frame(c, t)
        else: self.stairs_frame(c, t)
        self.header(c, t)
        e = ease(seg(t, self.S[-1], self.S[-1] + 0.4))
        if self.voice: self.captions(c, t)
        else: self.banners(c, t)
        vignette(c)

    # ================================================================ sound
    def audio(self, path, vo_dir):
        n = int(self.T * SR); music = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32); vo = np.zeros(n, np.float32); S = self.S
        if self.voice:
            for i in range(len(self.ep['lines'])):
                p = os.path.join(vo_dir, f'{i:02d}.wav')
                if not os.path.exists(p): continue
                a, sr = sf.read(p, dtype='float32')
                if a.ndim > 1: a = a.mean(1)
                a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
                s0 = int(S[i] * SR); vo[s0:s0 + len(a)] += a[:max(0, n - s0)]
        mv = int((getattr(self, 'look', {}) or {}).get('music', 0)) % 4
        beat = 60 / (84, 100, 72, 112)[mv]
        BR = [[[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7], [164.8, 207.7, 246.9]],
              [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]],
              [[293.7, 349.2, 440.0], [233.1, 293.7, 349.2], [261.6, 329.6, 392.0], [220.0, 277.2, 329.6]],
              [[196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 233.1, 293.7]]]
        DK = [[[220.0, 261.6, 311.1], [207.7, 246.9, 311.1], [196.0, 233.1, 293.7], [185.0, 220.0, 277.2]],
              [[246.9, 293.7, 349.2], [233.1, 277.2, 329.6], [220.0, 261.6, 311.1], [207.7, 246.9, 293.7]],
              [[293.7, 349.2, 415.3], [277.2, 329.6, 392.0], [261.6, 311.1, 370.0], [246.9, 293.7, 349.2]],
              [[185.0, 220.0, 261.6], [174.6, 207.7, 246.9], [164.8, 196.0, 233.1], [155.6, 185.0, 220.0]]]
        bright, dark = BR[mv], DK[mv]
        for b in range(int(self.T / beat) + 1):
            tb = b * beat; ch = (dark if S[3] <= tb < S[5] else bright)[(b // 4) % 4]; s0 = int(tb * SR)
            if b % 4 == 0:
                m = min(n - s0, int(beat * 4.2 * SR)); t2 = np.arange(max(0, m)) / SR
                for fq in ch: music[s0:s0 + m] += (np.sin(2 * np.pi * fq * t2) + 0.3 * np.sin(4 * np.pi * fq * t2)) * 0.012 * np.minimum(1, t2 * 2) * np.exp(-t2 * 0.35)
            m = min(n - s0, int(0.5 * SR))
            if m > 0: t3 = np.arange(m) / SR; music[s0:s0 + m] += np.sin(2 * np.pi * ch[(b * 2) % 3] * 2 * t3) * np.exp(-t3 * 7) * 0.018
            if b % 2 == 0:
                m = min(n - s0, int(0.2 * SR))
                if m > 0: t3 = np.arange(m) / SR; music[s0:s0 + m] += np.sin(2 * np.pi * (80 - 160 * t3) * t3) * np.exp(-t3 * 20) * 0.05
        def ting(t0, f=2200, v=0.05, dec=14):
            s0 = int(t0 * SR); m = min(n - s0, int(0.5 * SR))
            if m <= 0 or s0 < 0: return
            t3 = np.arange(m) / SR; sfx[s0:s0 + m] += (np.sin(2 * np.pi * f * t3) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t3)) * np.exp(-t3 * dec) * v
        def thud(t0, v=0.2, f=55):
            s0 = int(t0 * SR); m = min(n - s0, int(0.5 * SR))
            if m <= 0: return
            t3 = np.arange(m) / SR; sfx[s0:s0 + m] += np.sin(2 * np.pi * (f - 30 * t3) * t3) * np.exp(-t3 * 7) * v
        if self.tpl == 'race':
            for te, _ in self.race.events:
                ting(te + 0.5, 1500, 0.04, 18); ting(te + 0.58, 1900, 0.03, 18)
            hum = np.convolve(np.random.default_rng(5).standard_normal(n), np.ones(400) / 400, 'same').astype(np.float32) * 0.25
            hum *= np.array([self.race.speed(x / SR) for x in range(0, n, 441)], np.float32).repeat(441)[:n]
            sfx += hum
        if self.tpl == 'valley':
            vm = valleymod; vm.setup(self); B, CR = vm.BREAK, vm.CRACK
            a0, a1 = int(max(0, CR - 0.2) * SR), int(B * SR); m = max(1, a1 - a0); q = np.arange(m) / m
            nz = np.random.default_rng(3).standard_normal(m).astype(np.float32)
            hp = nz - np.convolve(nz, np.ones(8) / 8, 'same')
            sfx[a0:a1] += (hp * q ** 2 * 0.12 + np.sin(2 * np.pi * np.cumsum(80 + 400 * q ** 2) / SR) * q ** 2 * 0.05)[:max(0, n - a0)]
            for k in range(5): thud(CR + 0.15 + k * 0.22, 0.06, 140)
            thud(B, 0.55, 45); thud(B + 0.02, 0.3, 70); thud(B + 0.85, 0.35, 55)
            rr = np.random.default_rng(7); cr = np.zeros(n, np.float32)
            for s0 in rr.integers(0, max(1, n - 3000), int(self.T * 60)):
                L = int(rr.integers(100, 900)); cr[s0:s0 + L] += (rr.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4))).astype(np.float32) * rr.uniform(0.2, 1)
            cr = cr - np.convolve(cr, np.ones(6) / 6, 'same')
            env = np.array([0.15 + 0.6 * seg(x / SR, B + 0.6, S[5]) + 0.2 * seg(x / SR, S[5], S[5] + 1) for x in range(0, n, 441)], np.float32).repeat(441)[:n]
            sfx[:len(env)] += cr[:len(env)] * 0.05 * env
            for j, fq in enumerate([523.3, 659.3, 784.0, 1046.5]): ting(S[5] + 0.5 + j * 0.08, fq * 2, 0.04, 5)
        if self.tpl in propmod.PROPS:
            propmod.setup(self)
            for k in range(self.N):
                ts = next((f / FPS for f in range(self.NF) if propmod.year(f / FPS) >= k + 0.12), None)
                if ts is None: continue
                for j in range(3): ting(ts + j * 0.05, 1700 + j * 300 + 120 * (k % 3), 0.024)
            thud(propmod.BREAK, 0.5, 46); thud(propmod.BREAK + 0.03, 0.25, 80)
        elif self.tpl in ('split', 'race', 'valley'):
            for k in range(self.N):
                ts = next((f / FPS for f in range(self.NF) if self.step_at(f / FPS) >= k + 0.12), None)
                if ts is None: continue
                for j in range(3): ting(ts + j * 0.05, 2000 + j * 260, 0.026)
                if k >= self.TW: thud(ts + 0.25, 0.07, 70)
        else:
            for f in self.figs:
                if f.get('behavior') == 'never_start': continue
                for (a, b, s0, s1) in self.plan(f):
                    nst = abs(s1 - s0)
                    for k in range(nst): ting(a + (k + 0.5) * (b - a) / max(1, nst), 700 + k * 70, 0.03, 30)
        s0 = int(max(0, S[3] - 1.0) * SR); m = int(1.0 * SR); t3 = np.arange(m) / SR
        nz = np.convolve(np.random.default_rng(3).standard_normal(m), np.ones(30) / 30, 'same').astype(np.float32)
        sfx[s0:s0 + m] += (nz * (t3 / 1.0) ** 2 * 0.22)[:max(0, n - s0)]
        thud(S[3] + 0.28, 0.42, 48)
        for k in range(14): ting(S[5] + k * 0.09, 3000, 0.014, 40)
        for j, fq in enumerate([523.3, 659.3, 784.0, 1046.5]): ting(S[5] + 1.3 + j * 0.08, fq * 2, 0.045, 5)
        duck = np.convolve((np.abs(vo) > 0.02).astype(np.float32), np.ones(6000) / 6000, 'same')
        music *= (1 - 0.6 * np.clip(duck * 3, 0, 1)) * (0.8 if self.voice else 1.0)
        out = vo + music + sfx
        fo = int(1.2 * SR); out[-fo:] *= np.linspace(1, 0, fo); out /= max(1.0, np.abs(out).max() / 0.92)
        with wave.open(path, 'w') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ render
def part(ep_path, vo_dir, voice, f0, f1, out):
    show = Show(json.load(open(ep_path)), vo_dir, voice == 'voice')
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        c.save(); show.frame(c, f); c.restore(); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets:format=duration',
                        '-of', 'json', path], capture_output=True, text=True)
    js = json.loads(r.stdout or '{}')
    return float(js.get('format', {}).get('duration', 0)), int((js.get('streams') or [{}])[0].get('nb_read_packets', 0))

def render(ep_path, vo_dir, out_dir, parts=None):
    """-> {'voice': path, 'clean': path, 'seconds': T}; both files are checked for completeness"""
    ep = json.load(open(ep_path)); res = {}
    parts = parts or max(1, min(4, os.cpu_count() or 2))
    for ver in ('voice', 'clean'):
        show = Show(ep, vo_dir, ver == 'voice')
        cuts = [show.NF * i // parts for i in range(parts + 1)]
        names = [os.path.join(out_dir, f'{ver}_p{i}.mp4') for i in range(parts)]
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'part', ep_path, vo_dir, ver, str(cuts[i]), str(cuts[i + 1]), names[i]]) for i in range(parts)]
        for p in ps: p.wait()
        lst = os.path.join(out_dir, f'{ver}_list.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(n)}'\n" for n in names))
        wav = os.path.join(out_dir, f'{ver}.wav'); show.audio(wav, vo_dir)
        out = os.path.join(out_dir, f'video_{ver}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        dur, nf = probe(out)
        if nf < show.NF - 3 or dur < show.T - 0.5: raise RuntimeError(f'{ver} video incomplete: {nf}/{show.NF} frames, {dur:.1f}/{show.T:.1f}s')
        for n in names: os.remove(n)
        res[ver] = out; res['seconds'] = show.T
    return res

if __name__ == '__main__':
    if sys.argv[1] == 'part':
        part(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7])
    elif sys.argv[1] == 'still':
        ep = json.load(open(sys.argv[2])); show = Show(ep, sys.argv[3], sys.argv[4] == 'voice')
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        for ts in sys.argv[6:]:
            c.save(); show.frame(c, int(float(ts) * FPS)); c.restore(); surf.write_to_png(f'{sys.argv[5]}_{ts}.png')
        print('T', round(show.T, 2), 'S', [round(x, 2) for x in show.S])
