# Changelog

Toutes les dates sont au format AAAA-MM-JJ.

## [Non publié]

### Ajouté
- Projet ouvert aux contributions : code de conduite, guide de contribution détaillé, gouvernance, support, modèles de tickets (bug, idée, test matériel) et de pull request, `CODEOWNERS`, Dependabot pour les actions GitHub.
- Plan qualité « niveau Ubuntu » (`docs/QUALITE.md`) et décisions d'architecture (`docs/decisions/`).
- Documentation officielle en LaTeX et PDF : cahier des charges `TOS-CDC-001` (ISO/IEC/IEEE 29148, NF X50-151) et document de conception `TOS-DOC-CONC-001` v2.0 (IEEE 1016, ISO/IEC/IEEE 42010).
- 15 tickets, 4 jalons et des étiquettes par domaine pour organiser les contributions.

### Sécurité
- Droits minimaux pour l'intégration continue (`permissions: contents: read`).

### Modifié
- Documents historiques déplacés dans `docs/archives/`.

## [1.0 « Djolof »] — 2026-12-24

### Ajouté
- Distribution basée sur Debian 13 (trixie) avec GNOME 48 et variantes `core`, `cyber`, `full`.
- Build `live-build` avec script `build.sh` et variante Docker `build-docker.sh`.
- Design « Djolof » : thème Yaru, police Ubuntu, fonds d'écran Baobab et Savane, logo vectoriel.
- Extension GNOME « TérangaOS Shell », application Accueil (À propos / Fonctionnalités / Licence), widgets bureau et fastfetch.
- Services sénégalais, calendrier des jours fériés, mode économie de données et vérification `teranga-check`.
- Installateur Calamares personnalisé, SBOM JSON et checksum SHA256 (signature GPG optionnelle).

### Sécurité et reproductibilité
- Oh My Zsh et ses plugins épinglés par commit.
- Ollama épinglé par version (`OLLAMA_VERSION`).
- Pile Python IA et PyTorch CPU épinglées dans des fichiers `requirements`.
- Protection de la branche `main` et contrôles CI renforcés (Bash, Python, ShellCheck, `.desktop`, tests de cohérence).

### Limites connues
- Metasploit provient d'un dépôt Rapid7 historique (`buster`) : installation optionnelle et compatibilité Debian 13 non garantie.
- La première validation complète de l'ISO en machine réelle reste à faire.
