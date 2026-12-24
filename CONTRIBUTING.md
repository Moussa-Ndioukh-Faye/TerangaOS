# Contribuer à TérangaOS

Merci de vouloir améliorer TérangaOS ! Le projet est **libre et ouvert à tous** : étudiants, développeurs, designers, traducteurs, testeurs. Il n'est pas nécessaire d'être expert pour aider.

> Avant de participer, lisez le [Code de conduite](CODE_OF_CONDUCT.md). En contribuant, vous acceptez de le respecter.

## Sommaire

1. [Comment le projet est organisé](#1-comment-le-projet-est-organisé)
2. [Les façons de contribuer](#2-les-façons-de-contribuer)
3. [Votre première contribution, pas à pas](#3-votre-première-contribution-pas-à-pas)
4. [Règles de code](#4-règles-de-code)
5. [Messages de commit](#5-messages-de-commit)
6. [Pull requests et relecture](#6-pull-requests-et-relecture)
7. [Signaler un bug ou proposer une idée](#7-signaler-un-bug-ou-proposer-une-idée)
8. [Licence de vos contributions](#8-licence-de-vos-contributions)

---

## 1. Comment le projet est organisé

- **Tout le monde peut contribuer** : vous créez votre propre copie du dépôt (un *fork*), vous y faites vos modifications, puis vous proposez de les intégrer par une *pull request*.
- **La branche `main` est protégée** : personne ne peut y écrire directement. Seul le mainteneur principal, **Moussa Ndioukh Faye** ([@Moussa-Ndioukh-Faye](https://github.com/Moussa-Ndioukh-Faye)), relit et fusionne les pull requests. Les règles de décision sont décrites dans [GOVERNANCE.md](GOVERNANCE.md).
- **Chaque pull request est vérifiée automatiquement** (syntaxe des scripts, ShellCheck, tests de cohérence, extension GNOME, lanceurs). Elle ne peut être fusionnée que si ces vérifications passent.

```
 Votre fork                         Dépôt TérangaOS
 ─────────                          ───────────────
 branche fix/ma-correction  ──PR──▶  main (protégée)
                                       ▲
                       relecture + fusion par le mainteneur
```

## 2. Les façons de contribuer

| Vous savez… | Vous pouvez… |
| :--- | :--- |
| Utiliser Linux | Tester l'ISO sur votre machine et signaler les problèmes |
| Écrire en français, wolof, anglais… | Traduire, corriger la documentation, écrire des guides |
| Faire du Bash ou du Python | Améliorer les scripts de build et les applications `teranga-*` |
| Faire du JavaScript | Améliorer l'extension GNOME « TérangaOS Shell » |
| Dessiner | Proposer des fonds d'écran, icônes, illustrations (créations originales) |
| Empaqueter pour Debian | Transformer les personnalisations en paquets `.deb` |

Les tickets marqués [`good first issue`](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/labels/good%20first%20issue) sont prévus pour une première contribution. Ceux marqués [`help wanted`](https://github.com/Moussa-Ndioukh-Faye/TerangaOS/labels/help%20wanted) sont prioritaires.

Pour éviter de travailler en double, **commentez le ticket** (« Je m'en occupe ») avant de commencer.

## 3. Votre première contribution, pas à pas

```bash
# 1. Sur GitHub : bouton « Fork » en haut à droite du dépôt.

# 2. Récupérez votre fork (dans votre dossier Linux, pas sur une partition Windows)
git clone https://github.com/VOTRE-COMPTE/TerangaOS.git ~/TerangaOS
cd ~/TerangaOS
git remote add upstream https://github.com/Moussa-Ndioukh-Faye/TerangaOS.git

# 3. Partez de la dernière version et créez une branche
git fetch upstream
git checkout -b fix/description-courte upstream/main

# 4. Modifiez, puis vérifiez
./tests/test-repo.sh
shellcheck -S warning build.sh config/hooks/*/*.hook.chroot   # si vous touchez aux scripts

# 5. Enregistrez et envoyez
git add -A
git commit -m "fix: description courte de la correction"
git push -u origin fix/description-courte

# 6. Sur GitHub : « Compare & pull request » vers Moussa-Ndioukh-Faye/TerangaOS:main
```

Pour garder votre fork à jour : `git fetch upstream && git rebase upstream/main`.

### Tester vos changements

| Changement | Test minimum |
| :--- | :--- |
| Documentation | Relecture de l'aperçu Markdown sur GitHub |
| Liste de paquets, hook, `build.sh` | `./tests/test-repo.sh` + `./build-docker.sh --variant core` |
| Extension GNOME, thème, application | Construire l'ISO ou tester dans une session GNOME, joindre une capture d'écran |

## 4. Règles de code

### Listes de paquets (`config/package-lists/`)
- Un fichier par domaine : `base`, `desktop`, `live`, `installer`, `dev`, `cybersec`, `ai`.
- Noms de paquets **Debian 13 (trixie)** uniquement, un par ligne ; `#` pour les commentaires.
- Un paquet introuvable est ignoré avec un avertissement. S'il est indispensable, ajoutez-le à `REQUIRED_PACKAGES` dans `build.sh`.

### Hooks (`config/hooks/<common|cyber|full>/`)
- Nom : `NNNN-description.hook.chroot` (NNNN = ordre d'exécution sur 4 chiffres).
- `common/` : toutes les variantes · `cyber/` : cyber et full · `full/` : full uniquement.
- `set -euo pipefail` en tête ; fichier exécutable (`chmod +x`).
- Tout téléchargement hors des dépôts Debian doit être **épinglé** (version ou commit, idéalement empreinte SHA256) et **non bloquant** (afficher `[WARN]` en cas d'échec).
- Un hook doit pouvoir être relancé sans casser le système (idempotent).

### Fichiers de l'image (`config/includes.chroot/`)
- Copiés tels quels à la racine du système.
- Réglages GNOME par défaut : `etc/dconf/db/local.d/00-terangaos`.
- Images : **uniquement des créations originales** ou sous licence libre compatible, avec la source indiquée. Pas d'images récupérées sur Internet sans licence.

### Scripts Bash
- `#!/bin/bash` et `set -euo pipefail`.
- Variables entre guillemets (`"$var"`), constantes en MAJUSCULES, variables locales en minuscules.
- Pas de chemin propre à votre machine ; utilisez `$TERANGA_DIR`.
- Doivent passer `bash -n` et `shellcheck -S warning`.

### Python et JavaScript
- Python 3, compatible avec la version de Debian 13 ; GTK 4 / libadwaita pour les interfaces.
- Extension GNOME : modules ES (GNOME 46 à 48), tout ce qui est créé dans `enable()` est détruit dans `disable()`.

### Textes
- Interface et documentation en **français clair** ; anglais bienvenu pour la documentation développeur.
- Phrases courtes, termes simples, pas de jargon inutile.

## 5. Messages de commit

Format inspiré de [Conventional Commits](https://www.conventionalcommits.org/fr/) :

```
type: description courte à l'impératif ou au présent

Explication facultative : pourquoi ce changement, ce qu'il corrige.
```

| Type | Usage |
| :--- | :--- |
| `feat` | Nouvelle fonctionnalité |
| `fix` | Correction de bug |
| `docs` | Documentation |
| `design` | Apparence, thème, images |
| `build` | Scripts de construction, listes de paquets |
| `ci` | Intégration continue |
| `refactor` | Réorganisation sans changement de comportement |
| `test` | Tests |

Exemple : `fix: corrige le logo de l'écran de connexion sur Debian 13`

## 6. Pull requests et relecture

- Une pull request = **un sujet**. Plusieurs sujets = plusieurs pull requests.
- Remplissez le modèle proposé (description, tests faits, captures d'écran si l'apparence change).
- Les vérifications automatiques doivent être vertes.
- Le mainteneur relit, peut demander des modifications, puis fusionne. Délai indicatif : une semaine.
- Une pull request sans réponse de son auteur pendant 30 jours peut être fermée (elle pourra être rouverte).

## 7. Signaler un bug ou proposer une idée

- **Bug** : onglet *Issues* → *New issue* → « Signaler un bug ». Indiquez la variante, la date de l'ISO, la machine (réelle ou virtuelle), les étapes pour reproduire et la fin du journal (`build/build-core.log`) si le problème vient du build.
- **Idée** : « Proposer une fonctionnalité », ou l'onglet *Discussions* pour en parler d'abord.
- **Faille de sécurité** : **ne créez pas de ticket public**, suivez [SECURITY.md](SECURITY.md).
- **Question** : voir [SUPPORT.md](SUPPORT.md).

## 8. Licence de vos contributions

TérangaOS est distribué sous licence **GNU GPL v3** (voir [LICENSE](LICENSE)). En proposant une contribution, vous acceptez qu'elle soit publiée sous cette licence, et vous confirmez que vous avez le droit de la proposer (votre propre travail, ou un contenu sous licence compatible dont vous indiquez la source).

Les contributeurs sont remerciés dans le [CHANGELOG](CHANGELOG.md) et apparaissent automatiquement dans la liste des contributeurs de GitHub.
