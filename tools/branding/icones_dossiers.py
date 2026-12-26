#!/usr/bin/env python3
"""Dossiers orange de TérangaOS : thème d'icônes « TerangaOS » (hérite de Yaru).

Usage : tools/branding/icones_dossiers.py
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2] / "config/includes.chroot/usr/share/icons/TerangaOS"
SYMBOLE = "#5a3010"
MOTIFS = {
    "folder": "",
    "user-home": '<path d="M64 60 42 79h6v18h11V85h10v12h11V79h6z"/>',
    "folder-documents": '<path d="M48 60h22l10 10v28H48zm6 16v4h20v-4zm0 9v4h20v-4z" fill-rule="evenodd"/>',
    "folder-pictures": '<path d="M42 62h44v34H42zm5 5v22l11-12 8 8 7-6 8 8V67zm25 3a4 4 0 1 1 0 8 4 4 0 0 1 0-8z" '
                       'fill-rule="evenodd"/>',
    "folder-music": '<path d="M54 62l26-5v31a8 7 0 1 1-5-6.4V67l-16 3v22a8 7 0 1 1-5-6.4z"/>',
    "folder-download": '<path d="M59 58h10v17h11L64 92 48 75h11zM46 94h36v5H46z"/>',
    "folder-videos": '<path d="M54 60l28 18-28 18z"/>',
    "folder-publicshare": '<path d="M64 60a8 8 0 1 1 0 16 8 8 0 0 1 0-16zM46 98c0-12 8-18 18-18s18 6 18 18z"/>',
    "folder-templates": '<path d="M46 98l18-38 18 38H70l-6-14-6 14z"/>',
    "folder-recent": '<path d="M64 58a20 20 0 1 1 0 40 20 20 0 0 1 0-40zm-3 8v14l10 7 3-4-8-6V66z" fill-rule="evenodd"/>',
}
DOSSIER = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
<defs>
<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9791c"/><stop offset="1" stop-color="#b85d0d"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbbd62"/><stop offset="1" stop-color="#ee9330"/></linearGradient>
</defs>
<path d="M12 28a8 8 0 0 1 8-8h27a8 8 0 0 1 6 3l7 8h48a8 8 0 0 1 8 8v60H12z" fill="url(#a)"/>
<rect x="10" y="44" width="108" height="66" rx="9" fill="url(#b)"/>
<path d="M19 44.700h90" stroke="#ffe0ae" stroke-width="1.500" stroke-linecap="round"/>
<g fill="{couleur}" opacity=".88">{motif}</g>
</svg>
"""
BUREAU = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbbd62"/><stop offset="1" stop-color="#ee9330"/></linearGradient></defs>
<path d="M54 90h20l4 18H50z" fill="#b85d0d"/><rect x="38" y="105" width="52" height="8" rx="4" fill="#8f4508"/>
<rect x="10" y="18" width="108" height="76" rx="9" fill="#8f4508"/><rect x="17" y="25" width="94" height="62" rx="4" fill="url(#b)"/>
<path d="M17 74c20-12 34 4 52-6s28-8 42-3v18a4 4 0 0 1-4 4H21a4 4 0 0 1-4-4z" fill="#b85d0d" opacity=".55"/><circle cx="84" cy="46" r="9" fill="#fff0d2"/>
</svg>
"""
places = RACINE / "scalable/places"
places.mkdir(parents=True, exist_ok=True)
for nom, motif in MOTIFS.items():
    (places / f"{nom}.svg").write_text(DOSSIER.format(couleur=SYMBOLE, motif=motif))
(places / "user-desktop.svg").write_text(BUREAU)
for lien, cible in {"folder-open": "folder", "inode-directory": "folder", "folder-image": "folder-pictures",
                    "folder-video": "folder-videos", "folder-document": "folder-documents",
                    "folder-home": "user-home", "folder-downloads": "folder-download"}.items():
    chemin = places / f"{lien}.svg"
    chemin.unlink(missing_ok=True)
    chemin.symlink_to(f"{cible}.svg")
(RACINE / "index.theme").write_text("""[Icon Theme]
Name=TerangaOS
Comment=Dossiers orange de TérangaOS
Inherits=Yaru,Adwaita,hicolor
Directories=scalable/places

[scalable/places]
Context=Places
Size=128
MinSize=16
MaxSize=512
Type=Scalable
""")
