#!/bin/bash
# TérangaOS — vérifie la protection mémoire (OOM) pour les machines 4 Go.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

grep -qw "earlyoom" config/package-lists/base.list.chroot \
    || { echo "Paquet earlyoom manquant dans base.list.chroot"; exit 1; }

test -s config/includes.chroot/etc/default/earlyoom
grep -Eq '^EARLYOOM_ARGS=' config/includes.chroot/etc/default/earlyoom \
    || { echo "EARLYOOM_ARGS manquant"; exit 1; }
grep -Eq -- '-m[[:space:]]*[0-9]+' config/includes.chroot/etc/default/earlyoom \
    || { echo "Seuil mémoire (-m) manquant"; exit 1; }
grep -Eq -- '-s[[:space:]]*[0-9]+' config/includes.chroot/etc/default/earlyoom \
    || { echo "Seuil swap (-s) manquant"; exit 1; }

hook=config/hooks/common/0350-earlyoom.hook.chroot
test -s "$hook"
test -x "$hook"
grep -q 'earlyoom.service' "$hook" || { echo "Hook earlyoom n'active pas le service"; exit 1; }

test -s docs/decisions/0010-protection-memoire-earlyoom.md

echo "[TEST] Protection mémoire (earlyoom) : OK"
