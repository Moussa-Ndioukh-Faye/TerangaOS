#!/bin/bash
# TérangaOS Serveur — construit le paquet terangaos-serveur.
# Usage : serveur/construire-deb.sh [dossier_de_sortie]   (défaut : build/serveur)
# Variable : VERSION (défaut : fichier serveur/VERSION)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
OUT=$(realpath -m "${1:-build/serveur}")
VERSION=${VERSION:-$(tr -d '[:space:]' < serveur/VERSION)}
[[ "$VERSION" =~ ^[0-9]+(\.[0-9]+)+$ ]] || { echo "Version invalide : $VERSION" >&2; exit 1; }
NOM=terangaos-serveur
AUTEUR="Moussa Ndioukh Faye <contact@terangaos.com>"
R=$(mktemp -d)
trap 'rm -rf "$R"' EXIT

cp -a serveur/racine/. "$R/"
sed -i "s/@VERSION@/$VERSION/" "$R/usr/lib/os-release"
gzip -9n "$R/usr/share/man/man1/teranga-serveur.1"
mkdir -p "$R/DEBIAN" "$R/usr/share/doc/$NOM" "$R/usr/share/lintian/overrides"
cp serveur/debian/{preinst,postinst,prerm,postrm} "$R/DEBIAN/"
(cd "$R" && find etc -type f -printf '/%p\n' | sort) > "$R/DEBIAN/conffiles"
cat > "$R/usr/share/doc/$NOM/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: TérangaOS
Source: https://github.com/Moussa-Ndioukh-Faye/TerangaOS

Files: *
Copyright: 2026 Moussa Ndioukh Faye et les contributeurs de TérangaOS
License: GPL-3.0+
 Voir /usr/share/common-licenses/GPL-3.
EOF
printf '%s (%s) trixie; urgency=medium\n\n  * Version %s de TérangaOS Serveur.\n\n -- %s  %s\n' \
    "$NOM" "$VERSION" "$VERSION" "$AUTEUR" "$(date -R -d "@${SOURCE_DATE_EPOCH:-$(date +%s)}")" \
    | gzip -9n > "$R/usr/share/doc/$NOM/changelog.gz"
cat > "$R/DEBIAN/control" <<EOF
Package: $NOM
Version: $VERSION
Architecture: all
Maintainer: $AUTEUR
Section: admin
Priority: optional
Homepage: https://terangaos.com/serveur
Installed-Size: $(du -sk --exclude=DEBIAN "$R" | cut -f1)
Pre-Depends: base-files (>= 13), base-files (<< 14)
Depends: ca-certificates, iproute2, procps, unattended-upgrades, wget, zstd
Conflicts: terangaos-branding, terangaos-desktop
Description: transforme Debian 13 en TérangaOS Serveur
 TérangaOS Serveur garde Debian et ses paquets. Il ajoute son identité, un
 accueil qui montre l'état du serveur, des réglages de sécurité et la commande
 teranga-serveur : pare-feu, services, sites web et sauvegardes.
 .
 Retirer ce paquet rend le système à Debian.
EOF
find "$R" -type d -exec chmod 0755 {} +
mkdir -p "$OUT"
dpkg-deb --root-owner-group -Zxz --build "$R" "$OUT/${NOM}_${VERSION}_all.deb" >/dev/null
(cd "$OUT" && sha256sum "${NOM}_${VERSION}_all.deb" > SHA256SUMS)
echo "[OK] $OUT/${NOM}_${VERSION}_all.deb"
