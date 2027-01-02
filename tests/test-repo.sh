#!/bin/bash
# TérangaOS — vérifications rapides de cohérence du dépôt.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "[TEST] Variantes et listes de paquets"
grep -q 'core|cyber|ia|full' build.sh
for list in base desktop live installer dev; do
    test -s "config/package-lists/$list.list.chroot"
done
test -s config/package-lists/cybersec.list.chroot
test -s config/package-lists/ai.list.chroot

echo "[TEST] Paquets indispensables à l'installateur"
for paquet in calamares squashfs-tools cracklib-runtime qml6-module-qtquick console-setup util-linux-extra; do
    grep -qw "$paquet" config/package-lists/installer.list.chroot \
        || { echo "Paquet manquant dans installer.list.chroot : $paquet"; exit 1; }
done
if command -v localedef >/dev/null && [ -e /usr/share/i18n/locales/wo_SN ]; then
    tmp_locale=$(mktemp -d)
    localedef -i config/includes.chroot/usr/local/share/i18n/locales/fr_SN -f UTF-8 --no-archive "$tmp_locale/fr_SN.UTF-8"
    rm -rf "$tmp_locale"
fi

echo "[TEST] Hooks"
for dir in common cyber ia; do
    compgen -G "config/hooks/$dir/*.hook.chroot" >/dev/null
done
bad=$(find config/hooks config/includes.chroot/usr/local/bin -type f ! -perm -u+x)
if [ -n "$bad" ]; then
    echo "Fichiers non exécutables :"
    echo "$bad"
    exit 1
fi

echo "[TEST] Terminal"
tests/test-terminal.sh

echo "[TEST] Thème de démarrage (EF-06)"
test -s config/includes.chroot/usr/share/grub/themes/terangaos/theme.txt
test -s config/includes.chroot/usr/share/grub/themes/terangaos/background.png
compgen -G "config/includes.chroot/usr/share/grub/themes/terangaos/*.pf2" >/dev/null
test -s config/bootloader/isolinux-splash.png
grep -q 'GRUB_THEME=' config/includes.chroot/etc/default/grub.d/50-terangaos.cfg

echo "[TEST] Design (fonds, dossiers, couleurs des fenêtres, connexion)"
partage=config/includes.chroot/usr/share
grep -oh 'file://[^"'"'"' ]*' config/includes.chroot/etc/dconf/db/local.d/00-terangaos \
    "$partage"/gnome-shell/extensions/terangaos-*/stylesheet.css | sort -u | while read -r uri; do
    test -s "config/includes.chroot${uri#file://}" || { echo "Image absente : $uri"; exit 1; }
done
for f in gtk3-clair gtk3-sombre gtk4; do test -s "$partage/terangaos/gtk/$f.css"; done
test -s "$partage/terangaos/calamares/stylesheet.qss"
for m in "$partage"/gnome-shell/extensions/terangaos-*/metadata.json "$partage"/icons/TerangaOS/index.theme; do test -s "$m"; done

echo "[TEST] Thème selon l'heure"
tests/test-theme.sh

echo "[TEST] Traductions (EF-21)"
test -s po/terangaos.pot
for lang in en wo; do
    test -s "po/$lang.po"
    test -s "config/includes.chroot/usr/share/locale/$lang/LC_MESSAGES/terangaos.mo"
done

echo "[TEST] Widget Réseau"
if command -v node >/dev/null; then node tests/test-debit.js; else echo "node absent : test ignoré"; fi

echo "[TEST] Mesures de performance"
tests/test-mesures.sh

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
python3 tests/test-guide.py
python3 tests/verifier-services.py
python3 tests/test-rangement.py
# Le script de mise à jour doit viser la version proposée sur le site
grep -q "^VERSION=$(sed -n 's/.*VERSION = "\(.*\)".*/\1/p' site/src/data/site.js | head -1)$" site/public/mettre-a-jour.sh
# Le script lit ce numéro pour savoir s'il est lui-même à jour
grep -qx "$(sed -n 's/^VERSION=//p' site/public/mettre-a-jour.sh)" site/public/version.txt
if [ -d config/includes.chroot/usr/lib/terangaos ]; then
    for app in config/includes.chroot/usr/lib/terangaos/*.py; do
        test -f "$app"
    done
fi

echo "[TEST] Économie de données"
./tests/test-data-saver.sh

echo "[TEST] Réglages perf réseau/mémoire"
./tests/test-perf-sysctl.sh
echo "[TEST] Désinstallation"
./tests/test-desinstaller.sh
echo "[TEST] Protection mémoire (OOM)"
./tests/test-memory-oom.sh

echo "[TEST] Compression squashfs (benchmark xz/zstd)"
./tests/test-squashfs-compression.sh

echo "[TEST] Chargeur de démarrage"
python3 tests/test-chargeur.py

echo "[TEST] OK"
