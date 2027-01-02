<div align="center">

<img src="docs/images/banner.jpg" alt="TérangaOS" width="100%">

<h1>TérangaOS</h1>

<p><strong>Le système d'exploitation sénégalais : une distribution Linux libre, basée sur Debian 13 et GNOME 48.</strong></p>

[![Build](https://img.shields.io/github/actions/workflow/status/Moussa-Ndioukh-Faye/TerangaOS/build-iso.yml?branch=main&style=flat-square&label=build)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml)
[![Version](https://img.shields.io/github/v/release/Moussa-Ndioukh-Faye/TerangaOS?include_prereleases&style=flat-square&label=version&color=c85200)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases)
[![Licence](https://img.shields.io/badge/licence-GPL--3.0-4a2a12?style=flat-square)](LICENSE)

[Site officiel](https://terangaos.com) &nbsp;|&nbsp;
[Télécharger](https://terangaos.com/telecharger) &nbsp;|&nbsp;
[Documentation](https://terangaos.com/documentation) &nbsp;|&nbsp;
[Dépannage](https://terangaos.com/depannage) &nbsp;|&nbsp;
[Contribuer](CONTRIBUTING.md)

</div>

## Présentation

TérangaOS est un système d'exploitation complet pour les études, le
développement et l'apprentissage de la cybersécurité. Il s'appuie sur la
stabilité de Debian et y ajoute un bureau prêt à l'emploi et des outils pensés
pour le Sénégal : accès aux services en ligne du pays, calendrier des jours
fériés et réduction de la consommation de données.

<table>
  <tr>
    <td width="50%"><img src="docs/images/capture-atelier.jpg" alt="Bureau de TérangaOS, application Atelier ouverte"></td>
    <td width="50%"><img src="docs/images/capture-connexion.jpg" alt="Écran de connexion de TérangaOS"></td>
  </tr>
  <tr>
    <td align="center"><sub>Atelier : les logiciels par métier</sub></td>
    <td align="center"><sub>Connexion et verrouillage</sub></td>
  </tr>
  <tr>
    <td><img src="docs/images/capture-barre-en-bas.jpg" alt="Bureau avec la barre en bas, comme sous Windows"></td>
    <td><img src="docs/images/capture-installateur.jpg" alt="Installateur graphique de TérangaOS"></td>
  </tr>
  <tr>
    <td align="center"><sub>Barre en bas, au choix</sub></td>
    <td align="center"><sub>Installateur</sub></td>
  </tr>
</table>

## Fonctionnalités

- **Bureau GNOME 48** : menus Applications, Raccourcis et Système, dock à
  gauche ou barre en bas, widgets, thème clair le jour et sombre le soir.
- **Atelier** : logiciels de bureautique, de développement, de cybersécurité et
  d'IA, ouverts ou installés en un clic.
- **Facile en venant de Windows** : barre en bas au choix, mêmes raccourcis, aide
  pour les fichiers `.exe`.
- **Services Sénégal** : numéros d'urgence visibles sans Internet, et 27 services
  (e-Sénégal, Senelec, Campusen, Wave…), avec le raccourci `Super + Alt + S`.
- **Guide sans Internet** : prise en main, réglages, erreurs fréquentes et
  solutions.
- **Économie de données** : suspend les téléchargements en arrière-plan sur une
  connexion limitée.
- **Jours fériés du Sénégal** : fêtes civiles, chrétiennes et musulmanes (dates
  indicatives pour ces dernières).
- **Sécurité** : correctifs Debian automatiques, pare-feu actif, AppArmor, aucun
  service ouvert sur le réseau, chiffrement du disque en option.
- **Trois langues** pour les applications TérangaOS : français, anglais et
  wolof.

## Éditions

| Édition | Usage | Contenu principal | ISO |
| :--- | :--- | :--- | ---: |
| `core` | Bureau et développement | GNOME, Firefox, Atelier, Geany, Python, Node.js, Git, Docker | 1,8 Go |
| `cyber` | Cybersécurité | `core`, nmap, Zenmap, Wireshark, hashcat, sqlmap, Metasploit (Docker) | 2 Go |
| `ia` | Intelligence artificielle | `core`, Ollama, PyTorch, Transformers, JupyterLab | 2,3 Go |

Les éditions `core` et `cyber` se téléchargent depuis GitHub. L'édition `ia`,
trop volumineuse pour GitHub, est sur
[SourceForge](https://sourceforge.net/projects/terangaos/files/). L'édition
`full` (`cyber` et `ia` réunies) se construit localement. Les outils d'IA
s'installent aussi dans `core` et `cyber`, depuis l'Atelier ou avec
`teranga-ia installer` (environ 3 Go).

**Configuration minimale :** processeur x86-64 à 2 cœurs, 4 Go de mémoire (8 Go
pour `ia`), 25 Go de disque (40 Go pour `ia`), BIOS ou UEFI.

## Installation

**1. Télécharger** l'édition choisie depuis le
[site officiel](https://terangaos.com/telecharger) (hébergement officiel des ISO
sur [SourceForge](https://sourceforge.net/projects/terangaos/files/), compression
ZSTD officielle). Téléchargez aussi le fichier `SHA256SUMS` (ou le
`<iso>.sha256`) publié à côté de l'ISO, puis vérifiez l'intégrité :

```bash
# Vérifier une ISO téléchargée (dans le même dossier que SHA256SUMS)
sha256sum -c SHA256SUMS --ignore-missing

# Ou vérifier un fichier .sha256 individuel
sha256sum -c terangaos-1.6.1-core-amd64.iso.sha256
```

**2. Créer une clé USB** avec [balenaEtcher](https://etcher.balena.io), ou
utiliser l'image directement dans VirtualBox, VMware ou QEMU.

**3. Démarrer** sur l'image et choisir « Essayer TérangaOS ». La session d'essai
s'ouvre sans mot de passe et ne modifie pas le disque.

**4. Installer** avec l'icône « Installer » du dock.

Le [guide d'installation](https://terangaos.com/documentation#installer)
détaille chaque étape.

## Mettre à jour

Depuis une version 1.2, 1.2.1, 1.3 ou 1.4 installée, sans réinstaller. Sauvegardez vos
fichiers avant :

```bash
wget -qO- https://terangaos.com/mettre-a-jour.sh | sudo bash
```

Un problème ? La page [Dépannage](https://terangaos.com/depannage) réunit
les erreurs fréquentes et leurs solutions. Vous venez de Windows ? Voici
[vos repères](https://terangaos.com/venir-de-windows).

## Construire l'image

Sur Ubuntu, avec Docker et 25 Go d'espace libre :

```bash
git clone https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git
cd TerangaOS
./build-docker.sh --variant core
```

L'image est créée dans `build/`. Les autres options sont listées par
`./build.sh help`. La construction n'est pas possible depuis WSL ni depuis un
dossier Windows.

<details>
<summary>Organisation du dépôt</summary>

<br>

| Chemin | Rôle |
| :--- | :--- |
| `build.sh`, `build-docker.sh` | Construction de l'image avec live-build |
| `config/` | Listes de paquets, scripts de configuration et fichiers du système |
| `packaging/` | Paquets Debian `terangaos-*` |
| `po/` | Traductions |
| `site/` | Site officiel |
| `tests/` | Tests du dépôt et démarrage de l'image dans QEMU |
| `tools/` | Génération du logo, des icônes, des fonds d'écran et des thèmes |
| `docs/` | Documentation technique et notes de version |

</details>

## État du projet

TérangaOS est en **pré-version**. Il est conseillé de l'essayer dans une machine
virtuelle avant de l'installer sur un ordinateur de travail.

| Élément | État |
| :--- | :--- |
| Session d'essai, menus BIOS et UEFI | Vérifiés automatiquement dans QEMU |
| Démarrage de l'image avec Secure Boot | Vérifié automatiquement dans QEMU |
| Installation complète sur disque (UEFI et BIOS, avec et sans Internet) | Vérifiée automatiquement dans QEMU |
| Installation à côté de Windows (UEFI et BIOS) | Vérifiée automatiquement dans QEMU |
| Compatibilité avec des ordinateurs réels | À valider, [retours bienvenus](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/issues/11) |
| Mise à jour sans réinstaller | Avec `mettre-a-jour.sh`. Automatique dès que la clé de signature est prête ([détails](docs/MISES-A-JOUR.md)) |
| Traduction en wolof | À relire par des locuteurs natifs |

L'évolution prévue est décrite dans la [feuille de route](ROADMAP.md).

## Documentation

- [Cahier des charges](docs/documentation/pdf/TerangaOS-cahier-des-charges.pdf)
- [Dossier de conception](docs/documentation/pdf/TerangaOS-conception.pdf)
- [Décisions d'architecture](docs/decisions/)
- [Plan qualité](docs/QUALITE.md)
- [Historique des versions](CHANGELOG.md)

## Contribuer

Les contributions sont ouvertes à tous : tests sur ordinateur réel, traduction,
documentation, design ou code. Le [guide de contribution](CONTRIBUTING.md)
explique comment commencer. Les échanges suivent le
[code de conduite](CODE_OF_CONDUCT.md).

Une faille de sécurité se signale en privé, selon la procédure de
[SECURITY.md](SECURITY.md).

## Licence

TérangaOS est distribué sous [licence GNU GPL version 3](LICENSE). Les logiciels
inclus conservent leur propre licence. Les symboles des icônes viennent de
[Phosphor Icons](https://phosphoricons.com) (licence MIT). Le projet n'est affilié ni à Debian, ni à
Canonical, ni à la GNOME Foundation.

Projet créé et maintenu par
[Moussa Ndioukh Faye](https://github.com/Moussa-Ndioukh-Faye), École Supérieure
Polytechnique de Dakar (ESP / UCAD). Contact : <contact@terangaos.com>.
