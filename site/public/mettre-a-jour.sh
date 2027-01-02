#!/bin/bash
# TérangaOS — met à jour un système installé (1.2 ou plus récent), sans
# réinstaller. Vos fichiers, vos comptes et vos réglages sont gardés.
#
#   wget -qO- https://terangaos.com/mettre-a-jour.sh | sudo bash
#
# Rien n'est gardé sur l'ordinateur : c'est toujours le dernier script qui sert.
#   … | bash -s -- --verifier         dit seulement ce qui est à jour
#   … | sudo bash -s -- --tout        met à jour sans poser de question
#
# 1. TérangaOS : paquets téléchargés sur GitHub, sommes SHA-256 vérifiées.
# 2. Debian et les logiciels : par apt, après votre accord.
set -euo pipefail

VERSION=1.6.1
SITE="https://terangaos.com"
BASE="https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases/download/v$VERSION"

erreur() { echo "ERREUR : $*" >&2; exit 1; }
installe() { [ "$(dpkg-query -W -f '${db:Status-Status}' "$1" 2>/dev/null)" = installed ]; }

version_de() { dpkg-query -W -f '${Version}' "$1"; }
plus_recent() { dpkg --compare-versions "$1" gt "$2"; }

# Un script gardé d'une version précédente dirait à tort « déjà à jour » : il
# demande donc au site le numéro publié, et laisse la place au script récent.
script_recent() {
    local publiee nouveau
    [ -z "${TERANGAOS_SCRIPT_RECENT:-}" ] || return 0
    publiee=$(wget -q --tries=2 --timeout=15 -O - "$SITE/version.txt" 2>/dev/null | head -c 20 || true)
    if [[ ! "$publiee" =~ ^[0-9]+(\.[0-9]+)+$ ]]; then
        echo "Attention : le site ne répond pas. Vérification faite avec la $VERSION connue de ce script."
        return 0
    fi
    plus_recent "$publiee" "$VERSION" || return 0
    echo "== Ce script date de la $VERSION, la $publiee est sortie : téléchargement du nouveau"
    nouveau=$(mktemp /var/tmp/terangaos-script.XXXXXX)
    if ! wget -q --tries=3 -O "$nouveau" "$SITE/mettre-a-jour.sh" || ! bash -n "$nouveau"; then
        rm -f "$nouveau"
        erreur "téléchargement impossible. Vérifiez Internet, puis relancez."
    fi
    TERANGAOS_SCRIPT_RECENT=1 bash "$nouveau" "$@" && code=0 || code=$?
    rm -f "$nouveau"
    exit "$code"
}

# Paquets TérangaOS installés dont la version est plus ancienne que la publiée
paquets_anciens() {
    local p
    for p in branding desktop core cyber ia full; do
        if installe "terangaos-$p" && plus_recent "$VERSION" "$(version_de "terangaos-$p")"; then
            echo "$p"
        fi
    done
}

mettre_a_jour_terangaos() {
    local p anciens paquets=()
    anciens=$(paquets_anciens)
    if [ -z "$anciens" ]; then
        echo "[OK] TérangaOS $(version_de terangaos-core) : c'est la dernière version."
        return 0
    fi
    if plus_recent "$VERSION" "$(version_de terangaos-core)"; then
        echo "[À FAIRE] TérangaOS $(version_de terangaos-core) -> $VERSION"
    else
        echo "[À FAIRE] TérangaOS $VERSION : mise à jour incomplète, à réparer (${anciens//$'\n'/, })"
    fi
    [ "$MODE" != verifier ] || return 0
    for p in branding desktop core cyber ia full; do
        ! installe "terangaos-$p" || paquets+=("terangaos-${p}_${VERSION}_all.deb")
    done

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
    apt-get "${APT[@]}" update -qq || erreur "les dépôts Debian ne répondent pas. Vérifiez Internet, puis relancez."
    if ! apt-get "${APT[@]}" -s install "${paquets[@]/#/./}" >/dev/null 2>&1; then
        # Mise à jour coupée au milieu : apt refuse tout tant que nos paquets ne
        # sont pas de la même version. dpkg les pose, apt complète ensuite.
        echo "== Réparation des paquets"
        dpkg --force-confdef --force-confold -i "${paquets[@]/#/./}" || true
        apt-get "${APT[@]}" --fix-broken install -y
    fi
    apt-get "${APT[@]}" install -y -o APT::Install-Recommends=true "${paquets[@]/#/./}"

    # Pare-feu : SSH reste ouvert seulement si vous utilisez déjà un serveur SSH
    if command -v firewall-cmd >/dev/null && ! systemctl is-active --quiet ssh; then
        firewall-cmd --permanent --zone=public --remove-service=ssh >/dev/null 2>&1 || true
    fi
    # Wireshark (cyber) : la personne qui met à jour peut capturer le trafic
    if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] && getent group wireshark >/dev/null; then
        adduser --quiet "$SUDO_USER" wireshark || true
    fi
    cd /
    # Ne pas annoncer une réussite sans l'avoir vérifiée
    [ -z "$(paquets_anciens)" ] || erreur "la mise à jour n'est pas complète. Relancez le script."
    echo "[OK] TérangaOS $VERSION est installé."
    REDEMARRER=oui
}

mettre_a_jour_debian() {
    local liste nombre taille reponse=o verifie=oui
    # Error-Mode=any : sinon apt annonce une réussite même sans Internet
    if [ "$(id -u)" = 0 ] && ! apt-get "${APT[@]}" -o APT::Update::Error-Mode=any update -qq 2>/dev/null; then
        verifie=non
    fi
    if ! compgen -G '/var/lib/apt/lists/*_Packages*' >/dev/null; then
        echo "[?] Debian et les logiciels : liste absente. Relancez avec sudo pour vérifier."
        return 0
    fi
    if ! liste=$(LC_ALL=C apt-get -s --with-new-pkgs upgrade 2>/dev/null); then
        [ "$MODE" != verifier ] || { echo "[À FAIRE] Debian et les logiciels : des paquets sont à réparer."; return 0; }
        echo "== Réparation des paquets"
        apt-get "${APT[@]}" --fix-broken install -y
        liste=$(LC_ALL=C apt-get -s --with-new-pkgs upgrade)
    fi
    nombre=$(grep -c '^Inst ' <<<"$liste" || true)
    if [ "$nombre" = 0 ] && [ "$verifie" = non ]; then
        echo "[?] Debian et les logiciels : un dépôt ne répond pas, vérification impossible. Vérifiez Internet, puis relancez."
        return 0
    fi
    if [ "$nombre" = 0 ]; then
        echo "[OK] Debian et les logiciels : à jour."
        return 0
    fi
    taille=$(LC_ALL=C apt-get --print-uris -qq -y --with-new-pkgs upgrade 2>/dev/null \
        | awk '/^\x27/ {s += $3} END {printf "%d", s / 1000000 + 1}')
    echo "[À FAIRE] Debian et les logiciels : $nombre paquets à mettre à jour (environ $taille Mo)."
    [ "$MODE" != verifier ] || return 0
    if [ "$MODE" != tout ]; then
        # Lancé par « wget … | sudo bash », la réponse vient du terminal
        if { : </dev/tty; } 2>/dev/null; then
            read -r -p "Les installer maintenant ? [O/n] " reponse </dev/tty
        else
            reponse=n
        fi
    fi
    case "$reponse" in
        [nN]*) echo "Plus tard : relancez ce script, ou ouvrez Logiciels > Mises à jour."; return 0 ;;
    esac
    apt-get "${APT[@]}" --with-new-pkgs upgrade -y
    echo "[OK] Debian et les logiciels sont à jour."
    REDEMARRER=oui
}

main() {
    MODE=normal REDEMARRER=non
    case "${1:-}" in
        --verifier) MODE=verifier ;;
        --tout)     MODE=tout ;;
        "")         ;;
        *)          erreur "option inconnue : $1 (--verifier ou --tout)" ;;
    esac
    [ "$MODE" = verifier ] || [ "$(id -u)" = 0 ] || erreur "lancez : wget -qO- $SITE/mettre-a-jour.sh | sudo bash"
    grep -q '^ID=terangaos$' /etc/os-release || erreur "ce système n'est pas TérangaOS."
    [ ! -d /run/live/medium ] || erreur "session d'essai : lancez ce script sur le système installé."
    script_recent "$@"
    ! installe terangaos-serveur || erreur "ceci est un TérangaOS Serveur. Lancez : sudo teranga-serveur maj"
    installe terangaos-core || erreur "version trop ancienne : sauvegardez vos fichiers et installez la $VERSION avec une clé USB."

    export DEBIAN_FRONTEND=noninteractive
    # Attendre une mise à jour automatique en cours ; garder vos réglages modifiés
    APT=(-o DPkg::Lock::Timeout=300 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold)
    if [ "$MODE" != verifier ] && [ -n "$(dpkg --audit)" ]; then
        echo "== Réparation d'une installation interrompue"
        dpkg --configure -a --force-confdef --force-confold
    fi

    mettre_a_jour_terangaos
    mettre_a_jour_debian
    if [ "$MODE" = verifier ]; then
        return 0
    fi
    echo
    if [ "$REDEMARRER" = oui ]; then
        echo "Terminé. Redémarrez l'ordinateur."
    else
        echo "Terminé."
    fi
}

main "$@"
