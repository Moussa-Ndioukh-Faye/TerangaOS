"""TérangaOS — range les fichiers d'un dossier, sans Internet ni clé.

Les images, vidéos, archives… se reconnaissent à leur extension. Les documents
passent par un petit classeur (bayésien naïf) qui lit leur nom et leur début.
Il connaît déjà quelques mots de chaque rubrique et apprend des corrections.
Un dossier qui existe déjà est utilisé avant d'en créer un nouveau.
Rien n'est supprimé, aucun fichier n'est remplacé, et tout peut être annulé.
"""
import errno
import json
import math
import os
import re
import shutil
import time
import unicodedata
from collections import Counter
from pathlib import Path

from teranga_textes import LISIBLES, lire

DONNEES = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "terangaos"
EXTENSIONS = {
    "Images": "jpg jpeg png gif webp svg heic bmp tif tiff avif xcf",
    "Vidéos": "mp4 mkv avi mov webm 3gp m4v",
    "Musique": "mp3 m4a ogg opus flac wav aac",
    "Archives": "zip rar 7z tar gz xz bz2 tgz zst",
    "Logiciels": "deb appimage iso img exe msi apk flatpakref rpm run",
    "Code": "py js ts jsx tsx java c h cpp cs php html css sql json xml sh ipynb kt dart go rs yml yaml",
}
# Mots de départ du classeur, sans accents
MOTS = {
    "Cours et études": "cours td tp exercice exercices examen devoir chapitre corrige licence semestre universite ucad esp "
                       "memoire expose professeur etudiant algorithme partiel enonce seance module syllabus",
    "Factures et reçus": "facture recu devis montant total tva payer paiement prix fcfa cfa senelec eau abonnement commande "
                         "client achat echeance wave quittance",
    "Papiers administratifs": "attestation certificat extrait naissance identite passeport nationalite casier judiciaire "
                              "residence visa bourse campus france inscription releve diplome demande mairie contrat bulletin",
    "CV et candidatures": "cv curriculum vitae lettre motivation candidature stage emploi recrutement experience competences "
                          "poste recommandation entretien",
    "Projets": "cahier charges projet rapport presentation pitch budget planning equipe livrable specifications compte rendu "
               "reunion objectif",
}
DOCUMENTS = (*LISIBLES, ".doc", ".xls", ".ppt")
RUBRIQUES = [*MOTS, "Captures d'écran", *EXTENSIONS]
VIDES = set("les des une dans pour par sur avec est sont que qui aux ces son ses pas plus cette the and for from "
            "doc docx pdf xlsx pptx copie final version document fichier".split())
# Noms courants de dossiers qui existent peut-être déjà
SYNONYMES = {
    "Cours et études": "cours etudes universite ecole fac", "Factures et reçus": "factures recus facture",
    "Papiers administratifs": "administratif papiers administration", "CV et candidatures": "cv candidatures emploi",
    "Projets": "projet projets", "Images": "images photos image photo", "Vidéos": "videos video films",
    "Musique": "musique musiques audio", "Archives": "archives zip", "Logiciels": "logiciels applications programmes",
    "Code": "code", "Captures d'écran": "captures screenshots",
}
SEUIL = 0.75  # en dessous, le fichier reste où il est


def mots(texte):
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return [m for m in re.findall(r"[a-z]{2,}", texte) if m not in VIDES]


def dossiers_existants(*parents):
    """{rubrique ou nom de dossier: chemin} des dossiers déjà créés par l'utilisateur."""
    trouves = {}
    for parent in map(Path, parents):
        try:
            contenu = sorted(p for p in parent.iterdir() if p.is_dir() and not p.is_symlink() and p.name[0] not in "._")
        except OSError:
            continue
        for dossier in contenu:
            if (dossier / ".git").exists():
                continue  # projet de programmation : on n'y met rien
            nom = " ".join(mots(dossier.name))
            rubrique = next((r for r in RUBRIQUES if nom == " ".join(mots(r)) or nom in SYNONYMES[r].split()), dossier.name)
            trouves.setdefault(rubrique, dossier)
    return trouves


class Classeur:
    def __init__(self, memoire=None, dossiers=None):
        self.memoire = Path(memoire or DONNEES / "rangement-appris.json")
        self.dossiers = dossiers or {}
        # Dossiers personnels (« Dahira », « Mariage »…) : leur nom et celui de leurs fichiers servent d'exemples
        self.depart = {r: Counter({m: 4 for m in m_.split()}) for r, m_ in MOTS.items()}
        for nom, chemin in self.dossiers.items():
            if nom not in RUBRIQUES and mots(nom):
                self.depart[nom] = Counter({m: 4 for m in mots(nom)})
                try:
                    for fichier in [f for f in sorted(chemin.iterdir())[:50] if f.suffix.lower() in DOCUMENTS]:
                        self.depart[nom].update(mots(fichier.stem))
                except OSError:
                    pass
        self.appris = {r: Counter() for r in self.depart}
        try:
            for rubrique, compte in json.loads(self.memoire.read_text(encoding="utf-8")).items():
                self.appris.setdefault(rubrique, Counter()).update({str(m): int(n) for m, n in compte.items()})
        except (OSError, ValueError, AttributeError, TypeError):
            pass  # première utilisation, ou fichier abîmé : on repart des mots de départ
        self.preparer()

    def preparer(self):
        self.poids = {r: p + self.appris[r] for r, p in self.depart.items()}
        self.totaux = {r: sum(p.values()) for r, p in self.poids.items()}
        self.vocabulaire = set().union(*self.poids.values())

    @staticmethod
    def indices(fichier):
        """Mots du document ; ceux du nom comptent triple, un mot répété est limité."""
        compte = Counter({m: min(n, 4) for m, n in Counter(mots(lire(fichier, 6000))).items()})
        for m in mots(Path(fichier).stem):
            compte[m] += 3
        return compte

    def classer(self, compte):
        """(rubrique, confiance entre 0 et 1)."""
        connus = {m: n for m, n in compte.items() if m in self.vocabulaire}
        if not connus:
            return None, 0.0
        v = len(self.vocabulaire)
        scores = {r: sum(n * math.log((self.poids[r][m] + 0.5) / (self.totaux[r] + 0.5 * v)) for m, n in connus.items())
                  for r in self.poids}
        meilleur = max(scores, key=scores.get)
        somme = sum(math.exp(s - scores[meilleur]) for s in scores.values())
        # Un seul petit indice ne suffit pas à être sûr
        return meilleur, min(1 / somme, sum(connus.values()) / 4)

    def apprendre(self, compte, rubrique):
        if rubrique not in self.depart:
            return
        for m, n in compte.most_common(60):
            self.appris[rubrique][m] += min(n, 4)
        self.appris[rubrique] = Counter(dict(self.appris[rubrique].most_common(1500)))
        self.preparer()
        ecrire(self.memoire, self.appris)


def ecrire(chemin, contenu):
    """Écriture en une fois : une coupure de courant n'abîme pas le fichier."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    provisoire = chemin.with_suffix(".tmp")
    provisoire.write_text(json.dumps(contenu, ensure_ascii=False), encoding="utf-8")
    os.replace(provisoire, chemin)


def proposer(dossier, classeur, age=0, depuis=0):
    """Liste de (fichier, rubrique ou None, sûr, mots) pour les fichiers posés dans ce dossier,
    arrivés après `depuis` et en place depuis au moins `age` secondes."""
    resultat, presents = [], {p.name for p in Path(dossier).iterdir()}
    for fichier in sorted(Path(dossier).iterdir(), key=lambda p: p.name.lower()):
        fin = fichier.suffix.lower()
        if (fichier.name.startswith((".", "~$")) or fichier.is_symlink() or not fichier.is_file()
                or fin in (".part", ".crdownload", ".download", ".desktop", ".lnk", ".tmp")
                or fichier.name + ".part" in presents or f".~lock.{fichier.name}#" in presents):
            continue
        arrivee = fichier.stat().st_ctime
        if time.time() - arrivee < age or arrivee < depuis:
            continue
        if fin in DOCUMENTS:
            compte = classeur.indices(fichier)
            rubrique, confiance = classeur.classer(compte)
            resultat.append((fichier, rubrique, confiance >= SEUIL, compte))
            continue
        rubrique = next((r for r, fins in EXTENSIONS.items() if fin[1:] and fin[1:] in fins.split()), None)
        if rubrique == "Images" and re.match(r"(capture|screenshot|screen shot)", fichier.name.lower()):
            rubrique = "Captures d'écran"
        resultat.append((fichier, rubrique, bool(rubrique), Counter()))
    return resultat


def deplacer(fichier, dossier):
    """Déplace sans jamais remplacer : « nom.pdf », puis « nom 2.pdf »."""
    dossier.mkdir(exist_ok=True)
    cible, n = dossier / fichier.name, 2
    while os.path.lexists(cible):
        cible = dossier / f"{fichier.stem} {n}{fichier.suffix}"
        n += 1
    try:
        os.rename(fichier, cible)
    except OSError as erreur:
        if erreur.errno != errno.EXDEV:
            raise
        shutil.move(fichier, cible)  # autre disque ou autre partition
    return cible


def ranger(choix, journal=None, dossiers=None):
    """Range [(fichier, rubrique)] et garde de quoi annuler. Rend (déplacés, erreurs)."""
    dossiers = dossiers or {}
    journal = Path(journal or DONNEES / "rangement-dernier.json")
    faits, erreurs, crees = [], [], []
    for fichier, rubrique in choix:
        if rubrique not in RUBRIQUES and rubrique not in dossiers:
            raise ValueError(rubrique)
        dossier = dossiers.get(rubrique, fichier.parent / rubrique)
        nouveau = not dossier.exists()
        try:
            faits.append((str(fichier), str(deplacer(fichier, dossier))))
        except OSError as erreur:
            erreurs.append(f"{fichier.name} : {erreur.strerror}")
        if nouveau and dossier.exists():
            crees.append(str(dossier))
    if faits:
        ecrire(journal, {"fichiers": faits, "crees": crees})
    return faits, erreurs


def lire_journal(journal=None):
    try:
        contenu = json.loads(Path(journal or DONNEES / "rangement-dernier.json").read_text(encoding="utf-8"))
        return contenu if isinstance(contenu, dict) else {}
    except (OSError, ValueError):
        return {}


def annuler(journal=None):
    """Remet les fichiers du dernier rangement à leur place. Rend leur nombre."""
    journal = Path(journal or DONNEES / "rangement-dernier.json")
    contenu, remis = lire_journal(journal), []
    for avant, apres in reversed(contenu.get("fichiers", [])):
        if os.path.lexists(apres) and not os.path.lexists(avant):
            shutil.move(apres, avant)
            remis.append(avant)
    for dossier in contenu.get("crees", []):
        try:
            os.rmdir(dossier)  # seulement s'il est vide
        except OSError:
            pass
    journal.unlink(missing_ok=True)
    if remis:  # le mode automatique n'y touchera plus
        ecrire(journal.with_name("rangement-refus.json"), [*refuses(journal), *remis][-2000:])
    return len(remis)


def refuses(journal=None):
    """Fichiers remis à leur place par l'utilisateur."""
    try:
        contenu = json.loads(Path(journal or DONNEES / "x").with_name("rangement-refus.json").read_text(encoding="utf-8"))
        return contenu if isinstance(contenu, list) else []
    except (OSError, ValueError):
        return []
