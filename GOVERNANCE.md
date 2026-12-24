# Gouvernance du projet TérangaOS

Ce document explique qui décide quoi dans TérangaOS, et comment on peut prendre plus de responsabilités.

## Modèle

TérangaOS suit un modèle à **mainteneur principal** : le fondateur du projet a le dernier mot, mais les décisions importantes sont discutées publiquement avec la communauté.

## Rôles

| Rôle | Qui | Droits et responsabilités |
| :--- | :--- | :--- |
| **Mainteneur principal** | Moussa Ndioukh Faye ([@Moussa-Ndioukh-Faye](https://github.com/Moussa-Ndioukh-Faye)), fondateur | Seul à pouvoir fusionner dans `main` et publier une version. Fixe la feuille de route, tranche les désaccords, fait respecter le code de conduite. |
| **Relecteurs** | Contributeurs réguliers désignés par le mainteneur | Relisent les pull requests d'un domaine (design, build, cybersécurité, IA, traduction…), donnent un avis. N'ont pas le droit de fusionner dans `main`. |
| **Contributeurs** | Toute personne qui propose une pull request, un ticket ou une traduction | Proposent des changements depuis leur fork. |
| **Utilisateurs** | Toute personne qui utilise TérangaOS | Signalent les problèmes, proposent des idées, aident les autres. |

## Règles de la branche `main`

- `main` contient toujours une version qui se construit et passe les vérifications automatiques.
- Aucune écriture directe : **tout passe par une pull request**.
- Une pull request est fusionnée seulement si :
  1. les vérifications automatiques sont vertes ;
  2. le mainteneur principal l'a approuvée (il est propriétaire de tous les fichiers dans [`.github/CODEOWNERS`](.github/CODEOWNERS)) ;
  3. les discussions ouvertes sur la pull request sont résolues.
- L'historique de `main` n'est jamais réécrit (pas de `force push`) et la branche ne peut pas être supprimée.

## Prise de décision

| Type de décision | Comment |
| :--- | :--- |
| Correction, petite amélioration | Pull request, relecture, fusion |
| Nouvelle fonctionnalité | Ticket « Proposer une fonctionnalité » ou discussion, accord du mainteneur avant de coder |
| Changement d'architecture (base Debian, bureau, installateur, organisation du dépôt) | Proposition écrite dans *Discussions*, au moins 7 jours d'échanges, décision du mainteneur notée dans `docs/decisions/` |
| Version publiée | Décision du mainteneur, selon la [politique de versions](docs/QUALITE.md#5-cycle-de-versions) |

## Devenir relecteur

Un contributeur peut être proposé relecteur après plusieurs contributions de qualité fusionnées, une bonne connaissance d'un domaine et un comportement conforme au [code de conduite](CODE_OF_CONDUCT.md). Le mainteneur l'annonce publiquement et l'ajoute à `CODEOWNERS` pour son domaine, en avis consultatif.

## Évolution de la gouvernance

Quand la communauté grandira, ce modèle pourra évoluer vers une équipe de mainteneurs. Tout changement de ce document passe par une pull request approuvée par le mainteneur principal.
