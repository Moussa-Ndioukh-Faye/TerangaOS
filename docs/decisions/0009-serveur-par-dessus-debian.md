# 0009 — TérangaOS Serveur s'installe par-dessus Debian

- **Statut** : proposée
- **Date** : 2026-12-31

## Contexte
Le projet veut une version serveur pour les écoles, les petites entreprises et
les étudiants. Beaucoup de serveurs sont loués : l'hébergeur fournit Debian et
n'accepte pas d'ISO.

## Options
1. Une ISO serveur : construction et essais de plus d'une heure, inutilisable
   chez la plupart des hébergeurs.
2. Une image par hébergeur : autant d'images à tenir à jour.
3. **Un paquet Debian et une commande** qui l'installe sur un Debian 13
   existant. Proxmox VE et YunoHost proposent aussi cette méthode.

## Décision
Option 3 : un seul paquet, `terangaos-serveur`, et la commande `teranga-serveur`.

- **Les outils de Debian, sans les remplacer** : apt, ufw, fail2ban, nginx,
  Samba, PostgreSQL, Docker, systemd, tar. L'administrateur peut continuer à la main.
- **Rien d'ouvert ni de fermé à l'installation** : le pare-feu est une étape à
  part, qui s'annule seule sans confirmation.
- **Réversible** : retirer le paquet rend le système à Debian. Le nom du système
  passe par `dpkg-divert`, l'original reste à jour à côté.
- **Démarrage protégé** : `GRUB_DISTRIBUTOR` reste « Debian ». Debian en déduit
  le dossier UEFI, le seul que connaît son chargeur signé.
- **`VERSION_CODENAME=trixie`** : les dépôts tiers continuent de fonctionner.
- **Sa propre version** (`serveur/VERSION`, étiquettes `serveur-*`) : un
  correctif serveur ne reconstruit pas les ISO.

## Mise en ligne des applications
Dokku et Coolify proposent déjà `git push` sur son propre serveur. Les intégrer
aurait ajouté un dépôt tiers et un second système de réglages. `teranga-serveur
app` reste un fichier de shell au-dessus de Git, Docker et nginx de Debian :

- Dockerfile généré à partir de modèles lisibles (`modeles/`), sauf si le projet
  a le sien ;
- deux ports par application : la nouvelle version est vérifiée avant la bascule ;
- PostgreSQL de Debian, joint par un réseau privé, donc inclus dans les
  sauvegardes ;
- les clés de déploiement n'ouvrent pas de terminal et le compte n'a qu'un droit
  `sudo` : demander la mise en ligne.

Limite acceptée : une seule machine, pas de mise à l'échelle automatique.

## Conséquences
- Essais complets dans de vraies machines Debian à chaque modification et chaque
  semaine (`tests/test-serveur.sh`, `.github/workflows/serveur.yml`).
- Fonctionne aussi sur ARM64, sans essai automatique pour l'instant.
- Une interface web reste possible plus tard, par-dessus la même commande.
