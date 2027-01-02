#!/usr/bin/env python3
"""Vérifie le rangement des fichiers : classement, apprentissage, aucun fichier perdu, annulation."""
import sys
import tempfile
import time
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "config/includes.chroot/usr/share/terangaos"
sys.dont_write_bytecode = True
sys.path.insert(0, str(RACINE / "python"))
import teranga_rangement as r  # noqa: E402

with tempfile.TemporaryDirectory() as t:
    d, memoire, journal = Path(t, "Telechargements"), Path(t, "m/appris.json"), Path(t, "m/journal.json")
    d.mkdir()
    for nom, contenu in {
        "photo.JPG": "x", "Capture d'écran du 2027.png": "x", "film.mkv": "x", "video.mp4": "x", "video.mp4.part": "x",
        "setup.exe": "x", "inconnu.xyz": "x", ".cache": "x", "zzz.txt": "blabla", "notes.txt": "bla",
        "TD3 algorithmique.txt": "Université, licence 2, semestre 1. Exercice 1 : écrire un algorithme.",
        "scan001.txt": "Senelec. Facture du mois. Montant total à payer : 12 500 F CFA, TVA comprise.",
        "doc4.txt": "Attestation d'inscription. Certificat de nationalité et extrait de naissance.",
        "moussa.txt": "Curriculum vitae. Expérience : stage. Compétences. Poste recherché.",
    }.items():
        (d / nom).write_text(contenu, encoding="utf-8")
    (d / "projet").mkdir()
    (d / "lien.txt").symlink_to("/etc/hostname")
    with zipfile.ZipFile(d / "faux.docx", "w") as z:
        z.writestr("word/document.xml", "<w:p>Lettre de motivation</w:p><w:p>Candidature au poste, stage</w:p>")
    (d / "abime.docx").write_text("pas un zip")

    c = r.Classeur(memoire)
    vu = {f.name: (rub, sur) for f, rub, sur, _ in r.proposer(d, c)}
    for absent in ("video.mp4", "video.mp4.part", ".cache", "projet", "lien.txt"):
        assert absent not in vu, absent
    attendu = {"photo.JPG": "Images", "Capture d'écran du 2027.png": "Captures d'écran", "film.mkv": "Vidéos",
               "setup.exe": "Logiciels", "TD3 algorithmique.txt": "Cours et études", "scan001.txt": "Factures et reçus",
               "doc4.txt": "Papiers administratifs", "moussa.txt": "CV et candidatures", "faux.docx": "CV et candidatures"}
    for nom, rubrique in attendu.items():
        assert vu[nom] == (rubrique, True), (nom, vu[nom])
    for nom in ("inconnu.xyz", "zzz.txt", "notes.txt", "abime.docx"):
        assert not vu[nom][1], nom

    # Les modèles de Téranga One se rangent sans erreur
    for nom, rubrique in {"cv.docx": "CV et candidatures", "facture.xlsx": "Factures et reçus"}.items():
        assert c.classer(c.indices(RACINE / "modeles" / nom))[0] == rubrique, nom

    for nom, attendu_ in {"cv.docx": "Expérience", "budget.xlsx": "Nourriture", "expose.pptx": "Le plan"}.items():
        assert attendu_ in r.lire(RACINE / "modeles" / nom), nom

    # Apprentissage : une correction suffit, et elle est gardée
    (d / "dahira1.txt").write_text("Liste cotisations dahira magal thiant kourel")
    indices = c.indices(d / "dahira1.txt")
    assert c.classer(indices)[1] < r.SEUIL
    c.apprendre(indices, "Projets")
    (d / "dahira2.txt").write_text("Cotisations du kourel, thiant et magal")
    rubrique, confiance = r.Classeur(memoire).classer(c.indices(d / "dahira2.txt"))
    assert rubrique == "Projets" and confiance >= r.SEUIL, (rubrique, confiance)
    memoire.write_text("{abimé")
    r.Classeur(memoire)

    # Rangement : rien n'est remplacé ni perdu, et tout s'annule
    (d / "Images").mkdir()
    (d / "Images/photo.JPG").write_text("ancienne")
    avant = sorted(str(p.relative_to(d)) for p in d.rglob("*"))
    faits, erreurs = r.ranger([(f, rub) for f, rub, sur, _ in r.proposer(d, c) if sur], journal)
    assert len(faits) >= len(attendu) and not erreurs
    assert (d / "Images/photo.JPG").read_text() == "ancienne" and (d / "Images/photo 2.JPG").read_text() == "x"
    assert r.annuler(journal) == len(faits) and r.annuler(journal) == 0
    assert sorted(str(p.relative_to(d)) for p in d.rglob("*")) == avant
    try:
        r.ranger([(d / "zzz.txt", "../ailleurs")], journal)
        raise SystemExit("rubrique inconnue acceptée")
    except ValueError:
        pass
    # Un dossier déjà créé sert avant d'en faire un nouveau, même personnel ou rangé dans Documents
    docs = Path(t, "Documents")
    for nouveau in (docs / "Factures", d / "Mariage Awa", d / "code" / ".git"):
        nouveau.mkdir(parents=True)
    (d / "Mariage Awa/liste invites traiteur.txt").write_text("x")
    (d / "invites mariage.txt").write_text("Traiteur, salle et liste des invités du mariage")
    lieux = r.dossiers_existants(d, docs)
    assert lieux["Factures et reçus"] == docs / "Factures" and "Mariage Awa" in lieux and "Code" not in lieux
    c = r.Classeur(Path(t, "m/autre.json"), lieux)
    choix = {f.name: (f, rub) for f, rub, sur, _ in r.proposer(d, c) if sur}
    r.ranger([choix["scan001.txt"], choix["invites mariage.txt"]], journal, lieux)
    assert (docs / "Factures/scan001.txt").exists() and (d / "Mariage Awa/invites mariage.txt").exists()
    assert r.annuler(journal) == 2 and (docs / "Factures").exists() and str(d / "scan001.txt") in r.refuses(journal)
    # Mode automatique : ni les anciens fichiers, ni ceux qui viennent d'arriver
    assert r.proposer(d, c, age=300) == [] and r.proposer(d, c, depuis=time.time() + 5) == []
print("OK — rangement des fichiers")
