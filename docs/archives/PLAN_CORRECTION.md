# Plans de correction — TérangaOS

Document de travail établi le 24 décembre 2026 à partir de l’état réel du dépôt local et de GitHub (`Moussa-Ndioukh-Faye/TerangaOS`).

## Suivi d’exécution

| Plan | Statut | Dernière mise à jour |
| :--- | :--- | :--- |
| P1 — Git, branches et PR | ✅ Terminé | 24/12/2026 — PR #1 et #2 mergées dans `main`, travail local préservé sur `wip/local-avant-sync`, branches devenues inutiles supprimées |
| P2 — Build et chaîne d’approvisionnement | ⚠️ Partiel | 24/12/2026 — PR #3 et #5 mergées : commits Oh My Zsh épinglés, requirements Python IA versionnés, installeur Ollama récupéré depuis le tag et vérifié par SHA256 ; restent snapshot Debian et vérification SHA256 des wheels/index pip |
| P3 — CI, tests et protections | ✅ Terminé | 24/12/2026 — tests de cohérence, validation `.desktop`, vérification Python, ShellCheck, protection de `main`, concurrence anti-builds obsolètes, build ISO `core` CI réussi (run `51484008229`, 18 min 12 s) ; PR #6 borne le nettoyage disque |
| P4 — Applications et design | ⚠️ Partiel | 24/12/2026 — PR #2 (design complet) intégrée, icônes et fonds d’écran vérifiés, Accueil testé en headless (`gtk4-broadwayd`) ; tests réels dans GNOME à faire en P5 |
| P5 — Validation réelle et release | ⏳ En cours | 24/12/2026 — ISO `core` construite avec succès (artefact CI publié, build local avec SHA256 vérifié) ; restent QEMU/session live, variantes `cyber` et `full`, puis release GitHub |
| P6 — Documentation et sécurité | ✅ Terminé | 24/12/2026 — README, ROADMAP, SECURITY et CHANGELOG alignés |

## Vue d’ensemble

| Plan | Priorité | Objectif | Effort estimé |
| :--- | :---: | :--- | :---: |
| P1 — Git, branches et PR | Critique | Remettre le dépôt et les PR dans un état cohérent | 1–2 h |
| P2 — Build et chaîne d’approvisionnement | Haute | Rendre le build fiable et reproductible | 1–2 jours |
| P3 — CI, tests et protections | Haute | Empêcher les régressions et vérifier l’ISO | 0,5–1 jour |
| P4 — Applications et design | Moyenne | Finaliser l’intégration du design « Djolof » | 1–2 jours |
| P5 — Validation réelle et release | Haute | Valider l’ISO et publier une version propre | 1–2 jours |
| P6 — Documentation et sécurité | Moyenne | Aligner les documents avec la réalité | 2–4 h |

---

## P1 — Git, branches et pull requests

### Constat
- La branche locale `fix/build-trixie-docker` est à `da3852f`, soit **3 commits derrière** `origin/fix/build-trixie-docker` et **8 commits derrière** `origin/feat/design-teranga`.
- Du travail non commité existe dans 13 fichiers suivis et plusieurs fichiers non suivis (`about.py`, `services.py`, `teranga-about`, `design*.jpeg`, `docs/design/`).
- Les PR **#1** (`main` ← `fix/build-trixie-docker`) et **#2** (`fix/build-trixie-docker` ← `feat/design-teranga`) sont ouvertes, mergeables et au vert côté lint.
- `main` est restée sur une configuration ancienne (`live-build-config`, Bookworm) et ses derniers runs CI échouent.

### Actions
1. **Sauvegarder le travail local** avant toute synchronisation :
   ```bash
   git status --short
   mkdir -p /tmp/terangaos-sauvegarde
   git diff > /tmp/terangaos-sauvegarde/travail-suivi.patch
   cp -a config/includes.chroot/usr/lib/terangaos /tmp/terangaos-sauvegarde/
   cp -a config/includes.chroot/usr/local/bin/teranga-about /tmp/terangaos-sauvegarde/
   cp -a config/includes.chroot/usr/share/applications/teranga-about.desktop /tmp/terangaos-sauvegarde/
   ```
2. Créer une branche WIP pour ne rien perdre :
   ```bash
   git switch -c wip/local-avant-sync
   git add -A
   git commit -m "wip: travail local avant synchronisation"
   ```
3. Récupérer l’état distant :
   ```bash
   git fetch --all --prune
   ```
4. Merger la **PR #1** dans `main` via GitHub, puis mettre à jour `main` en local.
5. Rebrancher ou retargeter la **PR #2** sur `main` après merge de #1, puis vérifier les conflits et les checks.
6. Comparer le travail WIP avec `feat/design-teranga` :
   - conserver ce qui est spécifique (ex. `teranga-about` / `about.py` / `services.py` s’ils ne sont pas déjà couverts) ;
   - supprimer les doublons déjà présents sur la branche design ;
   - intégrer proprement via une branche dédiée et une PR.
7. Nettoyer les artefacts de maquettes : les intégrer dans `docs/design/` avec des noms explicites, ou les ignorer via `.gitignore` s’ils sont temporaires.
8. Supprimer l’ancienne branche `master` si elle n’a plus de rôle.

### Critères d’acceptation
- `main` contient la PR #1 puis la PR #2.
- Aucun fichier non suivi temporaire (`design.jpeg`, `design2.jpeg`) en racine.
- Le travail local utile est commité sur une branche et poussé.
- `git status` propre sur la branche de travail.

### Risques
- Écraser du travail local non commité : mitigé par l’étape de sauvegarde/WIP.
- Conflits entre le design de la PR #2 et les modifications locales : à résoudre fichier par fichier.

---

## P2 — Build et chaîne d’approvisionnement

### Constat
- Le build dépend de sources externes non épinglées : Oh My Zsh + plugins via `git clone`, Ollama via `curl | sh`, paquets Python IA installés sans versions figées.
- Le hook Metasploit utilise un dépôt APT `buster` (Debian 10) alors que la cible est `trixie` (Debian 13).
- `SECURITY.md` évoque une vérification SHA256 des sources qui n’est pas réellement implémentée.
- Les hooks doivent rester idempotents et non bloquants en cas d’échec réseau.

### Actions
1. **Oh My Zsh** : épingler un commit précis et vérifier le dépôt, ou rendre l’installation optionnelle avec un message clair. Exemple :
   ```bash
   OMZ_COMMIT="<sha>"  # version figée
   git clone https://github.com/ohmyzsh/ohmyzsh.git /etc/skel/.oh-my-zsh
   git -C /etc/skel/.oh-my-zsh checkout --detach "$OMZ_COMMIT"
   ```
   Faire de même pour `zsh-autosuggestions` et `zsh-syntax-highlighting`.
2. **Ollama** :
   - remplacer `curl … | sh` par le téléchargement d’une archive/version fixe ;
   - vérifier une somme SHA256 avant installation ;
   - conserver l’échec non bloquant avec `[WARN]`.
3. **Pile IA Python** :
   - créer `config/includes.chroot/opt/terangaos/requirements-ai.txt` ou équivalent ;
   - épingler les versions (`torch`, `jupyterlab`, `transformers`, `langchain`, etc.) ;
   - séparer PyTorch CPU du reste pour faciliter les mises à jour.
4. **Metasploit** :
   - tester l’installation du dépôt Rapid7 sur Debian 13 ;
   - si incompatible, utiliser l’installateur officiel supporté ou documenter clairement que Metasploit n’est pas garanti sur `trixie` ;
   - garder l’échec non bloquant.
5. **Miroirs Debian** : ajouter une option `SNAPSHOT_DATE` / `snapshot.debian.org` pour des builds reproductibles (peut rester optionnel en v1.0).
6. **Vérification d’intégrité** : factoriser une fonction `download_verified` dans les hooks pour les téléchargements critiques.
7. **Idempotence** : relire chaque hook et s’assurer qu’il peut être rejoué sans casser l’image (notamment `0100-base`, `0300-calamares`, `0400-metasploit`, `0500-ai-stack`).

### Critères d’acceptation
- Deux builds successifs sans changement de versions amont produisent des paquets identiques ou des téléchargements identiques.
- Les versions externes sont visibles dans le dépôt (commit SHA, version, requirements).
- Un échec réseau sur Ollama/Metasploit/Python IA n’empêche pas l’ISO de se construire.
- Aucun `curl | sh` non vérifié dans les hooks.

---

## P3 — CI, tests et protections GitHub

### Constat
- La branche locale contient encore un contrôle de `config/includes.chroot/usr/lib/live`, dossier supprimé, ce qui casse l’étape « Hooks exécutables ».
- L’étape `python3 -m py_compile` écrit des `__pycache__` dans l’arbre de travail.
- Le job ISO est skippé sur les PR ; il ne tourne que sur `push main` ou `workflow_dispatch`.
- Aucune protection de branche n’est configurée sur `main`.

### Actions
1. Reprendre la correction déjà présente dans `origin/fix/build-trixie-docker` (`f05125d`) pour la vérification des exécutables.
2. Remplacer `py_compile` par une vérification sans écriture :
   ```bash
   python3 -c "import ast, sys; [ast.parse(open(f).read(), f) for f in sys.argv[1:]]" \
     config/includes.chroot/usr/lib/terangaos/*.py
   ```
3. Renforcer le lint :
   - `shellcheck -S warning` sur tous les scripts shell et hooks ;
   - `desktop-file-validate` sur les fichiers `.desktop` ;
   - vérifier que les `Exec=` pointent vers des binaires existants ;
   - vérifier les `package-lists` (pas de doublons, commentaires acceptés).
4. Ajouter un test de cohérence shell/Python, par exemple `tests/test-repo.sh` :
   - variantes `core`, `cyber`, `full` acceptées ;
   - hook dirs présents ;
   - fichiers attendus dans `includes.chroot`.
5. Configurer une **protection de branche** sur `main` :
   - exiger une PR ;
   - exiger le check `Vérification des scripts` ;
   - interdire le force-push.
6. Après merge sur `main`, lancer manuellement le workflow ISO `core` via `workflow_dispatch` et vérifier l’artefact.

### Critères d’acceptation
- CI verte sur `main` et sur les PR.
- `git status` reste propre après la CI (pas de `__pycache__`).
- Le build ISO manuel `core` aboutit et l’artefact est téléchargeable.
- Impossible de merger une PR avec le lint en échec.

---

## P4 — Applications et design « Djolof »

### Constat
- L’icône `terangaos` utilisée par `about.py` n’a pas de fichier d’icône dans la branche locale : `usr/share/icons/terangaos/` ne contient que `index.theme`, qui référence des dossiers `apps@1x`, `apps@2x`, etc. inexistants.
- La PR #2 apporte une version beaucoup plus complète du design (logo vectoriel, icônes hicolor, extension TérangaOS Shell, thème Yaru, Plymouth, GDM, application Accueil, fastfetch).
- `teranga-calendar` ne gère que les jours fériés fixes ; les fêtes religieuses variables ne sont pas calculées.
- Les applications GTK4/libadwaita nécessitent les bons paquets (déjà ajoutés dans `desktop.list.chroot` : `python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`).

### Actions
1. **Intégrer d’abord la PR #2** au lieu de réécrire le design sur une branche obsolète.
2. Vérifier la présence effective des icônes :
   ```bash
   find config/includes.chroot/usr/share/icons -type f | sort
   gtk-update-icon-cache -f -t config/includes.chroot/usr/share/icons/hicolor
   ```
3. Corriger l’icône de `teranga-about` (`Gtk.Image.new_from_icon_name("terangaos")`) pour pointer vers une icône réellement installée (`terangaos-logo` ou `teranga-accueil` selon le design retenu).
4. Si le thème d’icônes personnalisé `terangaos` est conservé, créer les sous-dossiers déclarés dans `index.theme` ou simplifier `index.theme` pour hériter de `hicolor`.
5. Tester les applications en session GNOME :
   - `teranga-about`
   - `teranga-services`
   - `teranga-data-saver status`
   - `teranga-check`
   - `teranga-theme-engine --quiet`
6. Améliorer `teranga-calendar` si nécessaire : tableau local des fêtes religieuses par année (ou message explicite), sans appel réseau au démarrage.
7. Vérifier les raccourcis clavier dconf (`kgx`, `teranga-services`, `xdg-open guide_fr.md`) dans GNOME 48.

### Critères d’acceptation
- Toutes les applications se lancent sans erreur GTK/Adw.
- Aucune icône manquante visible dans le dock et « À propos ».
- Les fichiers `.desktop` sont valides et les raccourcis fonctionnent.
- Le design correspond aux maquettes validées.

---

## P5 — Validation réelle et release

### Constat
- La roadmap indique encore « Premier build complet validé sur machine réelle » non coché.
- Une ISO `core` existe dans `build/`, mais les variantes `cyber` et `full` ne sont pas validées.
- `build/` occupe environ 12 Go, avec des fichiers possédés par `root`.

### Actions
1. Nettoyer l’espace si l’ISO actuelle n’est plus nécessaire :
   ```bash
   sudo ./clean.sh
   ```
2. Construire `core` après merge :
   ```bash
   ./build-docker.sh --variant core
   ```
3. Tester en VM :
   ```bash
   qemu-system-x86_64 -enable-kvm -m 4G -smp 2 \
     -cdrom build/terangaos-1.0-core-amd64.iso
   ```
4. Vérifier dans la session live :
   - démarrage GNOME ;
   - compte temporaire / connexion ;
   - `teranga-check` ;
   - applications Services, À propos, Économie de données ;
   - lancement de Calamares et installation sur disque virtuel ;
   - redémarrage sur le système installé ;
   - `/etc/terangaos-sbom.json` et `/etc/terangaos/variant`.
5. Construire et tester au minimum `cyber`, puis `full` (prévoir le temps et l’espace disque).
6. Vérifier SHA256 et éventuellement la signature GPG.
7. Mettre à jour `ROADMAP.md` et publier une release GitHub avec ISO, SHA256 et notes de version.

### Critères d’acceptation
- ISO `core` démarrée et installée avec succès en VM.
- Variantes `cyber` et `full` construites et testées ou statut explicitement documenté.
- Artefacts publiés avec checksum.
- Roadmap mise à jour.

---

## P6 — Documentation et sécurité

### Constat
- `SECURITY.md` mentionne une vérification SHA256 des sources et une signature GPG « à partir de v1.1 », alors que le build supporte déjà GPG et ne vérifie pas les sources externes.
- Les documents divergent entre `main`, `fix/build-trixie-docker` et `feat/design-teranga`.
- `README.md` local et celui de la PR #2 décrivent des designs différents.

### Actions
1. Après merge, aligner `README.md`, `ROADMAP.md`, `CONTRIBUTING.md` et `SECURITY.md` sur l’état réel.
2. Clarifier dans `SECURITY.md` :
   - ce qui est signé/vérifié aujourd’hui ;
   - les sources externes non vérifiées ;
   - la procédure de signalement (adresse e-mail à définir ou issue privée).
3. Documenter les commandes de test, de build et de validation dans un fichier unique (ou compléter `CONTRIBUTING.md`).
4. Ajouter un `CHANGELOG.md` pour la version 1.0 « Djolof ».
5. Vérifier que la licence GPL-3.0 est cohérente avec les dépendances et assets ajoutés.

### Critères d’acceptation
- Aucune contradiction entre README, roadmap et comportement réel du build.
- Politique de sécurité réaliste et applicable.
- Notes de version disponibles pour 1.0.

---

## Ordre d’exécution recommandé

1. **P1** — sauvegarder le local, synchroniser, merger #1 puis #2.
2. **P3** — corriger la CI et activer la protection de branche.
3. **P2** — figer et sécuriser les dépendances externes.
4. **P4** — finaliser design, icônes et applications.
5. **P5** — construire, tester en VM et publier.
6. **P6** — mettre la documentation à jour.

## Fichiers principalement concernés

- `.github/workflows/build-iso.yml`
- `build.sh`, `build-docker.sh`, `clean.sh`
- `config/hooks/common/0100-base.hook.chroot`
- `config/hooks/cyber/0400-metasploit.hook.chroot`
- `config/hooks/full/0500-ai-stack.hook.chroot`
- `config/includes.chroot/usr/lib/terangaos/*.py`
- `config/includes.chroot/usr/local/bin/teranga-*`
- `config/includes.chroot/usr/share/icons/`
- `config/package-lists/*.list.chroot`
- `README.md`, `ROADMAP.md`, `SECURITY.md`, `CONTRIBUTING.md`
