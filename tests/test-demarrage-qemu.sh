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

bureau_ok() {  # bureau_ok <capture.png> [capture_à_différencier.png]
    # Le bureau TérangaOS (fond Savane, barre et dock bruns) est dominé par des
    # tons chauds (22 à 27 % mesurés selon les fenêtres et notifications) ;
    # l'écran de connexion de GDM (1 %) et les consoles sont gris.
    python3 - "$@" <<'PY'
import sys
from PIL import Image, ImageChops, ImageStat
img = Image.open(sys.argv[1]).convert("RGB")
petit = img.resize((320, 200))
px = list(petit.getdata())
chauds = sum(1 for r, g, b in px if r - b > 30) / len(px)
couleurs = len(petit.getcolors(1 << 16) or [])
print(f"{sys.argv[1]} : {couleurs} couleurs, {chauds:.0%} de tons chauds")
if couleurs < 200 or chauds < 0.15:
    sys.exit("ÉCHEC : le bureau TérangaOS n'est pas affiché (écran de connexion ou console ?)")
if len(sys.argv) > 2:
    autre = Image.open(sys.argv[2]).convert("RGB").resize(img.size)
    ecart = ImageStat.Stat(ImageChops.difference(img, autre).convert("L")).mean[0]
    print(f"Écart avec {sys.argv[2]} : {ecart:.1f}")
    if ecart < 8:
        sys.exit("ÉCHEC : l'écran n'a pas changé (toujours le menu de démarrage ?)")
PY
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

menu_visible() {  # menu_visible <fichier.png>
    # Le menu TérangaOS a un fond brun ; le logo du micrologiciel et un écran
    # noir n'ont pas de tons chauds.
    python3 - "$1" <<'PY'
import sys
from PIL import Image, ImageStat
img = Image.open(sys.argv[1]).convert("RGB").resize((320, 200))
data = img.tobytes()
chauds = sum(1 for i in range(0, len(data), 3) if data[i] - data[i + 2] > 15) / (320 * 200)
sys.exit(0 if chauds > 0.5 and ImageStat.Stat(img.convert("L")).stddev[0] > 8 else 1)
PY
}

capture_menu() {  # capture_menu <socket_moniteur> <fichier.png>
    # Le menu apparaît plus ou moins vite selon la machine et ne reste que
    # quelques secondes : on le guette dès l'allumage (90 s au plus).
    local fin=$((SECONDS + 90)) debut=$SECONDS
    while [ ! -S "$1" ] && [ "$SECONDS" -lt "$fin" ]; do sleep 0.2; done
    while [ "$SECONDS" -lt "$fin" ]; do
        if capture "$1" "$2" && menu_visible "$2"; then
            echo "Menu affiché après $((SECONDS - debut)) s"
            return 0
        fi
        sleep 0.5
    done
    echo "Menu TérangaOS jamais vu en 90 s"
    return 1
}

# --- 0. Dépôt de l'ISO pour l'installation hors ligne ----------------------
echo "== Dépôt de l'ISO (chargeur de démarrage hors ligne)"
contenu=$(xorriso -indev "$ISO" -find / -type f 2>/dev/null || true)
for paquet in grub-pc_ grub-efi-amd64_ shim-signed_; do
    if ! grep -q "/pool/.*/${paquet}" <<<"$contenu"; then
        echo "ÉCHEC : ${paquet%_} absent du dépôt de l'ISO (installation hors ligne impossible)"
        exit 1
    fi
done
grep -qE "/dists/[a-z]+/main/binary-amd64/Packages" <<<"$contenu" \
    || { echo "ÉCHEC : dépôt de l'ISO non indexé (dists/…/Packages absent)"; exit 1; }
echo "Dépôt de l'ISO : chargeurs de démarrage présents et indexés"

# --- 3. Chargeurs de démarrage (BIOS puis UEFI) --------------------------
chargeur() {  # chargeur <nom> [options qemu…]
    local nom=$1 essai pid vu
    shift
    for essai in 1 2; do
        rm -f "$WORK/mon"
        qemu-system-x86_64 "${ACCEL[@]}" -m 2048 -cdrom "$ISO" -boot d -vga std -display none \
            -monitor "unix:$WORK/mon,server,nowait" -no-reboot "$@" &
        pid=$!
        vu=0
        capture_menu "$WORK/mon" "$OUT/menu-$nom.png" && vu=1
        kill "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
        [ "$vu" = 1 ] && return 0
        echo "Attention : menu $nom absent à l'essai $essai"
        cp "$OUT/menu-$nom.png" "$OUT/menu-$nom-absent-$essai.png" 2>/dev/null || true
    done
    echo "ÉCHEC : le menu de démarrage ($nom) ne s'affiche pas"
    exit 1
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
    capture_menu "$WORK/mon" "$OUT/secureboot-menu.png" || { echo "ÉCHEC : menu absent avec Secure Boot"; exit 1; }
    # Le menu se ferme seul : on attend le bureau de la session d'essai.
    sleep $((ATTENTE / 2 + 90))
    capture "$WORK/mon" "$OUT/secureboot-bureau.png"
    kill "$QEMU" 2>/dev/null || true
    wait "$QEMU" 2>/dev/null || true
    non_noir "$OUT/secureboot-menu.png"
    bureau_ok "$OUT/secureboot-bureau.png" "$OUT/secureboot-menu.png"
else
    echo "Secure Boot non testé (micrologiciel OVMF secboot absent)"
fi
echo "OK — captures et console : $OUT"
