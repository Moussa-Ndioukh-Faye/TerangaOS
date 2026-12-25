# 0007 — Metasploit fourni par son image Docker officielle

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
Rapid7 ne publie pas de dépôt APT pour Debian 13 : le dépôt historique « buster » s'installait mal et l'ISO cyber était construite sans Metasploit (exigence EF-12 partielle).

## Options
1. Dépôt APT « buster » : incompatible, échoue souvent.
2. Compiler Metasploit depuis ses sources (Ruby, nombreuses dépendances) : long, fragile, alourdit l'ISO.
3. **Image Docker officielle `metasploitframework/metasploit-framework`** : maintenue par Rapid7, toujours à jour, isolée du système.

## Décision
Commande `teranga-msf` (et lien `msfconsole`) qui lance l'image officielle avec le réseau de l'hôte et les données dans `~/.msf4`. L'image est téléchargée au premier lancement.

## Conséquences
- Metasploit fonctionne sur Debian 13 sans dépôt externe dans le système.
- Premier lancement : connexion Internet nécessaire (environ 1 Go).
- Docker est déjà présent dans toutes les variantes.
