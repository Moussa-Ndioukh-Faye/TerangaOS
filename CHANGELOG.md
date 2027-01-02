# Changelog

Toutes les dates sont au format AAAA-MM-JJ.

## [Non publié]

## [1.6.2 « Djolof »] — 2027-01-02

### Ajouté
- **Désinstaller une application** (`teranga-desinstaller`) : une liste simple, pour les paquets Debian et Flatpak. Les paquets du bureau et du système sont refusés. Idée et première version de [biramth](https://github.com/biramth) (#110).
- ISO pour les puces ARM (`arm64`), dont les Mac M1, M2 et suivants dans une machine virtuelle : construite, installée et vérifiée à chaque publication.
- Compression zstd en option (`SQUASHFS_COMPRESSION=zstd`) : ISO construite plus vite pour les essais. xz reste la compression des ISO publiées. Travail de [biramth](https://github.com/biramth) (#102, #110).
- `tests/benchmark-squashfs.sh` : compare deux ISO (taille, démarrage, ouverture de Firefox et de Fichiers), par [biramth](https://github.com/biramth).

### Modifié
- Démarrage plus court : les index du système sont préparés à la construction, au lieu d'être refaits à l'allumage (#111).

## [1.6.1 « Djolof »] — 2027-01-02

### Ajouté
- **Téranga One** (`teranga-one`) : Téranga Texte, Tableur et Présentation (moteur LibreOffice), modèles, derniers documents, formats Word, Excel et PowerPoint par défaut, menus en rubans. LibreOffice est préinstallé dans l'édition `core`.
- Aide de l'IA dans Téranga One : écrire, corriger, résumer, avec un modèle local léger (Ollama), sans compte ni clé.
- **Rangement** (`teranga-ranger`) : les nouveaux téléchargements vont dans le bon dossier, automatiquement. Classement local qui apprend des corrections ; annulation et arrêt en un clic.
- Dépôt APT prêt pour les puces ARM (`arm64`).

Contributions de [biramth](https://github.com/biramth) (#99, #104, #106) :
- Matériel : microcode des processeurs Intel et AMD, son des portables Intel récents, mises à jour des micrologiciels avec `fwupd`. `teranga-check` les vérifie.
- Réseau : contrôle de débit BBR et découverte de la taille des paquets, utiles sur les connexions mobiles ou instables.
- Mémoire : `earlyoom` évite que l'ordinateur se fige quand la mémoire est pleine ; réglages adaptés à la mémoire compressée.
- Icône de Meld en double retirée (elle gênait la copie du dépôt sous Windows).

Contribution d'[abib17Drame](https://github.com/abib17Drame) (#107) :
- `tests/mesurer-performances.sh` : rapport sur le démarrage, la mémoire et le réseau, pour comparer deux versions. Sans donnée privée.

## [1.6 « Djolof »] — 2027-01-01

### Ajouté
- Nouveau bureau : dock flottant en bas avec le nom des applications, barre du haut en trois pastilles, carte avec l'heure et l'état de l'ordinateur. Le dock à gauche et la barre comme Windows restent au choix.
- Modes clair et sombre complets : fonds d'écran, barre du haut, menus et fenêtres changent ensemble.
- Nouvelles icônes « Terre et Sable », accents du Sénégal : dossier, magasin, calculatrice, calendrier…
- Police Figtree (licence libre OFL).
- TérangaOS Serveur 1.0 « Walo » : une commande transforme un Debian 13 en serveur TérangaOS (`serveur/`, commande `teranga-serveur`). Essais complets en machine virtuelle, UEFI et BIOS.

## [1.5 « Djolof »] — 2026-12-31

### Ajouté
- `teranga-maj` : prévient quand une version sort et met à jour le système sans réinstaller (menu Système, ou terminal).
- Édition `ia` : `core` avec Ollama, JupyterLab, PyTorch et Transformers. L'ISO est sur SourceForge.

### Corrigé
Contributions d'[abib17Drame](https://github.com/abib17Drame) (#85 à #90) :
- Économie de données : vise la connexion qui mène à Internet, même avec Docker ou un « : » dans le nom du réseau.
- Terminal : garde la langue du système (nouveaux comptes).
- Widget Réseau : le trafic de Docker et des VPN n'est plus compté deux fois.
- Widgets du bureau : se replacent quand la taille de l'écran change.
- Logo de la barre du haut : s'ouvre au clavier.
- Thème : le choix clair ou sombre de l'utilisateur est gardé ; changement automatique à 6 h et à 18 h.

## [1.4.1 « Djolof »] — 2026-12-30

### Corrigé
- Langue du système installé : `fr_SN.UTF-8` au lieu de `fr_SN`, nom que Python refuse. JupyterLab et d'autres programmes Python ne démarraient pas. Les systèmes déjà installés sont corrigés par la mise à jour, au redémarrage suivant.

## [1.4 « Djolof »] — 2026-12-29

### Applications et facilité d'utilisation
- **Atelier** (`teranga-atelier`) : logiciels par métier, ouverts ou installés en un clic. Lanceurs avec icône pour les outils en ligne de commande, dossiers « Développer », « Cyber » et « IA » dans la grille.
- Geany, Meld, gitg, DB Browser for SQLite (toutes éditions) et Zenmap (cyber).
- `teranga-ia` : PyTorch, Transformers et JupyterLab dans le dossier personnel, pour toutes les éditions.
- Bibliothèques d'IA : versions de PyTorch incompatibles entre elles corrigées, installation essayée de bout en bout.
- Dock à gauche ou barre des tâches en bas, au choix. Raccourcis de Windows.
- Aide à l'ouverture d'un fichier `.exe`.
- Jeu d'icônes complet (`tools/icones/generer.py`, symboles Phosphor, licence MIT).
- Accueil, Services, Guide et Atelier s'adaptent à la largeur de la fenêtre.
- Noyau : modules DCCP, RDS, SCTP et TIPC désactivés.
- Fonds d'écran de Debian retirés de Paramètres. ISO allégée (cartes réseau de centres de données, caches d'apt).

### Vitesse
- Pilotes de décodage vidéo Intel et AMD : YouTube utilise la carte graphique.
- Dock : « Ouverture… » s'affiche dès le clic, et un second clic ne relance pas l'application.
- Docker démarre à la demande ; modes d'énergie dans le menu rapide.
- Avertissement quand l'accélération 3D manque (machine virtuelle).

### Ajouté
- **Services Sénégal** refait : numéros d'urgence sans Internet, 27 services, recherche. Adresses contrôlées chaque mois ; deux sites fermés remplacés (e-Sénégal, Teledac).
- Script `mettre-a-jour.sh` : passe une 1.2 ou 1.2.1 installée à la 1.3 sans réinstaller.
- Application **Guide** : documentation avec sommaire et recherche, consultable sans Internet (dock, menu Système, Accueil).
- Guide complété : Wi-Fi et 4G, son, écran, imprimante, pare-feu, sauvegarde, installation à côté de Windows, dépannage.

## [1.3 « Djolof »] — 2026-12-28

### Corrigé
- Ordinateur en mode UEFI sans connexion Internet : l'installation échouait à l'étape du démarrage (paquet `grub-efi` absent de l'ISO).
- Bouton « Style sombre » : les fenêtres déjà ouvertes changent de couleurs sans être relancées.
- Démarrage : plus de cadre bleu de Debian après le menu.
- Installateur : bouton « À propos » illisible, couleurs crème et orange.
- Informations système du terminal (`fastfetch`) qui débordaient à la ligne.

- Fenêtre agrandie (Firefox, par exemple) : elle passait sous le dock.
- Son : réglages des portables récents (`alsa-ucm-conf`) et `rtkit` absents ; volume de départ à 70 % au lieu de 40 %.
- Dépôts `contrib` et `non-free` gardés après l'installation : les paquets qui en
  viennent (`nikto` par exemple) reçoivent leurs mises à jour.
- Cyber : Wireshark peut capturer le trafic sans être administrateur.
- Commande `docker` absente (paquet `docker-cli`).
- Réseau : partage de connexion Wi-Fi et clés 4G impossibles, paquets absents.

### Sécurité
- Pare-feu actif : les connexions entrantes sont bloquées (`firewalld`).
- AppArmor actif : les applications sensibles sont enfermées.
- Réglages du noyau et du réseau renforcés.

### Ajouté
- `teranga-check --materiel` : rapport sur l'ordinateur pour les tests matériels, sans numéro de série.
- Tests : installation UEFI sans Internet ; installation à côté de Windows, en UEFI et en BIOS, avec contrôle de ses fichiers.
- Mises à jour de TérangaOS sans réinstaller : dépôt signé, paquet `terangaos-depot`, nouveau numéro de version affiché après la mise à jour.
- Test : mise à jour d'un système installé vers une version plus récente.

## [1.2.1 « Djolof »] — 2026-12-26

### Corrigé
- Ordinateur en mode BIOS : si aucun disque n'était choisi pour le chargeur de démarrage, l'installation était annoncée réussie mais le système ne démarrait pas. Le disque du système est maintenant choisi, et l'installateur refuse d'annoncer une réussite sans chargeur.
- Clavier proposé par l'installateur : celui de la session (AZERTY français) au lieu de la disposition wolof.

### Ajouté
- Avertissement quand un autre système est présent et qu'aucun chargeur n'est prévu.
- Journal de l'installation gardé dans `/var/log/installation-terangaos.log`.
- Tests : installation BIOS sans chargeur demandé, décisions du module de démarrage.

## [1.2 « Djolof »] — 2026-12-26

### Ajouté
- Fonds d'écran photographiques, baobab doré par défaut.
- Écran de connexion et de verrouillage de TérangaOS (extension `terangaos-connexion`).
- Couleurs brun, crème et orange pour les fenêtres, en clair et en sombre ; dossiers orange.
- Nom et photo de l'utilisateur dans le menu rapide.
- Test : verrouillage et déverrouillage de la session installée.

### Retiré
- Fonds dessinés « Savane » et « Baobab » sans logo ; les versions avec logo restent.

## [1.1.3 « Djolof »] — 2026-12-26

### Corrigé
- Installation impossible : « error loading dictionary » à la page Utilisateurs (`cracklib-runtime`) et « Mauvaise configuration unpackfs » au début de la copie (`squashfs-tools`).
- Fuseau proposé : Dakar au lieu de New York ; dates en français et franc CFA (nouvelle langue système `fr_SN`).
- Diaporama et aperçu du clavier de l'installateur, vides auparavant.
- Logo Debian qui revenait à l'écran de démarrage du système installé.
- Shell zsh du compte créé, mise à l'heure de l'horloge, espace d'échange limité à 4 Gio.

### Ajouté
- Test d'installation complète (`tests/test-installation-qemu.py`) : UEFI avec Internet, BIOS sans Internet, puis contrôle du système installé. Une ISO qui échoue n'est pas publiée.

## [1.1.2 « Djolof »] — 2026-12-26

### Modifié
- ISO core et cyber sous 2 Gio, publiées en un seul fichier : compression par blocs de 1 Mio.
- Test QEMU : reconnaissance du bureau plus fiable ; la taille de l'ISO est affichée par la CI.

### Retiré
- Microprogrammes de centres de données (Marvell Prestera, NVIDIA Tesla) et fonds d'écran de GNOME.

## [1.1.1 « Djolof »] — 2026-12-25

### Corrigé
- Installateur lancé sans droits administrateur : « pas assez d'espace disque » et « pas des droits administrateur » même avec 40 Go (commande `teranga-installer`).
- Installation du chargeur de démarrage sans Internet (paquets GRUB, shim et chiffrement dans le dépôt de l'ISO).
- Dossier EFI « debian » pour Secure Boot et les mises à jour de GRUB.
- Système installé : Calamares et user-setup retirés, pas de connexion automatique vers le compte de la session d'essai.
- Identité TérangaOS protégée des mises à jour de base-files (dpkg-divert).
- Couleurs, liens et lanceur de l'installateur.

### Ajouté
- Outils invités VMware, SPICE et QEMU.
- Test QEMU de l'installateur avec un disque de 40 Go et contrôle du dépôt de l'ISO.

## [1.1 « Djolof »] — 2026-12-25

### Ajouté
- Mises à jour de sécurité automatiques (`unattended-upgrades`), suspendues sur connexion limitée (ENF-04).
- Paquets Debian `terangaos-branding`, `terangaos-desktop`, `terangaos-core`, `terangaos-cyber`, `terangaos-full` (`packaging/build-debs.sh`, vérifiés par lintian) et outils de publication d'un dépôt APT signé, activé dès que la clé du projet sera créée (EF-16, ADR-0008).
- Workflow « Publication » : ISO core et cyber, paquets, `SHA256SUMS` et notes de version dans une version GitHub.
- Thème GRUB « Djolof » pour l'ISO et le système installé, fond isolinux (EF-06).
- Diaporama de l'installateur Calamares.
- Traductions anglais et wolof (`po/`, `tools/i18n/`) (EF-21).
- Calendrier : fêtes chrétiennes calculées, fêtes musulmanes 2026–2035 (EF-10).
- Metasploit via son image Docker officielle, commande `teranga-msf` (EF-12, ADR-0007).
- Builds reproductibles avec `SNAPSHOT_DATE` (ENF-07).
- Test de démarrage de l'ISO dans QEMU (BIOS et UEFI) avec captures d'écran.
- Pages de manuel des commandes `teranga-*`.
- Version unique du projet dans le fichier `VERSION`.

### Modifié
- Commandes TérangaOS déplacées de `/usr/local/bin` vers `/usr/bin`.
- Étoile verte du drapeau sénégalais sur toutes les bandes tricolores (logo, fonds, documents, vidéo).
- Licence de l'application Accueil : plus de mention de Tux, le logo est une création originale.

## [Ouverture du projet] — 2026-12-24

### Ajouté
- Projet ouvert aux contributions : code de conduite, guide de contribution détaillé, gouvernance, support, modèles de tickets (bug, idée, test matériel) et de pull request, `CODEOWNERS`.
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
