#!/bin/bash
# TérangaOS — crée la clé de signature du dépôt APT (à lancer UNE fois, sur
# votre ordinateur, jamais dans la CI). La clé privée ne doit jamais être
# ajoutée au dépôt Git.
#
# Usage : packaging/creer-cle-apt.sh
# Ensuite :
#   1. GitHub > Settings > Secrets and variables > Actions > New repository secret
#        Nom : APT_GPG_PRIVATE_KEY   Valeur : contenu de terangaos-apt-prive.asc
#   2. Committez packaging/terangaos-archive-keyring.asc (clé PUBLIQUE).
#   3. Rangez terangaos-apt-prive.asc hors ligne (clé USB chiffrée) puis
#      supprimez-le de l'ordinateur : shred -u terangaos-apt-prive.asc
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

command -v gpg >/dev/null || { echo "gpg est requis (sudo apt install gnupg)"; exit 1; }
[ -e terangaos-archive-keyring.asc ] && { echo "Une clé publique existe déjà : terangaos-archive-keyring.asc"; exit 1; }

GNUPGHOME=$(mktemp -d)
export GNUPGHOME
trap 'rm -rf "$GNUPGHOME"' EXIT

gpg --batch --quiet --passphrase '' --quick-generate-key \
    "TérangaOS Archive Signing Key <fayemoussandioukh@gmail.com>" ed25519 sign 3y
FPR=$(gpg --list-keys --with-colons | awk -F: '/^fpr/ {print $10; exit}')
gpg --armor --export "$FPR" > terangaos-archive-keyring.asc
gpg --armor --export-secret-keys "$FPR" > ../terangaos-apt-prive.asc
chmod 600 ../terangaos-apt-prive.asc

echo "Empreinte : $FPR"
echo "Clé publique : packaging/terangaos-archive-keyring.asc  (à committer)"
echo "Clé privée   : terangaos-apt-prive.asc  (secret GitHub APT_GPG_PRIVATE_KEY, puis à retirer de l'ordinateur)"
