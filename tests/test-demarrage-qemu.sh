#!/bin/bash
# TérangaOS — test de démarrage de l'ISO dans QEMU (ticket #16)
#
# 1. Démarrage du noyau de l'ISO avec une console série : le test échoue si
#    le gestionnaire de connexion (GDM) ne démarre pas, puis si l'écran ne
#    montre pas une session graphique (capture analysée).
# 2. Démarrage par les chargeurs de l'ISO, BIOS (isolinux) puis UEFI (GRUB) :
#    captures d'écran du menu de démarrage, l'écran ne doit pas être noir.
#
# Usage : tests/test-demarrage-qemu.sh <fichier.iso> [dossier_captures]
# Dépendances : qemu-system-x86, xorriso, ovmf, python3-pil ; KVM conseillé.
set -euo pipefail

ISO=$(realpath "${1:?ISO à tester}")
OUT=$(realpath -m "${2:-build/captures}")
ATTENTE=${ATTENTE:-300}
mkdir -p "$OUT"
WORK=$(mktemp -d)
trap 'kill $(jobs -p) 2>/dev/null || true; rm -rf "$WORK"' EXIT

ACCEL=(-accel tcg)
if [ -w /dev/kvm ]; then ACCEL=(-accel kvm -cpu host); else ATTENTE=$((ATTENTE * 3)); fi

capture() {  # capture <socket_moniteur> <fichier.png>
    python3 - "$1" "$2" <<'PY'
import socket, sys, time
from PIL import Image
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1]); time.sleep(0.3); s.recv(65536)
ppm = sys.argv[2].replace(".png", ".ppm")
s.send(f"screendump {ppm}\n".encode()); time.sleep(2)
Image.open(ppm).convert("RGB").save(sys.argv[2])
PY
    rm -f "${2%.png}.ppm"
}

non_noir() {  # non_noir <fichier.png>
    python3 - "$1" <<'PY'
import sys
from PIL import Image, ImageStat
img = Image.open(sys.argv[1]).convert("L")
ecart = ImageStat.Stat(img).stddev[0]
print(f"{sys.argv[1]} : contraste {ecart:.1f}")
sys.exit(0 if ecart > 8 else "ÉCHEC : écran vide")
PY
}

# --- 1. Noyau + console série ---------------------------------------------
echo "== Démarrage du système (console série)"
xorriso -osirrox on -indev "$ISO" -extract /live/vmlinuz "$WORK/vmlinuz" \
    -extract /live/initrd.img "$WORK/initrd.img" >/dev/null 2>&1 \
    || { echo "ÉCHEC : noyau introuvable dans l'ISO (/live/vmlinuz)"; exit 1; }
qemu-system-x86_64 "${ACCEL[@]}" -m 4096 -smp 2 -cdrom "$ISO" \
    -kernel "$WORK/vmlinuz" -initrd "$WORK/initrd.img" \
    -append "boot=live components username=teranga hostname=terangaos locales=fr_FR.UTF-8 keyboard-layouts=fr timezone=Africa/Dakar console=tty0 console=ttyS0,115200 systemd.show_status=1 systemd.journald.forward_to_console=1" \
    -vga std -display none -serial "file:$OUT/console-serie.log" \
    -monitor "unix:$WORK/mon,server,nowait" -no-reboot &
QEMU=$!
ok=0
for ((t = 0; t < ATTENTE; t += 5)); do
    sleep 5
    if grep -aqE "Started .*gdm\.service|Reached target .*[Gg]raphical" "$OUT/console-serie.log" 2>/dev/null; then
        ok=1
        echo "GDM démarré après ~${t} s"
        break
    fi
    kill -0 "$QEMU" 2>/dev/null || break
done
if [ "$ok" = 1 ]; then
    sleep 120  # laisse GDM ouvrir la session d'essai et GNOME Shell s'afficher
    capture "$WORK/mon" "$OUT/bureau.png"
fi
kill "$QEMU" 2>/dev/null || true
wait "$QEMU" 2>/dev/null || true
if [ "$ok" != 1 ]; then
    echo "ÉCHEC : GDM non démarré en ${ATTENTE} s. Fin de la console :"
    tail -n 40 "$OUT/console-serie.log" || true
    exit 1
fi
python3 - "$OUT/bureau.png" <<'PY'
import sys
from PIL import Image, ImageStat
img = Image.open(sys.argv[1]).convert("RGB")
couleurs = len(img.resize((320, 180)).getcolors(1 << 16) or [])
ecart = ImageStat.Stat(img.convert("L")).stddev[0]
print(f"Capture du bureau : {img.size[0]}x{img.size[1]}, {couleurs} couleurs, contraste {ecart:.1f}")
# Une session graphique (fond d'écran, barre, dock) a des centaines de
# couleurs ; un écran noir ou une console texte en a très peu.
if couleurs < 200 or ecart < 8:
    sys.exit("ÉCHEC : aucune session graphique à l'écran")
PY
if grep -aE "\[FAILED\]" "$OUT/console-serie.log"; then
    echo "Attention : des services ont échoué (voir console-serie.log)"
fi
# Erreurs de l'extension TérangaOS Shell ou de GNOME Shell (journal recopié
# sur la console série) : signalées, et bloquantes pour l'extension.
sed 's/\x1b\[[0-9;]*m//g' "$OUT/console-serie.log" | grep -aiE "gnome-shell.*(error|exception|failed)|terangaos" \
    | grep -aviE "Started|Finished|Reached|Starting" > "$OUT/journal-shell.txt" || true
if [ -s "$OUT/journal-shell.txt" ]; then
    echo "Messages de GNOME Shell / TérangaOS :"
    head -n 30 "$OUT/journal-shell.txt"
fi
if grep -aiE "terangaos-shell.*(error|exception)|Extension terangaos-shell.*(had error|failed)" "$OUT/journal-shell.txt"; then
    echo "ÉCHEC : l'extension TérangaOS Shell signale des erreurs"
    exit 1
fi

# --- 2. Écran de connexion (GDM) sans connexion automatique --------------
# live-config.noautologin : GDM affiche l'écran de connexion de TérangaOS.
echo "== Écran de connexion (GDM)"
rm -f "$WORK/mon"
qemu-system-x86_64 "${ACCEL[@]}" -m 4096 -smp 2 -cdrom "$ISO" \
    -kernel "$WORK/vmlinuz" -initrd "$WORK/initrd.img" \
    -append "boot=live components username=teranga hostname=terangaos locales=fr_FR.UTF-8 keyboard-layouts=fr live-config.noautologin" \
    -vga std -display none -monitor "unix:$WORK/mon,server,nowait" -no-reboot &
QEMU=$!
sleep $((ATTENTE / 3 + 60))
capture "$WORK/mon" "$OUT/ecran-connexion.png"
kill "$QEMU" 2>/dev/null || true
wait "$QEMU" 2>/dev/null || true
non_noir "$OUT/ecran-connexion.png"

# --- 3. Chargeurs de démarrage (BIOS puis UEFI) --------------------------
chargeur() {  # chargeur <nom> [options qemu…]
    local nom=$1
    shift
    rm -f "$WORK/mon"
    qemu-system-x86_64 "${ACCEL[@]}" -m 2048 -cdrom "$ISO" -boot d -vga std -display none \
        -monitor "unix:$WORK/mon,server,nowait" -no-reboot "$@" &
    local pid=$!
    sleep 25
    capture "$WORK/mon" "$OUT/menu-$nom.png"
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    non_noir "$OUT/menu-$nom.png"
}

echo "== Menu de démarrage BIOS"
chargeur bios
OVMF=/usr/share/OVMF/OVMF_CODE_4M.fd
[ -f "$OVMF" ] || OVMF=/usr/share/OVMF/OVMF_CODE.fd
if [ -f "$OVMF" ]; then
    echo "== Menu de démarrage UEFI"
    chargeur uefi -drive if=pflash,format=raw,readonly=on,file="$OVMF"
fi

# --- 4. Secure Boot (UEFI avec les clés Microsoft, comme un PC du commerce) --
OVMF_SB=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd
VARS_SB=/usr/share/OVMF/OVMF_VARS_4M.ms.fd
if [ -f "$OVMF_SB" ] && [ -f "$VARS_SB" ]; then
    echo "== Démarrage avec Secure Boot"
    cp "$VARS_SB" "$WORK/vars-sb.fd"
    rm -f "$WORK/mon"
    qemu-system-x86_64 "${ACCEL[@]}" -machine q35,smm=on -m 4096 -smp 2 \
        -global driver=cfi.pflash01,property=secure,value=on \
        -drive if=pflash,format=raw,unit=0,readonly=on,file="$OVMF_SB" \
        -drive if=pflash,format=raw,unit=1,file="$WORK/vars-sb.fd" \
        -cdrom "$ISO" -vga std -display none -monitor "unix:$WORK/mon,server,nowait" -no-reboot &
    QEMU=$!
    sleep 25
    capture "$WORK/mon" "$OUT/secureboot-menu.png"
    # Le menu se ferme seul : on attend le bureau de la session d'essai.
    sleep $((ATTENTE / 2 + 90))
    capture "$WORK/mon" "$OUT/secureboot-bureau.png"
    kill "$QEMU" 2>/dev/null || true
    wait "$QEMU" 2>/dev/null || true
    non_noir "$OUT/secureboot-menu.png"
    python3 - "$OUT/secureboot-bureau.png" <<'PY'
import sys
from PIL import Image
img = Image.open(sys.argv[1]).convert("RGB")
couleurs = len(img.resize((320, 180)).getcolors(1 << 16) or [])
print(f"Secure Boot : {couleurs} couleurs à l'écran après le démarrage")
# Refus de Secure Boot = écran texte du micrologiciel (très peu de couleurs)
if couleurs < 200:
    sys.exit("ÉCHEC : le système ne démarre pas avec Secure Boot")
PY
else
    echo "Secure Boot non testé (micrologiciel OVMF secboot absent)"
fi
echo "OK — captures et console : $OUT"
