#!/bin/bash
# TérangaOS Serveur — transforme un Debian 13 en TérangaOS Serveur, ou le met à
# jour. Debian, vos services, vos comptes et vos fichiers restent en place.
#
#   wget -qO- https://terangaos.com/serveur.sh | sudo bash
#
#   … | bash -s -- --verifier      dit seulement ce qui changerait
#   … | sudo bash -s -- --oui      sans poser de question
#
# Revenir à Debian : sudo apt purge terangaos-serveur
#
# Le script ajoute un seul paquet, terangaos-serveur, téléchargé sur GitHub et
# vérifié (SHA-256). Il n'ouvre et ne ferme aucun port, et ne redémarre rien.
set -euo pipefail

VERSION=1.0
BASE="https://github.com/Moussa-Ndioukh-Faye/TerangaOS/releases/download/serveur-$VERSION"

erreur() { echo "ERREUR : $*" >&2; exit 1; }
version_installee() { dpkg-query -W -f '${db:Status-Status} ${Version}' terangaos-serveur 2>/dev/null | sed -n 's/^installed //p' || true; }
demander() {
    local r
    [ "$OUI" = 0 ] || return 0
    # Lancé par « wget … | sudo bash », la réponse vient du terminal
    { : </dev/tty; } 2>/dev/null || erreur "pas de terminal pour répondre : ajoutez --oui."
    read -r -p "$1 [O/n] " r </dev/tty || r=n
    case "$r" in [nN]*) return 1 ;; esac
}
telecharger() {
    if command -v wget >/dev/null; then
        wget -q --tries=3 --timeout=30 -O "$2" "$1"
    else
        curl -fsSL --retry 3 --max-time 120 -o "$2" "$1"
    fi
}

verifier_systeme() {
    # Lu dans un sous-shell : ses variables (VERSION…) ne remplacent pas les nôtres
    local id numero variante
    id=$(. /etc/os-release && echo "${ID:-}")
    numero=$(. /etc/os-release && echo "${VERSION_ID:-}")
    variante=$(. /etc/os-release && echo "${VARIANT_ID:-}")
    [ "$id/$variante" != terangaos/serveur ] || return 0
    [ "$id" != terangaos ] || erreur "ce système est TérangaOS pour ordinateur. La version serveur s'installe sur un Debian 13 sans bureau TérangaOS."
    [ "$id" = debian ] || erreur "il faut Debian 13. Ce système est : $(. /etc/os-release && echo "${PRETTY_NAME:-inconnu}")."
    [ "$numero" = 13 ] || erreur "il faut Debian 13 (trixie). Ce système est Debian ${numero:-en développement}."
    [ -d /run/systemd/system ] || erreur "systemd est nécessaire."
}

installer() {
    local ancienne paquet="terangaos-serveur_${VERSION}_all.deb"
    ancienne=$(version_installee)
    if [ -n "$ancienne" ] && ! dpkg --compare-versions "$VERSION" gt "$ancienne"; then
        echo "[OK] TérangaOS Serveur $ancienne : c'est la dernière version."
        return 0
    fi
    if [ -n "$ancienne" ]; then
        echo "[À FAIRE] TérangaOS Serveur $ancienne -> $VERSION"
    else
        echo "[À FAIRE] Installer TérangaOS Serveur $VERSION par-dessus Debian"
    fi
    [ "$VERIFIER" = 0 ] || return 0
    if [ -z "$ancienne" ]; then
        echo
        echo "  Ce qui change : le nom du système, l'accueil, des réglages de sécurité,"
        echo "  les correctifs automatiques et la commande teranga-serveur."
        echo "  Ce qui reste : Debian, vos services, vos comptes, vos fichiers, vos ports."
        echo "  Pour revenir à Debian : sudo apt purge terangaos-serveur"
        echo
        demander "Continuer ?" || { echo "Rien n'a été changé."; exit 0; }
    fi
    DOSSIER=$(mktemp -d /var/tmp/terangaos-serveur.XXXXXX)
    trap 'rm -rf "$DOSSIER"' EXIT
    chmod 755 "$DOSSIER"  # apt lit le paquet avec un compte sans droits
    echo "== Téléchargement"
    telecharger "$BASE/$paquet" "$DOSSIER/$paquet" || erreur "téléchargement impossible. Vérifiez Internet, puis relancez."
    telecharger "$BASE/SHA256SUMS" "$DOSSIER/SHA256SUMS" || erreur "téléchargement impossible. Vérifiez Internet, puis relancez."
    (cd "$DOSSIER" && grep -F "  $paquet" SHA256SUMS | sha256sum -c --quiet -) \
        || erreur "fichier abîmé ou modifié : $paquet. Rien n'a été installé."
    echo "== Installation"
    apt_ update -qq || erreur "les dépôts Debian ne répondent pas. Vérifiez Internet, puis relancez."
    apt_ install -y "$DOSSIER/$paquet"
    # Ne pas annoncer une réussite sans l'avoir vérifiée
    [ "$(version_installee)" = "$VERSION" ] || erreur "l'installation n'est pas complète. Relancez la commande."
    echo "[OK] TérangaOS Serveur $VERSION est installé."
    [ -n "$ancienne" ] || PREMIERE=1
}

debian() {
    local nombre
    if [ "$(id -u)" = 0 ]; then
        apt_ update -qq || erreur "les dépôts Debian ne répondent pas. Vérifiez Internet, puis relancez."
    fi
    nombre=$(LC_ALL=C apt-get -s --with-new-pkgs upgrade 2>/dev/null | grep -c '^Inst ' || true)
    if [ "$nombre" = 0 ]; then
        echo "[OK] Debian : à jour."
        return 0
    fi
    echo "[À FAIRE] Debian : $nombre paquets à mettre à jour."
    [ "$VERIFIER" = 0 ] || return 0
    if ! demander "Les installer maintenant ? Des services peuvent redémarrer."; then
        echo "Plus tard : sudo teranga-serveur maj"
        return 0
    fi
    apt_ --with-new-pkgs upgrade -y
    echo "[OK] Debian est à jour."
}

main() {
    OUI=0 VERIFIER=0 PREMIERE=0
    local a
    for a in "$@"; do
        case "$a" in
            --oui) OUI=1 ;;
            --verifier) VERIFIER=1 ;;
            *) erreur "option inconnue : $a (--verifier ou --oui)" ;;
        esac
    done
    [ "$VERIFIER" = 1 ] || [ "$(id -u)" = 0 ] || erreur "lancez : wget -qO- https://terangaos.com/serveur.sh | sudo bash"
    verifier_systeme
    export DEBIAN_FRONTEND=noninteractive
    installer
    debian
    [ "$VERIFIER" = 0 ] || return 0
    [ ! -e /run/reboot-required ] || echo "Un redémarrage est nécessaire : sudo reboot"
    if [ "$PREMIERE" = 1 ]; then
        echo
        echo "Prochaine étape, le pare-feu : sudo teranga-serveur proteger"
        echo "Toutes les commandes : teranga-serveur aide"
    fi
}
# Attendre une mise à jour automatique en cours ; garder les réglages modifiés
apt_() {
    apt-get -o DPkg::Lock::Timeout=300 \
        -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold "$@"
}

main "$@"
