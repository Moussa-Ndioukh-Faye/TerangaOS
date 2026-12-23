#!/usr/bin/env python3
"""Icône « Accueil » TérangaOS : maison orange (style Yaru), SVG + PNG."""
import sys
import cairocffi as cairo

def draw(c, s):
    c.scale(s / 256, s / 256)
    # ombre douce
    c.set_source_rgba(0.2, 0.08, 0.02, 0.25)
    c.move_to(40, 222); c.line_to(216, 222); c.line_to(216, 230); c.line_to(40, 230); c.close_path(); c.fill()
    # corps de la maison
    g = cairo.LinearGradient(0, 110, 0, 222)
    g.add_color_stop_rgb(0, 0.98, 0.62, 0.20); g.add_color_stop_rgb(1, 0.90, 0.42, 0.08)
    c.new_path(); c.move_to(58, 120); c.line_to(198, 120); c.line_to(198, 206)
    c.curve_to(198, 216, 192, 222, 182, 222); c.line_to(74, 222); c.curve_to(64, 222, 58, 216, 58, 206); c.close_path()
    c.set_source(g); c.fill()
    # toit
    r = cairo.LinearGradient(0, 30, 0, 140)
    r.add_color_stop_rgb(0, 1.0, 0.72, 0.30); r.add_color_stop_rgb(1, 0.93, 0.50, 0.10)
    c.new_path(); c.move_to(128, 30); c.line_to(232, 124)
    c.curve_to(238, 130, 234, 140, 225, 140); c.line_to(31, 140)
    c.curve_to(22, 140, 18, 130, 24, 124); c.close_path()
    c.set_source(r); c.fill()
    # porte
    c.new_path(); c.move_to(108, 222); c.line_to(108, 172); c.curve_to(108, 160, 116, 154, 128, 154)
    c.curve_to(140, 154, 148, 160, 148, 172); c.line_to(148, 222); c.close_path()
    c.set_source_rgb(1.0, 0.93, 0.80); c.fill()

out = sys.argv[1] if len(sys.argv) > 1 else "."
for size in (16, 32, 48, 64, 128, 256, 512):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    draw(cairo.Context(surf), size)
    surf.write_to_png(f"{out}/accueil-{size}.png")
svg = cairo.SVGSurface(f"{out}/accueil.svg", 256, 256)
draw(cairo.Context(svg), 256); svg.finish()
print("OK")
