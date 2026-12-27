# 0008 — Fichiers TérangaOS livrés en paquets Debian, dépôt APT signé

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
En 1.0, les fichiers de TérangaOS (applications `teranga-*`, thème, extension,
réglages) étaient copiés dans l'image par `includes.chroot`. Aucun paquet n'en
était propriétaire : un système installé ne pouvait recevoir ni correctif ni
nouvelle version sans réinstallation (exigence EF-16).

## Options
1. Garder la copie directe : simple, mais aucune mise à jour possible.
2. Paquets construits avec `debhelper` dans un dépôt source séparé : standard
   Debian complet, mais lourd pour une petite équipe.
3. **Paquets binaires `dpkg-deb` construits depuis le même dossier
   `includes.chroot`** (`packaging/build-debs.sh`), vérifiés par lintian, et
   **dépôt APT signé** publié par la CI sur GitHub Pages.

## Décision
Option 3. Cinq paquets : `terangaos-branding`, `terangaos-desktop` et les
méta-paquets `terangaos-core`, `terangaos-cyber`, `terangaos-full`. L'ISO
installe ces mêmes paquets ; les commandes passent de `/usr/local/bin` à
`/usr/bin` (le `postinst` retire les anciennes copies). Le dépôt est signé par
une clé ed25519 dont la partie privée n'existe que dans un secret GitHub ;
l'ISO n'active le dépôt que si la clé publique est présente dans le dépôt Git.

## Compléments (1.2.2)
Un sixième paquet, `terangaos-depot`, ajoute le dépôt et sa clé publique ; il
sert aussi à activer les mises à jour sur les systèmes déjà installés. Le dépôt
est publié après la version GitHub, donc seulement si les ISO ont passé leurs
essais. Voir [MISES-A-JOUR](../MISES-A-JOUR.md).

## Conséquences
- `sudo apt update && sudo apt upgrade` met à jour TérangaOS.
- Une seule source pour les fichiers : rien à maintenir en double.
- Les outils des méta-paquets sont en `Recommends` : un paquet absent d'un
  miroir Debian ne bloque pas l'installation.
- Passage à `debhelper` possible plus tard sans changer les noms de paquets.
