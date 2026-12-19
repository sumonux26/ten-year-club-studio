"""Procedural fire texture: domain-warped value-noise fbm, rising, colour ramp. Returns a cairo surface to ADD on top."""
import numpy as np, cairocffi as cairo, math

_G = np.random.default_rng(42).random((256, 256)).astype(np.float32)
def vnoise(x, y):
    xi = np.floor(x).astype(np.int32); yi = np.floor(y).astype(np.int32); xf = x - xi; yf = y - yi
    xf = xf * xf * (3 - 2 * xf); yf = yf * yf * (3 - 2 * yf)
    x0 = xi & 255; y0 = yi & 255; x1 = (x0 + 1) & 255; y1 = (y0 + 1) & 255
    a = _G[y0, x0]; b = _G[y0, x1]; c = _G[y1, x0]; d = _G[y1, x1]
    return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf
def fbm(x, y, oct=4):
    s = 0; a = 0.5; f = 1.0
    for _ in range(oct): s = s + a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5
    return s

# colour ramp
_stops = [(0.0, (0, 0, 0)), (0.18, (0.35, 0.02, 0.0)), (0.38, (0.85, 0.18, 0.02)), (0.6, (1.0, 0.48, 0.07)), (0.82, (1.0, 0.75, 0.22)), (0.95, (1.0, 0.9, 0.55)), (1.0, (1, 0.97, 0.8))]
LUT = np.zeros((256, 3), np.float32)
for i in range(256):
    v = i / 255
    for (a, ca), (b, cb) in zip(_stops, _stops[1:]):
        if v <= b:
            u = (v - a) / (b - a); LUT[i] = [ca[j] + (cb[j] - ca[j]) * u for j in range(3)]; break

class Fire:
    def __init__(self, w=150, h=170, seed=0):
        self.w, self.h, self.seed = w, h, seed
        u = np.linspace(-1, 1, w, dtype=np.float32)[None, :]; v = np.linspace(1, 0, h, dtype=np.float32)[:, None]
        self.u, self.v = np.broadcast_to(u, (h, w)), np.broadcast_to(v, (h, w))
        self.buf = np.zeros((h, w, 4), np.uint8)
        self.surf = cairo.ImageSurface.create_for_data(memoryview(self.buf.reshape(-1)), cairo.FORMAT_ARGB32, w, h)

    def render(self, t, k=1.0, gain=1.0):
        u, v = self.u, self.v; sd = self.seed * 17.3
        q = fbm(u * 2.2 + sd, v * 2.0 - t * 1.4)
        r = fbm(u * 3.4 + q * 1.6 + sd, v * 3.2 - t * 2.7 + q * 0.6)
        r = 0.55 * r + 0.45 * (1 - np.abs(2 * fbm(u * 5 + q * 2 + sd, v * 2.4 - t * 3.2, 3) - 1)) ** 2
        tongues = 0.4 + 0.6 * np.clip(np.sin(u * 9.0 + q * 5 + t * 1.3), 0, 1) ** 0.7
        base = np.clip(1 - np.abs(u) ** 2.2, 0, 1) * np.clip(1 - v * (1.05 / max(0.25, k)), 0, 1) ** 0.9
        grit = fbm(u * 9 + sd, v * 6 - t * 4.0, 2)
        val = base * (0.25 + 1.2 * r) * (0.7 + 0.4 * tongues) * (0.75 + 0.5 * grit) * 1.15 - v * 0.3
        val = np.clip((val - 0.08) / 0.82, 0, 1); val = val * val * (3 - 2 * val)
        val *= (0.75 + 0.25 * min(1, k)) * gain
        idx = (val * 255).astype(np.uint8)
        col = LUT[idx] * np.clip(val * 2.2, 0, 1)[..., None]
        self.buf[..., 0] = (col[..., 2] * 255).astype(np.uint8); self.buf[..., 1] = (col[..., 1] * 255).astype(np.uint8)
        self.buf[..., 2] = (col[..., 0] * 255).astype(np.uint8); self.buf[..., 3] = (np.clip(val * 2.2, 0, 1) * 255).astype(np.uint8)
        self.surf.mark_dirty(); return self.surf

    def draw(self, c, x0, x1, ybot, height, t, k=1.0, gain=1.0):
        if k <= 0.01: return
        s = self.render(t, k, gain); w = x1 - x0
        c.save(); c.translate(x0, ybot - height); c.scale(w / self.w, height / self.h)
        c.set_source_surface(s); c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.set_operator(cairo.OPERATOR_ADD); c.paint(); c.restore()
