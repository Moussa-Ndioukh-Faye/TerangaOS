#!/bin/bash
# TérangaOS — vérifications rapides de cohérence du dépôt.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "[TEST] Variantes et listes de paquets"
grep -q 'core|cyber|full' build.sh
for list in base desktop live installer dev; do
    test -s "config/package-lists/$list.list.chroot"
done
test -s config/package-lists/cybersec.list.chroot
test -s config/package-lists/ai.list.chroot

echo "[TEST] Hooks"
for dir in common cyber full; do
    compgen -G "config/hooks/$dir/*.hook.chroot" >/dev/null
done
bad=$(find config/hooks config/includes.chroot/usr/local/bin -type f ! -perm -u+x)
if [ -n "$bad" ]; then
    echo "Fichiers non exécutables :"
    echo "$bad"
    exit 1
fi

echo "[TEST] Lanceurs .desktop"
for desktop in config/includes.chroot/usr/share/applications/*.desktop; do
    cmd=$(sed -n 's/^Exec=\([^ ]*\).*/\1/p' "$desktop" | head -n 1)
    if [ -z "$cmd" ]; then
        echo "Exec manquant dans $desktop"
        exit 1
    fi
    if [ ! -x "config/includes.chroot/usr/local/bin/$cmd" ] \
       && [ ! -x "config/includes.chroot/usr/bin/$cmd" ]; then
        echo "Cible Exec introuvable pour $desktop : $cmd"
        exit 1
    fi
done

echo "[TEST] Applications GTK"
test -x config/includes.chroot/usr/local/bin/teranga-welcome
if [ -d config/includes.chroot/usr/lib/terangaos ]; then
    for app in config/includes.chroot/usr/lib/terangaos/*.py; do
        test -f "$app"
    done
fi

echo "[TEST] OK"
