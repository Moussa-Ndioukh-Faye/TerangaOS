#!/usr/bin/env python3
"""Génère les couleurs des fenêtres GTK 4 de TérangaOS (clair et sombre).

Un seul fichier sert aux deux modes : les applications ouvertes changent donc
de couleurs dès que l'on touche au bouton « Style sombre », sans être relancées.
GTK ne sait pas encore choisir une couleur selon le mode dans ce fichier. On se
sert d'une couleur de libadwaita que TérangaOS ne modifie pas,
--thumbnail-bg-color : blanche en mode clair, gris foncé en mode sombre. Chaque
couleur est calculée à partir d'elle.

Usage : tools/branding/couleurs_fenetres.py
"""
import pathlib
import re

SORTIE = pathlib.Path(__file__).parents[2] / "config/includes.chroot/usr/share/terangaos/gtk/gtk4.css"
REPERE_CLAIR, REPERE_SOMBRE = 0xFF, 0x39  # rouge de --thumbnail-bg-color dans chaque mode

# variable : (clair, sombre)
COULEURS = {
    "accent-color": ("#c2620a", "#f5a14a"),
    "accent-bg-color": ("#e07a1f", "#e07a1f"),
    "accent-fg-color": ("#ffffff", "#ffffff"),
    "headerbar-bg-color": ("#4a2a16", "#38200f"),
    "headerbar-fg-color": ("#fdf3e4", "#fdf3e4"),
    "headerbar-backdrop-color": ("#5c3820", "#2e1a0c"),
    "headerbar-border-color": ("#fdf3e4", "#fdf3e4"),
    "headerbar-shade-color": ("rgba(30,15,5,0.30)", "rgba(30,15,5,0.30)"),
    "window-bg-color": ("#f8efe4", "#24140a"),
    "window-fg-color": ("#33200f", "#f7e9d6"),
    "view-bg-color": ("#fdf7ef", "#1c0f07"),
    "view-fg-color": ("#33200f", "#f7e9d6"),
    "sidebar-bg-color": ("#efe0cf", "#2f1a0d"),
    "sidebar-fg-color": ("#33200f", "#f7e9d6"),
    "sidebar-backdrop-color": ("#f3e7d9", "#2a170b"),
    "secondary-sidebar-bg-color": ("#f3e7d9", "#2a170b"),
    "secondary-sidebar-fg-color": ("#33200f", "#f7e9d6"),
    "card-bg-color": ("#fffaf3", "rgba(255,225,185,0.07)"),
    "card-fg-color": ("#33200f", "#f7e9d6"),
    "dialog-bg-color": ("#f8efe4", "#2f1a0d"),
    "dialog-fg-color": ("#33200f", "#f7e9d6"),
    "popover-bg-color": ("#fffaf3", "#38200f"),
    "popover-fg-color": ("#33200f", "#f7e9d6"),
    "overview-bg-color": ("#efe0cf", "#2f1a0d"),
    "overview-fg-color": ("#33200f", "#f7e9d6"),
}

REGLES = """
/* Barre de titre brune, y compris au-dessus des panneaux latéraux */
headerbar, .top-bar, toolbarview > .top-bar {
  background-color: var(--headerbar-bg-color);
  background-image: none;
  color: #fdf3e4;
}
toolbarview > .top-bar headerbar { background: none; }
headerbar:backdrop { color: rgba(253, 243, 228, 0.75); }
/* Élément choisi dans les panneaux latéraux : orange plein */
.navigation-sidebar > row:selected,
.sidebar-pane row:selected,
placessidebar row:selected {
  background-color: #e07a1f;
  color: #ffffff;
}
"""


def composantes(couleur):
    if couleur.startswith("#"):
        return [int(couleur[i:i + 2], 16) for i in (1, 3, 5)] + [1.0]
    valeurs = [float(x) for x in re.findall(r"[\d.]+", couleur)]
    return valeurs if len(valeurs) == 4 else valeurs + [1.0]


def valeur(clair, sombre):
    if clair == sombre:
        return clair
    parties = []
    for c, s in zip(composantes(clair), composantes(sombre)):
        pente = (c - s) / (REPERE_CLAIR - REPERE_SOMBRE)
        parties.append(f"calc({s - pente * REPERE_SOMBRE:.4f} + r * {pente:.5f})" if pente else f"{s:g}")
    return "rgb(from var(--thumbnail-bg-color) {} {} {} / {})".format(*parties)


if __name__ == "__main__":
    texte = ("/* TérangaOS — couleurs des applications GNOME, claires (crème) et sombres (brun).\n"
             " * Généré par tools/branding/couleurs_fenetres.py : ne pas modifier à la main.\n"
             " * Relié depuis ~/.config/gtk-4.0/gtk.css par l'extension terangaos-shell. */\n:root {\n")
    texte += "".join(f"  --{nom}: {valeur(*c)};\n" for nom, c in COULEURS.items())
    SORTIE.write_text(texte + "}\n" + REGLES, encoding="utf-8")
    print(SORTIE)
