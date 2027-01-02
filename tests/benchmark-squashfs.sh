#!/bin/bash
# TérangaOS — benchmark squashfs xz vs zstd (ticket #102, ADR 0011)
#
# Construit deux ISO de la même variante puis mesure, pour chaque compression :
#   - la taille de l'ISO et le temps de construction ;
#   - le démarrage QEMU : systemd-analyze, systemd-analyze blame et le temps
#     hôte jusqu'au bureau GNOME ;
#   - le lancement à froid de Firefox ESR et de Nautilus (première fenêtre X11).
# Les ISO sont construites avec TERANGA_BENCH=1, qui ajoute l'instrumentation
# de mesure (config/hooks/bench/0355-perf-bench.hook.chroot) sans toucher aux
# ISO publiques.
#
# Usage : sudo ./tests/benchmark-squashfs.sh [options]
#   --variant core|cyber|ia|full   variante à comparer (défaut : core)
#   --compressions "xz zstd"       algorithmes à comparer (défaut : "xz zstd")
#   --output FILE                  rapport Markdown (défaut : build/bench-<variant>.md)
#   --reuse                        réutilise les ISO déjà présentes dans build/bench-<variant>/
#
# Prérequis : QEMU (qemu-system-x86), xorriso, squashfs-tools avec zstd, KVM
#             conseillé. Sur Debian 13 (trixie) le build tourne directement avec
#             build.sh ; sur Ubuntu (ou tout hôte avec Docker) il passe par
#             build-docker.sh, sans changer le protocole de mesure.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

VARIANT=core
COMPRESSIONS="xz zstd"
RAPPORT=""
REUSE=0
BUILD_CMD="./build.sh"
LIMITE_GITHUB=2147483648
VERSION="$(tr -d '[:space:]' < VERSION)"
OUT=""
WORK=$(mktemp -d)
QEMU_PID=""

aide() {
    cat <<'FIN'
Usage : sudo ./tests/benchmark-squashfs.sh [options]

  --variant core|cyber|ia|full   variante à comparer (défaut : core)
  --compressions "xz zstd"       algorithmes à comparer (défaut : "xz zstd")
  --output FILE                  rapport Markdown
  --reuse                        ne pas reconstruire les ISO déjà présentes
  --aide                         afficher cette aide
FIN
}

die() { echo "ERREUR : $*" >&2; exit 1; }

trap 'kill "$QEMU_PID" 2>/dev/null || true; wait "$QEMU_PID" 2>/dev/null || true; rm -rf "$WORK"' EXIT

while [ $# -gt 0 ]; do
    case "$1" in
        --variant)        [ $# -ge 2 ] || die "--variant demande une valeur"; VARIANT="$2"; shift 2 ;;
        --variant=*)      VARIANT="${1#*=}"; shift ;;
        --compressions)   [ $# -ge 2 ] || die "--compressions demande une valeur"; COMPRESSIONS="$2"; shift 2 ;;
        --compressions=*) COMPRESSIONS="${1#*=}"; shift ;;
        --output)         [ $# -ge 2 ] || die "--output demande une valeur"; RAPPORT="$2"; shift 2 ;;
        --output=*)       RAPPORT="${1#*=}"; shift ;;
        --reuse)          REUSE=1; shift ;;
        -h|--help|--aide) aide; exit 0 ;;
        *) die "option inconnue : $1" ;;
    esac
done

case "$VARIANT" in
    core|cyber|ia|full) ;;
    *) die "variante inconnue : '$VARIANT'" ;;
esac
[ -n "$COMPRESSIONS" ] || die "--compressions ne peut pas être vide"
OUT="build/bench-$VARIANT"
RAPPORT="${RAPPORT:-$OUT/rapport.md}"
mkdir -p "$OUT" "$(dirname "$RAPPORT")"

verifier_hote() {
    [ "$(id -u)" -eq 0 ] || die "lancez le benchmark avec sudo (build ISO et QEMU)."
    [ -r /etc/os-release ] || die "/etc/os-release introuvable."
    local os_id
    # shellcheck disable=SC1091
    os_id=$(. /etc/os-release; printf '%s' "${ID:-}")
    case "$os_id" in
        debian)
            command -v lb >/dev/null 2>&1 || die "live-build (lb) manquant : apt install live-build"
            command -v mksquashfs >/dev/null 2>&1 || die "squashfs-tools manquant"
            ;;
        *)
            command -v docker >/dev/null 2>&1 \
                || die "hôte '$os_id' : installez Docker pour build-docker.sh (ou utilisez Debian 13)."
            BUILD_CMD="./build-docker.sh"
            echo "== Hôte $os_id : build ISO via $BUILD_CMD (conteneur Debian)"
            ;;
    esac
    local outil
    for outil in mksquashfs xorriso qemu-system-x86_64; do
        command -v "$outil" >/dev/null 2>&1 || die "outil manquant : $outil"
    done
    # Avec Docker, c'est le mksquashfs du conteneur Debian qui compresse
    if [ "$BUILD_CMD" = ./build.sh ] && [[ " $COMPRESSIONS " == *" zstd "* ]]; then
        { mksquashfs -help 2>&1; mksquashfs -help-all 2>&1 || true; } | grep -cw zstd >/dev/null \
            || die "mksquashfs ne prend pas en charge zstd (squashfs-tools >= 4.4)."
    fi
    if [[ " $COMPRESSIONS " == *" xz "* ]] && [[ " $COMPRESSIONS " == *" zstd "* ]]; then
        echo "== Comparaison xz vs zstd sur la variante $VARIANT"
    else
        echo "== Mesure ($COMPRESSIONS) sur la variante $VARIANT"
    fi
}

construire() {  # construire <compression>
    local comp=$1
    local cible="$OUT/$VARIANT-$comp.iso" iso debut fin
    if [ "$REUSE" = 1 ] && [ -s "$cible" ]; then
        echo "== Réutilisation de $cible"
        return 0
    fi
    echo "== Construction de l'ISO $VARIANT avec squashfs/$comp"
    debut=$(date +%s)
    SQUASHFS_COMPRESSION="$comp" TERANGA_BENCH=1 "$BUILD_CMD" --variant "$VARIANT"
    fin=$(date +%s)
    iso="build/terangaos-$VERSION-$VARIANT-amd64.iso"
    [ -s "$iso" ] || die "ISO produite introuvable : $iso"
    mv -f "$iso" "$cible"
    mv -f "$iso.sha256" "$cible.sha256" 2>/dev/null || true
    echo "$((fin - debut))" > "$OUT/$VARIANT-$comp-build-s.txt"
}

mesurer_qemu() {  # mesurer_qemu <compression>
    local comp=$1
    local iso="$OUT/$VARIANT-$comp.iso" console="$OUT/$VARIANT-$comp-console.log"
    local accel=(-accel tcg) attente=360 debut maintenant t desktop_ms=""
    [ -s "$iso" ] || die "ISO absente : $iso"
    xorriso -osirrox on -indev "$iso" -extract /live/vmlinuz "$WORK/vmlinuz" \
        -extract /live/initrd.img "$WORK/initrd.img" >/dev/null 2>&1 \
        || die "noyau introuvable dans $iso (/live/vmlinuz)"
    if [ -w /dev/kvm ]; then
        accel=(-accel kvm -cpu host)
    else
        attente=900
        echo "ATTENTION : /dev/kvm absent, démarrage en TCG (mesures lentes, non représentatives du matériel)" >&2
    fi

    echo "== Démarrage QEMU : $comp"
    : > "$console"
    debut=$(date +%s%3N)
    qemu-system-x86_64 "${accel[@]}" -m 4096 -smp 2 -cdrom "$iso" \
        -kernel "$WORK/vmlinuz" -initrd "$WORK/initrd.img" \
        -append "boot=live components username=teranga hostname=terangaos locales=fr_FR.UTF-8 keyboard-layouts=fr timezone=Africa/Dakar console=tty0 console=ttyS0,115200 systemd.show_status=1 systemd.journald.forward_to_console=1" \
        -vga std -display none -serial "file:$console" -no-reboot &
    QEMU_PID=$!
    for ((t = 0; t < attente; t += 2)); do
        sleep 2
        maintenant=$(date +%s%3N)
        if [ -z "$desktop_ms" ] && grep -aq 'TERANGA_BENCH desktop|' "$console"; then
            desktop_ms=$((maintenant - debut))
        fi
        if grep -aq 'TERANGA_BENCH fin' "$console" || grep -aq 'TERANGA_BENCH erreur' "$console"; then
            break
        fi
        kill -0 "$QEMU_PID" 2>/dev/null || break
    done
    kill "$QEMU_PID" 2>/dev/null || true
    wait "$QEMU_PID" 2>/dev/null || true
    QEMU_PID=""
    echo "${desktop_ms:-NA}" > "$OUT/$VARIANT-$comp-bureau-ms.txt"
    if ! grep -aq 'TERANGA_BENCH fin' "$console"; then
        echo "ATTENTION : mesures incomplètes pour $comp (voir $console)" >&2
    fi
}

mesure() {  # mesure <fichier_console> <cle> [occurrence]
    awk -v prefixe="TERANGA_BENCH $2|" -v max="${3:-1}" \
        'index($0, prefixe) == 1 { print substr($0, length(prefixe) + 1); if (++n == max) exit }' "$1"
}

boot_total() {  # boot_total <fichier_console> : extrait « = 12.345s » de systemd-analyze
    mesure "$1" boot | sed -n 's/.*= \([^ ]*\)/\1/p'
}

rapport() {
    local comp iso taille mio build boot bureau firefox nautilus delta
    local -a comps
    local base_taille=0
    local premiere=1
    read -r -a comps <<< "$COMPRESSIONS"

    {
        echo "# Benchmark squashfs : xz vs zstd (variante $VARIANT)"
        echo
        echo "Protocole : \`sudo ./tests/benchmark-squashfs.sh --variant $VARIANT\`"
        echo "Date : $(date -u '+%Y-%m-%dT%H:%M:%SZ') — noyau hôte : $(uname -srm)"
        echo
        echo "| Compression | Taille ISO (Mio) | Δ taille | Build (s) | systemd-analyze | QEMU → bureau GNOME (s) | Firefox ESR (ms) | Nautilus (ms) |"
        echo "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
    } > "$RAPPORT"

    for comp in "${comps[@]}"; do
        iso="$OUT/$VARIANT-$comp.iso"
        taille=$(stat -c %s "$iso")
        mio=$((taille / 1048576))
        build=$(cat "$OUT/$VARIANT-$comp-build-s.txt" 2>/dev/null || echo NA)
        boot=$(boot_total "$OUT/$VARIANT-$comp-console.log")
        bureau=$(cat "$OUT/$VARIANT-$comp-bureau-ms.txt" 2>/dev/null || echo NA)
        case "$bureau" in
            ''|NA) bureau=NA ;;
            *)     bureau=$(awk -v ms="$bureau" 'BEGIN { printf "%.1f", ms / 1000 }') ;;
        esac
        firefox=$(mesure "$OUT/$VARIANT-$comp-console.log" 'app|firefox-esr')
        nautilus=$(mesure "$OUT/$VARIANT-$comp-console.log" 'app|nautilus')

        if [ "$premiere" = 1 ]; then
            base_taille=$taille
            premiere=0
        fi
        delta="—"
        if [ "$taille" -ne "$base_taille" ]; then
            delta=$(awk -v a="$taille" -v b="$base_taille" 'BEGIN { printf "%+.1f %%", (a - b) * 100 / b }')
        fi
        {
            printf '| %s | %s | %s | %s | %s | %s | %s | %s |\n' \
                "$comp" "$mio" "$delta" "${build:-NA}" "${boot:-NA}" "${bureau:-NA}" "${firefox:-NA}" "${nautilus:-NA}"
        } >> "$RAPPORT"
        if [ "$taille" -ge "$LIMITE_GITHUB" ]; then
            echo "::warning::ISO $comp dépasse 2 Gio (limite GitHub de 2 Gio par fichier)"
        fi
    done

    {
        echo
        echo "## Détail du démarrage (\`systemd-analyze blame\`, 15 premiers services)"
        for comp in "${comps[@]}"; do
            echo
            echo "### $comp"
            echo '```'
            mesure "$OUT/$VARIANT-$comp-console.log" blame 15 || true
            echo '```'
        done
        echo
        echo "## Décision"
        echo
        echo "Voir [ADR 0011](../docs/decisions/0011-compression-squashfs.md)."
        echo "Par défaut : \`xz\`, qui garde chaque ISO sous la limite GitHub de 2 Gio."
        echo "\`SQUASHFS_COMPRESSION=zstd\` : construction et session d'essai plus rapides."
    } >> "$RAPPORT"
    echo "Rapport écrit : $RAPPORT"
}

verifier_hote
read -r -a comps <<< "$COMPRESSIONS"
for comp in "${comps[@]}"; do
    construire "$comp"
    mesurer_qemu "$comp"
done
rapport
