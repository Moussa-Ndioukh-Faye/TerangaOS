#!/usr/bin/env python3
"""TérangaOS — contrôle des services sénégalais.

  tests/verifier-services.py             format des adresses et des numéros
  tests/verifier-services.py --en-ligne  ouvre aussi chaque site (chaque mois en CI)
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
source = (RACINE / "config/includes.chroot/usr/local/bin/teranga-services").read_text(encoding="utf-8")
app = {"__name__": "services"}
exec(source.split("# --- Interface")[0], app)  # noqa: S102

services = [s for _, liste in app["SERVICES"] for s in liste]
for nom, _, adresse, telephone in services:
    assert adresse or telephone, f"{nom} : ni adresse ni téléphone"
    assert not adresse or re.fullmatch(r"https://[a-z0-9.-]+(/[\w./-]*)?", adresse), f"{nom} : {adresse}"
    assert not telephone or re.fullmatch(r"(33|800)( \d{2,3}){3}", telephone), f"{nom} : {telephone}"
assert {"112", "1515", "17", "18"} <= {u[0] for u in app["URGENCES"]}, "numéro d'urgence manquant"
print(f"[TEST] Services Sénégal : {len(services)} services, {len(app['URGENCES'])} urgences")

if "--en-ligne" not in sys.argv:
    sys.exit(0)

# Domaine perdu ou site piraté : la page parle d'autre chose que du service
SUSPECT = re.compile(r"casino|betting|viagra|\bslot\b|parked|domain (is )?for sale|account suspended", re.I)
NAVIGATEUR = "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0"
erreurs = 0
for nom, _, adresse, _ in services:
    if not adresse:
        continue
    for essai in range(3):
        r = subprocess.run(["curl", "-sL", "-m", "30", "-A", NAVIGATEUR, "-w", "\n%{http_code} %{url_effective}", adresse],
                           capture_output=True)
        page, _, etat = r.stdout.decode("utf-8", "replace").rpartition("\n")
        code, _, finale = etat.partition(" ")
        if code == "200":
            break
        time.sleep(10)
    trouve = SUSPECT.search(page)
    # Un pare-feu qui refuse les robots (403) n'est pas un site en panne
    if code in ("200", "403") and not trouve:
        print(f"  OK    {nom} : {finale}")
    elif code == "000" and os.environ.get("GITHUB_EVENT_NAME") == "pull_request":
        # Panne passagère du site : le contrôle mensuel tranchera
        print(f"::warning::{nom} ne répond pas : {adresse}")
    else:
        erreurs += 1
        print(f"  NON   {nom} : {adresse} (code {code}{', texte suspect : ' + ' '.join(page[max(0, trouve.start() - 60):trouve.end() + 60].split()) if trouve else ''})")
sys.exit(1 if erreurs else 0)
