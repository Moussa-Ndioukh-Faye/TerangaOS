#!/usr/bin/env python3
"""Crée les modèles de Téranga One. Usage : tools/modeles/generer.py
   (pip install python-docx openpyxl python-pptx)"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.lang import MSO_LANGUAGE_ID
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Cm as PCm
from pptx.util import Pt as PPt

SORTIE = Path(__file__).resolve().parents[2] / "config/includes.chroot/usr/share/terangaos/modeles"
ORANGE, BRUN, CREME = "C8570F", "2A1408", "FBF3E4"
POLICE = "Carlito"  # mêmes largeurs que Calibri : la page ne bouge pas dans Word


def texte():
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2)
    s.top_margin = s.bottom_margin = Cm(2)
    d.styles["Normal"].font.name, d.styles["Normal"].font.size = POLICE, Pt(11)
    langue = OxmlElement("w:lang")  # correcteur en français
    langue.set(qn("w:val"), "fr-FR")
    for ancien in d.styles.element.findall(".//" + qn("w:lang")):
        ancien.set(qn("w:val"), "fr-FR")
    d.styles["Normal"].element.get_or_add_rPr().append(langue)
    for n, taille in ((1, 16), (2, 13)):
        t = d.styles[f"Heading {n}"]
        t.font.name, t.font.size, t.font.bold = POLICE, Pt(taille), True
        t.font.color.rgb = RGBColor.from_string(ORANGE)
        t.element.rPr.rFonts.attrib.clear()
        t.font.name = POLICE
    return d


def ligne(d, contenu, taille=11, gras=False, couleur=None, place=None, apres=4):
    p = d.add_paragraph()
    r = p.add_run(contenu)
    r.font.size, r.bold = Pt(taille), gras
    if couleur:
        r.font.color.rgb = RGBColor.from_string(couleur)
    if place is not None:
        p.alignment = place
    p.paragraph_format.space_after = Pt(apres)
    return p


def cv():
    d = texte()
    ligne(d, "Prénom NOM", 26, True, BRUN, apres=0)
    ligne(d, "Métier ou poste recherché", 14, False, ORANGE)
    ligne(d, "Ville, Sénégal  |  77 000 00 00  |  prenom.nom@exemple.sn", 10.5, apres=10)
    for titre, lignes in (
        ("Profil", ["Deux ou trois phrases : ce que vous savez faire et ce que vous cherchez."]),
        ("Expérience", ["Poste, Entreprise, Ville (mois année – mois année)", "• Une action, avec un résultat chiffré", "• Une autre action"]),
        ("Formation", ["Diplôme, Établissement (année)", "Baccalauréat, série, Lycée (année)"]),
        ("Compétences", ["Informatique : …", "Métier : …"]),
        ("Langues", ["Français, wolof, anglais (préciser le niveau)"])):
        d.add_heading(titre, 1)
        for x in lignes:
            ligne(d, x)
    d.save(SORTIE / "cv.docx")


def lettre():
    d = texte()
    for x in ("Prénom NOM", "Adresse, Ville", "77 000 00 00", "prenom.nom@exemple.sn"):
        ligne(d, x, apres=0)
    ligne(d, "À Madame / Monsieur [fonction]", place=AL.RIGHT, apres=0).paragraph_format.space_before = Pt(18)
    ligne(d, "[Service ou établissement]", place=AL.RIGHT, apres=0)
    ligne(d, "Dakar, le [date]", place=AL.RIGHT, apres=22)
    p = ligne(d, "Objet : ", gras=True, apres=16)
    p.add_run("[demande de …]")
    for x in ("Madame, Monsieur,",
              "Je me permets de vous écrire pour [dire la demande en une phrase].",
              "[Expliquer la situation et les raisons, en deux ou trois phrases.]",
              "Vous trouverez ci-joint [liste des pièces]. Je reste à votre disposition pour toute information.",
              "Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées."):
        ligne(d, x, apres=10)
    ligne(d, "Prénom NOM", place=AL.RIGHT).paragraph_format.space_before = Pt(36)
    d.save(SORTIE / "lettre.docx")


def rapport():
    d = texte()
    ligne(d, "Établissement ou entreprise", 12, True, BRUN, AL.CENTER, 150)
    ligne(d, "Titre du rapport", 28, True, ORANGE, AL.CENTER, 6)
    ligne(d, "Sous-titre ou matière", 14, False, BRUN, AL.CENTER, 160)
    for x in ("Présenté par : Prénom NOM", "Encadré par : Prénom NOM", "Année 20… – 20…"):
        ligne(d, x, 12, place=AL.CENTER)
    d.add_page_break()
    for titre, x in (("Introduction", "Le sujet, la question posée et le plan."),
                     ("1. Contexte", "Ce qu'il faut savoir avant de commencer."),
                     ("2. Travail réalisé", "Ce qui a été fait, étape par étape."),
                     ("3. Résultats", "Ce que l'on obtient, avec des chiffres et des images."),
                     ("Conclusion", "La réponse à la question, les limites et la suite."),
                     ("Sources", "Auteur, titre, année, adresse.")):
        d.add_heading(titre, 1)
        ligne(d, x, apres=12)
    d.save(SORTIE / "rapport.docx")


FIN = Side(style="thin", color="D9C7A8")


def entete(f, rang, titres):
    for i, t in enumerate(titres, 1):
        c = f.cell(rang, i, t)
        c.font = Font(name=POLICE, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=ORANGE)
        c.alignment = Alignment(horizontal="left" if i == 1 else "right")


def finir(f, largeurs):
    for lettre_, largeur in zip("ABCDEF", largeurs):
        f.column_dimensions[lettre_].width = largeur
    for rang in f.iter_rows():
        for c in rang:
            if c.font.name != POLICE:
                c.font = Font(name=POLICE, size=11)
    f.sheet_view.showGridLines = False
    f.page_setup.paperSize, f.page_setup.fitToWidth, f.page_setup.fitToHeight = 9, 1, 0
    f.sheet_properties.pageSetUpPr.fitToPage = True


def facture():
    w = Workbook()
    f = w.active
    f.title = "Facture"
    f["A1"] = "FACTURE"
    f["A1"].font = Font(name=POLICE, size=24, bold=True, color=ORANGE)
    for r, (a, b) in enumerate((("Votre entreprise", "Facture n° : 001"), ("Adresse, téléphone", "Date : "),
                                ("NINEA : ", "À payer avant le : ")), 3):
        f.cell(r, 1, a), f.cell(r, 3, b)
    f["A7"] = "Client : nom, adresse, téléphone"
    entete(f, 9, ("Désignation", "Quantité", "Prix unitaire (F CFA)", "Montant (F CFA)"))
    for r in range(10, 20):
        f.cell(r, 4, f'=IF(B{r}*C{r}=0,"",B{r}*C{r})')
        for c in range(1, 5):
            f.cell(r, c).border = Border(bottom=FIN)
            if c > 1:
                f.cell(r, c).number_format = "#,##0"
    f["A10"], f["B10"], f["C10"] = "Exemple : réparation d'ordinateur", 1, 15000
    for r, (nom, formule) in enumerate((("Total hors taxes", "=SUM(D10:D19)"), ("TVA", "=D21*B22"),
                                        ("Total à payer", "=D21+D22")), 21):
        f.cell(r, 3, nom), f.cell(r, 4, formule).number_format
        f.cell(r, 4).number_format = '#,##0" F"'
    f["B22"] = 0.18
    f["B22"].number_format = "0%"
    for x in ("C23", "D23"):
        f[x].font = Font(name=POLICE, bold=True, size=13, color=BRUN)
        f[x].fill = PatternFill("solid", fgColor=CREME)
    f["A25"] = "Le taux de TVA se change dans la case B22 : mettez 0 si vous n'êtes pas concerné."
    f["A26"] = "Paiement : espèces, virement, Wave ou Orange Money au "
    finir(f, (44, 11, 24, 20))
    w.save(SORTIE / "facture.xlsx")


def budget():
    w = Workbook()
    f = w.active
    f.title = "Budget"
    f["A1"] = "Budget du mois"
    f["A1"].font = Font(name=POLICE, size=22, bold=True, color=ORANGE)
    entete(f, 3, ("Argent qui entre", "Prévu (F CFA)", "Réel (F CFA)"))
    for r, n in enumerate(("Salaire ou bourse", "Aide de la famille", "Autre"), 4):
        f.cell(r, 1, n)
    entete(f, 9, ("Dépenses", "Prévu (F CFA)", "Réel (F CFA)"))
    for r, n in enumerate(("Logement", "Nourriture", "Transport", "Électricité et eau", "Téléphone et Internet",
                           "Études", "Santé", "Famille", "Tontine ou épargne", "Autre"), 10):
        f.cell(r, 1, n)
    for nom, r, bas, haut in (("Total", 7, 4, 6), ("Total", 20, 10, 19)):
        f.cell(r, 1, nom)
        for c in "BC":
            f[f"{c}{r}"] = f"=SUM({c}{bas}:{c}{haut})"
    f["A22"], f["B22"], f["C22"] = "Il reste", "=B7-B20", "=C7-C20"
    for r in list(range(4, 8)) + list(range(10, 21)) + [22]:
        for c in range(1, 4):
            f.cell(r, c).border = Border(bottom=FIN)
            if c > 1:
                f.cell(r, c).number_format = "#,##0"
            if r in (7, 20, 22):
                f.cell(r, c).font = Font(name=POLICE, bold=True, size=13 if r == 22 else 11, color=BRUN)
                f.cell(r, c).fill = PatternFill("solid", fgColor=CREME)
    finir(f, (34, 18, 18))
    w.save(SORTIE / "budget.xlsx")


def expose():
    p = Presentation()
    p.slide_width, p.slide_height = PCm(33.867), PCm(19.05)

    def bloc(d, x, y, l, h, lignes, taille, couleur, gras=False):
        cadre = d.shapes.add_textbox(PCm(x), PCm(y), PCm(l), PCm(h)).text_frame
        cadre.word_wrap = True
        for i, t in enumerate(lignes):
            a = cadre.paragraphs[0] if i == 0 else cadre.add_paragraph()
            a.space_after = PPt(12)
            r = a.add_run()
            r.text, r.font.size, r.font.bold, r.font.name = t, PPt(taille), gras, POLICE
            r.font.color.rgb = PRGB.from_string(couleur)
            r.font.language_id = MSO_LANGUAGE_ID.FRENCH

    def page(fond):
        d = p.slides.add_slide(p.slide_layouts[6])
        d.background.fill.solid()
        d.background.fill.fore_color.rgb = PRGB.from_string(fond)
        return d

    d = page(BRUN)
    bloc(d, 2.5, 6, 28, 4, ["Titre de l'exposé"], 48, "FFFFFF", True)
    bloc(d, 2.5, 10, 28, 3, ["Prénom NOM, classe, date"], 22, "F7A13C")
    for titre, lignes in (("Le plan", ["1. La question", "2. Ce que nous avons fait", "3. Ce que nous retenons"]),
                          ("La question", ["Une phrase claire.", "Pourquoi elle compte."]),
                          ("Ce que nous avons fait", ["Une idée par ligne.", "Une image vaut mieux qu'un long texte."]),
                          ("Ce que nous retenons", ["La réponse en une phrase.", "Merci. Des questions ?"])):
        d = page("FFFFFF")
        barre = d.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, PCm(.7), p.slide_height)
        barre.fill.solid()
        barre.fill.fore_color.rgb = PRGB.from_string(ORANGE)
        barre.line.fill.background()
        bloc(d, 2.5, 1.8, 28, 2.5, [titre], 36, BRUN, True)
        bloc(d, 2.5, 5.5, 28, 11, lignes, 26, "3C2A1E")
    p.save(SORTIE / "expose.pptx")


if __name__ == "__main__":
    for f_ in (cv, lettre, rapport, facture, budget, expose):
        f_()
    print("\n".join(sorted(x.name for x in SORTIE.iterdir())))
