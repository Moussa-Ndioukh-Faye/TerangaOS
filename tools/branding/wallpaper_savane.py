#!/usr/bin/env python3
"""TérangaOS — fond d'écran original « Savane aux baobabs » (dessin procédural).

Aucune image externe : ciel, nuages, baobabs et savane sont générés.
Usage : python3 wallpaper_savane.py sortie.jpg [graine] [violette|doree]

« violette » : crépuscule violet ; « doree » : coucher de soleil doré, baobab
feuillu (fond par défaut depuis TérangaOS 1.2).
"""
import math
import random
import sys

import cairocffi as cairo
import cv2
import numpy as np

W, H = 3840, 2160
HORIZON = 0.72 * H
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 21
DOREE = len(sys.argv) > 3 and sys.argv[3] == "doree"
SUN = (0.655 * W, HORIZON - 0.062 * H) if DOREE else (0.80 * W, HORIZON - 0.012 * H)
OUT = sys.argv[1] if len(sys.argv) > 1 else "terangaos-savane-4k.jpg"
rnd = random.Random(SEED)
nrng = np.random.default_rng(SEED)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


# ----------------------------------------------------------------------------
# 1. Ciel + nuages (numpy, à quart de résolution puis agrandi)
# ----------------------------------------------------------------------------
w4, h4 = W // 4, H // 4
y = np.linspace(0, 1, h4)[:, None]
stops = [(0.00, (52, 36, 92)), (0.28, (122, 54, 120)), (0.50, (206, 78, 104)),
         (0.66, (240, 120, 52)), (0.72, (255, 176, 82)), (1.00, (255, 196, 110))]
if DOREE:
    stops = [(0.00, (214, 142, 84)), (0.22, (232, 164, 100)), (0.45, (246, 186, 118)),
             (0.62, (253, 205, 134)), (0.72, (255, 218, 150)), (1.00, (255, 218, 150))]
sky = np.zeros((h4, w4, 3), np.float32)
for (o0, c0), (o1, c1) in zip(stops, stops[1:]):
    m = ((y >= o0) & (y <= o1)).astype(np.float32)
    t = np.clip((y - o0) / max(o1 - o0, 1e-6), 0, 1)
    for k in range(3):
        sky[..., k] += m[:, 0:1] * (c0[k] + (c1[k] - c0[k]) * t)[:, 0:1]
# halo du soleil
yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
d = np.sqrt(((xx - SUN[0] / 4) / 1.0) ** 2 + ((yy - SUN[1] / 4) * 1.6) ** 2)
glow = np.exp(-d / (0.18 * w4))[..., None]
sky = sky * (1 - 0.55 * glow) + np.array([255, 226, 160], np.float32) * 0.55 * glow


def fractal_noise(h, w, octaves=6, stretch=4.0):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        sh, sw = max(2, int(3 * stretch * 2 ** o)), max(2, int(3 * 2 ** o))
        n = nrng.random((sh, sw)).astype(np.float32)
        out += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.55
    return out / tot


n = fractal_noise(h4, w4)
band = np.clip(1 - np.abs(y - 0.42) / 0.36, 0, 1)        # nuages au milieu du ciel
cloud = np.clip((n - 0.52) * 3.2, 0, 1) * band
cloud = cv2.GaussianBlur(cloud, (0, 0), 1.2)
# côté éclairé (vers le soleil) / côté ombre
lit = np.clip(1 - d / (0.9 * w4), 0, 1)[..., None]
col_lit = np.array([255, 214, 160] if DOREE else [255, 170, 110], np.float32)
col_dark = np.array([188, 112, 72] if DOREE else [96, 44, 86], np.float32)
shade = np.clip(cv2.GaussianBlur(cloud, (0, 0), 3) - cloud * 0.6, 0, 1)[..., None]
ccol = col_lit * (0.35 + 0.65 * lit) + col_dark * (1 - lit) * 0.9
ccol = ccol * (1 - 0.6 * shade) + col_dark * 0.6 * shade
sky = sky * (1 - 0.85 * cloud[..., None]) + ccol * 0.85 * cloud[..., None]
sky = np.clip(sky, 0, 255).astype(np.uint8)
sky = cv2.resize(sky, (W, H), interpolation=cv2.INTER_CUBIC)

# ----------------------------------------------------------------------------
# 2. Dessin vectoriel (cairo) par-dessus le ciel
# ----------------------------------------------------------------------------
argb = np.zeros((H, W, 4), np.uint8)
argb[..., 0] = sky[..., 2]
argb[..., 1] = sky[..., 1]
argb[..., 2] = sky[..., 0]
argb[..., 3] = 255
buf = bytearray(argb.tobytes())
surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H, W * 4)
c = cairo.Context(surf)

# soleil
c.arc(SUN[0], SUN[1], 0.020 * W, 0, 2 * math.pi)
c.set_source_rgba(*hexc("#fffbe6" if DOREE else "#fff4d6")); c.fill()

# collines lointaines
def ridge(base, amp, col, seed, steps=14):
    r = random.Random(seed)
    pts = [(i * W / steps, base - r.uniform(0.1, 1.0) * amp) for i in range(steps + 1)]
    c.move_to(0, H); c.line_to(*pts[0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        c.curve_to(mx, y0, mx, y1, x1, y1)
    c.line_to(W, H); c.close_path(); c.set_source_rgba(*hexc(col)); c.fill()

if DOREE:
    ridge(HORIZON - 0.020 * H, 0.050 * H, "#dda06a", 12, 7)
    ridge(HORIZON - 0.010 * H, 0.030 * H, "#c07f4b", 4)
    # village au loin, dans la brume
    v = random.Random(8)
    for _ in range(150):
        x = (0.50 + 0.36 * v.random()) * W
        l, h = v.uniform(12, 34), v.uniform(8, 40)
        c.rectangle(x, HORIZON - 0.016 * H - h, l, h + 0.03 * H)
        c.set_source_rgba(*hexc(v.choice(("#e2a872", "#cf915c", "#b97a48", "#f0bd88")), 0.9)); c.fill()
    ridge(HORIZON + 0.002 * H, 0.016 * H, "#94562c", 9)
else:
    ridge(HORIZON - 0.004 * H, 0.028 * H, "#9a4a52", 4)
    ridge(HORIZON + 0.004 * H, 0.016 * H, "#6e3238", 9)


# --- baobab procédural --------------------------------------------------------
def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3*u*u*t * p1[0] + 3*u*t*t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3*u*u*t * p1[1] + 3*u*t*t * p2[1] + t**3 * p3[1])


def tapered(p0, p1, p2, p3, w0, w1, col, steps=None):
    """Branche effilée : polygone le long d'une courbe de Bézier."""
    steps = steps or max(6, int(math.dist(p0, p3) / 6))
    left, right = [], []
    prev = bez(p0, p1, p2, p3, 0)
    for i in range(steps + 1):
        t = i / steps
        x, y = bez(p0, p1, p2, p3, t)
        nx, ny = bez(p0, p1, p2, p3, min(1, t + 1e-3))
        dx, dy = nx - x, ny - y
        if abs(dx) + abs(dy) < 1e-9:
            dx, dy = x - prev[0], y - prev[1]
        L = math.hypot(dx, dy) or 1
        ox, oy = -dy / L, dx / L
        hw = (w0 + (w1 - w0) * t) / 2
        left.append((x + ox * hw, y + oy * hw)); right.append((x - ox * hw, y - oy * hw))
        prev = (x, y)
    c.move_to(*left[0])
    for p in left[1:]:
        c.line_to(*p)
    for p in reversed(right):
        c.line_to(*p)
    c.close_path(); c.set_source_rgba(*col); c.fill()


FEUILLES = None      # liste où noter le bout des rameaux, pour y poser le feuillage


def twigs(x, y, ang, length, width, depth, col, r):
    if depth == 0 or width < 0.9:
        return
    a = ang + r.uniform(-0.35, 0.35)
    ex, ey = x + math.cos(a) * length, y - math.sin(a) * length
    bend = r.uniform(-0.25, 0.25)
    p1 = (x + math.cos(a + bend) * length * 0.4, y - math.sin(a + bend) * length * 0.4)
    p2 = (x + math.cos(a - bend) * length * 0.7, y - math.sin(a - bend) * length * 0.7)
    tapered((x, y), p1, p2, (ex, ey), width, width * 0.62, col, steps=8)
    if FEUILLES is not None and depth <= 4:
        FEUILLES.append((ex, ey))
    n = 2 if r.random() < 0.7 else 3
    for k in range(n):
        spread = r.uniform(0.25, 0.65) * (1 if k % 2 == 0 else -1)
        # légère tendance à monter, comme les rameaux de baobab
        na = a + spread + (math.pi / 2 - a) * 0.12
        twigs(ex, ey, na, length * r.uniform(0.62, 0.80), width * 0.62, depth - 1, col, r)


def baobab(bx, by, scale, col, seed, rim=None, detail=7):
    r = random.Random(seed)
    tw, th = 300 * scale, 900 * scale        # largeur à la base / hauteur du tronc
    top = by - th
    # tronc : base évasée, renflement, rétrécissement sous les branches
    c.move_to(bx - tw * 0.78, by + 8 * scale)
    c.curve_to(bx - tw * 0.50, by - th * 0.05, bx - tw * 0.56, by - th * 0.55, bx - tw * 0.30, top)
    c.line_to(bx + tw * 0.28, top)
    c.curve_to(bx + tw * 0.54, by - th * 0.55, bx + tw * 0.48, by - th * 0.05, bx + tw * 0.82, by + 8 * scale)
    c.close_path()
    c.set_source_rgba(*col); c.fill_preserve()
    if rim:   # lumière rasante du côté du soleil
        g = cairo.LinearGradient(bx - tw * 0.2, 0, bx + tw * 0.6, 0)
        g.add_color_stop_rgba(0, *rim[:3], 0); g.add_color_stop_rgba(1, *rim[:3], rim[3])
        c.set_source(g); c.fill()
        for _ in range(int(30 * scale) + 4):       # écorce
            x = bx + r.uniform(-0.40, 0.40) * tw; y0 = by - r.uniform(0.0, 0.8) * th
            if DOREE:
                x, y0 = bx + r.uniform(-0.25, 0.25) * tw, by - r.uniform(0.0, 0.72) * th
            c.move_to(x, y0)
            c.curve_to(x + r.uniform(-8, 8) * scale, y0 - 60 * scale, x + r.uniform(-8, 8) * scale,
                       y0 - 120 * scale, x + r.uniform(-10, 10) * scale, y0 - r.uniform(100, 260) * scale)
            c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3 * scale); c.stroke()
    else:
        c.new_path()
    # branches maîtresses épaisses, très étalées
    limbs = ((2.85, 0.95, 0.34), (2.35, 0.80, 0.30), (1.85, 0.75, 0.30),
             (1.30, 0.75, 0.30), (0.80, 0.80, 0.30), (0.30, 0.95, 0.34))
    for ang, ln, wf in limbs:
        ang += r.uniform(-0.12, 0.12)
        L = ln * th * 0.62
        x0 = bx + math.cos(ang) * tw * 0.16
        y0 = top + 30 * scale
        ex = x0 + math.cos(ang) * L
        ey = y0 - math.sin(ang) * L * 0.75 - 0.10 * th
        p1 = (x0 + math.cos(ang) * L * 0.35, y0 - 0.12 * th)
        p2 = (x0 + math.cos(ang) * L * 0.75, ey + 0.08 * th)
        tapered((x0, y0), p1, p2, (ex, ey), wf * tw, wf * tw * 0.35, col)
        end_ang = math.atan2(-(ey - p2[1]), ex - p2[0])
        for k in range(3):
            twigs(ex, ey, end_ang + (k - 1) * 0.6, 0.16 * th, wf * tw * 0.30, detail, col, r)


def feuillage(points, bx, seed):
    """Bouquets de petites feuilles au bout des rameaux, dorés du côté du soleil."""
    r = random.Random(seed)
    haut = min(p[1] for p in points)
    bas = max(p[1] for p in points)
    for passe, (taille, teintes) in enumerate(((1.0, ("#33190a", "#40210c")), (0.8, ("#5c3311", "#6e4015")),
                                               (0.55, ("#a5661f", "#c07c2a", "#e29b40")))):
        for x, y in points:
            lumiere = 0.35 + 0.4 * (x > bx) + 0.35 * (1 - (y - haut) / (bas - haut))
            if passe == 2 and r.random() > lumiere * 0.62:
                continue
            for _ in range(5):
                fx, fy = x + r.gauss(0, 24), y + r.gauss(0, 13) - 7 * passe
                c.save(); c.translate(fx, fy); c.rotate(r.uniform(-0.5, 0.5)); c.scale(1, 0.55)
                c.arc(0, 0, r.uniform(4, 13) * taille, 0, 2 * math.pi); c.restore()
                c.set_source_rgba(*hexc(r.choice(teintes), 0.92)); c.fill()


# baobabs lointains (plus clairs : perspective atmosphérique)
for bx, s, colr in ((0.06, 0.16, "#5a2a34"), (0.13, 0.10, "#6a3038"), (0.60, 0.12, "#5e2c36"),
                    (0.70, 0.22, "#4a2230"), (0.92, 0.14, "#5a2a34"), (0.98, 0.09, "#6a3038")):
    if DOREE:
        colr = {"#6a3038": "#a8683a", "#5a2a34": "#8d5229", "#5e2c36": "#8d5229", "#4a2230": "#754020"}[colr]
    baobab(bx * W, HORIZON + 0.010 * H, s, hexc(colr), int(bx * 1000), detail=5)

# savane : sol en dégradé
g = cairo.LinearGradient(0, HORIZON, 0, H)
SOL = ((0, "#a8642c"), (0.20, "#824617"), (0.55, "#4d280e"), (1, "#241105")) if DOREE else (
    (0, "#7a3e26"), (0.18, "#5e2e18"), (0.55, "#2e160b"), (1, "#140904"))
for off, col in SOL:
    g.add_color_stop_rgba(off, *hexc(col))
c.rectangle(0, HORIZON + 0.006 * H, W, H); c.set_source(g); c.fill()
# reflets dorés sur les herbes vers le soleil
for _ in range(2600):
    t = rnd.random() ** 1.3
    yb = HORIZON + 0.01 * H + t * (H - HORIZON)
    x = rnd.uniform(0, W)
    h = (6 + 70 * t) * rnd.uniform(0.6, 1.3)
    near_sun = max(0, 1 - abs(x - SUN[0]) / (0.6 * W))
    col = hexc("#e8a050", 0.25 + 0.45 * near_sun * (1 - t)) if rnd.random() < 0.5 else hexc("#2a1208", 0.7)
    c.set_source_rgba(*col); c.set_line_width(1.2 + 2.5 * t)
    c.move_to(x, yb); c.curve_to(x, yb - h * 0.5, x + rnd.uniform(-6, 6), yb - h, x + rnd.uniform(-16, 16), yb - h)
    c.stroke()
# buissons
for _ in range(90 if DOREE else 26):
    x = rnd.uniform(0, W); t = rnd.random() ** 2.5
    yb = HORIZON + 0.012 * H + t * 0.12 * H; s = 10 + 40 * t
    for _ in range(7):
        c.save(); c.translate(x + rnd.uniform(-s, s), yb - rnd.uniform(0, s * 0.6)); c.scale(1, 0.6)
        c.arc(0, 0, rnd.uniform(0.4, 0.8) * s, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*hexc(rnd.choice(("#4a260c", "#653611", "#7d4715")) if DOREE else "#24100a", 0.9)); c.fill()

# grand baobab au premier plan
if DOREE:
    FEUILLES = []
    baobab(0.37 * W, HORIZON + 0.15 * H, 1.0, hexc("#4a240f"), SEED, rim=hexc("#f0a050", 0.62), detail=7)
    # le haut du tronc se fond dans les branches
    g = cairo.LinearGradient(0, HORIZON + 0.15 * H - 960, 0, HORIZON + 0.15 * H - 640)
    g.add_color_stop_rgba(0, *hexc("#4a240f")); g.add_color_stop_rgba(1, *hexc("#4a240f", 0))
    bx, by = 0.37 * W, HORIZON + 0.15 * H
    c.move_to(bx - 116, by - 640); c.line_to(bx - 90, by - 960); c.line_to(bx + 84, by - 960); c.line_to(bx + 112, by - 640)
    c.close_path(); c.set_source(g); c.fill()
    feuillage(FEUILLES, 0.37 * W, SEED)
else:
    baobab(0.33 * W, HORIZON + 0.17 * H, 1.02, hexc("#1f0e09"), SEED, rim=hexc("#d8743a", 0.28), detail=7)

# herbes au premier plan, devant le pied du grand baobab
for _ in range(900):
    x = rnd.uniform(0.18 * W, 0.50 * W)
    yb = HORIZON + 0.17 * H + rnd.uniform(-0.01, 0.06) * H
    h = rnd.uniform(25, 90)
    c.set_source_rgba(*(hexc("#e8a050", 0.35) if rnd.random() < 0.35 else hexc("#1a0c06", 0.9)))
    c.set_line_width(rnd.uniform(1.5, 3.5))
    c.move_to(x, yb); c.curve_to(x, yb - h * 0.5, x + rnd.uniform(-6, 6), yb - h, x + rnd.uniform(-18, 18), yb - h)
    c.stroke()

# oiseaux
for bx, by, s in ((0.66, 0.30, 26), (0.69, 0.27, 20), (0.72, 0.32, 22), (0.75, 0.29, 16)):
    x, y0 = bx * W, (by + (0.17 if DOREE else 0)) * H
    c.move_to(x - s, y0 - s * 0.2); c.curve_to(x - s * 0.5, y0 - s * 0.6, x - s * 0.15, y0 - s * 0.4, x, y0)
    c.curve_to(x + s * 0.15, y0 - s * 0.4, x + s * 0.5, y0 - s * 0.6, x + s, y0 - s * 0.2)
    c.set_source_rgba(*hexc("#2a1220", 0.85)); c.set_line_width(4); c.stroke()

# vignettage
vg = cairo.RadialGradient(W / 2, H * 0.55, 0.30 * W, W / 2, H * 0.55, 0.78 * W)
vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0.06, 0.02, 0.02, 0.30 if DOREE else 0.55)
c.rectangle(0, 0, W, H); c.set_source(vg); c.fill()

surf.flush()
argb = np.frombuffer(buf, np.uint8).reshape(H, W, 4)
out = argb[..., [2, 1, 0]].copy()
# léger grain photographique
grain = nrng.normal(0, 3.0, (H // 2, W // 2)).astype(np.float32)
grain = cv2.resize(grain, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
out = np.clip(out.astype(np.float32) + grain, 0, 255).astype(np.uint8)
cv2.imwrite(OUT, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("OK", OUT)
