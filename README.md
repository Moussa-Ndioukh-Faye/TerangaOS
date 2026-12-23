# 🌍 TérangaOS 1.0 — « Djolof »

Distribution GNU/Linux basée sur **Debian 13 (trixie)**, avec le bureau **GNOME 48**, pensée pour l'Afrique de l'Ouest autour de trois piliers : 🔒 cybersécurité, ⚡ développement et 🤖 intelligence artificielle.

*Projet ESP / UCAD · Dakar, Sénégal — « Dalal ak diam »*

## 🎭 Variantes

| Variante | Contenu | ISO (environ) | Build (environ) |
| :--- | :--- | :--- | :--- |
| `core` | GNOME 48, Firefox, Python, Node.js, Docker, installateur Calamares | 3 Go | 30–45 min |
| `cyber` | `core` + nmap, Wireshark, hashcat, sqlmap, hydra, Metasploit… | 4,5 Go | 45–60 min |
| `full` (défaut) | `cyber` + Ollama, PyTorch (CPU), Jupyter, Transformers, LangChain | 7 Go | 60–120 min |

Les durées dépendent surtout de la connexion Internet : tous les paquets sont téléchargés pendant le build.

## 🚀 Construire l'ISO

### Sur Ubuntu (dual boot) — recommandé

Le paquet `live-build` d'Ubuntu est trop ancien pour Debian 13 : `build-docker.sh` lance donc le build dans un conteneur Debian.

```bash
# 1. Installer Docker (une seule fois, puis se déconnecter/reconnecter)
sudo apt install docker.io git
sudo usermod -aG docker $USER

# 2. Cloner dans votre dossier personnel Ubuntu (PAS sur la partition Windows)
cd ~
git clone https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git
cd TerangaOS

# 3. Commencer par la variante la plus légère
./build-docker.sh --variant core
```

L'ISO arrive dans `build/terangaos-1.0-core-amd64.iso` (avec son `.sha256`).
Prévoyez **25 Go libres** pour `core` et **40 Go** pour `full`.

### Sur Debian 13

```bash
sudo apt install live-build debootstrap xorriso squashfs-tools isolinux \
    syslinux-common grub-efi-amd64-bin grub-pc-bin mtools dosfstools
sudo ./build.sh --variant core
```

### Commandes utiles

```bash
./build.sh help                         # toutes les options
sudo ./build.sh check                   # vérifier la machine
sudo ./build.sh clean --variant core    # supprimer un build
sudo ./clean.sh                         # tout supprimer, cache compris
```

> ⚠️ Ne lancez pas le build depuis WSL ou un dossier Windows/OneDrive : ces systèmes de fichiers cassent `debootstrap` (erreur « tar failed »). `build.sh` refuse désormais de démarrer dans ce cas.

## 🧪 Tester l'ISO

```bash
sudo apt install qemu-system-x86 ovmf
qemu-system-x86_64 -enable-kvm -m 4G -smp 2 -cdrom build/terangaos-1.0-core-amd64.iso
```

Ou créez une machine virtuelle VirtualBox/VMware (4 Go de RAM minimum), ou copiez l'ISO sur une clé USB avec `sudo dd if=build/terangaos-1.0-core-amd64.iso of=/dev/sdX bs=4M status=progress` (vérifiez bien `/dev/sdX` !).

Session live : utilisateur **`teranga`**, mot de passe **`live`**, connexion automatique.

| Raccourci | Action |
| :--- | :--- |
| `SUPER` | Vue d'ensemble GNOME, recherche d'applications (dont « Installer TérangaOS ») |
| `CTRL + ALT + T` | Terminal |
| `SUPER + ALT + S` | Services sénégalais |
| `SUPER + F1` | Application Accueil (À propos, Fonctionnalités, Licence) |

Dans un terminal : `teranga-check` vérifie que les outils de la variante sont bien présents.

## 🏗️ Organisation du dépôt

```
build.sh                  Build principal (live-build, Debian 13)
build-docker.sh           Build depuis Ubuntu ou toute machine avec Docker
clean.sh                  Nettoyage des builds
config/
  package-lists/          Paquets Debian par domaine (base, desktop, dev, cybersec, ai…)
  hooks/common/           Scripts exécutés dans l'image, toutes variantes
  hooks/cyber/            … variantes cyber et full (Metasploit)
  hooks/full/             … variante full (Ollama, pile IA)
  includes.chroot/        Fichiers copiés tels quels dans l'image (réglages GNOME, scripts teranga-*)
docs/                     Charte graphique et présentation
experimental/from-scratch Pipeline « Linux from scratch » (non fonctionnel, voir son README)
```

## 🎨 Design

- **Look Ubuntu** : thème Yaru, police Ubuntu, dock à gauche sur toute la hauteur, icônes sur le bureau, menus « Applications » et « Emplacements » dans la barre du haut.
- **Couleurs TérangaOS** : barre du haut, dock et menus brun « terre de Djolof », accent orange (thème GNOME Shell `TerangaOS`).
- **Fonds d'écran originaux** : baobab au coucher du soleil, avec ou sans le logo (`tools/branding/wallpaper.py` les régénère en 4K).
- **Application Accueil** : À propos, Fonctionnalités et Licence, ouverte au premier démarrage et depuis le dock.
- **Logo partout** : « À propos » de GNOME, écran de connexion, écran de démarrage (Plymouth), installateur Calamares.
- **Terminal** : `fastfetch` (ou `neofetch`) affiche un baobab en ASCII.
- **Logiciels** : GNOME Logiciels avec Flathub.

Le thème suit l'heure : **Djolof** (clair, accent or) le jour, **Harmattan** (sombre, accent orange) le soir.

Les paquets absents de Debian sont signalés et ignorés au moment du build ; seuls quelques paquets indispensables (GNOME, GDM, Calamares…) arrêtent le build s'ils manquent.

## 🛡️ Sécurité

- Les paquets viennent des dépôts Debian signés.
- Metasploit (dépôt Rapid7), Ollama et les paquets Python IA viennent de sources externes : leur échec n'empêche pas la création de l'ISO, il est signalé dans le journal.
- Chaque ISO contient l'inventaire de ses paquets dans `/etc/terangaos-sbom.json` et est livrée avec un fichier SHA256. Signature GPG possible : `GPG_KEY=<id> sudo -E ./build.sh`.

Voir [SECURITY.md](SECURITY.md), [ROADMAP.md](ROADMAP.md) et [CONTRIBUTING.md](CONTRIBUTING.md).
