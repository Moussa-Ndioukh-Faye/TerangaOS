#!/bin/bash
# TérangaOS — vérifie la politique de compression squashfs (ZSTD officiel, ADR 0011).
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "[TEST] Compression squashfs (ZSTD officiel, ticket #102)"
grep -Fq 'SQUASHFS_COMPRESSION="${SQUASHFS_COMPRESSION:-zstd}"' build.sh \
    || { echo "Défaut zstd attendu dans build.sh"; exit 1; }
grep -Fq 'compression officielle' build.sh \
    || { echo "La politique ZSTD officielle doit être documentée dans build.sh"; exit 1; }
grep -Fq -- '--chroot-squashfs-compression-type "$SQUASHFS_COMPRESSION"' build.sh \
    || { echo "build.sh ne transmet pas SQUASHFS_COMPRESSION à live-build"; exit 1; }
grep -Fq -- '--chroot-squashfs-compression-level "$SQUASHFS_COMPRESSION_LEVEL"' build.sh \
    || { echo "Niveau de compression non transmis à live-build"; exit 1; }
if grep -Fq 'SQUASHFS_COMPRESSION=xz' build.sh; then
    echo "Aucun repli/fallback xz ne doit subsister dans build.sh"
    exit 1
fi
grep -Fq 'TERANGA_BENCH=1' build.sh \
    || { echo "Le hook de mesure n'est pas conditionné par TERANGA_BENCH=1"; exit 1; }
for var in SQUASHFS_COMPRESSION SQUASHFS_COMPRESSION_LEVEL TERANGA_BENCH; do
    grep -Fq -- "-e $var=" build-docker.sh \
        || { echo "build-docker.sh ne transmet pas $var"; exit 1; }
done

bench=tests/benchmark-squashfs.sh
test -x "$bench" || { echo "Benchmark non exécutable : $bench"; exit 1; }
for motif in 'xz zstd' 'systemd-analyze' 'systemd-analyze blame' \
             'firefox-esr' 'nautilus' 'TERANGA_BENCH=1' '| Compression |' 'SourceForge'; do
    grep -Fq -- "$motif" "$bench" \
        || { echo "Élément manquant dans $bench : $motif"; exit 1; }
done
if grep -Fq 'SQUASHFS_COMPRESSION=xz ./build.sh' "$bench"; then
    echo "Le benchmark ne doit pas recommander un repli xz pour la taille"
    exit 1
fi

hook=config/hooks/bench/0355-perf-bench.hook.chroot
test -x "$hook" || { echo "Hook de mesure non exécutable : $hook"; exit 1; }
for motif in 'TERANGA_BENCH' 'systemd-analyze blame' 'firefox-esr' 'nautilus'; do
    grep -Fq -- "$motif" "$hook" \
        || { echo "Élément manquant dans $hook : $motif"; exit 1; }
done

adr=docs/decisions/0011-compression-squashfs.md
test -s "$adr" || { echo "ADR 0011 absent"; exit 1; }
for motif in 'Compression officielle' 'zstd' 'SourceForge' 'systemd-analyze' 'Tableau avant/après'; do
    grep -Fq -- "$motif" "$adr" \
        || { echo "Élément manquant dans $adr : $motif"; exit 1; }
done
if grep -Fq 'repli `xz` obligatoire' "$adr"; then
    echo "ADR 0011 ne doit pas imposer de repli xz pour la taille"
    exit 1
fi
grep -Fq '0011-compression-squashfs.md' docs/decisions/README.md \
    || { echo "ADR 0011 absent de l'index"; exit 1; }

workflow=.github/workflows/benchmark-squashfs.yml
test -s "$workflow" || { echo "Workflow de benchmark absent : $workflow"; exit 1; }
grep -Fq 'tests/benchmark-squashfs.sh' "$workflow" \
    || { echo "Le workflow n'appelle pas tests/benchmark-squashfs.sh"; exit 1; }

# Pas de fallback taille->xz / pas de découpage 2 Gio pour contourner GitHub
if grep -Fq 'split -b' .github/workflows/release.yml; then
    echo "release.yml ne doit pas découper les ISO (hébergement SourceForge)"; exit 1
fi
if grep -Fq 'options: [zstd, xz]' .github/workflows/build-iso.yml; then
    echo "build-iso.yml ne doit pas proposer xz comme alternative officielle"; exit 1
fi
grep -Fq 'sourceforge.net' .github/workflows/release.yml     || { echo "release.yml doit référencer SourceForge pour l'hébergement ISO"; exit 1; }

for f in build.sh build-docker.sh "$bench" "$hook"; do
    bash -n "$f" || { echo "Syntaxe bash invalide : $f"; exit 1; }
done

echo "[TEST] Compression squashfs (ZSTD officiel) : OK"
