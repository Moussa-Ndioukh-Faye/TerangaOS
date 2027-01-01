"""TérangaOS — lit le texte d'un document (Word, Excel, PowerPoint, LibreOffice, PDF, texte)."""
import re
import shutil
import subprocess
import zipfile
from html import unescape
from pathlib import Path

LISIBLES = (".docx", ".odt", ".xlsx", ".ods", ".pptx", ".odp", ".pdf", ".txt", ".md", ".csv", ".rtf")
LIMITE = 5_000_000  # octets lus au plus dans un fichier : un document piégé ne remplit pas la mémoire


def lire(fichier, longueur=20_000):
    """Début du texte d'un document, ou "" s'il est illisible."""
    fichier = Path(fichier)
    fin = fichier.suffix.lower()
    try:
        if fin == ".pdf":
            if not shutil.which("pdftotext"):
                return ""
            sortie = subprocess.run(["pdftotext", "-l", "15", "-nopgbrk", "--", str(fichier.absolute()), "-"],
                                    capture_output=True, timeout=20, check=False).stdout
            return sortie[:longueur * 4].decode("utf-8", "replace")[:longueur].strip()
        if fin in (".txt", ".md", ".csv"):
            with open(fichier, "rb") as source:
                return source.read(longueur * 4).decode("utf-8", "replace")[:longueur].strip()
        if fin in (".docx", ".odt", ".xlsx", ".ods", ".pptx", ".odp"):
            return _archive(fichier, longueur)
    except (OSError, ValueError, zipfile.BadZipFile, NotImplementedError, RuntimeError, subprocess.SubprocessError):
        pass
    return ""


def _archive(fichier, longueur):
    morceaux, reste = [], LIMITE
    with zipfile.ZipFile(fichier) as archive:
        noms = [n for n in archive.namelist() if re.fullmatch(
            r"word/document\.xml|xl/sharedStrings\.xml|xl/worksheets/sheet\d+\.xml|ppt/slides/slide\d+\.xml|content\.xml", n)]
        noms.sort(key=lambda n: [int(x) for x in re.findall(r"\d+", n)])
        for nom in noms:
            with archive.open(nom) as partie:
                xml = partie.read(reste).decode("utf-8", "replace")
            reste -= len(xml)
            if nom.startswith("xl/worksheets/"):  # texte écrit dans la feuille ; les nombres ne servent pas ici
                xml = "\n".join(re.findall(r"<is>.*?</is>", xml, re.S))
            xml = re.sub(r"</(w:p|a:p|si|text:p|text:h)>|<w:br[^>]*/>", "\n", xml)
            morceaux.append(unescape(re.sub(r"<[^>]*>", "", xml)))
            if reste <= 0 or sum(map(len, morceaux)) > longueur:
                break
    return "\n".join(morceaux)[:longueur].strip()
