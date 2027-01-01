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
    # Le fond change avec l'heure (baobab le jour, Dakar la nuit) : on reconnaît
    # le bureau au dock, en bas au milieu, par le drapeau vert, jaune et rouge de
    # Services. L'écran de connexion et les consoles ne l'ont pas.
    python3 - "$@" <<'PY'
import sys
from PIL import Image, ImageChops, ImageStat
img = Image.open(sys.argv[1]).convert("RGB")
petit = img.resize((320, 200))
couleurs = len(petit.getcolors(1 << 16) or [])
l, h = img.size
dock = list(img.crop((int(l * .3), int(h * .9), int(l * .7), int(h * .99))).getdata())
part = lambda test: sum(1 for p in dock if test(*p)) / len(dock)
vert = part(lambda r, g, b: g - r > 60 and g - b > 30)
jaune = part(lambda r, g, b: r > 220 and g > 170 and b < 110)
rouge = part(lambda r, g, b: r > 190 and g < 60 and b < 70)
print(f"{sys.argv[1]} : {couleurs} couleurs, dock vert {vert:.1%}, jaune {jaune:.1%}, rouge {rouge:.1%}")
if couleurs < 200 or min(vert, jaune, rouge) < 0.003:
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
bureau_ok "$OUT/bureau.png"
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
python3 - "$OUT/ecran-connexion.png" <<'PY'
import sys
from PIL import Image
image = Image.open(sys.argv[1]).convert("RGB").resize((320, 200))
px = list(image.getdata())
chauds = sum(1 for r, g, b in px if r - b > 30) / len(px)
# En session, la barre du haut est brun foncé ; à la connexion, elle laisse voir le fond
barre = list(image.crop((60, 1, 120, 6)).getdata())
clarte = sum(sum(p) for p in barre) / (3 * len(barre))
print(f"Écran de connexion : {chauds:.0%} de tons chauds, barre du haut {clarte:.0f}/255")
if clarte < 80:
    sys.exit("ÉCHEC : connexion automatique alors que « noautologin » est demandé")
if chauds < 0.6:
    sys.exit("ÉCHEC : l'écran de connexion n'a pas le fond de TérangaOS")
PY

# --- 2 bis. Installateur avec un disque de 40 Go --------------------------
# L'installateur doit s'ouvrir avec les droits administrateur et voir le disque
# (sinon : « pas assez d'espace disque », « pas des droits administrateur »).
echo "== Installateur (disque de 40 Go)"
qemu-img create -q -f qcow2 "$WORK/disque.qcow2" 40G
rm -f "$WORK/mon"
qemu-system-x86_64 "${ACCEL[@]}" -m 4096 -smp 2 -cdrom "$ISO" \
    -drive file="$WORK/disque.qcow2",if=virtio,format=qcow2 \
    -kernel "$WORK/vmlinuz" -initrd "$WORK/initrd.img" \
    -append "boot=live components username=teranga hostname=terangaos locales=fr_FR.UTF-8 keyboard-layouts=fr terangaos.test-installateur console=ttyS0,115200 systemd.journald.forward_to_console=1" \
    -vga std -display none -serial "file:$OUT/console-installateur.log" \
    -monitor "unix:$WORK/mon,server,nowait" -no-reboot &
QEMU=$!
sleep $((ATTENTE / 3 + 150))
capture "$WORK/mon" "$OUT/installateur.png"
kill "$QEMU" 2>/dev/null || true
wait "$QEMU" 2>/dev/null || true
grep -aiE "calamares|pkexec|polkit" "$OUT/console-installateur.log" | sed 's/\x1b\[[0-9;]*m//g' | tail -n 25 || true
python3 - "$OUT/installateur.png" <<'PY'
import sys
from PIL import Image
# Contenu de la fenêtre de l'installateur, sans le fond d'écran
img = Image.open(sys.argv[1]).convert("RGB").resize((320, 200)).crop((84, 45, 282, 180))
px = list(img.getdata())
# Les erreurs d'exigences de Calamares sont des bandeaux rose saumon
rose = sum(1 for r, g, b in px if r > 220 and 120 < g < 190 and 110 < b < 180) / len(px)
print(f"Installateur : {rose:.1%} de bandeaux d'erreur")
if rose > 0.02:
    sys.exit("ÉCHEC : l'installateur signale des exigences non remplies")
PY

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
