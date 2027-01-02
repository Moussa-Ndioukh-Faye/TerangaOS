#!/bin/bash
# TérangaOS — teranga-desinstaller : refuse les paquets du système, même indirects.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
outil=$PWD/config/includes.chroot/usr/local/bin/teranga-desinstaller
faux=$(mktemp -d); trap 'rm -rf "$faux"' EXIT
[ "$(head -c 2 "$outil")" = '#!' ] || { echo "La première ligne doit commencer par #!"; exit 1; }
cat > "$faux/apt-get" <<'FIN'
#!/bin/bash
case "${*: -1}" in
    jeu) echo "Remv jeu [1.0]" ;;
    piege) printf 'Remv piege [1]\nRemv gnome-shell [48]\n' ;;
    gnome-calculator) printf 'Remv gnome-core [48]\nRemv gnome-calculator [48]\n' ;;
    gdm3) echo "Remv gdm3 [48]" ;;
esac
FIN
printf '#!/bin/bash\necho no\n' > "$faux/dpkg-query"
printf '#!/bin/bash\necho "RETRAIT $*"\n' > "$faux/pkexec"
chmod +x "$faux"/*
essai() { printf 'o\n' | env -u DISPLAY -u WAYLAND_DISPLAY LC_ALL=C.UTF-8 PATH="$faux:$PATH" "$outil" "$1" 2>&1 || true; }
for p in jeu gnome-calculator; do [[ "$(essai "$p")" = *RETRAIT*"--retirer $p"* ]] || { echo "$p devrait pouvoir être retiré"; exit 1; }; done
for p in piege gdm3 inconnu; do if [[ "$(essai "$p")" = *RETRAIT* ]]; then echo "$p ne doit pas être retiré"; exit 1; fi; done
echo "Désinstallateur : OK"
