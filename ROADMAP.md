# Roadmap TérangaOS

Objectif : atteindre la qualité d'Ubuntu en gardant l'identité TérangaOS. Les critères détaillés sont dans le [plan qualité](docs/QUALITE.md). Chaque étape correspond à un jalon GitHub ; les tâches sont des tickets que chacun peut prendre.

## v1.0 (Djolof) — publiée
- [x] Build live-build sur Debian 13 (trixie)
- [x] Build depuis Ubuntu via conteneur Docker (`build-docker.sh`)
- [x] Variantes core / cyber / full
- [x] Bureau GNOME 48 (Dash to Dock, AppIndicator) aux couleurs TérangaOS
- [ ] Hyprland en option (disponible dans trixie-backports)
- [x] Installateur graphique Calamares aux couleurs TérangaOS
- [x] Cybersécurité (nmap, Wireshark, hashcat, sqlmap, Metasploit via Docker)
- [x] IA locale (Ollama, PyTorch CPU, Jupyter) dans un environnement isolé
- [x] Services Sénégal, calendrier, mode économie de données
- [x] Thème dynamique Djolof / Harmattan
- [x] SBOM JSON + SHA256, signature GPG optionnelle
- [x] CI GitHub Actions (vérification des scripts, tests de cohérence, ISO) et protection de `main`
- [ ] Premier build complet validé sur machine réelle

## v1.0 — Design « Djolof »
- [x] Logo TérangaOS « croissant et baobab » en vectoriel (icônes, À propos, connexion, démarrage, installateur)
- [x] Fonds d'écran originaux « Baobab » et « Savane » (4K)
- [x] Look Ubuntu : Yaru, police Ubuntu
- [x] Extension « TérangaOS Shell » : logo + menus Applications / Raccourcis / Système, date complète, dock avec libellés
- [x] Barre du haut et dock bruns, accent orange
- [x] Application Accueil (À propos / Fonctionnalités / Licence)
- [x] fastfetch avec baobab ASCII
- [x] GNOME Logiciels + Flathub
- [x] Widgets Système (CPU, mémoire, disque) et Réseau sur le bureau

## v1.1 — Stabilisation (publiée)
- [x] Empaqueter les éléments TérangaOS en paquets Debian (`terangaos-branding`, `terangaos-desktop`, méta-paquets)
- [x] Tests automatiques de démarrage de l’ISO dans QEMU (session graphique atteinte, menus BIOS et UEFI, captures)
- [x] Mises à jour de sécurité automatiques (`unattended-upgrades`)
- [x] Traductions anglais et wolof de l'interface TérangaOS (wolof à relire par des locuteurs natifs)
- [x] Thème GRUB du menu de démarrage de l'ISO
- [x] Diaporama Calamares propre à TérangaOS
- [x] Miroirs Debian figés (snapshot.debian.org) pour des builds reproductibles
- [x] Documentation hors ligne : application Guide avec recherche
- [ ] Volatility 3 et autres outils forensics hors Debian

## v2.0 — Professionnel
- [ ] Liste des ordinateurs testés
- [ ] Secure Boot sur ordinateur réel (démarrage de l'ISO déjà vérifié dans QEMU)
- [ ] Publier le dépôt APT TérangaOS signé (outils prêts depuis la v1.1, clé du projet à créer)
- [ ] SBOM CycloneDX automatisé
- [ ] Builds reproductibles (reproducible-builds.org)
- [ ] Portage ARM64 (Raspberry Pi, etc.)

## Expérimental
- [ ] Build « from scratch » (toolchain, noyau, rootfs) — voir `experimental/from-scratch/`
- [ ] Layer Yocto `meta-terangaos`

## Long terme
- [ ] Modèles NLP wolof / pulaar
- [ ] OCR de documents sénégalais
- [ ] SOC intégré (cyberdéfense)
- [ ] Infrastructure cloud souveraine
