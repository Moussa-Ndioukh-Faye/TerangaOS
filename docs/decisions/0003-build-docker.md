# 0003 — Construire dans un conteneur Debian

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
Le mainteneur construit depuis Ubuntu (double démarrage). `live-build` doit tourner sur une Debian de même version que la cible.

## Options
1. Installer une Debian à côté : lourd.
2. Installer le `live-build` de Debian sur Ubuntu : mélange de paquets risqué.
3. **Conteneur Docker `debian:trixie`** : rapide, isolé, identique pour tous.

## Décision
`build-docker.sh` lance `build.sh` dans un conteneur `debian:trixie --privileged`, le dossier du projet étant partagé.

## Conséquences
- Une seule commande pour tout le monde, y compris dans GitHub Actions.
- Il faut Docker et des droits privilégiés (montages dans le chroot).
- Le projet doit être sur un système de fichiers Linux (pas NTFS).
