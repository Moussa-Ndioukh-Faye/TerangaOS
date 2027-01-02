#!/bin/bash
# TérangaOS — construit les paquets Debian du projet (EF-16)
#
#   terangaos-branding  logo, fonds d'écran, icônes, thème GNOME Shell et GRUB
#   terangaos-depot     adresse et clé du dépôt de mises à jour (si la clé existe)
#   terangaos-desktop   applications teranga-*, extension, réglages, traductions
#   terangaos-core      méta-paquet : bureau TérangaOS complet
#   terangaos-cyber     méta-paquet : core + outils de cybersécurité
#   terangaos-ia        méta-paquet : core + intelligence artificielle
#   terangaos-full      méta-paquet : cyber + ia
#
# Usage : packaging/build-debs.sh [dossier_de_sortie]   (défaut : build/debs)
# Variables : VERSION (défaut : fichier VERSION), DEB_SUFFIXE (ex. « +2 »)
#
# Les mêmes fichiers servent à l'ISO (build.sh installe ces paquets dans
# l'image) et au dépôt APT (mises à jour des systèmes installés).
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
SRC=config/includes.chroot
LISTE_CHEMINS=0
[ "${1:-}" = "--liste-chemins" ] && LISTE_CHEMINS=1 && shift
OUT=$(realpath -m "${1:-build/debs}")
VERSION=${VERSION:-$(tr -d '[:space:]' < VERSION)}
# Paquets natifs (pas de révision Debian) ; DEB_SUFFIXE permet « 1.1+2 » pour un correctif
DEB_VERSION="$VERSION${DEB_SUFFIXE:-}"
APT_URL=${APT_URL:-https://terangaos.com/apt}
CLE_APT=${CLE_APT:-packaging/terangaos-archive-keyring.asc}
MAINTAINER="Moussa Ndioukh Faye <fayemoussandioukh@gmail.com>"
HOMEPAGE="https://github.com/Moussa-Ndioukh-Faye/TerangaOS"
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT

# Chemins (relatifs à includes.chroot) de chaque paquet. Ce qui n'y figure pas
# reste propre à l'ISO live (session d'essai, nom d'hôte, motd…).
BRANDING_PATHS=(
    usr/share/backgrounds/terangaos
    usr/share/gnome-background-properties
    usr/share/fonts/truetype/terangaos
    usr/share/grub/themes/terangaos
    usr/share/icons/hicolor
    usr/share/icons/TerangaOS
    usr/share/pixmaps
    usr/share/terangaos
    usr/share/themes/TerangaOS
    usr/share/themes/TerangaOS-Clair
    etc/default/grub.d/50-terangaos.cfg
)
DESKTOP_PATHS=(
    usr/local/bin
    usr/share/applications
    usr/share/gnome-shell/extensions/terangaos-shell@terangaos.org
    usr/share/gnome-shell/extensions/terangaos-connexion@terangaos.org
    usr/share/locale/en/LC_MESSAGES/terangaos.mo
    usr/share/locale/wo/LC_MESSAGES/terangaos.mo
    etc/apt/apt.conf.d/52terangaos-unattended-upgrades
    etc/dconf/db/local.d
    etc/dconf/profile
    etc/sysctl.d
    etc/modprobe.d/terangaos.conf
    etc/terangaos/docs
    usr/lib/libreoffice/share/registry/terangaos.xcd
    etc/xdg/autostart
    etc/xdg/fastfetch
    usr/lib/systemd/user/teranga-ranger.service
    usr/lib/systemd/user/teranga-ranger.timer
    usr/lib/systemd/user/timers.target.wants/teranga-ranger.timer
    usr/lib/systemd/user/teranga-theme.service
    usr/lib/systemd/user/teranga-theme.timer
    usr/lib/systemd/user/timers.target.wants/teranga-theme.timer
    etc/xdg/mimeapps.list
    etc/wireplumber/wireplumber.conf.d/50-terangaos.conf
)

log() { echo "[debs] $*"; }

# Affiche, un par ligne, les chemins empaquetés (utilisé par build.sh)
if [ "$LISTE_CHEMINS" = 1 ]; then
    printf '%s\n' "${BRANDING_PATHS[@]}" "${DESKTOP_PATHS[@]}"
    exit 0
fi


copier() {  # copier <racine_paquet> <chemins…>
    local root=$1 p dest
    shift
    for p in "$@"; do
        [ -e "$SRC/$p" ] || { echo "Chemin absent : $SRC/$p" >&2; exit 1; }
        # /usr/local est réservé à l'administrateur : les commandes vont dans /usr/bin
        dest=${p/#usr\/local\/bin/usr\/bin}
        mkdir -p "$root/$(dirname "$dest")"
        cp -a "$SRC/$p" "$root/$dest"
    done
}

controle() {  # controle <racine> <nom> <arch> <description courte> <champs supplémentaires…>
    local root=$1 name=$2 arch=$3 desc=$4
    shift 4
    mkdir -p "$root/DEBIAN"
    {
        echo "Package: $name"
        echo "Version: $DEB_VERSION"
        echo "Architecture: $arch"
        echo "Maintainer: $MAINTAINER"
        echo "Section: misc"
        echo "Priority: optional"
        echo "Homepage: $HOMEPAGE"
        if [ -d "$root/usr" ] || [ -d "$root/etc" ]; then
            echo "Installed-Size: $(du -sk --exclude=DEBIAN "$root" | cut -f1)"
        fi
        printf '%s\n' "$@"
        echo "Description: $desc"
        echo " TérangaOS est une distribution Linux sénégalaise basée sur Debian."
        echo " Ce paquet fait partie du projet TérangaOS (licence GPL-3.0)."
    } > "$root/DEBIAN/control"
    # Tout ce qui est dans /etc est un fichier de configuration
    if [ -d "$root/etc" ]; then
        (cd "$root" && find etc -type f -printf '/%p\n' | sort) > "$root/DEBIAN/conffiles"
    fi
    mkdir -p "$root/usr/share/doc/$name"
    cat > "$root/usr/share/doc/$name/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: TérangaOS
Source: $HOMEPAGE

Files: *
Copyright: 2026 Moussa Ndioukh Faye et les contributeurs de TérangaOS
License: GPL-3.0+
 Voir /usr/share/common-licenses/GPL-3.
EOF
}

construire() {  # construire <racine> <nom>
    local root=$1 name=$2
    printf '%s (%s) %s; urgency=medium\n\n  * Version %s de TérangaOS.\n\n -- %s  %s\n' \
        "$name" "$DEB_VERSION" "${SUITE:-trixie}" "$DEB_VERSION" "$MAINTAINER" "$(date -R -d "@${SOURCE_DATE_EPOCH:-$(date +%s)}")" \
        | gzip -9n > "$root/usr/share/doc/$name/changelog.gz"
    find "$root" -type d -exec chmod 0755 {} +
    dpkg-deb --root-owner-group -Zxz --build "$root" "$OUT/${name}_${DEB_VERSION}_all.deb" >/dev/null
    log "OK ${name}_${DEB_VERSION}_all.deb"
}

# Liste « a, b, c » des paquets d'une ou plusieurs listes live-build
depuis_listes() {
    local f
    for f in "$@"; do
        grep -v '^\s*#' "config/package-lists/$f.list.chroot" | tr -s ' \t' '\n'
    done | sed '/^$/d' | sort -u | paste -sd, | sed 's/,/, /g'
}

mkdir -p "$OUT"
rm -f "$OUT"/terangaos-*.deb

# --- terangaos-branding --------------------------------------------------
R="$STAGE/branding"
copier "$R" "${BRANDING_PATHS[@]}"
echo "$VERSION" > "$R/usr/share/terangaos/version"
controle "$R" terangaos-branding all "identité visuelle de TérangaOS" \
    "Recommends: fonts-ubuntu, yaru-theme-gtk, yaru-theme-icon"
cat > "$R/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    # Mise à jour d'un système installé : affiche le nouveau numéro de version
    version=$(cat /usr/share/terangaos/version)
    if [ -n "$2" ] && grep -q '^ID=terangaos$' /usr/lib/os-release; then
        sed -i -e "s/^PRETTY_NAME=.*/PRETTY_NAME=\"TérangaOS $version (Djolof)\"/" \
               -e "s/^VERSION_ID=.*/VERSION_ID=\"$version\"/" \
               -e "s/^VERSION=.*/VERSION=\"$version (Djolof)\"/" /usr/lib/os-release
        for f in /etc/issue /etc/issue.net /etc/motd; do
            [ ! -f "$f" ] || sed -i "s/TérangaOS [0-9][0-9.]*/TérangaOS $version/" "$f"
        done
        if [ -f /etc/terangaos/version ]; then
            echo "$version" > /etc/terangaos/version
        fi
    fi
    if command -v gtk-update-icon-cache >/dev/null 2>&1; then
        gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
        gtk-update-icon-cache -q -t -f /usr/share/icons/TerangaOS || true
    fi
    # Applique le thème GRUB sur un système installé (pas dans une image en construction)
    if [ -f /boot/grub/grub.cfg ] && command -v update-grub >/dev/null 2>&1; then
        update-grub >/dev/null 2>&1 || true
    fi
fi
exit 0
EOF
chmod 0755 "$R/DEBIAN/postinst"
construire "$R" terangaos-branding

# --- terangaos-depot -------------------------------------------------------
# Sans clé publique, pas de dépôt signé : le paquet n'est pas construit.
DEPOT=""
if [ -s "$CLE_APT" ]; then
    R="$STAGE/depot"
    mkdir -p "$R/usr/share/keyrings" "$R/etc/apt/sources.list.d"
    cp "$CLE_APT" "$R/usr/share/keyrings/terangaos-archive-keyring.asc"
    printf 'Types: deb\nURIs: %s\nSuites: %s\nComponents: main\nSigned-By: /usr/share/keyrings/terangaos-archive-keyring.asc\n' \
        "$APT_URL" "${SUITE:-trixie}" > "$R/etc/apt/sources.list.d/terangaos.sources"
    chmod 0644 "$R/usr/share/keyrings/"* "$R/etc/apt/sources.list.d/"*
    controle "$R" terangaos-depot all "dépôt de mises à jour de TérangaOS" "Depends: ca-certificates"
    # Sa raison d'être : ajouter le dépôt signé de TérangaOS
    mkdir -p "$R/usr/share/lintian/overrides"
    echo "terangaos-depot: package-installs-apt-sources *" > "$R/usr/share/lintian/overrides/terangaos-depot"
    construire "$R" terangaos-depot
    DEPOT=", terangaos-depot"
fi

# --- terangaos-desktop ---------------------------------------------------
R="$STAGE/desktop"
copier "$R" "${DESKTOP_PATHS[@]}"
mkdir -p "$R/usr/share/man/man1"
for m in packaging/man/*.1; do
    gzip -9n -c "$m" > "$R/usr/share/man/man1/$(basename "$m").gz"
done
controle "$R" terangaos-desktop all "applications et réglages du bureau TérangaOS" \
    "Depends: terangaos-branding (= $DEB_VERSION), python3, python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1, zenity, gettext-base, dconf-cli, network-manager, libnotify-bin" \
    "Recommends: gnome-shell, unattended-upgrades, apt-listchanges, fastfetch, xdg-utils" \
    "Suggests: docker.io"
cat > "$R/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    # Les systèmes installés depuis l'ISO 1.0 avaient des copies dans
    # /usr/local/bin, prioritaires dans le PATH : on les retire.
    for f in /usr/bin/teranga-*; do
        old="/usr/local/bin/$(basename "$f")"
        if [ -f "$old" ] && [ ! -L "$old" ]; then
            rm -f "$old"
        fi
    done
    # Raccourci msfconsole des variantes cyber/full : suit le déplacement
    if [ -L /usr/local/bin/msfconsole ]; then
        ln -sfn /usr/bin/teranga-msf /usr/local/bin/msfconsole
    fi
    # Jusqu'à la 1.4, la langue installée s'appelait « fr_SN », nom que Python refuse
    if [ -n "$2" ] && command -v locale-gen >/dev/null 2>&1; then
        sh /usr/share/terangaos/langue.sh || true
    fi
    # Fonds d'écran de Debian : plus proposés dans Paramètres (depuis la 1.4)
    if [ -n "$2" ] && [ -f /etc/dpkg/dpkg.cfg.d/terangaos-allegement ]; then
        rm -f /usr/share/gnome-background-properties/debian-*.xml
    fi
    # Téranga One : nos lanceurs de LibreOffice passent avant ceux de Debian
    mkdir -p /usr/local/share/applications
    for f in /usr/share/terangaos/applications/*.desktop; do
        lien="/usr/local/share/applications/$(basename "$f")"
        [ -e "$lien" ] || ln -sfn "$f" "$lien"
    done
    if command -v update-desktop-database >/dev/null 2>&1; then
        update-desktop-database -q /usr/share/applications /usr/local/share/applications || true
    fi
    if command -v dconf >/dev/null 2>&1; then
        dconf update || true
    fi
fi
exit 0
EOF
cat > "$R/DEBIAN/prerm" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
    for lien in /usr/local/share/applications/libreoffice-*.desktop; do
        case "$(readlink "$lien" || true)" in
            /usr/share/terangaos/applications/*) rm -f "$lien" ;;
        esac
    done
fi
exit 0
EOF
chmod 0755 "$R/DEBIAN/postinst" "$R/DEBIAN/prerm"
construire "$R" terangaos-desktop

# --- Méta-paquets --------------------------------------------------------
# Les outils sont en « Recommends » : un paquet absent d'un miroir ne bloque
# pas l'installation (même logique que le filtrage de build.sh).
meta_override() {  # un méta-paquet est vide par définition
    mkdir -p "$1/usr/share/lintian/overrides"
    echo "$2: empty-binary-package" > "$1/usr/share/lintian/overrides/$2"
}

R="$STAGE/core"
controle "$R" terangaos-core all "méta-paquet : bureau TérangaOS" \
    "Depends: terangaos-desktop (= $DEB_VERSION), terangaos-branding (= $DEB_VERSION)$DEPOT" \
    "Recommends: $(depuis_listes base desktop dev)"
meta_override "$R" terangaos-core
construire "$R" terangaos-core

R="$STAGE/cyber"
controle "$R" terangaos-cyber all "méta-paquet : TérangaOS et outils de cybersécurité" \
    "Depends: terangaos-core (= $DEB_VERSION)" \
    "Recommends: docker.io, $(depuis_listes cybersec)"
meta_override "$R" terangaos-cyber
construire "$R" terangaos-cyber

R="$STAGE/ia"
controle "$R" terangaos-ia all "méta-paquet : TérangaOS et intelligence artificielle" \
    "Depends: terangaos-core (= $DEB_VERSION)" \
    "Recommends: $(depuis_listes ai)"
meta_override "$R" terangaos-ia
construire "$R" terangaos-ia

R="$STAGE/full"
controle "$R" terangaos-full all "méta-paquet : TérangaOS complet (cybersécurité et IA)" \
    "Depends: terangaos-cyber (= $DEB_VERSION), terangaos-ia (= $DEB_VERSION)"
meta_override "$R" terangaos-full
construire "$R" terangaos-full

log "Paquets dans $OUT"
