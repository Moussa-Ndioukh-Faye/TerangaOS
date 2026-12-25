<div align="center">

<img src="docs/images/banner.jpg" alt="TérangaOS — Innover. Partager. Avancer." width="100%">

# TérangaOS 1.1.1 « Djolof »

**La distribution Linux africaine, pensée au Sénégal.**
Cybersécurité · Développement · Intelligence artificielle

🌐 **Site officiel : [terangaos.vercel.app](https://terangaos.vercel.app)** · [Télécharger](https://terangaos.vercel.app/telecharger) · [Contribuer](https://terangaos.vercel.app/communaute)

[![Vérification](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml/badge.svg)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml)
![Debian 13](https://img.shields.io/badge/base-Debian%2013%20trixie-A81D33?logo=debian&logoColor=white)
![GNOME 48](https://img.shields.io/badge/bureau-GNOME%2048-4A86CF?logo=gnome&logoColor=white)
![Licence GPL-3.0](https://img.shields.io/badge/licence-GPL--3.0-E07A1F)
![Fait au Sénégal](https://img.shields.io/badge/fait%20au-S%C3%A9n%C3%A9gal%20%F0%9F%87%B8%F0%9F%87%B3-2A1408)
[![Contributions bienvenues](https://img.shields.io/badge/contributions-bienvenues-00853F)](CONTRIBUTING.md)

[Télécharger](#-télécharger) · [Démarrage rapide](#-démarrage-rapide) · [Aperçu](#-aperçu) · [Variantes](#-variantes) · [Construire](#-construire-liso) · [Tester](#-tester-liso) · [Dépannage](#-dépannage) · [Contribuer](#-contribuer) · [Feuille de route](ROADMAP.md) · [Changelog](CHANGELOG.md)

</div>

---

## 📥 Télécharger

Rendez-vous sur la page [**Télécharger** du site officiel](https://terangaos.vercel.app/telecharger) : elle pointe toujours vers la dernière version. Les ISO officiels sont publiés dans les [**versions GitHub**](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases/latest), avec le fichier `SHA256SUMS` et les notes de version.

| Variante | Contenu |
|---|---|
| `core` | Bureau GNOME 48 TérangaOS + outils de développement |
| `cyber` | `core` + outils de cybersécurité (nmap, Wireshark, Metasploit…) |
| `full` | `cyber` + IA locale (à construire soi-même, trop lourde pour GitHub) |

Vérifiez toujours le téléchargement : `sha256sum -c SHA256SUMS --ignore-missing`.

Sur un système installé, TérangaOS se met à jour comme Debian : `sudo apt update && sudo apt upgrade` (dépôt APT signé des paquets `terangaos-*`).

## ⚡ Démarrage rapide

Sur Ubuntu, avec Docker installé, trois commandes suffisent :

```bash
git clone https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git ~/TerangaOS
cd ~/TerangaOS
./build-docker.sh --variant core      # ≈ 30–45 min → build/terangaos-1.1.1-core-amd64.iso
```

Vous ne voulez pas construire ? Chaque mise à jour de `main` lance un build sur GitHub : l'ISO `core` se télécharge dans l'onglet [**Actions**](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml) → dernier build réussi → section *Artifacts* (conservée 14 jours).

> [!NOTE]
> TérangaOS est un projet étudiant en cours de validation : testez-le d'abord dans une machine virtuelle avant de l'installer sur un vrai ordinateur.

## 🌍 Aperçu

TérangaOS est une distribution GNU/Linux basée sur **Debian 13**, avec un bureau **GNOME 48** façon Ubuntu aux couleurs de la terre de Djolof : brun profond, orange coucher de soleil, baobabs.

<p align="center"><img src="docs/images/capture-bureau.jpg" alt="Bureau TérangaOS" width="100%"><br>
<sub><b>Le bureau TérangaOS</b> — logo et menus dans la barre du haut, date complète, dock avec libellés, widgets Système et Réseau</sub></p>

<table>
<tr>
<td width="50%"><img src="docs/images/capture-menu-systeme.jpg" alt="Menu Système"><br><sub><b>Menu Système</b></sub></td>
<td width="50%"><img src="docs/images/capture-calendrier.jpg" alt="Calendrier et notifications"><br><sub><b>Calendrier et notifications</b></sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/fond-savane.jpg" alt="Fond d'écran Savane"><br><sub><b>Savane</b> — fond par défaut</sub></td>
<td width="50%"><img src="docs/images/fond-baobab.jpg" alt="Fond d'écran Baobab"><br><sub><b>Baobab au bord de l'eau</b></sub></td>
</tr>
<tr>
<td><img src="docs/images/accueil-a-propos.png" alt="Application Accueil — À propos"><br><sub><b>Accueil</b> — À propos</sub></td>
<td><img src="docs/images/accueil-fonctionnalites.png" alt="Application Accueil — Fonctionnalités"><br><sub><b>Accueil</b> — Fonctionnalités</sub></td>
</tr>
</table>

<sub>Captures faites dans un vrai GNOME Shell de test (les icônes de certaines applications y sont des icônes de remplacement). Les fonds d'écran et le logo sont des créations originales du projet, générées par code (<code>tools/branding/</code>) : ils peuvent être redistribués librement avec TérangaOS.</sub>

### Ce qui fait TérangaOS

| | |
| :--- | :--- |
| 🎨 **Design « Djolof »** | Thème Yaru et police Ubuntu, barre du haut brune avec le logo et les menus **Applications / Raccourcis / Système**, date complète (« Sam. 27 Déc. 2025 • 14:32 »), accent orange, logo au démarrage et à la connexion. |
| 🧭 **Dock TérangaOS** | Dock vertical à gauche avec le nom sous chaque icône : Accueil, Navigateur, Fichiers, Terminal, Paramètres, Logiciels, Aide. |
| 📊 **Widgets du bureau** | Système (CPU, mémoire, disque) et Réseau (débit montant/descendant avec courbe), mis à jour en direct. |
| 🏠 **Application Accueil** | À propos, fonctionnalités et licence ; elle s'ouvre au premier démarrage, depuis le dock ou avec `SUPER + F1`. |
| 🌗 **Thème Djolof / Harmattan** | Clair le jour, sombre le soir, avec une notification les jours fériés du Sénégal. |
| 🇸🇳 **Services sénégalais** | Service Public, Teledac, Senelec, Sen'Eau, Wave, ESP/UCAD, RTS en un clic (`SUPER + ALT + S`). |
| 📡 **Économie de données** | Marque la connexion comme « limitée » pour stopper les téléchargements en arrière-plan. |
| 🛍️ **Logiciels** | GNOME Logiciels avec Flathub : Firefox, LibreOffice, VLC, GIMP, VS Code… |
| 💻 **Terminal** | zsh + Oh My Zsh, et `fastfetch` (ou `neofetch`) qui affiche un baobab en ASCII. |
| 🔐 **Installation simple** | Session d'essai sans mot de passe ; à l'installation, chacun crée son compte et son mot de passe avec Calamares. |

## 🎭 Variantes

| Variante | Contenu | ISO (environ) | Build (environ) |
| :--- | :--- | :---: | :---: |
| `core` | Bureau GNOME, Firefox, Python, Node.js, Git, Docker, installateur | 3 Go | 30–45 min |
| `cyber` | `core` + nmap, Wireshark, hashcat, sqlmap, hydra, Metasploit… | 4,5 Go | 45–60 min |
| `full` | `cyber` + Ollama, PyTorch (CPU), Jupyter, Transformers, LangChain | 7 Go | 60–120 min |

La durée dépend surtout de la connexion Internet : tous les paquets sont téléchargés pendant le build.

### Configuration requise

| | Pour utiliser TérangaOS | Pour construire l'ISO |
| :--- | :--- | :--- |
| **Processeur** | 64 bits (x86-64), 2 cœurs | 64 bits, 4 cœurs conseillés |
| **Mémoire** | 4 Go (8 Go pour `full`) | 8 Go |
| **Disque** | 25 Go à l'installation | 25 Go libres (`core`) à 40 Go (`full`) |
| **Système hôte** | — | Ubuntu 22.04+ avec Docker, ou Debian 13 |

## 🚀 Construire l'ISO

### Sur Ubuntu (recommandé)

Le `live-build` d'Ubuntu est trop ancien pour Debian 13 : `build-docker.sh` construit donc dans un conteneur Debian.

```bash
# 1. Docker (une seule fois, puis se déconnecter / se reconnecter)
sudo apt install docker.io git
sudo usermod -aG docker $USER

# 2. Cloner dans le dossier personnel (pas sur une partition Windows)
cd ~ && git clone https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git
cd TerangaOS

# 3. Construire la variante la plus légère
./build-docker.sh --variant core
```

L'ISO arrive dans `build/terangaos-1.1.1-core-amd64.iso`, avec son fichier `.sha256`.
Prévoyez **25 Go libres** pour `core` et **40 Go** pour `full`.

### Sur Debian 13

```bash
sudo apt install live-build debootstrap xorriso squashfs-tools isolinux \
    syslinux-common grub-efi-amd64-bin grub-pc-bin mtools dosfstools
sudo ./build.sh --variant core
```

<details>
<summary><b>Commandes utiles</b></summary>

```bash
./build.sh help                         # toutes les options
sudo ./build.sh check                   # vérifier la machine
sudo ./build.sh clean --variant core    # supprimer un build
sudo ./clean.sh                         # tout supprimer, cache compris
GPG_KEY=<id> sudo -E ./build.sh         # signer l'ISO
```

</details>

> [!WARNING]
> Ne construisez pas depuis WSL ou un dossier Windows/OneDrive : ces systèmes de fichiers cassent `debootstrap` (erreur « tar failed »). `build.sh` refuse de démarrer dans ce cas.

## 🧪 Tester l'ISO

```bash
sudo apt install qemu-system-x86 ovmf
qemu-system-x86_64 -enable-kvm -m 4G -smp 2 -cdrom build/terangaos-1.1.1-core-amd64.iso
```

Vous pouvez aussi utiliser VirtualBox ou VMware (4 Go de RAM minimum), ou une clé USB :
`sudo dd if=build/terangaos-1.1.1-core-amd64.iso of=/dev/sdX bs=4M status=progress` (vérifiez bien `/dev/sdX`).

La session d'essai s'ouvre directement (utilisateur `teranga`, mot de passe `live` si demandé). Pour installer, cliquez sur **Installer TérangaOS** dans le dock.

### Raccourcis

| Raccourci | Action |
| :--- | :--- |
| `SUPER` | Vue d'ensemble et recherche d'applications |
| `CTRL + ALT + T` | Terminal |
| `SUPER + ALT + S` | Services sénégalais |
| `SUPER + F1` | Application Accueil |

Dans un terminal, `teranga-check` vérifie que les outils de la variante sont présents.

## ⚙️ Comment l'ISO est construite

```mermaid
flowchart LR
    A[build-docker.sh] --> B[Conteneur Debian 13]
    B --> C[build.sh<br/>lb config]
    C --> D[package-lists<br/>paquets filtrés]
    D --> E[hooks<br/>common · cyber · full]
    E --> F[includes.chroot<br/>design, apps, réglages]
    F --> G[(ISO hybride<br/>+ SHA256 + SBOM)]
```

1. `build-docker.sh` lance un conteneur Debian 13, car le `live-build` d'Ubuntu est trop ancien.
2. `build.sh` prépare la configuration `live-build` et vérifie les listes de paquets : un paquet absent est ignoré avec un avertissement.
3. Les **hooks** s'exécutent dans l'image : langue et fuseau, zsh, design, installateur, puis les outils propres à chaque variante.
4. Les fichiers de `config/includes.chroot/` sont copiés tels quels (thème, extension GNOME, application Accueil, fonds d'écran).
5. Le résultat est une ISO hybride (utilisable sur clé USB ou DVD), avec son SHA256 et l'inventaire de ses paquets.

## 🩺 Dépannage

<details>
<summary><b>« permission denied » en lançant <code>build-docker.sh</code></b></summary>

Votre compte n'est pas encore dans le groupe `docker`. Après `sudo usermod -aG docker $USER`, déconnectez-vous puis reconnectez-vous (ou lancez `newgrp docker`).
</details>

<details>
<summary><b>« tar failed » ou erreur <code>debootstrap</code></b></summary>

Le dépôt est sur une partition Windows (NTFS), dans WSL ou dans OneDrive. Clonez-le dans votre dossier personnel Linux (`~/TerangaOS`).
</details>

<details>
<summary><b>« paquet indispensable absent »</b></summary>

Un paquet essentiel n'existe pas dans Debian 13 ou le miroir est injoignable. Vérifiez la connexion, puis relancez avec `sudo ./build.sh clean --variant core` avant le build.
</details>

<details>
<summary><b>« No space left on device »</b></summary>

Il faut 25 Go libres pour `core`. Libérez de la place avec `sudo ./clean.sh` (supprime les anciens builds et le cache) et `docker system prune`.
</details>

<details>
<summary><b>L'écran de connexion demande un mot de passe</b></summary>

En session d'essai, l'utilisateur est `teranga` avec le mot de passe `live`. Sur un système installé, c'est le compte créé pendant l'installation.
</details>

<details>
<summary><b>Écran noir ou très lent dans VirtualBox / VMware</b></summary>

Donnez 4 Go de RAM et 2 processeurs à la machine virtuelle, et activez l'accélération 3D. Dans VirtualBox, choisissez le contrôleur graphique **VMSVGA**.
</details>

Un autre problème ? Ouvrez une [issue](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/issues) avec la fin du journal `build/build-core.log` (remplacez `core` par votre variante).

## 🏗️ Organisation du dépôt

```
build.sh                    Build principal (live-build, Debian 13)
build-docker.sh             Build depuis Ubuntu ou toute machine avec Docker
clean.sh                    Nettoyage des builds
config/
  package-lists/            Paquets Debian par domaine (base, desktop, dev, cybersec, ai…)
  hooks/common/             Scripts exécutés dans l'image, toutes variantes (base, design, installateur)
  hooks/cyber/              … variantes cyber et full (Metasploit)
  hooks/full/               … variante full (Ollama, pile IA)
  includes.chroot/          Fichiers copiés tels quels : réglages GNOME, thème, logo,
                            fonds d'écran, extension GNOME « TérangaOS Shell »,
                            application Accueil, scripts teranga-*
docs/                       Documentation (PDF + LaTeX), plan qualité, décisions, images
tools/branding/             Génération du logo, des fonds d'écran et des icônes
experimental/from-scratch/  Pipeline « Linux from scratch » (non fonctionnel)
```

Un paquet absent de Debian est signalé et ignoré au moment du build. Seuls quelques paquets indispensables (GNOME, GDM, Calamares…) arrêtent le build s'ils manquent.

## 🛡️ Sécurité

- Les paquets viennent des dépôts Debian signés.
- Oh My Zsh et ses plugins sont épinglés à des commits précis, Ollama à une version fixe, et la pile Python IA à des versions figées (`requirements-ai.txt`, `requirements-torch-cpu.txt`).
- Metasploit (dépôt Rapid7 historique `buster`), Ollama et les paquets Python IA viennent de sources externes : un échec n'empêche pas la création de l'ISO et il est signalé dans le journal. La compatibilité de Metasploit avec Debian 13 n'est pas garantie.
- Chaque ISO contient l'inventaire de ses paquets (`/etc/terangaos-sbom.json`) et est livrée avec un fichier SHA256 ; une signature GPG optionnelle est disponible via `GPG_KEY`.

Voir [SECURITY.md](SECURITY.md).

## 📚 Documentation

| Document | Contenu |
| :--- | :--- |
| [Cahier des charges](docs/documentation/pdf/TerangaOS-cahier-des-charges.pdf) (PDF, 24 p.) | Besoins, 37 exigences numérotées, critères d'acceptation, risques, état de réalisation |
| [Conception et architecture](docs/documentation/pdf/TerangaOS-conception.pdf) (PDF, 93 p.) | Fonctionnement complet du système, normes IEEE 1016 et ISO/IEC/IEEE 42010 |
| [Présentation](docs/documentation/pdf/TerangaOS-presentation.pdf) (PDF, 20 diapositives) | Diaporama de présentation du projet |
| [Plan qualité](docs/QUALITE.md) | Chemin vers la qualité d'Ubuntu, critères mesurables |
| [Décisions d'architecture](docs/decisions/) | Pourquoi Debian, GNOME, Docker, l'extension maison… |

Sources LaTeX et compilation : [`docs/documentation/`](docs/documentation/).

## 🤝 Contribuer

TérangaOS est un **projet libre et communautaire** : tout le monde peut y contribuer, même sans être expert (tests, traduction, documentation, design, scripts, empaquetage).

| Pour… | Lire |
| :--- | :--- |
| Faire une première contribution, pas à pas | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Savoir qui décide et comment | [GOVERNANCE.md](GOVERNANCE.md) |
| Connaître les règles de la communauté | [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) |
| Voir où va le projet | [ROADMAP.md](ROADMAP.md) et [plan qualité](docs/QUALITE.md) |
| Comprendre les choix techniques | [Décisions d'architecture](docs/decisions/) |
| Obtenir de l'aide | [SUPPORT.md](SUPPORT.md) |

En bref : **forkez** le dépôt, créez une branche, faites vos changements, puis ouvrez une **pull request** vers `main`. La branche `main` est protégée : les vérifications automatiques doivent passer, et le mainteneur principal relit et fusionne chaque contribution. Les tickets [`good first issue`](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/labels/good%20first%20issue) sont parfaits pour commencer.

## 📜 Licence et crédits

- TérangaOS est distribué sous licence **GNU GPL v3** ([LICENSE](LICENSE)).
- Basé sur **Debian GNU/Linux** et le bureau **GNOME** ; thème **Yaru** du projet Ubuntu.
- Le logo « croissant et baobab », les fonds d'écran et l'extension GNOME « TérangaOS Shell » sont des créations originales du projet (sources dans `tools/branding/` et `config/includes.chroot/`).

## 👤 Auteur

**Moussa Ndioukh Faye** — étudiant en génie logiciel et systèmes d'information à l'École Supérieure Polytechnique (ESP / UCAD), Dakar.
[GitHub](https://github.com/Moussa-Ndioukh-Faye)

<div align="center">

**Projet ESP / UCAD · Dakar, Sénégal**
*« Dalal ak diam » — Bienvenue en paix* 🌍

</div>
