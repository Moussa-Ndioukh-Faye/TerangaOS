<div align="center">

<img src="docs/images/banner.jpg" alt="TérangaOS — Innover. Partager. Avancer." width="100%">

# TérangaOS

**Distribution GNU/Linux libre, basée sur Debian 13 et GNOME 48, conçue au Sénégal.**

[Site officiel](https://terangaos.vercel.app) · [Télécharger](https://terangaos.vercel.app/telecharger) · [Documentation](https://terangaos.vercel.app/documentation) · [Notes de version](docs/notes-de-version/) · [Contribuer](CONTRIBUTING.md)

[![Build et tests](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml/badge.svg)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml)
[![Dernière version](https://img.shields.io/github/v/release/Moussa-Ndioukh-Faye/TerangaOS?include_prereleases&label=version&color=E07A1F)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases)
![Base Debian 13](https://img.shields.io/badge/base-Debian%2013%20trixie-A81D33)
![Bureau GNOME 48](https://img.shields.io/badge/bureau-GNOME%2048-4A86CF)
[![Licence GPL-3.0](https://img.shields.io/badge/licence-GPL--3.0-2A1408)](LICENSE)

</div>

---

## Sommaire

1. [Présentation](#présentation)
2. [Télécharger](#télécharger)
3. [Éditions](#éditions)
4. [Fonctionnalités](#fonctionnalités)
5. [Configuration requise](#configuration-requise)
6. [Installer](#installer)
7. [Construire l'ISO](#construire-liso)
8. [Architecture](#architecture)
9. [Qualité et tests](#qualité-et-tests)
10. [Sécurité](#sécurité)
11. [Documentation](#documentation)
12. [Contribuer](#contribuer)
13. [Licence](#licence)

## Présentation

TérangaOS est une distribution GNU/Linux destinée aux étudiants, aux
entreprises et aux administrations d'Afrique de l'Ouest. Elle reprend la base
stable de **Debian 13 « trixie »** et y ajoute :

- un bureau **GNOME 48** prêt à l'emploi, à l'identité visuelle « Djolof » ;
- des outils adaptés au contexte local : services en ligne sénégalais,
  calendrier des jours fériés, économie de données sur connexion limitée ;
- trois éditions selon l'usage : bureau et développement, cybersécurité,
  intelligence artificielle ;
- des mises à jour de sécurité automatiques et des paquets propres, publiés
  dans un dépôt APT signé.

<p align="center">
  <img src="docs/images/capture-bureau.jpg" alt="Bureau de TérangaOS" width="100%"><br>
  <sub>Bureau de TérangaOS : menus Applications, Raccourcis et Système, dock avec libellés, widgets Système et Réseau.</sub>
</p>

> [!NOTE]
> TérangaOS est en phase de validation (pré-versions). Testez-le d'abord en
> session d'essai ou dans une machine virtuelle avant de l'installer sur un
> ordinateur de travail.

## Télécharger

Les images ISO sont publiées dans les
[versions GitHub](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases),
avec le fichier `SHA256SUMS` et les notes de version. La page
[Télécharger](https://terangaos.vercel.app/telecharger) du site renvoie
toujours vers la dernière version.

Les fichiers de plus de 2 Gio sont publiés en morceaux (`.part0`, `.part1`).
Rassemblez-les, puis vérifiez l'intégrité de l'image :

```bash
cat terangaos-1.1.1-core-amd64.iso.part* > terangaos-1.1.1-core-amd64.iso
sha256sum -c terangaos-1.1.1-core-amd64.iso.sha256
```

Pour créer une clé USB démarrable : balenaEtcher, Rufus (mode DD) ou `dd`
(remplacez `/dev/sdX` par la clé, après vérification) :

```bash
sudo dd if=terangaos-1.1.1-core-amd64.iso of=/dev/sdX bs=4M status=progress conv=fsync
```

## Éditions

| Édition | Contenu | Image ISO | Disque minimal |
| :--- | :--- | :---: | :---: |
| `core` | Bureau GNOME 48, Firefox, GNOME Logiciels, Python, Node.js, Git, Docker | ≈ 2,2 Go | 15 Go |
| `cyber` | `core` + nmap, Wireshark, hashcat, John, hydra, sqlmap, nikto, Metasploit | ≈ 2,4 Go | 20 Go |
| `full` | `cyber` + Ollama, PyTorch (CPU), Jupyter, Transformers, LangChain | ≈ 7 Go | 30 Go |

Les éditions `core` et `cyber` sont publiées à chaque version. L'édition
`full` dépasse les limites de GitHub et se construit localement.

## Fonctionnalités

| Domaine | Description |
| :--- | :--- |
| Bureau | GNOME 48 avec le thème Yaru et la police Ubuntu, barre supérieure avec menus Applications, Raccourcis et Système, dock vertical avec libellés, widgets Système et Réseau. |
| Thème automatique | Thème clair « Djolof » le jour, sombre « Harmattan » le soir. |
| Services sénégalais | Accès direct à service-public.gouv.sn, Teledac, Senelec, Sen'Eau, Wave, ESP/UCAD et RTS (`Super + Alt + S`). |
| Jours fériés | Fêtes civiles, chrétiennes et musulmanes du Sénégal (dates musulmanes indicatives). |
| Économie de données | Marque la connexion comme limitée pour suspendre les téléchargements en arrière-plan. |
| Langues | Interface en français ; applications TérangaOS traduites en anglais et en wolof. |
| Logiciels | GNOME Logiciels avec les dépôts Debian et Flathub. |
| Mises à jour | Correctifs de sécurité Debian appliqués automatiquement ; paquets `terangaos-*` dans un dépôt APT signé. |
| Installation | Installateur graphique Calamares : effacement du disque, installation à côté de Windows, partitionnement manuel, chiffrement complet du disque. Fonctionne sans connexion Internet. |
| Machines virtuelles | Outils invités VMware, SPICE (VirtualBox, GNOME Boxes) et QEMU/KVM. |

## Configuration requise

| Élément | Minimum | Conseillé |
| :--- | :--- | :--- |
| Processeur | x86-64, 2 cœurs | 4 cœurs |
| Mémoire | 4 Go (8 Go pour `full`) | 8 Go |
| Disque | 15 Go (`core`), 20 Go (`cyber`), 30 Go (`full`) | 40 Go, SSD |
| Micrologiciel | BIOS ou UEFI | UEFI, Secure Boot pris en charge |

Les processeurs ARM (Raspberry Pi, Mac Apple Silicon) ne sont pas encore pris
en charge.

## Installer

1. Démarrez sur la clé USB et choisissez **Essayer TérangaOS**. La session
   d'essai s'ouvre sans mot de passe (utilisateur `teranga`).
2. Lancez **Installer TérangaOS** depuis le dock.
3. Choisissez la langue, le fuseau horaire, le clavier, puis le disque.
   L'option « Chiffrer le système » protège les données en cas de vol.
4. Créez votre compte et votre mot de passe, puis redémarrez.

Guide détaillé et questions fréquentes :
[terangaos.vercel.app/documentation](https://terangaos.vercel.app/documentation).
Sur un système installé, la mise à jour se fait comme sous Debian :

```bash
sudo apt update && sudo apt upgrade
```

## Construire l'ISO

### Depuis Ubuntu ou toute machine avec Docker (recommandé)

Le paquet `live-build` d'Ubuntu est trop ancien pour Debian 13 : le script
`build-docker.sh` construit l'image dans un conteneur Debian.

```bash
sudo apt install docker.io git
sudo usermod -aG docker "$USER"        # puis se déconnecter et se reconnecter

git clone https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git ~/TerangaOS
cd ~/TerangaOS
./build-docker.sh --variant core       # environ 30 à 45 minutes
```

L'image est produite dans `build/terangaos-<version>-core-amd64.iso`, avec son
fichier `.sha256`. Prévoir 25 Go libres pour `core` et 40 Go pour `full`.

### Depuis Debian 13

```bash
sudo apt install live-build debootstrap xorriso squashfs-tools isolinux \
    syslinux-common grub-efi-amd64-bin grub-pc-bin mtools dosfstools
sudo ./build.sh --variant core
```

### Options

| Commande | Rôle |
| :--- | :--- |
| `./build.sh help` | Liste des options |
| `sudo ./build.sh check` | Vérification de la machine de build |
| `sudo ./build.sh clean --variant core` | Suppression d'un build |
| `sudo ./clean.sh` | Suppression de tous les builds et du cache |
| `SNAPSHOT_DATE=20261201T000000Z ./build-docker.sh` | Build reproductible à partir d'un instantané Debian |
| `GPG_KEY=<id> sudo -E ./build.sh` | Signature de l'image |

> [!WARNING]
> Ne construisez pas depuis WSL ni depuis un dossier Windows ou OneDrive :
> ces systèmes de fichiers ne conviennent pas à `debootstrap`.

### Tester l'image

```bash
sudo apt install qemu-system-x86 ovmf
qemu-system-x86_64 -enable-kvm -m 4G -smp 2 -cdrom build/terangaos-*-core-amd64.iso
```

## Architecture

```mermaid
flowchart LR
    A[build-docker.sh] --> B[Conteneur Debian 13]
    B --> C[build.sh / live-build]
    C --> D[Listes de paquets]
    C --> E[Paquets terangaos-*]
    D --> F[Hooks common, cyber, full]
    E --> F
    F --> G[(ISO hybride, SHA256, SBOM)]
    G --> H[Test QEMU]
    H --> I[Publication GitHub et dépôt APT]
```

| Chemin | Contenu |
| :--- | :--- |
| `build.sh`, `build-docker.sh` | Construction de l'image (live-build, Debian 13) |
| `config/package-lists/` | Paquets Debian par domaine (base, bureau, développement, cybersécurité, IA) |
| `config/hooks/` | Scripts exécutés dans l'image : base, design, installateur, outils par édition |
| `config/includes.chroot/` | Fichiers du système : applications `teranga-*`, extension GNOME, thèmes, réglages |
| `packaging/` | Construction des paquets Debian et du dépôt APT signé |
| `po/`, `tools/i18n/` | Traductions anglais et wolof |
| `tools/branding/` | Génération du logo, des fonds d'écran, du thème GRUB et du diaporama |
| `tests/` | Tests du dépôt et test de démarrage de l'ISO dans QEMU |
| `site/` | Site officiel (Astro, déployé sur Vercel) |
| `docs/` | Cahier des charges, conception, décisions d'architecture, notes de version |

## Qualité et tests

Chaque modification passe par une pull request et des vérifications
automatiques :

- ShellCheck, `bash -n`, validation des lanceurs, tests du dépôt ;
- construction des paquets Debian et contrôle `lintian` ;
- construction complète de l'ISO, puis démarrage dans QEMU : bureau de la
  session d'essai, écran de connexion, installateur avec un disque de 40 Go,
  menus BIOS et UEFI, démarrage avec Secure Boot ;
- vérification du dépôt de paquets embarqué pour l'installation hors ligne.

Le plan qualité et les critères mesurables sont décrits dans
[docs/QUALITE.md](docs/QUALITE.md).

## Sécurité

- Paquets issus des dépôts Debian signés, correctifs de sécurité automatiques.
- Paquets TérangaOS publiés dans un dépôt APT signé ; la clé privée n'est
  jamais stockée dans le dépôt.
- Chaque image est livrée avec sa somme SHA256 et contient l'inventaire de
  ses logiciels (`/etc/terangaos-sbom.json`).
- Metasploit est fourni par son image Docker officielle ; Ollama et la pile
  Python IA sont épinglés à des versions précises.
- Aucune télémétrie.

Pour signaler une vulnérabilité, utilisez le
[signalement privé](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/security/advisories/new)
et consultez [SECURITY.md](SECURITY.md).

## Documentation

| Document | Contenu |
| :--- | :--- |
| [Cahier des charges](docs/documentation/pdf/TerangaOS-cahier-des-charges.pdf) | Besoins, exigences numérotées, critères d'acceptation, traçabilité (ISO/IEC/IEEE 29148) |
| [Dossier de conception](docs/documentation/pdf/TerangaOS-conception.pdf) | Architecture et fonctionnement détaillé (IEEE 1016, ISO/IEC/IEEE 42010) |
| [Présentation](docs/documentation/pdf/TerangaOS-presentation.pdf) | Diaporama de présentation du projet |
| [Décisions d'architecture](docs/decisions/) | Justification des choix techniques (ADR) |
| [Notes de version](docs/notes-de-version/) et [CHANGELOG](CHANGELOG.md) | Historique des versions |
| [Feuille de route](ROADMAP.md) | Évolutions prévues |

## Contribuer

Les contributions sont les bienvenues : tests sur matériel réel, traductions,
documentation, design, scripts et empaquetage. Pour commencer :

1. lisez le [guide de contribution](CONTRIBUTING.md) et le
   [code de conduite](CODE_OF_CONDUCT.md) ;
2. choisissez un ticket, par exemple parmi les
   [bons premiers tickets](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/labels/good%20first%20issue) ;
3. créez une branche depuis votre fork, puis ouvrez une pull request vers
   `main`. Les vérifications automatiques doivent réussir et chaque
   contribution est relue par un mainteneur.

Gouvernance du projet : [GOVERNANCE.md](GOVERNANCE.md). Aide :
[SUPPORT.md](SUPPORT.md).

## Licence

TérangaOS est distribué sous licence [GNU GPL version 3](LICENSE). Le système
est basé sur Debian GNU/Linux et le bureau GNOME, avec le thème Yaru du projet
Ubuntu ; chaque logiciel inclus conserve sa propre licence. Le logo, les fonds
d'écran et l'extension « TérangaOS Shell » sont des créations originales du
projet.

TérangaOS n'est affilié ni au projet Debian, ni à Canonical, ni à la GNOME
Foundation.

---

<div align="center">

Projet initié par **Moussa Ndioukh Faye** — École Supérieure Polytechnique (ESP / UCAD), Dakar, Sénégal.

</div>
