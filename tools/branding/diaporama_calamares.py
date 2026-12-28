#!/usr/bin/env python3
"""Génère le diaporama de l'installateur Calamares (ticket #21).

Usage : python3 tools/branding/diaporama_calamares.py
Sortie : config/includes.chroot/usr/share/terangaos/calamares/diapo-*.png + show.qml
"""
import math
import pathlib

try:
    import cairocffi as cairo
except ImportError:  # pragma: no cover
    import cairo

from PIL import Image

RACINE = pathlib.Path(__file__).resolve().parents[2]
EMBLEME = RACINE / "config/includes.chroot/usr/share/terangaos/branding/terangaos-emblem-light.png"
SORTIE = RACINE / "config/includes.chroot/usr/share/terangaos/calamares"
W, H = 800, 440

BRUN_FONCE = (0x1F / 255, 0x12 / 255, 0x08 / 255)
BRUN = (0x4A / 255, 0x2A / 255, 0x12 / 255)
CREME = (0xF5 / 255, 0xED / 255, 0xD8 / 255)
ORANGE = (0xF2 / 255, 0x8A / 255, 0x1E / 255)
VERT = (0x00 / 255, 0x85 / 255, 0x3F / 255)
JAUNE = (0xFD / 255, 0xEF / 255, 0x42 / 255)
ROUGE = (0xE3 / 255, 0x1B / 255, 0x23 / 255)

DIAPOS = [
    ("Bienvenue dans TérangaOS",
     "Une distribution Linux sénégalaise, basée sur Debian 13.",
     ["Stable et sûre, comme Debian", "Pensée pour le Sénégal et l'Afrique", "Libre : GPL-3.0, code ouvert"]),
    ("Un bureau simple et beau",
     "GNOME 48 aux couleurs « Djolof ».",
     ["Thème clair le jour, sombre le soir", "Menus Applications et Raccourcis", "Logiciels : des milliers d'applications"]),
    ("Fait pour chez nous",
     "Des outils pensés pour le quotidien au Sénégal.",
     ["Services sénégalais : Super + Alt + S", "Jours fériés du Sénégal", "Économie de données sur connexion limitée"]),
    ("Pour apprendre et créer",
     "Développement, cybersécurité, intelligence artificielle.",
     ["Python, Node.js, Git, Docker", "nmap, Wireshark, Metasploit (cyber)", "Ollama, Jupyter, PyTorch (full)"]),
    ("Toujours à jour",
     "Les correctifs de sécurité s'installent tout seuls.",
     ["Mises à jour automatiques de sécurité", "Paquets TérangaOS signés", "Aide : tapez « teranga-check »"]),
]


def etoile(c, cx, cy, r):
    c.move_to(cx, cy - r)
    for i in range(1, 10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.4
        c.line_to(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.close_path()
    c.set_source_rgb(*VERT)
    c.fill()


def texte(c, x, y, s, taille, couleur, poids=cairo.FONT_WEIGHT_NORMAL):
    c.select_font_face("Ubuntu", cairo.FONT_SLANT_NORMAL, poids)
    c.set_font_size(taille)
    c.set_source_rgb(*couleur)
    c.move_to(x, y)
    c.show_text(s)


def diapo(n, titre, sous_titre, points):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, *BRUN)
    g.add_color_stop_rgb(1, *BRUN_FONCE)
    c.set_source(g)
    c.paint()
    texte(c, 48, 86, titre, 34, CREME, cairo.FONT_WEIGHT_BOLD)
    texte(c, 48, 124, sous_titre, 18, ORANGE)
    for i, p in enumerate(points):
        y = 196 + i * 58
        c.set_source_rgb(*ORANGE)
        c.arc(60, y - 7, 6, 0, 2 * math.pi)
        c.fill()
        texte(c, 82, y, p, 21, CREME)
    for i, coul in enumerate((VERT, JAUNE, ROUGE)):
        c.rectangle(i * W / 3, H - 12, W / 3 + 0.5, 12)
        c.set_source_rgb(*coul)
        c.fill()
    etoile(c, W / 2, H - 6, 5.5)
    texte(c, W - 70, H - 26, f"{n} / {len(DIAPOS)}", 14, CREME)
    surf.flush()
    img = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    # emblème TérangaOS (croissant et baobab) à droite, en transparence
    emb = Image.open(EMBLEME).convert("RGBA")
    emb = emb.resize((round(emb.width * 190 / emb.height), 190), Image.LANCZOS)
    a = emb.getchannel("A").point(lambda v: v * 55 // 100)
    emb.putalpha(a)
    img.paste(emb, (W - emb.width - 36, 150), emb)
    img.save(SORTIE / f"diapo-{n}.png")


SHOW_QML = """/* TérangaOS — diaporama de l'installateur (généré par
   tools/branding/diaporama_calamares.py) */
import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    // Fond crème autour des images, comme le reste de l'installateur
    Rectangle {
        anchors.fill: parent
        color: "#F8EFE4"
        z: -1
    }

    Timer {
        interval: 12000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }
%s
    function onActivate() { }
    function onLeave() { }
}
"""

SLIDE_QML = """
    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-%d.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }
"""


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    for n, (t, s, p) in enumerate(DIAPOS, 1):
        diapo(n, t, s, p)
    (SORTIE / "show.qml").write_text(SHOW_QML % "".join(SLIDE_QML % n for n in range(1, len(DIAPOS) + 1)),
                                     encoding="utf-8")
    print("Diaporama :", SORTIE.relative_to(RACINE))


if __name__ == "__main__":
    main()
