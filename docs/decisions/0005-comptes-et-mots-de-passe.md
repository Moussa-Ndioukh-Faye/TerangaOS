# 0005 — Session d'essai sans mot de passe, comptes créés à l'installation

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
Au premier test, l'écran de connexion demandait un mot de passe inconnu. Le mainteneur veut que chaque utilisateur crée son propre mot de passe.

## Décision
- **Session d'essai (ISO)** : connexion automatique de l'utilisateur `teranga`, sans mot de passe ; un script `live-config` s'en assure à chaque démarrage, uniquement si `boot=live`.
- **Système installé** : Calamares demande le nom, l'identifiant et le mot de passe ; connexion automatique non cochée par défaut ; pas de mot de passe root (administration par `sudo`).

## Conséquences
- Essai sans friction, système installé protégé.
- Un seul mot de passe à retenir pour l'utilisateur.
