# Documentation officielle de TérangaOS

| Document | Référence | Version | PDF | Normes |
| :--- | :--- | :--- | :--- | :--- |
| Cahier des charges | `TOS-CDC-001` | 1.0 | [TerangaOS-cahier-des-charges.pdf](pdf/TerangaOS-cahier-des-charges.pdf) | ISO/IEC/IEEE 29148:2018, NF X50-151 |
| Conception et architecture | `TOS-DOC-CONC-001` | 2.1 | [TerangaOS-conception.pdf](pdf/TerangaOS-conception.pdf) | IEEE 1016-2009, ISO/IEC/IEEE 42010:2022, ISO/IEC/IEEE 26514 |
| Présentation du projet (Beamer 16:9, 16 diapositives) | — | 1.1 | [TerangaOS-presentation.pdf](pdf/TerangaOS-presentation.pdf) | — |
| Guide de TérangaOS Serveur | `TOS-GUI-SRV-001` | 1.0 | [TerangaOS-serveur.pdf](pdf/TerangaOS-serveur.pdf) | — |

Le cahier des charges et la conception suivent aussi la présentation d'un rapport académique (ESP / UCAD) : fiche documentaire, historique des révisions, validation, sommaire, listes des figures et des tableaux, sigles, introduction et conclusion générales, bibliographie, glossaire.

## Organisation

```
documentation/
├── commun/
│   ├── terangaos.sty      mise en forme commune (page de garde, couleurs, encadrés, exigences…)
│   ├── fonts/             police Ubuntu (Ubuntu Font Licence)
│   └── img/               logo, fonds d'écran, captures
├── conception/
│   ├── conception.tex     document principal
│   └── chapitres/         un fichier par chapitre
├── cahier-des-charges/
│   └── cahier-des-charges.tex
├── presentation/
│   └── presentation.tex   diapositives Beamer
├── serveur/
│   └── serveur.tex        guide de TérangaOS Serveur
├── pdf/                   PDF compilés (à jour avec les sources)
└── compiler.sh            compilation
```

## Compiler

```bash
sudo apt install texlive-xetex texlive-lang-french texlive-latex-extra texlive-pictures
cd docs/documentation
./compiler.sh                 # tous les documents
./compiler.sh conception      # un seul
```

## Modifier un document

1. Modifiez le fichier `.tex` concerné (un chapitre = un fichier).
2. Ajoutez une ligne dans l'**historique des révisions** et augmentez la **version** (`\docVersion`) en tête du document.
3. Compilez avec `./compiler.sh` et vérifiez le PDF.
4. Proposez la modification par pull request, avec le PDF mis à jour.

Licence de la documentation : [Creative Commons BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr).
