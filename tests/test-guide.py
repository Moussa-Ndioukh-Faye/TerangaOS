#!/usr/bin/env python3
"""TérangaOS — vérifie que l'application Guide sait lire tout le guide."""
import re
import xml.dom.minidom
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "config/includes.chroot"
source = (RACINE / "usr/local/bin/teranga-guide").read_text(encoding="utf-8")
app = {"__name__": "guide"}
# Seule la lecture du guide est testée ici : GTK n'est pas nécessaire
exec(source.split("# --- Interface")[0], app)  # noqa: S102

guide = (RACINE / "etc/terangaos/docs/guide_fr.md").read_text(encoding="utf-8")
rubriques = app["lire_guide"](guide)
assert len(rubriques) == len(re.findall(r"^## ", guide, re.M)) + 1, "rubriques perdues"
for titre, blocs, texte in rubriques:
    assert blocs and texte, f"rubrique vide : {titre}"
    assert "*" not in titre, f"mise en forme dans un titre : {titre}"
    for genre, contenu in blocs:
        textes = {"texte": lambda c: [c], "titre": lambda c: [c], "code": lambda c: [],
                  "liste": lambda c: [t for _, t in c],
                  "tableau": lambda c: [t for r in c for t in r]}[genre](contenu)
        for t in textes:
            balises = app["en_pango"](t)
            xml.dom.minidom.parseString(f"<p>{balises}</p>")  # balises bien fermées
            reste = re.sub(r"<tt>.*?</tt>|<[^>]+>", "", balises)
            assert "**" not in reste and "`" not in reste, f"mise en forme non reconnue : {t}"
trouve = [t for t, _, texte in rubriques if app["normaliser"]("Réseau") in texte]
assert trouve, "recherche sans résultat"
print(f"[TEST] Guide hors ligne : {len(rubriques)} rubriques lues")
