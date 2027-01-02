#!/bin/bash
# =============================================================================
# TérangaOS — construction de l'ISO live avec live-build
#
# Usage : sudo ./build.sh [commande] [--variant core|cyber|ia|full]
#
# À lancer sur Debian 13 (trixie). Sur Ubuntu ou ailleurs, utilisez
# ./build-docker.sh, qui lance ce script dans un conteneur Debian.
# =============================================================================
set -euo pipefail

TERANGA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$TERANGA_DIR"

# --- Paramètres (modifiables par variables d'environnement) ------------------
VARIANT="${VARIANT:-full}"
# Puce visée : amd64 (PC) ou arm64 (Mac Apple en machine virtuelle, PC ARM)
ARCH="${ARCH:-$(dpkg --print-architecture 2>/dev/null || echo amd64)}"
SUITE="${SUITE:-trixie}"
MIRROR="${MIRROR:-http://deb.debian.org/debian/}"
SECURITY_MIRROR="${SECURITY_MIRROR:-http://security.debian.org/debian-security/}"
# Miroirs inscrits dans le système livré (toujours les miroirs officiels)
MIRROR_BINARY="${MIRROR_BINARY:-http://deb.debian.org/debian/}"
SECURITY_MIRROR_BINARY="${SECURITY_MIRROR_BINARY:-http://security.debian.org/debian-security/}"
# Build reproductible (ENF-07) : figer l'archive Debian à une date, au format
# AAAAMMJJTHHMMSSZ, par exemple SNAPSHOT_DATE=20261224T000000Z.
SNAPSHOT_DATE="${SNAPSHOT_DATE:-}"
if [ -n "$SNAPSHOT_DATE" ]; then
    [[ "$SNAPSHOT_DATE" =~ ^[0-9]{8}T[0-9]{6}Z$ ]] || { echo "SNAPSHOT_DATE invalide : $SNAPSHOT_DATE (attendu AAAAMMJJTHHMMSSZ)" >&2; exit 1; }
    MIRROR="http://snapshot.debian.org/archive/debian/$SNAPSHOT_DATE/"
    SECURITY_MIRROR="http://snapshot.debian.org/archive/debian-security/$SNAPSHOT_DATE/"
fi
# Compression du rootfs squashfs (ticket #102, ADR 0011). xz garde chaque ISO
# sous la limite GitHub de 2 Gio et économise ~230 Mio par téléchargement.
# SQUASHFS_COMPRESSION=zstd : construction deux fois plus rapide et session
# d'essai plus vive (sans effet une fois le système installé).
SQUASHFS_COMPRESSION="${SQUASHFS_COMPRESSION:-xz}"
SQUASHFS_COMPRESSION_LEVEL="${SQUASHFS_COMPRESSION_LEVEL:-}"
# Instrumentation de mesure (tests/benchmark-squashfs.sh) : jamais activée
# dans les ISO publiques.
TERANGA_BENCH="${TERANGA_BENCH:-0}"
# Version unique du projet : fichier VERSION à la racine du dépôt
VERSION="$(tr -d '[:space:]' < "$TERANGA_DIR/VERSION")"
CODENAME="Djolof"

# Paquets sans lesquels l'ISO n'a pas de sens : le build s'arrête s'ils
# n'existent pas dans la version de Debian ciblée.
REQUIRED_PACKAGES="live-boot live-config gnome-core gdm3 calamares"

BUILD_ROOT="$TERANGA_DIR/build"
LOG_FILE=""
WORK_DIR=""

# =============================================================================
# Utilitaires
# =============================================================================
log()  { echo "[$(date '+%H:%M:%S')] $*" | tee -a "${LOG_FILE:-/dev/null}"; }
warn() { log "ATTENTION : $*"; }
die()  { log "ERREUR : $*"; exit 1; }

set_paths() {
    WORK_DIR="$BUILD_ROOT/$VARIANT"
    LOG_FILE="$BUILD_ROOT/build-$VARIANT.log"
    mkdir -p "$BUILD_ROOT"
}

banner() {
    cat <<'EOF'

  ████████╗███████╗██████╗  █████╗ ███╗   ██╗ ██████╗  █████╗
  ╚══██╔══╝██╔════╝██╔══██╗██╔══██╗████╗  ██║██╔════╝ ██╔══██╗
     ██║   █████╗  ██████╔╝███████║██╔██╗ ██║██║  ███╗███████║
     ██║   ██╔══╝  ██╔══██╗██╔══██║██║╚██╗██║██║   ██║██╔══██║
     ██║   ███████╗██║  ██║██║  ██║██║ ╚████║╚██████╔╝██║  ██║
     ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═╝
        Build System v1.0 · Codename Djolof · ESP/UCAD Dakar

EOF
}

# =============================================================================
# Vérifications
# =============================================================================
check_root() {
    [ "$(id -u)" -eq 0 ] || die "lancez le build avec sudo (live-build a besoin des droits root)."
}

check_arch() {
    case "$ARCH" in
        amd64|arm64) ;;
        *) die "puce non prise en charge : '$ARCH' (choix : amd64, arm64)" ;;
    esac
    [ "$ARCH" = "$(dpkg --print-architecture)" ] \
        || die "pour une ISO $ARCH, construisez sur une machine $ARCH (ici : $(dpkg --print-architecture))."
}

check_variant() {
    case "$VARIANT" in
        core|cyber|ia|full) ;;
        *) die "variante inconnue : '$VARIANT' (choix : core, cyber, ia, full)" ;;
    esac
}

check_squashfs_compression() {
    case "$SQUASHFS_COMPRESSION" in
        gzip|lzma|lzo|lz4|xz|zstd) ;;
        *) die "compression squashfs inconnue : '$SQUASHFS_COMPRESSION' (choix : gzip, lzma, lzo, lz4, xz, zstd)" ;;
    esac
    if [ -n "$SQUASHFS_COMPRESSION_LEVEL" ]; then
        [[ "$SQUASHFS_COMPRESSION_LEVEL" =~ ^[0-9]+$ ]] \
            || die "SQUASHFS_COMPRESSION_LEVEL invalide : '$SQUASHFS_COMPRESSION_LEVEL' (entier attendu)"
    fi
    case "$TERANGA_BENCH" in
        0|1) ;;
        *) die "TERANGA_BENCH invalide : '$TERANGA_BENCH' (0 ou 1 attendu)" ;;
    esac
}

check_host() {
    log "Vérification de la machine hôte..."
    check_arch

    # live-build d'Ubuntu (3.0~a57) ne sait pas construire une Debian récente
    local host_id="" host_codename=""
    if [ -r /etc/os-release ]; then
        host_id=$(. /etc/os-release && echo "${ID:-}")
        host_codename=$(. /etc/os-release && echo "${VERSION_CODENAME:-}")
    fi
    if [ "$host_id" != "debian" ]; then
        die "hôte '$host_id' : construisez avec ./build-docker.sh (conteneur Debian $SUITE)."
    fi
    if [ "$host_codename" != "$SUITE" ]; then
        warn "hôte Debian '$host_codename' et cible '$SUITE' : la vérification des paquets est désactivée."
    fi

    # Les systèmes de fichiers Windows/réseau cassent debootstrap (« tar failed »)
    local fstype
    fstype=$(stat -f -c %T "$TERANGA_DIR")
    case "$fstype" in
        ntfs*|fuseblk|msdos|vfat|exfat|9p|v9fs|drvfs|smb*|cifs|vboxsf|nfs*)
            die "le projet est sur un système de fichiers '$fstype'. Clonez-le dans votre dossier Linux (ext4), par exemple ~/TerangaOS." ;;
    esac

    local missing=()
    for cmd in lb debootstrap xorriso mksquashfs dpkg-deb; do
        command -v "$cmd" >/dev/null 2>&1 || missing+=("$cmd")
    done
    if [ ${#missing[@]} -ne 0 ]; then
        die "outils manquants : ${missing[*]}
  Installez-les : sudo apt install live-build debootstrap xorriso squashfs-tools isolinux syslinux-common grub-efi-amd64-bin grub-pc-bin mtools dosfstools"
    fi
    if [ "$SQUASHFS_COMPRESSION" = zstd ] \
       && ! { mksquashfs -help 2>&1; mksquashfs -help-all 2>&1 || true; } | grep -cw zstd >/dev/null; then
        die "mksquashfs ne prend pas en charge zstd : installez squashfs-tools >= 4.4 (Debian 13 : apt install squashfs-tools)"
    fi

    local free_gb
    free_gb=$(df -P -BG "$TERANGA_DIR" | awk 'NR==2 {gsub("G","",$4); print $4}')
    if [ "${free_gb:-0}" -lt 25 ]; then
        warn "seulement ${free_gb} Go libres. Prévoir 20 Go (core) à 40 Go (full)."
    fi
    log "OK : hôte compatible"
}

# =============================================================================
# Préparation de la configuration live-build
# =============================================================================
package_lists_for_variant() {
    echo base desktop live installer dev
    case "$VARIANT" in
        core)  echo bureautique ;;  # les autres éditions l'installent depuis Téranga One
        cyber) echo cybersec ;;
        ia)    echo ai ;;
        full)  echo cybersec ai ;;
    esac
}

hook_dirs_for_variant() {
    echo common
    case "$VARIANT" in
        cyber) echo cyber ;;
        ia)    echo ia ;;
        full)  echo cyber ia ;;
    esac
}

# Indique si un paquet est installable dans la suite ciblée (via l'APT de
# l'hôte, qui doit être sur la même version de Debian).
package_available() {
    local policy
    policy=$(LC_ALL=C apt-cache policy "$1" 2>/dev/null) || return 1
    [[ "$policy" =~ Candidate:\ [^\(] ]]
}

can_check_packages() {
    [ "$(. /etc/os-release && echo "${VERSION_CODENAME:-}")" = "$SUITE" ] \
        && [ "${SKIP_PACKAGE_CHECK:-0}" != 1 ]
}

# Les listes sont écrites pour les PC (amd64). Pour une puce ARM : chargeur de
# démarrage arm64, et pas de démarrage BIOS, qui n'existe que sur les PC.
paquets_puce() {
    if [ "$ARCH" = amd64 ]; then cat; else
        sed -E "s/\bgrub-pc(-bin)?\b//g; s/\bgrub-efi-amd64\b/grub-efi-$ARCH/g"
    fi
}

stage_package_lists() {
    log "Listes de paquets (variante $VARIANT)..."
    local dest="$WORK_DIR/config/package-lists"
    rm -rf "$dest"
    mkdir -p "$dest"

    local check=0 missing=() list pkg
    if can_check_packages; then
        check=1
        LC_ALL=C apt-get update -qq || warn "apt-get update a échoué : vérification moins fiable"
    fi

    for list in $(package_lists_for_variant); do
        local src="config/package-lists/$list.list.chroot"
        [ -f "$src" ] || die "liste introuvable : $src"
        : > "$dest/$list.list.chroot"
        for pkg in $(sed -e 's/#.*//' "$src" | paquets_puce); do
            if [ "$check" -eq 1 ] && ! package_available "$pkg"; then
                missing+=("$pkg")
                continue
            fi
            echo "$pkg" >> "$dest/$list.list.chroot"
        done
    done

    # Listes « binary » : paquets copiés dans le dépôt de l'ISO (pool/), pour
    # que l'installateur puisse installer le chargeur de démarrage hors ligne.
    for list in config/package-lists/*.list.binary; do
        sed -e 's/#.*//' "$list" | paquets_puce > "$dest/$(basename "$list")"
    done

    if [ ${#missing[@]} -ne 0 ]; then
        warn "paquets absents de Debian $SUITE, ignorés : ${missing[*]}"
        for pkg in $REQUIRED_PACKAGES; do
            for m in "${missing[@]}"; do
                [ "$pkg" = "$m" ] && die "paquet indispensable absent : $pkg"
            done
        done
    fi
    log "OK : $(cat "$dest"/*.list.chroot | wc -l) paquets"
}

stage_includes_and_hooks() {
    log "Fichiers et hooks..."
    local inc="$WORK_DIR/config/includes.chroot"
    local hooks="$WORK_DIR/config/hooks/live"
    rm -rf "$inc" "$hooks"
    mkdir -p "$inc" "$hooks"

    cp -a config/includes.chroot/. "$inc/"
    mkdir -p "$inc/etc/terangaos"
    echo "$VARIANT" > "$inc/etc/terangaos/variant"
    echo "$VERSION" > "$inc/etc/terangaos/version"
    [ -z "$SNAPSHOT_DATE" ] || echo "$SNAPSHOT_DATE" > "$inc/etc/terangaos/snapshot"

    local dir hook
    for dir in $(hook_dirs_for_variant); do
        for hook in config/hooks/"$dir"/*.hook.chroot config/hooks/"$dir"/*.hook.binary; do
            [ -e "$hook" ] || continue
            install -m 0755 "$hook" "$hooks/"
        done
    done
    # Instrumentation de mesure (ticket #102) : uniquement si TERANGA_BENCH=1
    if [ "$TERANGA_BENCH" = 1 ]; then
        for hook in config/hooks/bench/*.hook.chroot; do
            [ -e "$hook" ] || continue
            install -m 0755 "$hook" "$hooks/"
        done
        log "OK : instrumentation de performance incluse (TERANGA_BENCH=1)"
    fi

    # Thème du menu de démarrage de l'ISO (utilisé par 0500-boot-theme.hook.binary)
    local boot="$WORK_DIR/config/terangaos-boot"
    rm -rf "$boot"
    mkdir -p "$boot"
    cp -R config/includes.chroot/usr/share/grub/themes/terangaos "$boot/grub"
    cp config/bootloader/isolinux-splash.png "$boot/"

    log "OK : $(ls "$hooks" | wc -l) hooks ($(hook_dirs_for_variant | xargs))"
}

stage_terangaos_packages() {
    # EF-16 : les fichiers TérangaOS sont installés sous forme de paquets Debian,
    # ce qui permet de les mettre à jour sur les systèmes installés (dépôt APT).
    log "Paquets Debian TérangaOS..."
    local out="$WORK_DIR/config/packages.chroot" inc="$WORK_DIR/config/includes.chroot" p
    rm -rf "$out"
    VERSION="$VERSION" packaging/build-debs.sh "$out" >> "$LOG_FILE" 2>&1 \
        || die "échec de la construction des paquets (voir $LOG_FILE)"
    # Un seul méta-paquet de variante : core, cyber, ia ou full (tout)
    case "$VARIANT" in
        core)  rm -f "$out"/terangaos-{cyber,ia,full}_*.deb ;;
        cyber) rm -f "$out"/terangaos-{ia,full}_*.deb ;;
        ia)    rm -f "$out"/terangaos-{cyber,full}_*.deb ;;
    esac
    # Ces fichiers sont désormais fournis par les paquets : on les retire des includes
    while read -r p; do
        rm -rf "${inc:?}/$p"
    done < <(packaging/build-debs.sh --liste-chemins)
    log "OK : $(cd "$out" && echo *.deb)"
}

configure_live_build() {
    log "Configuration de live-build ($SUITE, $ARCH)..."
    mkdir -p "$WORK_DIR"
    (
        cd "$WORK_DIR"
        # Repart d'une configuration propre en gardant le cache des paquets
        lb clean --all >/dev/null 2>&1 || true
        rm -rf config/binary config/bootstrap config/chroot config/common config/source

        local compression_options=(--chroot-squashfs-compression-type "$SQUASHFS_COMPRESSION")
        if [ -n "$SQUASHFS_COMPRESSION_LEVEL" ]; then
            compression_options+=(--chroot-squashfs-compression-level "$SQUASHFS_COMPRESSION_LEVEL")
        fi

        lb config \
            --mode debian \
            --distribution "$SUITE" \
            --architecture "$ARCH" \
            --archive-areas "main contrib non-free non-free-firmware" \
            --mirror-bootstrap "$MIRROR" \
            --mirror-chroot "$MIRROR" \
            --mirror-binary "$MIRROR_BINARY" \
            --mirror-chroot-security "$SECURITY_MIRROR" \
            --mirror-binary-security "$SECURITY_MIRROR_BINARY" \
            --security true \
            --updates true \
            --binary-images iso-hybrid \
            "${compression_options[@]}" \
            --debian-installer none \
            --apt-recommends false \
            --firmware-chroot true \
            --firmware-binary false \
            --linux-packages "linux-image linux-headers" \
            --bootappend-live "boot=live components quiet splash username=teranga hostname=terangaos user-fullname=Teranga locales=fr_FR.UTF-8 keyboard-layouts=fr timezone=Africa/Dakar" \
            --iso-application "TerangaOS" \
            --iso-publisher "ESP-UCAD-Dakar-TerangaOS-Project" \
            --iso-volume "TERANGAOS_${VARIANT^^}" \
            --image-name "terangaos-$VERSION-$VARIANT" \
            --cache true \
            --cache-packages true
    ) 2>&1 | tee -a "$LOG_FILE"
    # Caches d'apt (90 Mo) : apt les refait à la première commande
    mkdir -p "$WORK_DIR/config/rootfs"
    printf 'var/cache/apt/pkgcache.bin\nvar/cache/apt/srcpkgcache.bin\n' > "$WORK_DIR/config/rootfs/excludes"
    if [ -n "$SNAPSHOT_DATE" ]; then
        # Les instantanés anciens ont un fichier Release « expiré » : on l'accepte.
        mkdir -p "$WORK_DIR/config/apt"
        echo 'Acquire::Check-Valid-Until "false";' > "$WORK_DIR/config/apt/apt.conf"
        log "OK : archive Debian figée au $SNAPSHOT_DATE"
    fi
    log "OK : live-build configuré"
}

prepare() {
    check_variant
    set_paths
    mkdir -p "$WORK_DIR"
    configure_live_build
    stage_package_lists
    stage_includes_and_hooks
    stage_terangaos_packages
}

# =============================================================================
# Construction
# =============================================================================
build_iso() {
    log "Construction de l'ISO $VARIANT (30 à 120 minutes selon la variante et la connexion)..."
    log "Journal complet : $LOG_FILE"
    # Blocs de 1 Mio au lieu de 128 Kio : ISO nettement plus petite, sous la
    # limite de 2 Gio par fichier de GitHub.
    export MKSQUASHFS_OPTIONS="${MKSQUASHFS_OPTIONS:--b 1M}"
    if ! (cd "$WORK_DIR" && lb build) 2>&1 | tee -a "$LOG_FILE"; then
        log "=== 40 dernières lignes du journal ==="
        tail -n 40 "$LOG_FILE"
        die "le build a échoué."
    fi
}

finalize() {
    local iso
    iso=$(find "$WORK_DIR" -maxdepth 1 -name '*.iso' -print -quit)
    [ -n "$iso" ] || die "aucune ISO produite, voir $LOG_FILE"

    local final="$BUILD_ROOT/terangaos-$VERSION-$VARIANT-$ARCH.iso"
    mv -f "$iso" "$final"
    (cd "$BUILD_ROOT" && sha256sum "$(basename "$final")" > "$(basename "$final").sha256")

    if [ -n "${GPG_KEY:-}" ] && command -v gpg >/dev/null 2>&1; then
        gpg --batch --yes --local-user "$GPG_KEY" --armor --detach-sign "$final" \
            && log "OK : signature GPG $(basename "$final").asc"
    fi

    # Rend les fichiers à l'utilisateur qui a lancé sudo
    if [ -n "${HOST_UID:-${SUDO_UID:-}}" ]; then
        chown "${HOST_UID:-$SUDO_UID}:${HOST_GID:-${SUDO_GID:-$SUDO_UID}}" \
            "$BUILD_ROOT" "$final"* "$LOG_FILE" 2>/dev/null || true
    fi

    log ""
    log "✅ BUILD TERMINÉ — TérangaOS $VERSION ($CODENAME), variante $VARIANT"
    log "   ISO    : $final ($(du -h "$final" | cut -f1))"
    log "   SHA256 : $final.sha256"
    log "   « Dalal ak diam » 🌍"
}

clean() {
    check_variant
    set_paths
    if [ -d "$WORK_DIR" ]; then
        (cd "$WORK_DIR" && lb clean --purge) || true
        rm -rf "$WORK_DIR"
    fi
    log "OK : $WORK_DIR supprimé"
}

# =============================================================================
# Point d'entrée
# =============================================================================
show_help() {
    cat <<EOF
Usage : sudo $0 [commande] [--variant core|cyber|ia|full]

Commandes :
  all        Build complet (défaut)
  check      Vérifier la machine hôte
  prepare    Préparer la configuration live-build sans construire
  build      Construire à partir d'une configuration déjà préparée
  clean      Supprimer le dossier de build de la variante
  help       Afficher cette aide

Options :
  --variant  core  : GNOME 48 + outils de développement      (~3 Go)
             cyber : core + cybersécurité, Metasploit          (~4 Go)
             ia    : core + IA (Ollama, PyTorch CPU, Jupyter)
             full  : cyber + ia  [défaut]

Variables : SUITE (trixie), MIRROR, SECURITY_MIRROR, SNAPSHOT_DATE (AAAAMMJJTHHMMSSZ), GPG_KEY, SKIP_PACKAGE_CHECK=1
            SQUASHFS_COMPRESSION (xz par défaut ; zstd : construction et session d'essai plus rapides), SQUASHFS_COMPRESSION_LEVEL
Mesures :   sudo TERANGA_BENCH=1 ./tests/benchmark-squashfs.sh --variant core

Sur Ubuntu : ./build-docker.sh --variant core
EOF
}

main() {
    local cmd="all"
    while [ $# -gt 0 ]; do
        case "$1" in
            --variant)   [ $# -ge 2 ] || die "--variant demande une valeur"; VARIANT="$2"; shift 2 ;;
            --variant=*) VARIANT="${1#*=}"; shift ;;
            help|-h|--help) show_help; exit 0 ;;
            *) cmd="$1"; shift ;;
        esac
    done

    check_squashfs_compression

    case "$cmd" in
        all)
            banner; check_root; check_variant; set_paths
            : > "$LOG_FILE"
            check_host; prepare; build_iso; finalize ;;
        check)   check_variant; set_paths; check_host ;;
        prepare) check_root; prepare ;;
        build)   check_root; check_variant; set_paths; build_iso; finalize ;;
        clean)   check_root; clean ;;
        *) show_help; die "commande inconnue : $cmd" ;;
    esac
}

main "$@"
