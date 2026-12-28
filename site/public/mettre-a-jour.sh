#!/bin/bash
# TérangaOS — passe un système installé (1.2 ou plus récent) à la version publiée,
# sans réinstaller. Vos fichiers, vos comptes et vos réglages sont gardés.
#
#   wget https://terangaos.vercel.app/mettre-a-jour.sh
#   sudo bash mettre-a-jour.sh
#
# Le script télécharge les paquets TérangaOS sur GitHub, vérifie leurs sommes
# SHA-256, puis laisse apt les installer.
set -euo pipefail

VERSION=1.3
BASE="https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases/download/v$VERSION"

erreur() { echo "ERREUR : $*" >&2; exit 1; }
installe() { [ "$(dpkg-query -W -f '${db:Status-Status}' "$1" 2>/dev/null)" = installed ]; }

main() {
    [ "$(id -u)" = 0 ] || erreur "lancez : sudo bash mettre-a-jour.sh"
    grep -q '^ID=terangaos$' /etc/os-release || erreur "ce système n'est pas TérangaOS."
    [ ! -d /run/live/medium ] || erreur "session d'essai : lancez ce script sur le système installé."
    installe terangaos-core || erreur "version trop ancienne : sauvegardez vos fichiers et installez la $VERSION avec une clé USB."

    local actuelle p paquets=()
    actuelle=$(dpkg-query -W -f '${Version}' terangaos-core)
    if dpkg --compare-versions "$actuelle" ge "$VERSION"; then
        echo "TérangaOS $actuelle est déjà à jour."
        exit 0
    fi
    for p in branding desktop core cyber full; do
        ! installe "terangaos-$p" || paquets+=("terangaos-${p}_${VERSION}_all.deb")
    done
    echo "== TérangaOS $actuelle -> $VERSION"

    DOSSIER=$(mktemp -d /var/tmp/terangaos-maj.XXXXXX)
    trap 'rm -rf "$DOSSIER"' EXIT
    chmod 755 "$DOSSIER"  # apt lit les paquets avec un compte sans droits
    cd "$DOSSIER"
    echo "== Téléchargement"
    for p in SHA256SUMS "${paquets[@]}"; do
        wget -q --tries=3 "$BASE/$p" || erreur "téléchargement impossible ($p). Vérifiez Internet, puis relancez."
    done
    for p in "${paquets[@]}"; do
        grep -F "  $p" SHA256SUMS | sha256sum -c --quiet - || erreur "fichier abîmé ou modifié : $p. Rien n'a été installé."
    done
    chmod 644 ./*.deb

    # Depuis la 1.3, les dépôts contrib et non-free restent activés
    if [ -f /etc/apt/sources.list ]; then
        sed -i '/^deb/s/ main non-free-firmware$/ main contrib non-free non-free-firmware/' /etc/apt/sources.list
    fi

    echo "== Installation (quelques minutes)"
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    # Les fichiers de réglages que vous avez modifiés sont gardés
    apt-get install -y -o APT::Install-Recommends=true \
        -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \
        "${paquets[@]/#/./}"

    # Pare-feu : SSH reste ouvert seulement si vous utilisez déjà un serveur SSH
    if command -v firewall-cmd >/dev/null && ! systemctl is-active --quiet ssh; then
        firewall-cmd --permanent --zone=public --remove-service=ssh >/dev/null 2>&1 || true
    fi
    # Wireshark (cyber) : la personne qui met à jour peut capturer le trafic
    if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] && getent group wireshark >/dev/null; then
        adduser --quiet "$SUDO_USER" wireshark || true
    fi

    echo
    echo "TérangaOS $VERSION est installé. Redémarrez l'ordinateur pour terminer."
}

main "$@"
