# Décisions d'architecture (ADR)

Chaque décision importante est notée dans un fichier court : le contexte, les options étudiées, le choix et ses conséquences. Une décision n'est jamais effacée : si elle change, une nouvelle décision la remplace.

| N° | Décision | Statut |
| :--- | :--- | :--- |
| [0001](0001-base-debian-13.md) | Debian 13 comme base | Acceptée |
| [0002](0002-gnome-48.md) | GNOME 48 au lieu d'Hyprland | Acceptée |
| [0003](0003-build-docker.md) | Construire dans un conteneur Debian | Acceptée |
| [0004](0004-extension-gnome-maison.md) | Une extension GNOME propre au projet pour l'interface | Acceptée |
| [0005](0005-comptes-et-mots-de-passe.md) | Session d'essai sans mot de passe, comptes créés à l'installation | Acceptée |
| [0006](0006-images-originales.md) | Images créées par code | Acceptée |
| [0007](0007-metasploit-docker.md) | Metasploit fourni par son image Docker officielle | Acceptée |
| [0008](0008-paquets-et-depot-apt.md) | Fichiers TérangaOS en paquets Debian, dépôt APT signé | Acceptée |
| [0009](0009-serveur-par-dessus-debian.md) | TérangaOS Serveur s'installe par-dessus Debian | Proposée |
| [0010](0010-protection-memoire-earlyoom.md) | Protection mémoire : earlyoom | Acceptée |
| [0011](0011-compression-squashfs.md) | Compression du rootfs squashfs : xz par défaut, zstd en option | Acceptée |

Modèle : copier un fichier existant, prendre le numéro suivant, proposer par pull request.
