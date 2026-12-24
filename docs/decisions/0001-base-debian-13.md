# 0001 — Debian 13 comme base

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
TérangaOS a d'abord été construit avec le `live-build` d'Ubuntu et le bureau Hyprland. Le `live-build` d'Ubuntu (3.0~a57) ne sait pas construire une Debian récente, et les builds échouaient.

## Options
1. **Ubuntu** comme base : proche du look visé, mais outil de construction ancien, paquets Snap imposés, dépendance aux choix de Canonical.
2. **Debian 13 « trixie »** : version stable actuelle, outil `live-build` officiel et à jour, très grande archive de paquets, équipe sécurité.
3. Construire depuis les sources (« from scratch ») : formateur, mais irréaliste à maintenir.

## Décision
Debian 13, architecture amd64.

## Conséquences
- Sécurité et mises à jour des paquets assurées par Debian.
- L'apparence « Ubuntu » s'obtient avec le thème Yaru et la police Ubuntu, disponibles dans Debian.
- Construction sur Ubuntu possible via un conteneur Debian (voir 0003).
