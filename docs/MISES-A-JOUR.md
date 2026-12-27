# Mises à jour de TérangaOS

Comment un système installé passe à une nouvelle version sans être réinstallé,
et comment le projet publie ces mises à jour.

> **État** : le mécanisme est en place et testé. Le dépôt sera ouvert avec la
> version 1.2.2, une fois la clé de signature du projet ajoutée.

## Pour les utilisateurs

Il existe deux sortes de mises à jour :

| Mise à jour | Origine | Installation |
| :--- | :--- | :--- |
| Correctifs de sécurité | Debian | Automatique, chaque jour |
| Nouvelle version de TérangaOS | Dépôt TérangaOS | Quand vous le décidez |

À partir de la 1.2.2, le dépôt TérangaOS est déjà activé dans l'ISO. Pour
mettre à jour, ouvrez **Logiciels > Mises à jour**, ou tapez :

```bash
sudo apt update && sudo apt upgrade
```

Redémarrez ensuite. Le numéro de version se lit dans l'application Accueil ou avec :

```bash
grep PRETTY_NAME /etc/os-release
```

### Depuis la 1.2 ou la 1.2.1

Activez le dépôt une seule fois, dès qu'il est ouvert :

```bash
wget https://terangaos.vercel.app/apt/terangaos-depot.deb
sudo apt install ./terangaos-depot.deb
sudo apt update && sudo apt upgrade
```

### Ce qui est mis à jour

Le bureau, les applications `teranga-*`, les fonds d'écran, les icônes et les
réglages du système. Vos fichiers et vos comptes ne sont pas touchés. Les
corrections de l'installateur ne concernent que les nouvelles ISO.

## Pour les mainteneurs

### Les éléments

| Élément | Rôle |
| :--- | :--- |
| `packaging/build-debs.sh` | Construit les paquets `terangaos-*` |
| `terangaos-depot` | Ajoute l'adresse du dépôt et la clé publique au système |
| `packaging/publier-depot-apt.sh` | Construit et signe le dépôt |
| `.github/workflows/depot-apt.yml` | Publie le dépôt sur GitHub Pages |
| `https://terangaos.vercel.app/apt` | Adresse fixe, redirigée vers GitHub Pages (`site/vercel.json`) |

Les systèmes installés connaissent seulement l'adresse `terangaos.vercel.app/apt`.
Elle doit rester valable même si l'hébergement ou le nom du projet change.

### Créer la clé (une seule fois)

1. Lancez `packaging/creer-cle-apt.sh` sur votre ordinateur.
2. Dans **Settings > Secrets and variables > Actions**, créez le secret
   `APT_GPG_PRIVATE_KEY` avec le contenu de `terangaos-apt-prive.asc`.
3. Dans **Settings > Pages**, choisissez la source **GitHub Actions**.
4. Ajoutez la clé publique `packaging/terangaos-archive-keyring.asc` au dépôt
   par une pull request. Sa fusion publie le dépôt de mises à jour.
5. Gardez la clé privée hors ligne, puis effacez-la de l'ordinateur.

La clé privée ne doit jamais être ajoutée au dépôt Git ni envoyée à quelqu'un :
elle permet de proposer des mises à jour à tous les utilisateurs. Elle expire
après trois ans ; prolongez-la et publiez la nouvelle clé publique avant cette date.

### Publier une version

1. Changez `VERSION`, `CHANGELOG.md` et ajoutez `docs/notes-de-version/<version>.md`.
2. Fusionnez la pull request quand les essais sont réussis.
3. « Publication » construit et essaie les ISO, crée la version GitHub, puis met
   à jour le dépôt APT. Si un essai échoue, aucune mise à jour n'est proposée.

### Essais

`tests/preparer-mise-a-jour.sh` crée un dépôt d'essai signé par une clé jetable,
avec une version plus récente. `tests/test-installation-qemu.py` installe
TérangaOS, le met à jour depuis ce dépôt, redémarre, puis contrôle la version,
l'ouverture de session et les services.

Décision d'architecture : [ADR 0008](decisions/0008-paquets-et-depot-apt.md).
