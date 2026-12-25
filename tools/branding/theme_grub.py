#!/usr/bin/env python3
"""Génère le thème GRUB TérangaOS (EF-06) et l'image de démarrage isolinux.

Usage (depuis la racine du dépôt, après modification du design) :
    python3 tools/branding/theme_grub.py

Dépendances : python3-cairo ou cairocffi, Pillow, grub-mkfont (paquet grub-common).
Sorties :
    config/includes.chroot/usr/share/grub/themes/terangaos/  (thème complet)
    config/bootloader/isolinux-splash.png                    (menu BIOS du live)
"""
import math
import pathlib
import subprocess

try:
    import cairocffi as cairo
except ImportError:  # pragma: no cover
    import cairo
from PIL import Image

RACINE = pathlib.Path(__file__).resolve().parents[2]
THEME = RACINE / "config/includes.chroot/usr/share/grub/themes/terangaos"
BOOT = RACINE / "config/bootloader"
LOGO = RACINE / "config/includes.chroot/usr/share/terangaos/branding/terangaos-logo-full-light.png"
POLICES = RACINE / "docs/documentation/commun/fonts"

BRUN_FONCE = (0x1F / 255, 0x12 / 255, 0x08 / 255)
BRUN = (0x4A / 255, 0x2A / 255, 0x12 / 255)
VERT = (0x00 / 255, 0x85 / 255, 0x3F / 255)
JAUNE = (0xFD / 255, 0xEF / 255, 0x42 / 255)
ROUGE = (0xE3 / 255, 0x1B / 255, 0x23 / 255)
ORANGE = (0xC8 / 255, 0x52 / 255, 0x00 / 255)


def etoile(c, cx, cy, r, couleur=VERT):
    c.move_to(cx, cy - r)
    for i in range(1, 10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.4
        c.line_to(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.close_path()
    c.set_source_rgb(*couleur)
    c.fill()


def tricolore(c, x, y, w, h):
    for i, coul in enumerate((VERT, JAUNE, ROUGE)):
        c.rectangle(x + i * w / 3, y, w / 3 + 0.5, h)
        c.set_source_rgb(*coul)
        c.fill()
    etoile(c, x + w / 2, y + h / 2 + h * 0.04, h * 0.48)


def fond(w, h, logo_h, logo_y, bande_h):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    c = cairo.Context(surf)
    g = cairo.RadialGradient(w / 2, h * 0.35, 0, w / 2, h * 0.35, max(w, h) * 0.75)
    g.add_color_stop_rgb(0, *BRUN)
    g.add_color_stop_rgb(1, *BRUN_FONCE)
    c.set_source(g)
    c.paint()
    # motif discret de points (pagne)
    c.set_source_rgba(1, 0.85, 0.5, 0.05)
    pas = max(w // 48, 12)
    for yy in range(pas // 2, h, pas):
        for xx in range(pas // 2 + (yy // pas % 2) * pas // 2, w, pas):
            c.arc(xx, yy, max(w / 1100, 0.8), 0, 2 * math.pi)
            c.fill()
    tricolore(c, 0, h - bande_h, w, bande_h)
    surf.flush()
    img = Image.frombuffer("RGBA", (w, h), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    logo = Image.open(LOGO).convert("RGBA")
    lw = round(logo.width * logo_h / logo.height)
    logo = logo.resize((lw, logo_h), Image.LANCZOS)
    img.paste(logo, ((w - lw) // 2, logo_y), logo)
    return img


def selection():
    """Fond de l'entrée sélectionnée, en 9 morceaux (select_*.png)."""
    t, r = 48, 12
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, t, t)
    c = cairo.Context(surf)
    c.new_sub_path()
    for (cx, cy, a) in ((t - r, r, -90), (t - r, t - r, 0), (r, t - r, 90), (r, r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()
    c.set_source_rgba(*ORANGE, 0.88)
    c.fill_preserve()
    c.set_source_rgba(*JAUNE, 0.9)
    c.set_line_width(2)
    c.stroke()
    surf.flush()
    img = Image.frombuffer("RGBA", (t, t), bytes(surf.get_data()), "raw", "BGRA", 0, 1)
    # cairo stocke en alpha prémultiplié : on le défait
    px = img.load()
    for y in range(t):
        for x in range(t):
            b, g, rr, a = img.getpixel((x, y))[2], img.getpixel((x, y))[1], img.getpixel((x, y))[0], img.getpixel((x, y))[3]
            if a:
                px[x, y] = (min(255, rr * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    coupes = {"nw": (0, 0, r, r), "n": (r, 0, t - r, r), "ne": (t - r, 0, t, r),
              "w": (0, r, r, t - r), "c": (r, r, t - r, t - r), "e": (t - r, r, t, t - r),
              "sw": (0, t - r, r, t), "s": (r, t - r, t - r, t), "se": (t - r, t - r, t, t)}
    for nom, boite in coupes.items():
        img.crop(boite).save(THEME / f"select_{nom}.png")


def polices():
    # Noms obtenus (ceux de theme.txt) : « Ubuntu Regular 16 », « Ubuntu Bold 20 »…
    # La graisse « Bold » vient de Ubuntu Medium épaissi par grub-mkfont (-b).
    for fichier, famille, gras, taille in (("Ubuntu-R.ttf", "Ubuntu", False, 16),
                                          ("Ubuntu-R.ttf", "Ubuntu", False, 20),
                                          ("Ubuntu-M.ttf", "Ubuntu", True, 20),
                                          ("Ubuntu-M.ttf", "Ubuntu", True, 26),
                                          ("UbuntuMono-R.ttf", "Ubuntu Mono", False, 16)):
        sortie = THEME / f"{famille.lower().replace(' ', '')}-{'bold' if gras else 'regular'}-{taille}.pf2"
        cmd = ["grub-mkfont", "-n", famille, "-s", str(taille), "-o", str(sortie), str(POLICES / fichier)]
        if gras:
            cmd.insert(1, "-b")
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


def main():
    THEME.mkdir(parents=True, exist_ok=True)
    BOOT.mkdir(parents=True, exist_ok=True)
    fond(1920, 1080, 230, 150, 26).save(THEME / "background.png")
    fond(640, 480, 92, 34, 12).save(BOOT / "isolinux-splash.png")
    selection()
    polices()
    print("Thème GRUB généré dans", THEME.relative_to(RACINE))


if __name__ == "__main__":
    main()
