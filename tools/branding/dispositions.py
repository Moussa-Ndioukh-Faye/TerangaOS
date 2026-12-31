#!/usr/bin/env python3
"""Dessine les vignettes « Où voulez-vous vos applications ? » de l'Accueil.

Usage : tools/branding/dispositions.py   (demande rsvg-convert)
"""
import pathlib
import subprocess

SORTIE = pathlib.Path(__file__).parents[2] / "config/includes.chroot/usr/share/terangaos/branding"
COULEURS = ["#ff7a18", "#4b566b", "#fdb52f", "#5cc3ff", "#4fd07f", "#93a1b5"]


def icones(x, y, dx, dy, taille):
    return "".join(f'<rect x="{x + i * dx}" y="{y + i * dy}" width="{taille}" height="{taille}" rx="{taille * .26:.1f}" fill="{c}"/>'
                   for i, c in enumerate(COULEURS))


DOCKS = {
    "flottant": '<rect x="77" y="150" width="166" height="31" rx="10" fill="#fffaf4" fill-opacity=".9"/>' + icones(84, 155, 26, 0, 21),
    "bas": '<rect y="164" width="320" height="26" fill="#fffaf4" fill-opacity=".95"/>' + icones(9, 168, 24, 0, 18),
    "gauche": '<rect x="6" y="26" width="32" height="158" rx="10" fill="#fffaf4" fill-opacity=".9"/>' + icones(12, 33, 0, 25, 20),
}
for nom, dock in DOCKS.items():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 190">
<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3b27a"/><stop offset=".6" stop-color="#f08a24"/><stop offset="1" stop-color="#7a3a12"/></linearGradient>
<clipPath id="e"><rect width="320" height="190" rx="12"/></clipPath></defs>
<g clip-path="url(#e)"><rect width="320" height="190" fill="url(#c)"/>
<g fill="#fffaf4" fill-opacity=".9"><rect x="6" y="6" width="54" height="13" rx="5"/><rect x="132" y="6" width="56" height="13" rx="5"/><rect x="268" y="6" width="46" height="13" rx="5"/></g>
<rect x="84" y="38" width="152" height="94" rx="8" fill="#fff"/><path d="M84 46a8 8 0 0 1 8-8h28v94H92a8 8 0 0 1-8-8z" fill="#f4f1ec"/>
<g fill="#fdb52f"><rect x="132" y="60" width="24" height="17" rx="3"/><rect x="166" y="60" width="24" height="17" rx="3"/><rect x="200" y="60" width="24" height="17" rx="3"/></g>
{dock}</g></svg>"""
    subprocess.run(["rsvg-convert", "-w", "480", "-o", SORTIE / f"disposition-{nom}.png"], input=svg.encode(), check=True)
