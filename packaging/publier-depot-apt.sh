#!/bin/bash
# TérangaOS — construit un dépôt APT signé à partir de paquets .deb (EF-16)
#
# Usage : APT_GPG_PRIVATE_KEY="$(cat cle.asc)" packaging/publier-depot-apt.sh <dossier_debs> <sortie>
# Résultat (à publier tel quel sur un serveur web statique) :
#   <sortie>/pool/main/t/terangaos/*.deb
#   <sortie>/dists/<suite>/{Release,InRelease,Release.gpg}
#   <sortie>/dists/<suite>/main/binary-{amd64,arm64,all}/Packages{,.gz,.xz}
#   <sortie>/terangaos-archive-keyring.asc   (clé publique)
set -euo pipefail

DEBS=$(realpath "${1:?dossier des .deb}")
OUT=$(realpath -m "${2:?dossier de sortie}")
SUITE=${SUITE:-trixie}
: "${APT_GPG_PRIVATE_KEY:?secret APT_GPG_PRIVATE_KEY manquant}"
command -v apt-ftparchive >/dev/null || { echo "apt-ftparchive requis (paquet apt-utils)"; exit 1; }

GNUPGHOME=$(mktemp -d)
export GNUPGHOME
trap 'rm -rf "$GNUPGHOME"' EXIT
printf '%s\n' "$APT_GPG_PRIVATE_KEY" | gpg --batch --quiet --import
KEY=$(gpg --list-secret-keys --with-colons | awk -F: '/^fpr/ {print $10; exit}')

rm -rf "$OUT"
mkdir -p "$OUT/pool/main/t/terangaos"
cp "$DEBS"/*.deb "$OUT/pool/main/t/terangaos/"
cd "$OUT"

for arch in amd64 arm64 all; do
    d="dists/$SUITE/main/binary-$arch"
    mkdir -p "$d"
    apt-ftparchive --arch "$arch" packages pool > "$d/Packages"
    gzip -9nk "$d/Packages"
    xz -9k "$d/Packages"
done

apt-ftparchive \
    -o APT::FTPArchive::Release::Origin="TerangaOS" \
    -o APT::FTPArchive::Release::Label="TerangaOS" \
    -o APT::FTPArchive::Release::Suite="$SUITE" \
    -o APT::FTPArchive::Release::Codename="$SUITE" \
    -o APT::FTPArchive::Release::Architectures="amd64 arm64 all" \
    -o APT::FTPArchive::Release::Components="main" \
    -o APT::FTPArchive::Release::Description="Paquets TérangaOS" \
    release "dists/$SUITE" > "dists/$SUITE/Release"

gpg --batch --yes --default-key "$KEY" --clearsign -o "dists/$SUITE/InRelease" "dists/$SUITE/Release"
gpg --batch --yes --default-key "$KEY" -abs -o "dists/$SUITE/Release.gpg" "dists/$SUITE/Release"
# Adresse fixe du paquet qui active les mises à jour
for f in pool/main/t/terangaos/terangaos-depot_*.deb; do
    [ ! -f "$f" ] || cp "$f" terangaos-depot.deb
done
gpg --armor --export "$KEY" > terangaos-archive-keyring.asc

cat > index.html <<EOF
<!doctype html><html lang="fr"><meta charset="utf-8"><title>Dépôt APT TérangaOS</title>
<h1>Dépôt APT TérangaOS</h1>
<p>Suite <code>$SUITE</code>, composant <code>main</code>. Clé publique :
<a href="terangaos-archive-keyring.asc">terangaos-archive-keyring.asc</a> (empreinte <code>$KEY</code>).</p>
</html>
EOF
echo "Dépôt APT prêt dans $OUT (clé $KEY)"
