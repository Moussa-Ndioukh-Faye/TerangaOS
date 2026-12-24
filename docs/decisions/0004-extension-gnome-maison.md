# 0004 — Une extension GNOME propre au projet pour l'interface

- **Statut** : acceptée
- **Date** : 2026-12

## Contexte
La maquette « Djolof » demande : logo et menus Applications / Raccourcis / Système dans la barre, date complète, dock vertical avec le nom des applications, widgets Système et Réseau. GNOME ne propose aucun de ces éléments.

## Options
1. Assembler des extensions existantes (Dash-to-Dock, ArcMenu, widgets tiers) : pas de libellés sous les icônes, dépendance à des projets extérieurs qui cassent souvent à chaque version de GNOME.
2. **Écrire une extension unique « TérangaOS Shell »** : contrôle total, un seul composant à maintenir.
3. Modifier GNOME Shell lui-même : impossible à maintenir.

## Décision
Extension `terangaos-shell@terangaos.org` (GNOME 46 à 48), plus un thème de barre qui recolore le thème officiel.

## Conséquences
- L'apparence est exactement celle de la maquette.
- L'extension doit être testée à chaque nouvelle version de GNOME.
- Dash-to-Dock et les icônes de bureau restent installés mais désactivés.
