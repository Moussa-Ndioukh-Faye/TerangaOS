#!/usr/bin/env python3
"""TérangaOS — dessine les icônes des applications (tuile en dégradé, symbole blanc).

Usage : tools/icones/generer.py <dossier assets/fill de @phosphor-icons/core>
        (npm install @phosphor-icons/core — symboles Phosphor, licence MIT)

Écrit les SVG dans le thème « TerangaOS » et, pour nos propres applications,
dans « hicolor » afin qu'elles gardent leur icône avec un autre thème.
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent.parent
ICONES = RACINE / "config/includes.chroot/usr/share/icons"

# Couleurs : haut et bas du dégradé
ORANGE, ROUGE, ROSE = ("#ffa63d", "#e8590c"), ("#ff7b6b", "#d6293e"), ("#ff85b3", "#cf2f74")
JAUNE, VERT, SARCELLE = ("#ffd043", "#f08c00"), ("#4fd07f", "#16834a"), ("#38d0c4", "#0b7f86")
CIEL, BLEU, VIOLET = ("#5cc3ff", "#1577d4"), ("#6596ff", "#2b4fd0"), ("#a78bff", "#6235cf")
GRIS, NUIT, BRUN = ("#93a1b5", "#4d5b70"), ("#4b566b", "#1b2230"), ("#a8683a", "#5b2e13")

# nom de l'icône : (symbole Phosphor, couleurs)
SYSTEME = {
    "org.gnome.Console": ("terminal", NUIT),
    "org.gnome.Settings": ("gear-six", GRIS),
    "org.gnome.Software": ("bag", CIEL),
    "org.gnome.TextEditor": ("note-pencil", JAUNE),
    "org.gnome.Calculator": ("calculator", GRIS),
    "org.gnome.Calendar": ("calendar-dots", ROUGE),
    "org.gnome.Contacts": ("address-book", VERT),
    "org.gnome.Evince": ("file-pdf", ROUGE),
    "org.gnome.Loupe": ("image", CIEL),
    "org.gnome.Totem": ("film-strip", VIOLET),
    "org.gnome.Snapshot": ("camera", ROSE),
    "org.gnome.clocks": ("clock", NUIT),
    "org.gnome.Weather": ("cloud-sun", CIEL),
    "org.gnome.Maps": ("map-pin", VERT),
    "org.gnome.Characters": ("smiley", JAUNE),
    "org.gnome.Connections": ("monitor", SARCELLE),
    "org.gnome.DiskUtility": ("hard-drives", GRIS),
    "org.gnome.FileRoller": ("file-zip", BRUN),
    "org.gnome.Logs": ("list-magnifying-glass", GRIS),
    "org.gnome.SystemMonitor": ("pulse", VERT),
    "org.gnome.baobab": ("chart-pie-slice", ORANGE),
    "org.gnome.font-viewer": ("text-aa", VIOLET),
    "org.gnome.tweaks": ("sliders-horizontal", SARCELLE),
    "org.gnome.Yelp": ("question", CIEL),
    "org.gnome.SimpleScan": ("scan", SARCELLE),
    "com.mattjakeman.ExtensionManager": ("puzzle-piece", VIOLET),
    "multimedia-volume-control": ("speaker-high", ROSE),
    "mpv": ("play-circle", VIOLET),
    "btop": ("chart-bar", NUIT),
    "htop": ("chart-line-up", NUIT),
    "gvim": ("keyboard", VERT),
    "zenmap": ("eye", SARCELLE),
    "geany": ("pencil-line", JAUNE),
    "org.gnome.gitg": ("git-commit", ORANGE),
    "org.gnome.Meld": ("git-diff", VERT),
    "org.gnome.meld": ("git-diff", VERT),
    "sqlitebrowser": ("database", SARCELLE),
}
ALIAS = {
    "org.gnome.Console": ["utilities-terminal"],
    "org.gnome.Settings": ["preferences-system", "gnome-control-center"], "org.gnome.Yelp": ["help-browser", "yelp-icon"],
    "org.gnome.TextEditor": ["accessories-text-editor"], "org.gnome.SimpleScan": ["simple-scan", "scanner"],
    "org.gnome.SystemMonitor": ["utilities-system-monitor"],
    "org.gnome.FileRoller": ["file-roller"],
}
TERANGA = {
    "teranga-accueil": ("house-line", ORANGE),
    "teranga-atelier": ("toolbox", ORANGE),
    "teranga-guide": ("question", CIEL),
    "teranga-economie": ("cell-signal-medium", SARCELLE),
    "teranga-installer": ("download-simple", VERT),
    "teranga-windows": ("app-window", BLEU),
    # Logiciels proposés par l'Atelier, avant leur installation
    "teranga-bureautique": ("files", BLEU),
    "teranga-video": ("film-slate", ORANGE),
    "teranga-courrier": ("envelope-simple", CIEL),
    "teranga-photo": ("palette", ROSE),
    "teranga-code": ("code", BLEU),
    "teranga-editeur": ("pencil-line", JAUNE),
    "teranga-base": ("database", SARCELLE),
    "teranga-historique": ("git-commit", ORANGE),
    "teranga-comparer": ("git-diff", VERT),
    "teranga-android": ("device-mobile", VERT),
    "teranga-java": ("coffee", ROUGE),
    "teranga-api": ("plugs-connected", VIOLET),
    # Développement
    "teranga-python": ("file-py", BLEU),
    "teranga-node": ("file-js", VERT),
    "teranga-docker": ("shipping-container", CIEL),
    "teranga-git": ("git-branch", ROUGE),
    "teranga-c": ("file-cpp", BLEU),
    "teranga-postgresql": ("database", BLEU),
    "teranga-redis": ("stack", ROUGE),
    # Cybersécurité
    "teranga-reseau": ("network", SARCELLE),
    "teranga-capture": ("wave-sine", BLEU),
    "teranga-mots-de-passe": ("password", ROUGE),
    "teranga-force-brute": ("lock-key-open", ROUGE),
    "teranga-sql": ("database", ROUGE),
    "teranga-web": ("globe-hemisphere-west", VIOLET),
    "teranga-wifi": ("wifi-high", CIEL),
    "teranga-binaire": ("binary", NUIT),
    "teranga-cache": ("eye-slash", VIOLET),
    "teranga-metasploit": ("bug-beetle", ROUGE),
    "teranga-debogueur": ("bug", NUIT),
    # Intelligence artificielle
    "teranga-jupyter": ("notebook", ORANGE),
    "teranga-ia": ("brain", VIOLET),
    "teranga-modele": ("chat-circle-dots", SARCELLE),
}

MODELE = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
<defs>
<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haut}"/><stop offset="1" stop-color="{bas}"/></linearGradient>
<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<rect x="8" y="12" width="112" height="112" rx="28" fill="#1b0d04" fill-opacity=".22"/>
<rect x="8" y="8" width="112" height="112" rx="28" fill="url(#f)"/>
<rect x="9" y="9" width="110" height="110" rx="27" fill="none" stroke="url(#r)" stroke-width="2"/>
<g transform="translate(28 31) scale(.28125)" fill="{bas}" fill-opacity=".55">{trace}</g>
<g transform="translate(28 28) scale(.28125)" fill="#fff">{trace}</g>
</svg>
"""

# Deux dessins que tout le monde reconnaît sans lire : le dossier et le drapeau
DOSSIER = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
<defs>
<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0a21c"/><stop offset="1" stop-color="#d98206"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd76a"/><stop offset="1" stop-color="#fdb52f"/></linearGradient>
</defs>
<rect x="8" y="42" width="112" height="76" rx="12" fill="#1b0d04" fill-opacity=".2"/>
<path d="M8 30a12 12 0 0 1 12-12h26a12 12 0 0 1 9 4l9 10h44a12 12 0 0 1 12 12v50H8z" fill="url(#a)"/>
<rect x="8" y="42" width="112" height="72" rx="12" fill="url(#b)"/>
<path d="M20 43h88" stroke="#fff" stroke-opacity=".65" stroke-width="2" stroke-linecap="round"/>
</svg>
"""
DRAPEAU = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
<defs><clipPath id="c"><rect x="8" y="8" width="112" height="112" rx="28"/></clipPath></defs>
<rect x="8" y="12" width="112" height="112" rx="28" fill="#1b0d04" fill-opacity=".22"/>
<g clip-path="url(#c)"><path d="M8 8h38v112H8z" fill="#00853f"/><path d="M45 8h38v112H45z" fill="#fdef42"/><path d="M83 8h37v112H83z" fill="#e31b23"/></g>
<path d="M64 46l4.300 13.100h13.800l-11.200 8.100 4.300 13.100L64 72.200l-11.200 8.100 4.300-13.100-11.200-8.100h13.800z" fill="#00853f"/>
<rect x="9" y="9" width="110" height="110" rx="27" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>
</svg>
"""


def dessiner(source, symbole, couleurs):
    svg = (source / f"{symbole}-fill.svg").read_text(encoding="utf-8")
    trace = "".join(re.findall(r'<path d="[^"]+"/>', svg))
    assert trace, symbole
    return MODELE.format(haut=couleurs[0], bas=couleurs[1], trace=trace)


def main():
    source = Path(sys.argv[1])
    theme, commun = ICONES / "TerangaOS/scalable/apps", ICONES / "hicolor/scalable/apps"
    theme.mkdir(parents=True, exist_ok=True)
    for nom, (symbole, couleurs) in SYSTEME.items():
        for sortie in [nom, *ALIAS.get(nom, [])]:
            (theme / f"{sortie}.svg").write_text(dessiner(source, symbole, couleurs), encoding="utf-8")
    for nom, (symbole, couleurs) in TERANGA.items():
        (commun / f"{nom}.svg").write_text(dessiner(source, symbole, couleurs), encoding="utf-8")
    for nom in ("org.gnome.Nautilus", "system-file-manager"):
        (theme / f"{nom}.svg").write_text(DOSSIER, encoding="utf-8")
    (commun / "teranga-services.svg").write_text(DRAPEAU, encoding="utf-8")
    print(f"{len(SYSTEME) + len(TERANGA) + 3} icônes")


if __name__ == "__main__":
    main()
