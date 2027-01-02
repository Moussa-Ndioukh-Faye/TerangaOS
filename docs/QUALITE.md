# Plan qualité : viser le niveau d'Ubuntu

Objectif à long terme : qu'un utilisateur de TérangaOS n'ait **rien à envier à Ubuntu** en fiabilité, en sécurité, en facilité d'installation et en finition, tout en gardant ce qui fait la différence de TérangaOS (identité, langue, services locaux, outils pour apprendre).

Ce document fixe des critères **mesurables**. Une case n'est cochée que lorsque le critère est vérifié.

## 1. Où en est TérangaOS par rapport à Ubuntu

| Domaine | Ubuntu | TérangaOS aujourd'hui | Écart à combler |
| :--- | :--- | :--- | :--- |
| Base et sécurité | Archive propre, équipe sécurité Canonical | Debian 13 et son équipe sécurité | Équivalent pour les paquets Debian |
| Mises à jour des éléments propres | Paquets dans l'archive Ubuntu | Paquets `terangaos-*` construits, mise à jour testée, dépôt APT pas encore publié ([détails](MISES-A-JOUR.md)) | En cours |
| Démarrage sécurisé (Secure Boot) | shim et noyau signés | shim et GRUB signés par Debian, démarrage de l'ISO vérifié dans QEMU | À confirmer sur matériel réel |
| Installateur | Installateur maison, très testé | Calamares personnalisé | Installation complète testée à chaque image |
| Tests automatiques | Tests d'installation et de démarrage à chaque image | Scripts, build et démarrage de l'ISO dans QEMU | En place, installation complète comprise |
| Compatibilité matérielle | Programme de certification | Aucune liste | À faire |
| Cycle de versions | Une version tous les 6 mois, LTS de 5 ans | Version 1.0, pas de calendrier | À faire |
| Traductions | Des dizaines de langues | Français, anglais, wolof | Wolof à relire |
| Accessibilité | Lecteur d'écran, contraste, zoom | Ceux de GNOME, non vérifiés | À vérifier |
| Documentation | Site complet, aide en ligne | Site, guide hors ligne, dossier de conception | En place |
| Communauté et support | Forums, Ask Ubuntu, équipes | GitHub (tickets, Discussions) | À faire vivre |

## 2. Les sept chantiers

### Chantier 1 — Empaqueter TérangaOS (priorité absolue)

Aujourd'hui, le thème, l'extension, les applications et les réglages sont copiés dans l'ISO. Une fois TérangaOS installé, **aucune correction ne peut lui parvenir**. C'est la plus grande différence avec Ubuntu.

- [ ] Transformer `config/includes.chroot/` en paquets Debian : `terangaos-branding`, `terangaos-desktop` (thème, extension, dconf), `terangaos-apps` (applications `teranga-*`), `terangaos-settings` (sysctl, zram, live).
- [ ] Méta-paquets `terangaos-core`, `terangaos-cyber`, `terangaos-full`.
- [ ] Construire les paquets dans l'intégration continue (`dpkg-buildpackage`, vérification `lintian` sans erreur).
- [ ] Publier un **dépôt APT TérangaOS signé** (clé GPG du projet), ajouté automatiquement au système installé.
- **Critère** : une correction fusionnée dans `main` arrive sur un système installé par `sudo apt upgrade`.

### Chantier 2 — Tests automatiques de l'ISO

- [ ] Démarrer l'ISO dans QEMU à chaque build et vérifier que le bureau apparaît (capture d'écran comparée à une référence).
- [ ] Tester une installation automatique complète sur un disque virtuel, en mode BIOS et UEFI.
- [ ] Vérifier dans l'ISO : `teranga-check` sans erreur, extension active, réseau, son, `apt update`.
- **Critère** : aucune ISO publiée sans que ces tests soient verts.

### Chantier 3 — Builds reproductibles et traçables

- [ ] Figer les miroirs Debian à une date (`snapshot.debian.org`) pour chaque version.
- [ ] SBOM au format standard CycloneDX ou SPDX.
- [ ] Signature GPG systématique des ISO publiées.
- **Critère** : deux builds de la même version donnent la même liste de paquets et les mêmes versions.

### Chantier 4 — Sécurité

- [ ] Vérifier le démarrage avec Secure Boot activé sur au moins trois machines.
- [ ] Remplacer ou retirer Metasploit tant qu'aucun dépôt officiel n'existe pour Debian 13.
- [ ] Activer le signalement privé des failles sur GitHub et documenter le traitement.
- [ ] Mises à jour de sécurité automatiques activées par défaut (`unattended-upgrades`).
- **Critère** : une faille corrigée par Debian est installée automatiquement sous 24 heures.

### Chantier 5 — Matériel

- [ ] Liste publique des ordinateurs testés (rapports « Test matériel » des utilisateurs).
- [ ] Au moins 20 modèles courants au Sénégal (portables d'entreprise reconditionnés, PC d'université) testés.
- [ ] Pilotes NVIDIA et Wi-Fi Broadcom installables simplement.
- **Critère** : Wi-Fi, son, écran et veille fonctionnent sur 90 % des machines testées.

### Chantier 6 — Expérience utilisateur

- [ ] Assistant de premier démarrage : langue, clavier, réseau, comptes en ligne, confidentialité.
- [ ] Traductions anglais et wolof de l'interface TérangaOS (plateforme de traduction collaborative).
- [ ] Vérification d'accessibilité : lecteur d'écran Orca, contraste élevé, navigation au clavier.
- [ ] Diaporama de l'installateur aux couleurs de TérangaOS, thème du menu de démarrage.
- **Critère** : une personne qui n'a jamais utilisé Linux installe TérangaOS seule en moins de 20 minutes.

### Chantier 7 — Communauté, documentation, support

- [ ] Site de documentation (installation, premiers pas, dépannage, contribution).
- [ ] Onglet *Discussions* actif, réponses aux questions sous 72 heures.
- [ ] Au moins 3 relecteurs par domaine (build, design, applications).
- **Critère** : 10 contributeurs réguliers.

## 3. Indicateurs suivis

| Indicateur | Cible v1.1 | Cible v2.0 |
| :--- | :--- | :--- |
| Vérifications automatiques vertes sur `main` | 100 % | 100 % |
| Tests de démarrage automatiques | Oui | Oui, BIOS et UEFI |
| Éléments TérangaOS livrés en paquets | 50 % | 100 % |
| Machines testées | 5 | 20 |
| Tickets « bug » ouverts depuis plus de 30 jours | < 10 | < 5 |
| Contributeurs ayant au moins une PR fusionnée | 3 | 10 |

### Mesurer les performances

Une optimisation se décide sur des mesures, prises avant et après le changement :

```bash
./tests/mesurer-performances.sh avant.md            # démarrage, mémoire, réglages, latence
./tests/mesurer-performances.sh --debit avant.md    # mesure aussi le débit (télécharge 10 Mo)
```

Le script fonctionne seul : copiez-le sur une session d'essai ou un système installé. Pour comparer deux images :

1. même machine (ou mêmes réglages QEMU), même connexion ;
2. redémarrer, ouvrir la session, ne rien lancer et attendre 3 minutes ;
3. mesurer, puis recommencer : au moins 3 démarrages par image, et comparer les valeurs du milieu ;
4. joindre les rapports au ticket ou à la pull request.

Le rapport ne contient ni nom d'utilisateur ou de machine, ni adresse réseau, ni numéro de série. Relisez-le quand même avant de le publier : les noms des services installés y apparaissent.

## 4. Définition de « prêt à publier »

Une version n'est publiée que si :

1. toutes les vérifications automatiques et les tests de démarrage sont verts ;
2. l'installation a été testée sur au moins une machine réelle et une machine virtuelle, en BIOS et en UEFI ;
3. aucun bug bloquant n'est ouvert pour cette version ;
4. le CHANGELOG, les notes de version et la documentation sont à jour ;
5. l'ISO est signée et accompagnée de son SHA256 et de son SBOM.

## 5. Cycle de versions

- **Base** : chaque version majeure de TérangaOS suit une version stable de Debian (TérangaOS 1.x ↔ Debian 13).
- **Versions mineures** (1.1, 1.2…) : environ tous les 6 mois, avec les nouveautés TérangaOS et une image à jour des dernières mises à jour de Debian.
- **Correctifs** (1.0.1, 1.0.2…) : quand c'est nécessaire, pour les problèmes de sécurité ou bloquants.
- **Durée de suivi** : une version majeure est suivie aussi longtemps que la version de Debian sur laquelle elle repose.
- **Numérotation** : `MAJEUR.MINEUR.CORRECTIF`, avec un nom de code par version majeure (1.x « Djolof »).

## 6. Ce qui restera différent d'Ubuntu

TérangaOS ne cherche pas à copier Ubuntu, mais à atteindre le même niveau d'exigence. Il garde ses propres choix : base Debian (sans Snap), identité visuelle « Djolof », français et langues nationales en premier, services sénégalais, mode économie de données, et des variantes pour apprendre la cybersécurité et l'intelligence artificielle.
