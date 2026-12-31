#!/bin/bash
# TérangaOS — signe un fichier SHA256SUMS avec la clé du projet.
#
# Usage : APT_GPG_PRIVATE_KEY=… packaging/signer-sommes.sh <SHA256SUMS>
# Crée <SHA256SUMS>.asc. Sans clé, ne fait rien : la version sort non signée.
# Vérifier : gpg --verify SHA256SUMS.asc SHA256SUMS
set -euo pipefail
SOMMES=$(realpath "${1:?fichier SHA256SUMS}")
PUBLIQUE="$(dirname "$(realpath "${BASH_SOURCE[0]}")")/terangaos-archive-keyring.asc"
[ -s "$SOMMES" ] || { echo "Fichier vide ou absent : $SOMMES" >&2; exit 1; }
if [ -z "${APT_GPG_PRIVATE_KEY:-}" ] || [ ! -s "$PUBLIQUE" ]; then
    echo "::notice::Clé de signature absente : SHA256SUMS non signé."
    exit 0
fi
GNUPGHOME=$(mktemp -d)
export GNUPGHOME
trap 'rm -rf "$GNUPGHOME"' EXIT
printf '%s\n' "$APT_GPG_PRIVATE_KEY" | gpg --batch --quiet --import
gpg --batch --yes --armor --detach-sign -o "$SOMMES.asc" "$SOMMES"
# La signature doit répondre à la clé publique donnée aux utilisateurs
gpg --dearmor < "$PUBLIQUE" > "$GNUPGHOME/publique.gpg"
gpgv --keyring "$GNUPGHOME/publique.gpg" "$SOMMES.asc" "$SOMMES"
echo "[OK] $SOMMES.asc"
