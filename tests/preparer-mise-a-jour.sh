#!/bin/bash
# Prépare un dépôt de mises à jour d'essai, signé par une clé jetable, avec une
# version fictive plus récente. Usage : tests/preparer-mise-a-jour.sh <dossier>
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
OUT=$(realpath -m "$1")
GNUPGHOME=$(mktemp -d)
export GNUPGHOME
trap 'rm -rf "$GNUPGHOME"' EXIT
gpg --batch --quiet --passphrase '' --quick-generate-key "Essai <essai@exemple.invalid>" ed25519 sign 1d
gpg --armor --export > "$GNUPGHOME/publique.asc"
version="$(tr -d '[:space:]' < VERSION).99"
VERSION=$version CLE_APT="$GNUPGHOME/publique.asc" APT_URL=http://10.0.2.2:8765/apt \
    packaging/build-debs.sh "$GNUPGHOME/debs"
APT_GPG_PRIVATE_KEY=$(gpg --armor --export-secret-keys) packaging/publier-depot-apt.sh "$GNUPGHOME/debs" "$OUT/apt"
echo "$version" > "$OUT/version"
