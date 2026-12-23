#!/usr/bin/env python3
"""TérangaOS — fond d'écran original « Baobab au coucher du soleil » (vectoriel, cairo)."""
import math, random, sys
import cairocffi as cairo

W, H = 3840, 2160
HORIZON = 0.66 * H
SUN = (0.70 * W, HORIZON - 0.035 * H)
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "terangaos-baobab-4k.png"

surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
c = cairo.Context(surf)

def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

# --- Ciel ----------------------------------------------------------------------
g = cairo.LinearGradient(0, 0, 0, HORIZON)
for off, col in ((0.0, "#4a1f0c"), (0.30, "#8a3a14"), (0.62, "#d46a22"),
                 (0.85, "#f2a24a"), (1.0, "#ffd79a")):
    g.add_color_stop_rgba(off, *hexc(col))
c.rectangle(0, 0, W, HORIZON); c.set_source(g); c.fill()

# halo du soleil
for r, a in ((0.55 * W, 0.20), (0.30 * W, 0.25), (0.14 * W, 0.35)):
    rg = cairo.RadialGradient(SUN[0], SUN[1], 0, SUN[0], SUN[1], r)
    rg.add_color_stop_rgba(0, *hexc("#ffe7a8", a)); rg.add_color_stop_rgba(1, *hexc("#ffb050", 0))
    c.rectangle(0, 0, W, HORIZON); c.set_source(rg); c.fill()
c.arc(SUN[0], SUN[1], 0.040 * W, 0, 2 * math.pi)
c.set_source_rgba(*hexc("#fff1c9")); c.fill()

# --- Collines lointaines (perspective atmosphérique) ---------------------------
def hills(base, amp, col, seed, steps=12):
    rnd = random.Random(seed)
    c.move_to(0, H)
    c.line_to(0, base)
    pts = [(i * W / steps, base - rnd.uniform(0.2, 1.0) * amp) for i in range(steps + 1)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        c.curve_to(mx, y0, mx, y1, x1, y1)
    c.line_to(W, H); c.close_path()
    c.set_source_rgba(*hexc(col)); c.fill()

hills(HORIZON - 0.005 * H, 0.05 * H, "#c97a3c", 3)
hills(HORIZON + 0.002 * H, 0.03 * H, "#a65a2a", 11, 16)

# colline et monument stylisé à droite (évocation, pas une reproduction)
c.move_to(0.80 * W, HORIZON)
c.curve_to(0.86 * W, HORIZON - 0.10 * H, 0.90 * W, HORIZON - 0.11 * H, 0.97 * W, HORIZON)
c.close_path(); c.set_source_rgba(*hexc("#7a3d1c")); c.fill()

# --- Eau ------------------------------------------------------------------------
wg = cairo.LinearGradient(0, HORIZON, 0, H)
for off, col in ((0.0, "#f0b066"), (0.25, "#c8742e"), (0.7, "#6e3214"), (1.0, "#3a170a")):
    wg.add_color_stop_rgba(off, *hexc(col))
c.rectangle(0, HORIZON, W, H - HORIZON); c.set_source(wg); c.fill()

# reflet du soleil : traits horizontaux qui s'élargissent vers le bas
rnd = random.Random(5)
y = HORIZON + 6
while y < H:
    t = (y - HORIZON) / (H - HORIZON)
    half = (0.03 + 0.10 * t) * W * rnd.uniform(0.4, 1.0)
    alpha = max(0.0, 0.75 * (1 - t) ** 1.6)
    c.set_source_rgba(*hexc("#ffe2a0", alpha))
    c.rectangle(SUN[0] - half + rnd.uniform(-40, 40) * t, y, 2 * half, 2 + 6 * t)
    c.fill()
    y += 6 + 22 * t
# ondulations
for _ in range(260):
    t = rnd.random() ** 1.5
    yy = HORIZON + t * (H - HORIZON)
    xx = rnd.uniform(0, W); ln = rnd.uniform(60, 260) * (0.3 + t)
    c.set_source_rgba(*hexc("#ffd28a", 0.08 + 0.10 * (1 - t)))
    c.set_line_width(1.5 + 3 * t); c.move_to(xx, yy); c.line_to(xx + ln, yy); c.stroke()

# --- Rive gauche ---------------------------------------------------------------
c.move_to(0, H)
c.line_to(0, HORIZON + 0.05 * H)
c.curve_to(0.18 * W, HORIZON + 0.02 * H, 0.34 * W, HORIZON + 0.06 * H, 0.46 * W, HORIZON + 0.13 * H)
c.curve_to(0.52 * W, HORIZON + 0.18 * H, 0.50 * W, H, 0.42 * W, H)
c.close_path()
bg = cairo.LinearGradient(0, HORIZON, 0, H)
bg.add_color_stop_rgba(0, *hexc("#7a3a16")); bg.add_color_stop_rgba(1, *hexc("#2a1108"))
c.set_source(bg); c.fill()
# herbes
for _ in range(420):
    x = rnd.uniform(0, 0.47 * W)
    yb = HORIZON + 0.05 * H + (x / (0.46 * W)) ** 2 * 0.08 * H + rnd.uniform(0, 0.02 * H)
    h = rnd.uniform(10, 45)
    c.set_source_rgba(*hexc("#3a1a0a", 0.9)); c.set_line_width(2.2)
    c.move_to(x, yb); c.curve_to(x, yb - h / 2, x + rnd.uniform(-8, 8), yb - h, x + rnd.uniform(-14, 14), yb - h)
    c.stroke()

# --- Baobab ---------------------------------------------------------------------
TRUNK = "#2e140a"
BX, BY = 0.25 * W, HORIZON + 0.07 * H            # pied du tronc
TW, TH = 0.095 * W, 0.24 * H                      # largeur / hauteur du tronc
TOP = BY - TH
CROWN_Y = TOP - 0.17 * H                          # niveau moyen de la couronne

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c_ + t**3*d for a, b, c_, d in zip(p0, p1, p2, p3))

def limb(p0, p1, p2, p3, w0, w1, steps=40):
    """Branche effilée le long d'une courbe de Bézier (cercles qui se chevauchent)."""
    c.set_source_rgba(*hexc(TRUNK))
    for i in range(steps + 1):
        t = i / steps
        x, y = bez(p0, p1, p2, p3, t)
        c.arc(x, y, (w0 + (w1 - w0) * t) / 2, 0, 2 * math.pi); c.fill()
    return bez(p0, p1, p2, p3, 1.0)

tips = []
def twigs(x, y, ang, ln, w, depth):
    a = ang + rnd.uniform(-0.25, 0.25)
    ex, ey = x + math.cos(a) * ln, y - math.sin(a) * ln
    mx, my = x + math.cos(a) * ln * 0.5 + rnd.uniform(-20, 20), y - math.sin(a) * ln * 0.5 + rnd.uniform(-20, 20)
    limb((x, y), (mx, my), (mx, my), (ex, ey), w, w * 0.55, steps=14)
    if depth == 0:
        tips.append((ex, ey)); return
    for k in range(2):
        twigs(ex, ey, a + rnd.uniform(0.3, 0.7) * (1 if k else -1) * 0.8 + 0.12, ln * 0.7, w * 0.55, depth - 1)

# tronc : large cylindre légèrement renflé, base évasée
c.move_to(BX - TW * 0.85, BY + 10)
c.curve_to(BX - TW * 0.55, BY - 20, BX - TW * 0.60, BY - TH * 0.55, BX - TW * 0.40, TOP)
c.line_to(BX + TW * 0.40, TOP)
c.curve_to(BX + TW * 0.62, BY - TH * 0.55, BX + TW * 0.57, BY - 20, BX + TW * 0.88, BY + 10)
c.close_path(); c.set_source_rgba(*hexc(TRUNK)); c.fill_preserve()
lg = cairo.LinearGradient(BX - TW * 0.3, 0, BX + TW * 0.7, 0)
lg.add_color_stop_rgba(0, *hexc("#c86a2a", 0)); lg.add_color_stop_rgba(1, *hexc("#d27a34", 0.38))
c.set_source(lg); c.fill()
for _ in range(16):
    x = BX + rnd.uniform(-0.42, 0.42) * TW; y0 = BY - rnd.uniform(0.0, 0.5) * TH
    c.move_to(x, y0)
    c.curve_to(x + rnd.uniform(-14, 14), y0 - 80, x + rnd.uniform(-14, 14), y0 - 160, x + rnd.uniform(-18, 18), y0 - rnd.uniform(160, 330))
    c.set_source_rgba(*hexc("#1c0b05", 0.45)); c.set_line_width(4); c.stroke()

# branches maîtresses : partent du sommet, s'étalent puis remontent
for dx, reach, rise, w in ((-0.30, -0.22, 0.12, 0.30), (-0.15, -0.12, 0.17, 0.26), (0.0, -0.02, 0.19, 0.24),
                           (0.12, 0.10, 0.17, 0.26), (0.28, 0.21, 0.12, 0.30)):
    x0, y0 = BX + dx * TW, TOP + 40
    x3, y3 = BX + reach * W, CROWN_Y + 0.05 * H - rise * 0.15 * H
    p1 = (x0 + (x3 - x0) * 0.25, y0 - 0.06 * H)
    p2 = (x3 - (x3 - x0) * 0.15, y3 + 0.07 * H)
    ex, ey = limb((x0, y0), p1, p2, (x3, y3), w * TW, w * TW * 0.35)
    base_ang = math.atan2(-(y3 - p2[1]), x3 - p2[0])
    for k in range(3):
        twigs(ex, ey, base_ang + (k - 1) * 0.55, 0.045 * W, w * TW * 0.3, 2)

# couronne : masse de feuillage large et aplatie, irrégulière
cx0, cw, ch = BX, 0.50 * W, 0.13 * H
for _ in range(900):
    u, v = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
    if u * u + (v * 1.0) ** 2 > 1 or rnd.random() < 0.18:
        continue
    x = cx0 + u * cw / 2; y = CROWN_Y + v * ch / 2 - (1 - u * u) * 0.03 * H
    r = rnd.uniform(14, 40)
    shade = rnd.choice(("#3a1a0c", "#44200e", "#2f150a", "#4d2510"))
    c.save(); c.translate(x, y); c.scale(1, 0.55); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc(shade, 0.96)); c.fill()
for (x, y) in tips:
    for _ in range(5):
        c.save(); c.translate(x + rnd.uniform(-40, 40), y + rnd.uniform(-20, 12)); c.scale(1, 0.55)
        c.arc(0, 0, rnd.uniform(14, 34), 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*hexc("#3a1a0c", 0.96)); c.fill()
# contre-jour orangé sur le dessus de la couronne
for _ in range(160):
    u = rnd.uniform(-0.95, 0.95)
    x = cx0 + u * cw / 2; y = CROWN_Y - math.sqrt(max(0, 1 - u * u)) * ch / 2 - (1 - u * u) * 0.03 * H + rnd.uniform(0, 18)
    c.save(); c.translate(x, y); c.scale(1, 0.5); c.arc(0, 0, rnd.uniform(12, 26), math.pi * 1.1, math.pi * 1.9); c.restore()
    c.set_source_rgba(*hexc("#e08a3a", 0.35)); c.set_line_width(4); c.stroke()

# --- Pirogue ------------------------------------------------------------------
px, py, pl = 0.555 * W, HORIZON + 0.215 * H, 0.17 * W
def hull():
    c.move_to(px - pl / 2, py - 70)                       # proue relevée
    c.curve_to(px - pl * 0.40, py + 10, px - pl * 0.20, py + 45, px, py + 45)
    c.curve_to(px + pl * 0.25, py + 45, px + pl * 0.42, py + 10, px + pl / 2, py - 60)   # poupe
    c.curve_to(px + pl * 0.30, py - 8, px - pl * 0.30, py - 8, px - pl / 2, py - 70)
    c.close_path()
hull(); c.set_source_rgba(*hexc("#2a1208")); c.fill()
c.move_to(px - pl * 0.43, py - 36)
c.curve_to(px - pl * 0.2, py - 2, px + pl * 0.2, py - 2, px + pl * 0.43, py - 30)
c.set_source_rgba(*hexc("#c0702e", 0.85)); c.set_line_width(7); c.stroke()
c.save(); c.translate(0, 2 * (py + 45)); c.scale(1, -1); c.translate(0, 0)
c.save(); c.translate(px, py + 45); c.scale(1, 0.35); c.translate(-px, -(py + 45)); hull(); c.restore()
c.restore(); c.set_source_rgba(*hexc("#2a1208", 0.30)); c.fill()

# --- Oiseaux -------------------------------------------------------------------
for bx, by, s in ((0.55, 0.20, 34), (0.585, 0.17, 26), (0.61, 0.215, 30), (0.64, 0.19, 22), (0.52, 0.24, 20)):
    x, y = bx * W, by * H
    c.move_to(x - s, y - s * 0.2); c.curve_to(x - s * 0.5, y - s * 0.6, x - s * 0.15, y - s * 0.4, x, y)
    c.curve_to(x + s * 0.15, y - s * 0.4, x + s * 0.5, y - s * 0.6, x + s, y - s * 0.2)
    c.set_source_rgba(*hexc("#3a1a0c", 0.85)); c.set_line_width(5); c.stroke()

# --- Vignettage ---------------------------------------------------------------
vg = cairo.RadialGradient(W / 2, H / 2, 0.35 * W, W / 2, H / 2, 0.75 * W)
vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0.08, 0.03, 0.0, 0.45)
c.rectangle(0, 0, W, H); c.set_source(vg); c.fill()

surf.write_to_png(OUT)
print("OK", OUT)
