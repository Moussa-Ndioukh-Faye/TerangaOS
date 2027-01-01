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

# Couleurs « Terre et Sable, accents du Sénégal » : haut et bas du dégradé
ORANGE, ROUGE, ROSE = ("#ff8a1f", "#e4570a"), ("#f2564b", "#c3201f"), ("#f0668f", "#b92c63")
JAUNE, VERT, SARCELLE = ("#ffc04a", "#ef8f0c"), ("#3aa655", "#0f6b34"), ("#a9714a", "#6d3d1d")
CIEL, BLEU, VIOLET = ("#3f9cff", "#0f5fd2"), ("#3f82f5", "#1c4bc0"), ("#8f4be0", "#4c1a9c")
GRIS, NUIT, BRUN = ("#a9714a", "#6d3d1d"), ("#33363a", "#15171a"), ("#8a5230", "#4f2a12")

# nom de l'icône : (symbole Phosphor, couleurs)
SYSTEME = {
    "org.gnome.Evince": ("file-pdf", ROUGE),
    "org.gnome.Snapshot": ("camera", ROSE),
    "org.gnome.clocks": ("clock", NUIT),
    "org.gnome.Characters": ("smiley", JAUNE),
    "org.gnome.Connections": ("monitor", SARCELLE),
    "org.gnome.DiskUtility": ("hard-drives", GRIS),
    "org.gnome.Logs": ("list-magnifying-glass", GRIS),
    "org.gnome.baobab": ("chart-pie-slice", ORANGE),
    "org.gnome.font-viewer": ("text-aa", VIOLET),
    "org.gnome.tweaks": ("sliders-horizontal", SARCELLE),
    "org.gnome.SimpleScan": ("scan", SARCELLE),
    "com.mattjakeman.ExtensionManager": ("puzzle-piece", VIOLET),
    "multimedia-volume-control": ("speaker-high", ROSE),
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
TERANGA = {
    "teranga-accueil": ("house-line", ORANGE),
    "teranga-atelier": ("toolbox", ORANGE),
    "teranga-economie": ("cell-signal-medium", SARCELLE),
    "teranga-installer": ("download-simple", VERT),
    "teranga-windows": ("app-window", BLEU),
    # Logiciels proposés par l'Atelier, avant leur installation
    "teranga-bureautique": ("files", BLEU),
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

def dessiner(source, symbole, couleurs):
    svg = (source / f"{symbole}-fill.svg").read_text(encoding="utf-8")
    trace = "".join(re.findall(r'<path d="[^"]+"/>', svg))
    assert trace, symbole
    return MODELE.format(haut=couleurs[0], bas=couleurs[1], trace=trace)


# --- Icônes principales, dessinées d'après la planche « Modèle d'icônes » -------
BAOBAB = (Path(__file__).parent / "baobab.txt").read_text()  # silhouette du logo, base en (0, 0), largeur 100


def tuile(haut, bas, contenu, reflet=".45"):
    """Tuile arrondie : dégradé, ombre légère, liseré clair en haut."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
<defs>
<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haut}"/><stop offset="1" stop-color="{bas}"/></linearGradient>
<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{reflet}"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="o" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb938"/><stop offset="1" stop-color="#f5930f"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#e9e6e2"/></linearGradient>
<clipPath id="c"><rect x="8" y="8" width="112" height="112" rx="28"/></clipPath>
</defs>
<rect x="8" y="12" width="112" height="112" rx="28" fill="#1b0d04" fill-opacity=".22"/>
<rect x="8" y="8" width="112" height="112" rx="28" fill="url(#f)"/>
{contenu}
<rect x="9" y="9" width="110" height="110" rx="27" fill="none" stroke="url(#r)" stroke-width="2"/>
</svg>
"""


def ombre(forme, dy=3, opacite=".25"):
    """Répète une forme en dessous, en sombre : léger volume."""
    sombre = re.sub(r'(fill|stroke)="(?!none)[^"]*"', r'\1="#000"', forme)
    return f'<g transform="translate(0 {dy})" opacity="{opacite}">{sombre}</g>{forme}'


def touche(x, y, signe, fond, trait="#fff"):
    return (f'<rect x="{x}" y="{y + 2}" width="40" height="40" rx="9" fill="#000" fill-opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="40" height="40" rx="9" fill="{fond}"/>'
            f'<path transform="translate({x + 20} {y + 20})" d="{signe}" stroke="{trait}" stroke-width="5" stroke-linecap="round" fill="none"/>')


ENGRENAGE = "".join(f'<rect x="55" y="25" width="18" height="24" rx="5" fill="url(#b)" transform="rotate({a} 64 64)"/>' for a in range(0, 360, 45)) \
    + '<circle cx="64" cy="64" r="22.500" fill="none" stroke="url(#b)" stroke-width="16"/>'
FERMETURE = "".join(f'<rect x="{57 if k % 2 else 64}" y="{9 + 7 * k}" width="7" height="6" rx="1" fill="#fff"/>' for k in range(9))
CARTE = ('<path d="M24 50l26-10v50l-26 10z" fill="#3aa655"/><path d="M50 40l28 10v50L50 90z" fill="#fde28a"/>'
         '<path d="M78 50l26-10v50l-26 10z" fill="#3aa655"/><path d="M24 76l26-14 28 16 26-16" stroke="#fff" stroke-width="5" fill="none"/>')



def feuille(x, y, contenu, pli="#d5dbe6"):
    """Page blanche au coin plié (54 × 70), pour les documents de Téranga One."""
    page = f'<path d="M{x + 7} {y}h{30}l17 17v{46}a7 7 0 0 1-7 7h-40a7 7 0 0 1-7-7v-56a7 7 0 0 1 7-7z" fill="url(#b)"/>'
    return (ombre(page, 4, ".22") + f'<path d="M{x + 37} {y}l17 17h-12a5 5 0 0 1-5-5z" fill="{pli}"/>'
            f'<g transform="translate({x} {y})">{contenu}</g>')


def eventail(angle, couleur):
    """Une page de couleur, tournée : les trois documents de Téranga One."""
    return (f'<g transform="rotate({angle} 64 112)">' + ombre(f'<rect x="41" y="30" width="46" height="62" rx="8" fill="{couleur}"/>', 3, ".2")
            + '<rect x="41.750" y="30.750" width="44.500" height="60.500" rx="7.250" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.500"/></g>')


ETINCELLE = "M0-13c1.500 7.500 5.500 11.500 13 13-7.500 1.500-11.500 5.500-13 13-1.500-7.500-5.500-11.500-13-13 7.500-1.500 11.500-5.500 13-13z"

PRINCIPALES = {
    # Téranga One : la couleur dit le type de document, comme partout ailleurs
    "teranga-one": tuile("#ff9a2e", "#dc5206",
        eventail(-21, "#2f74f0") + eventail(21, "#d93a30")
        + ombre('<rect x="39" y="29" width="50" height="68" rx="8" fill="url(#b)"/>', 4, ".25")
        + f'<path transform="translate(64 86) scale(.42)" d="{BAOBAB}" fill="#dc5206" fill-rule="evenodd"/>'),
    "teranga-texte": tuile("#4b93ff", "#1149c9", feuille(37, 28,
        '<path d="M10 17h18" stroke="#1149c9" stroke-width="6" stroke-linecap="round"/>'
        '<path d="M10 31h34M10 41h34M10 51h34M10 61h20" stroke="#9db4dc" stroke-width="4" stroke-linecap="round"/>')),
    "teranga-tableur": tuile("#3fb960", "#0b6a33",
        ombre('<rect x="27" y="33" width="74" height="62" rx="8" fill="url(#b)"/>', 4, ".22")
        + '<path d="M27 48V41a8 8 0 0 1 8-8h58a8 8 0 0 1 8 8v7z" fill="#0b6a33"/>'
        '<path d="M27 64h74M27 80h74M51 48v47M76 48v47" stroke="#b9d3c1" stroke-width="2.500"/>'
        '<path d="M34 40.500h10M58 40.500h11M83 40.500h10" stroke="#fff" stroke-opacity=".85" stroke-width="3.500" stroke-linecap="round"/>'
        '<rect x="51" y="64" width="25" height="16" fill="#3fb960" fill-opacity=".28" stroke="#149447" stroke-width="3.500"/>'
        '<rect x="73" y="77" width="6" height="6" rx="1" fill="#149447" stroke="#fff" stroke-width="1.500"/>'),
    "teranga-presentation": tuile("#ff6f5e", "#c0241b",
        '<path d="M64 84v10M64 90l-14 14M64 90l14 14" stroke="#fff" stroke-width="5.500" stroke-linecap="round"/>'
        + ombre('<rect x="26" y="33" width="76" height="52" rx="7" fill="url(#b)"/>', 4, ".22")
        + '<rect x="22" y="28" width="84" height="9" rx="4.500" fill="#fff"/><rect x="22" y="33" width="84" height="4" rx="2" fill="#7c120c" fill-opacity=".16"/>'
        '<path d="M50 48a13 13 0 1 0 13 13H50z" fill="#c0241b"/><path d="M54 44a13 13 0 0 1 13 13H54z" fill="#ff9a8d"/>'
        '<path d="M75 50h17M75 60h17M75 70h10" stroke="#d6aaa5" stroke-width="4" stroke-linecap="round"/>'),
    "teranga-ranger": tuile("#2fb3a6", "#0b6c66",
        '<path d="M27 52a7 7 0 0 1 7-7h17a7 7 0 0 1 5 2l6 7h32a7 7 0 0 1 7 7v32H27z" fill="#ee8b0d"/>'
        + ombre('<rect x="42" y="26" width="38" height="46" rx="6" fill="url(#b)"/>', 3, ".2")
        + '<path d="M50 38h22M50 47h22" stroke="#9cc9c4" stroke-width="4" stroke-linecap="round"/>'
        + ombre('<rect x="27" y="62" width="74" height="41" rx="8" fill="url(#o)"/>', 3, ".2")
        + '<path d="M52 82l9 9 16-17" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'),
    "teranga-aide": tuile("#a368f2", "#5620ad",
        feuille(33, 32, '<path d="M10 18h16M10 30h30M10 41h34M10 52h18" stroke="#b9a5dc" stroke-width="4" stroke-linecap="round"/>', "#ddd2ef")
        + ombre(f'<path transform="translate(85 39) scale(1.350)" d="{ETINCELLE}" fill="#ffd25c"/>', 2, ".2")
        + f'<path transform="translate(97 66) scale(.620)" d="{ETINCELLE}" fill="#fff"/>'),
    "org.gnome.Nautilus system-file-manager": tuile("#fff3d8", "#f8dfae",
        '<path d="M26 38a7 7 0 0 1 7-7h19a7 7 0 0 1 5 2l6 7h33a7 7 0 0 1 7 7v40H26z" fill="#ee8b0d"/>'
        '<rect x="33" y="44" width="62" height="24" rx="4" fill="#fff"/>'
        + ombre('<rect x="26" y="53" width="77" height="48" rx="8" fill="url(#o)"/>', 3, ".18")
        + '<path d="M34 54.500h61" stroke="#fff" stroke-opacity=".6" stroke-width="2" stroke-linecap="round"/>'),
    "org.gnome.Console utilities-terminal": tuile("#34373b", "#141619",
        ombre('<path d="M34 46l20 17-20 17" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
              '<path d="M65 82h27" stroke="#fff" stroke-width="8" stroke-linecap="round"/>', 3, ".5"), ".3"),
    "org.gnome.Software": tuile("#ff7d1c", "#dc4a06",
        '<path d="M46 50V38a18 18 0 0 1 36 0v12" fill="none" stroke="url(#b)" stroke-width="6" stroke-linecap="round"/>'
        + ombre('<rect x="27" y="44" width="74" height="62" rx="11" fill="#ff8f35"/>')
        + '<rect x="28" y="45" width="72" height="60" rx="10" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.500"/>'
        '<circle cx="46" cy="51" r="3" fill="#a83a05"/><circle cx="82" cy="51" r="3" fill="#a83a05"/>'
        f'<path transform="translate(64 101) scale(.52)" d="{BAOBAB}" fill="#fff" fill-rule="evenodd"/>'),
    "org.gnome.Settings preferences-system gnome-control-center": tuile("#a56c45", "#69391a", ombre(ENGRENAGE)),
    "org.gnome.TextEditor accessories-text-editor": tuile("#ffffff", "#ece9e5",
        '<path clip-path="url(#c)" d="M8 8h112v25H8z" fill="url(#o)"/>'
        '<path d="M26 50h62M26 66h54M26 82h42M26 98h34" stroke="#b9b4ae" stroke-width="4" stroke-linecap="round"/>'
        '<g transform="translate(66 104) rotate(-52)">' + ombre(
            '<path d="M0 0l15-8.500v17z" fill="#f6d9ae"/><path d="M0 0l5.500-3.100v6.200z" fill="#33251b"/><rect x="15" y="-8.500" width="42" height="17" fill="#f9a11b"/>'
            '<path d="M57-8.500h9a5 5 0 0 1 5 5v7a5 5 0 0 1-5 5h-9z" fill="#e2452e"/>', 3, ".2")
        + '<path d="M15-2.800h42M15 2.800h42" stroke="#d97f06" stroke-width="1.500"/></g>'),
    "org.gnome.Totem mpv teranga-video": tuile("#8f45e3", "#45148f",
        ombre('<path d="M48 40a5 5 0 0 1 7.600-4.300l36 23a5 5 0 0 1 0 8.600l-36 23A5 5 0 0 1 48 86z" fill="url(#b)"/>', 4)),
    "org.gnome.Loupe": tuile("#1f6bff", "#c9a4e6",
        '<g clip-path="url(#c)"><circle cx="86" cy="42" r="13" fill="#ffd25c"/><path d="M8 72c22-20 42-17 60 0s34 18 52 10v40H8z" fill="#fdb52f"/>'
        '<path d="M8 104c26 2 50-24 78-28 14-2 24 2 34 8v36H8z" fill="#e4830f"/><path d="M8 72c22-20 42-17 60 0-14 10-34 30-60 32z" fill="#ffc954"/></g>'),
    "org.gnome.Calculator": tuile("#3b3e42", "#17191c",
        touche(21, 21, "M-8 0H8M0-8V8", "#5a5d61") + touche(67, 21, "M-8 0H8", "#5a5d61")
        + touche(21, 67, "M-6.500-6.500L6.500 6.500M6.500-6.500L-6.500 6.500", "#5a5d61") + touche(67, 67, "M-8-4.500H8M-8 4.500H8", "#f8910f"), ".3"),
    "org.gnome.SystemMonitor utilities-system-monitor": tuile("#17331a", "#061407",
        '<g clip-path="url(#c)"><path d="M8 36h112M8 64h112M8 92h112M36 8v112M64 8v112M92 8v112" stroke="#4fd34a" stroke-opacity=".16" stroke-width="1.500"/>'
        '<path d="M8 66h34l10-32 14 58 11-34 6 8h37" fill="none" stroke="#4fd34a" stroke-opacity=".3" stroke-width="11" stroke-linejoin="round"/>'
        '<path d="M8 66h34l10-32 14 58 11-34 6 8h37" fill="none" stroke="#5fe04f" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/></g>', ".25"),
    "org.gnome.FileRoller file-roller": tuile("#2f95f7", "#0a4fc0",
        '<path d="M53 8h22v62H53z" fill="#083f9c" fill-opacity=".55"/>' + FERMETURE
        + ombre('<path fill-rule="evenodd" d="M57 70h14a5 5 0 0 1 5 5v22a12 12 0 0 1-24 0V75a5 5 0 0 1 5-5zm3 18v9a4 4 0 0 0 8 0v-9z" fill="url(#b)"/>')),
    "org.gnome.seahorse.Application seahorse teranga-securite": tuile("#ffffff", "#dfdedc",
        ombre('<path d="M64 24l34 11v28c0 21-14 34-34 42-20-8-34-21-34-42V35z" fill="#2b9a24"/>', 3, ".2")
        + '<path d="M64 24l34 11v28c0 21-14 34-34 42z" fill="#1c7d1a"/>'
        '<path d="M48 64l12 12 21-23" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'),
    # Complément, dans le même style
    "org.gnome.Calendar": tuile("#ffffff", "#ece9e5",
        '<path clip-path="url(#c)" d="M8 8h112v30H8z" fill="#ff7d1c"/><circle cx="40" cy="23" r="5" fill="#fff"/><circle cx="88" cy="23" r="5" fill="#fff"/>'
        '<path d="M34 58h17l-10 14c8 0 12 5 12 11 0 8-6 13-13 13-4 0-7-1-9-3" fill="none" stroke="#3b2113" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M72 65l11-8v39" fill="none" stroke="#3b2113" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'),
    "org.gnome.Weather": tuile("#3f9cff", "#0f5fd2",
        '<g stroke="#ffd25c" stroke-width="5" stroke-linecap="round"><path d="M50 24v-3M31 32l-2-2M23 51h-3M69 32l2-2"/></g><circle cx="50" cy="51" r="17" fill="#ffc62f"/>'
        + ombre('<path d="M47 98a15 15 0 0 1-1-30 21 21 0 0 1 40-5 17.500 17.500 0 0 1 3 35z" fill="url(#b)"/>', 3, ".2")),
    "org.gnome.Maps": tuile("#fff3d8", "#f3dcae",
        ombre(CARTE, 3, ".18") + ombre('<path fill-rule="evenodd" d="M66 22a20 20 0 0 1 20 20c0 14-20 34-20 34S46 56 46 42a20 20 0 0 1 20-20zm0 12a8 8 0 1 0 0 16 8 8 0 0 0 0-16z" fill="#e3261d"/>', 2, ".2")),
    "org.gnome.Contacts": tuile("#8a5230", "#4f2a12",
        ombre('<circle cx="64" cy="48" r="17" fill="url(#b)"/><path d="M33 98c0-18 12-28 31-28s31 10 31 28a4 4 0 0 1-4 4H37a4 4 0 0 1-4-4z" fill="url(#b)"/>')),
    "teranga-courrier org.gnome.Geary": tuile("#ffab2e", "#ee7d0a",
        ombre('<rect x="26" y="37" width="76" height="56" rx="8" fill="#fff4dc"/>')
        + '<path d="M29 89l26-25M99 89L73 64" stroke="#e8cf9f" stroke-width="3" stroke-linecap="round"/><path d="M29 41l30 27a8 8 0 0 0 10 0l30-27" fill="none" stroke="#dba85a" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
    "org.gnome.Rhythmbox3 org.gnome.Music org.gnome.Decibels audio-player": tuile("#ff8a1f", "#e4570a",
        ombre('<path d="M52 86V44l36-8v41" fill="none" stroke="url(#b)" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path d="M52 50l36-8" stroke="#fff" stroke-width="9"/><ellipse cx="43" cy="87" rx="12" ry="10" fill="url(#b)"/><ellipse cx="79" cy="78" rx="12" ry="10" fill="url(#b)"/>')),
    "org.gnome.Yelp help-browser yelp-icon teranga-guide": tuile("#3f9cff", "#0a55d6",
        ombre('<path d="M47 49a17 17 0 1 1 25 15c-5 3-8 6-8 12" fill="none" stroke="#fff" stroke-width="9.500" stroke-linecap="round"/><circle cx="64" cy="92" r="6" fill="#fff"/>')),
    "teranga-services": tuile("#00853f", "#00853f",
        '<g clip-path="url(#c)"><path d="M45 8h38v112H45z" fill="#fdef42"/><path d="M83 8h37v112H83z" fill="#e31b23"/></g>'
        '<path d="M64 46l4.300 13.100h13.800l-11.200 8.100 4.300 13.100L64 72.200l-11.200 8.100 4.300-13.100-11.200-8.100h13.800z" fill="#00853f"/>'),
}


def main():
    source = Path(sys.argv[1])
    theme, commun = ICONES / "TerangaOS/scalable/apps", ICONES / "hicolor/scalable/apps"
    theme.mkdir(parents=True, exist_ok=True)
    alias = {"org.gnome.SimpleScan": ["simple-scan", "scanner"]}
    for nom, (symbole, couleurs) in SYSTEME.items():
        for sortie in [nom, *alias.get(nom, [])]:
            (theme / f"{sortie}.svg").write_text(dessiner(source, symbole, couleurs), encoding="utf-8")
    for noms, svg in PRINCIPALES.items():
        for nom in noms.split():
            ((commun if nom.startswith("teranga-") else theme) / f"{nom}.svg").write_text(svg, encoding="utf-8")
    for nom, (symbole, couleurs) in TERANGA.items():
        (commun / f"{nom}.svg").write_text(dessiner(source, symbole, couleurs), encoding="utf-8")
    print(f"{len(SYSTEME) + len(TERANGA) + len(PRINCIPALES)} icônes")


if __name__ == "__main__":
    main()
