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
    "accent-color": ("#b4560a", "#f5a14a"),
    "accent-bg-color": ("#d2660f", "#d2660f"),
    "accent-fg-color": ("#ffffff", "#ffffff"),
    "headerbar-bg-color": ("#ffffff", "#211d1f"),
    "headerbar-fg-color": ("#201a16", "#f3eee9"),
    "headerbar-backdrop-color": ("#faf8f5", "#1d1a1b"),
    "headerbar-border-color": ("#201a16", "#f3eee9"),
    "headerbar-shade-color": ("rgba(32,26,22,0.10)", "rgba(0,0,0,0.36)"),
    "window-bg-color": ("#faf8f5", "#211d1f"),
    "window-fg-color": ("#201a16", "#f3eee9"),
    "view-bg-color": ("#ffffff", "#1b1819"),
    "view-fg-color": ("#201a16", "#f3eee9"),
    "sidebar-bg-color": ("#f4f1ec", "#2a2527"),
    "sidebar-fg-color": ("#201a16", "#f3eee9"),
    "sidebar-backdrop-color": ("#f7f5f1", "#262224"),
    "secondary-sidebar-bg-color": ("#f7f5f1", "#262224"),
    "secondary-sidebar-fg-color": ("#201a16", "#f3eee9"),
    "card-bg-color": ("#ffffff", "rgba(255,255,255,0.07)"),
    "card-fg-color": ("#201a16", "#f3eee9"),
    "dialog-bg-color": ("#faf8f5", "#2a2527"),
    "dialog-fg-color": ("#201a16", "#f3eee9"),
    "popover-bg-color": ("#ffffff", "#322c2f"),
    "popover-fg-color": ("#201a16", "#f3eee9"),
    "overview-bg-color": ("#f4f1ec", "#2a2527"),
    "overview-fg-color": ("#201a16", "#f3eee9"),
}

REGLES = """
/* Barre de titre de la couleur de la fenêtre, et panneau latéral d'un seul tenant */
headerbar, .top-bar, toolbarview > .top-bar { background-image: none; box-shadow: none; }
/* Élément choisi dans les panneaux latéraux : orange doux, texte toujours lisible */
.navigation-sidebar > row:selected,
.sidebar-pane row:selected,
placessidebar row:selected {
  background-color: alpha(#e8791a, 0.24);
  color: inherit;
  font-weight: 600;
}
/* Boutons de fenêtre : symboles connus (réduire, agrandir, fermer), fermer en orange */
windowcontrols > button.close > image { background-color: #d2660f; color: #ffffff; }
windowcontrols > button.close:hover > image { background-color: #b4560a; }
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
    texte = ("/* TérangaOS — couleurs des applications GNOME, claires et sombres.\n"
             " * Généré par tools/branding/couleurs_fenetres.py : ne pas modifier à la main.\n"
             " * Relié depuis ~/.config/gtk-4.0/gtk.css par l'extension terangaos-shell. */\n:root {\n")
    texte += "".join(f"  --{nom}: {valeur(*c)};\n" for nom, c in COULEURS.items())
    SORTIE.write_text(texte + "}\n" + REGLES, encoding="utf-8")
    print(SORTIE)
