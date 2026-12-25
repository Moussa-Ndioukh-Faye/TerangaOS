#!/usr/bin/env python3
"""TérangaOS — logo « croissant et baobab » redessiné en vectoriel (cairo).

Produit : emblème seul, logo complet (emblème + TerangaOS + devise) en version
claire et sombre, en SVG et en PNG.
Usage : python3 logo_croissant.py dossier_de_sortie
"""
import math
import os
import random
import sys

import cairocffi as cairo

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

BROWN = (0x46 / 255, 0x22 / 255, 0x10 / 255)
BROWN_D = (0x3a / 255, 0x1b / 255, 0x0b / 255)
GOLD_L = (0xe8 / 255, 0xb2 / 255, 0x5c / 255)
GOLD_D = (0xc0 / 255, 0x80 / 255, 0x30 / 255)
ORANGE = (0xe0 / 255, 0x8a / 255, 0x1e / 255)
CREAM = (0xf5 / 255, 0xed / 255, 0xd8 / 255)


def emblem(c, light_bg=True):
    """Dessine l'emblème dans un carré 1000 × 1000."""
    rnd = random.Random(4)
    # --- croissant doré, ouvert vers la droite ------------------------------
    c.save()
    c.new_path()
    c.arc(470, 470, 390, 0, 2 * math.pi)
    c.clip()                                   # rester dans le grand cercle
    c.new_path()
    c.arc(470, 470, 390, 0, 2 * math.pi)
    c.new_sub_path()
    c.arc(610, 500, 360, 0, 2 * math.pi)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.LinearGradient(150, 100, 400, 800)
    g.add_color_stop_rgb(0, *GOLD_L)
    g.add_color_stop_rgb(1, *GOLD_D)
    c.set_source(g)
    c.fill()
    c.restore()

    # --- grande vague brune sous l'arbre, pointe vers la droite --------------
    c.new_path()
    c.move_to(95, 560)
    c.curve_to(200, 650, 360, 640, 520, 600)
    c.curve_to(680, 560, 830, 590, 950, 690)          # pointe
    c.curve_to(820, 650, 700, 690, 560, 760)
    c.curve_to(420, 830, 260, 850, 175, 790)
    c.curve_to(120, 730, 98, 650, 95, 560)
    c.close_path()
    c.set_source_rgb(*(BROWN if light_bg else GOLD_D))
    c.fill()
    # liseré clair entre le croissant et la vague
    c.new_path()
    c.move_to(190, 818)
    c.curve_to(330, 880, 520, 830, 640, 775)
    c.curve_to(760, 720, 860, 700, 945, 712)
    c.set_line_width(13)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*(CREAM if light_bg else GOLD_L))
    c.stroke()

    # --- baobab ---------------------------------------------------------------
    tx, ty = 610, 612            # pied du tronc
    c.new_path()
    c.move_to(tx - 78, ty)
    c.curve_to(tx - 50, ty - 70, tx - 46, ty - 170, tx - 36, ty - 262)
    c.line_to(tx + 30, ty - 262)
    c.curve_to(tx + 40, ty - 170, tx + 46, ty - 70, tx + 80, ty)
    c.close_path()
    c.set_source_rgb(*(BROWN_D if light_bg else CREAM))
    c.fill()
    top = ty - 255
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx, dy, w in ((-215, -70, 26), (-130, -110, 24), (-45, -128, 22), (40, -128, 22),
                      (125, -112, 24), (210, -72, 26)):
        c.new_path()
        c.move_to(tx - 3, top + 12)
        c.curve_to(tx + dx * 0.25, top - 25, tx + dx * 0.65, top + dy * 0.55, tx + dx, top + dy)
        c.set_line_width(w)
        c.stroke()
    # couronne large et plate en touffes, bord irrégulier
    cx, cy = tx, top - 128
    for _ in range(900):
        u = rnd.uniform(-1, 1)
        v = rnd.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        x = cx + u * 280
        y = cy + v * 52 - (1 - u * u) * 22
        r = rnd.uniform(9, 20)
        c.new_path()
        c.save(); c.translate(x, y); c.scale(1, 0.72); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.fill()
    for i in range(14):             # touffes qui dépassent sur les bords
        u = -1 + 2 * i / 13
        x = cx + u * 290 + rnd.uniform(-10, 10)
        y = cy + rnd.uniform(-10, 45) - (1 - u * u) * 22
        c.new_path(); c.save(); c.translate(x, y); c.scale(1, 0.7)
        c.arc(0, 0, rnd.uniform(14, 24), 0, 2 * math.pi); c.restore(); c.fill()


def etoile(c, cx, cy, r, col=(0, 0.52, 0.25)):
    """Étoile verte à cinq branches du drapeau du Sénégal."""
    c.new_path()
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.382
        a = -math.pi / 2 + k * math.pi / 5
        (c.move_to if k == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.close_path()
    c.set_source_rgb(*col)
    c.fill()


def wordmark(c, x, y, size, light_bg=True, tagline="Innover. Partager. Avancer."):
    """« TerangaOS » + devise, centrés sur x, ligne de base à y."""
    c.select_font_face("Ubuntu", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    t1, t2 = "Teranga", "OS"
    w1 = c.text_extents(t1)[4]
    w2 = c.text_extents(t2)[4]
    x0 = x - (w1 + w2) / 2
    c.move_to(x0, y)
    c.set_source_rgb(*(BROWN if light_bg else CREAM))
    c.show_text(t1)
    c.move_to(x0 + w1, y)
    c.set_source_rgb(*ORANGE)
    c.show_text(t2)
    if tagline:
        c.select_font_face("Ubuntu", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size * 0.36)
        tw = c.text_extents(tagline)[4]
        c.move_to(x - tw / 2, y + size * 0.62)
        c.set_source_rgb(*(BROWN if light_bg else CREAM))
        c.show_text(tagline)
        # trait courbe aux couleurs du Sénégal
        yy = y + size * 0.95
        for i, col in enumerate(((0, 0.52, 0.25), (0.99, 0.84, 0.0), (0.89, 0.11, 0.14))):
            c.new_path()
            c.move_to(x - tw * 0.42 + i * tw * 0.28, yy - i * 2)
            c.curve_to(x - tw * 0.30 + i * tw * 0.28, yy - 6 - i * 3, x - tw * 0.22 + i * tw * 0.28,
                       yy - 8 - i * 3, x - tw * 0.14 + i * tw * 0.28, yy - 9 - i * 4)
            c.set_source_rgb(*col)
            c.set_line_width(size * 0.05)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        # étoile verte au centre de la bande jaune, comme sur le drapeau
        p0 = (x - tw * 0.14, yy - 2)
        p1 = (x - tw * 0.02, yy - 9)
        p2 = (x + tw * 0.06, yy - 11)
        p3 = (x + tw * 0.14, yy - 13)
        mx = (p0[0] + 3 * p1[0] + 3 * p2[0] + p3[0]) / 8
        my = (p0[1] + 3 * p1[1] + 3 * p2[1] + p3[1]) / 8
        etoile(c, mx, my, size * 0.09)


def render(name, w, h, draw):
    for kind in ("svg", "png"):
        path = os.path.join(OUT, f"{name}.{kind}")
        surf = (cairo.SVGSurface(path, w, h) if kind == "svg"
                else cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h))
        c = cairo.Context(surf)
        draw(c)
        if kind == "png":
            surf.write_to_png(path)
        surf.finish()


# Emblème seul (icône), version claire pour les fonds sombres (barre du haut)
render("terangaos-emblem", 1000, 1000, lambda c: emblem(c, True))
render("terangaos-emblem-light", 1000, 1000, lambda c: emblem(c, False))


def full(light_bg, tagline):
    def d(c):
        c.save(); c.translate(150, 0); c.scale(0.70, 0.70); emblem(c, light_bg); c.restore()
        wordmark(c, 500, 870, 190, light_bg, tagline)
    return d

render("terangaos-logo-full", 1000, 1060, full(True, "Innover. Partager. Avancer."))
render("terangaos-logo-full-light", 1000, 1060, full(False, "Innover. Partager. Avancer."))
render("terangaos-logo-fierte", 1000, 1000, full(True, "Notre Linux, notre fierté"))
render("terangaos-logo-fierte-light", 1000, 1000, full(False, "Notre Linux, notre fierté"))


def wordmark_only(light_bg):
    def d(c):
        wordmark(c, 500, 190, 190, light_bg, "Innover. Partager. Avancer.")
    return d

render("terangaos-wordmark-light", 1000, 400, wordmark_only(False))
print("OK", OUT)
