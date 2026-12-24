<div align="center">

<img src="docs/images/banner.jpg" alt="TérangaOS — Innover. Partager. Avancer." width="100%">

# TérangaOS 1.0 « Djolof »

**La distribution Linux africaine, pensée au Sénégal.**
Cybersécurité · Développement · Intelligence artificielle

[![Vérification](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml/badge.svg)](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/actions/workflows/build-iso.yml)
![Debian 13](https://img.shields.io/badge/base-Debian%2013%20trixie-A81D33?logo=debian&logoColor=white)
![GNOME 48](https://img.shields.io/badge/bureau-GNOME%2048-4A86CF?logo=gnome&logoColor=white)
![Licence GPL-3.0](https://img.shields.io/badge/licence-GPL--3.0-E07A1F)
![Fait au Sénégal](https://img.shields.io/badge/fait%20au-S%C3%A9n%C3%A9gal%20%F0%9F%87%B8%F0%9F%87%B3-2A1408)

[Aperçu](#-aperçu) · [Variantes](#-variantes) · [Construire l'ISO](#-construire-liso) · [Tester](#-tester-liso) · [Organisation](#-organisation-du-dépôt) · [Feuille de route](ROADMAP.md)

</div>

---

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

L'ISO arrive dans `build/terangaos-1.0-core-amd64.iso`, avec son fichier `.sha256`.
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
qemu-system-x86_64 -enable-kvm -m 4G -smp 2 -cdrom build/terangaos-1.0-core-amd64.iso
```

Vous pouvez aussi utiliser VirtualBox ou VMware (4 Go de RAM minimum), ou une clé USB :
`sudo dd if=build/terangaos-1.0-core-amd64.iso of=/dev/sdX bs=4M status=progress` (vérifiez bien `/dev/sdX`).

La session d'essai s'ouvre directement (utilisateur `teranga`, mot de passe `live` si demandé). Pour installer, cliquez sur **Installer TérangaOS** dans le dock.

### Raccourcis

| Raccourci | Action |
| :--- | :--- |
| `SUPER` | Vue d'ensemble et recherche d'applications |
| `CTRL + ALT + T` | Terminal |
| `SUPER + ALT + S` | Services sénégalais |
| `SUPER + F1` | Application Accueil |

Dans un terminal, `teranga-check` vérifie que les outils de la variante sont présents.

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
docs/                       Images du README, charte graphique, logo source
tools/branding/             Génération des fonds d'écran et détourage du logo
experimental/from-scratch/  Pipeline « Linux from scratch » (non fonctionnel)
```

Un paquet absent de Debian est signalé et ignoré au moment du build. Seuls quelques paquets indispensables (GNOME, GDM, Calamares…) arrêtent le build s'ils manquent.

## 🛡️ Sécurité

- Les paquets viennent des dépôts Debian signés.
- Oh My Zsh et ses plugins sont épinglés à des commits précis, Ollama à une version fixe, et la pile Python IA à des versions figées (`requirements-ai.txt`, `requirements-torch-cpu.txt`).
- Metasploit (dépôt Rapid7 historique `buster`), Ollama et les paquets Python IA viennent de sources externes : un échec n'empêche pas la création de l'ISO et il est signalé dans le journal. La compatibilité de Metasploit avec Debian 13 n'est pas garantie.
- Chaque ISO contient l'inventaire de ses paquets (`/etc/terangaos-sbom.json`) et est livrée avec un fichier SHA256 ; une signature GPG optionnelle est disponible via `GPG_KEY`.

Voir [SECURITY.md](SECURITY.md).

## 🤝 Contribuer

Les contributions sont les bienvenues. Voir [CONTRIBUTING.md](CONTRIBUTING.md) pour les conventions (listes de paquets, hooks, fichiers de l'image) et [ROADMAP.md](ROADMAP.md) pour les prochaines étapes.

## 📜 Licence et crédits

- TérangaOS est distribué sous licence **GNU GPL v3** ([LICENSE](LICENSE)).
- Basé sur **Debian GNU/Linux** et le bureau **GNOME** ; thème **Yaru** du projet Ubuntu.
- Le logo « croissant et baobab », les fonds d'écran et l'extension GNOME « TérangaOS Shell » sont des créations originales du projet (sources dans `tools/branding/` et `config/includes.chroot/`).

<div align="center">

**Projet ESP / UCAD · Dakar, Sénégal**
*« Dalal ak diam » — Bienvenue en paix* 🌍

</div>
