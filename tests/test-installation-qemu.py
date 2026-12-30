#!/usr/bin/env python3
"""TérangaOS — test d'installation complète dans QEMU.

Démarre l'ISO avec un disque vide, parcourt l'installateur Calamares au
clavier et à la souris comme un utilisateur, attend la fin de la copie, puis
démarre le système installé sans l'ISO.

Usage : tests/test-installation-qemu.py <iso> <dossier_captures> [bios|uefi]
Variables d'environnement :
  DISQUE=virtio|sata|sas  contrôleur du disque (virtio par défaut ; sata et sas donnent /dev/sda)
  INTERNET=oui|non        par défaut : non, comme sur un ordinateur pas encore connecté
  PARCOURS=droit|retour|sans-chargeur|a-cote
                          retour : revient à la page du disque avant de continuer
                          sans-chargeur : aucun disque choisi pour GRUB (BIOS)
                          a-cote : installe à côté de Windows, qui doit rester intact
  DISQUE_WINDOWS=<image>  disque de départ (voir tests/preparer-disque-windows.sh)
  MISE_A_JOUR=<dossier>   met à jour le système installé (voir tests/preparer-mise-a-jour.sh)
Dépendances : qemu-system-x86, qemu-utils, xorriso, ovmf, python3-pil.
"""
import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import wave

from PIL import Image, ImageChops, ImageStat

iso, sortie, mode = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), (sys.argv[3:] or ["uefi"])[0]
os.makedirs(sortie, exist_ok=True)
travail = tempfile.mkdtemp()
disque = f"{travail}/disque.qcow2"
DISQUE = os.environ.get("DISQUE", "virtio")
INTERNET = os.environ.get("INTERNET", "non") == "oui"
PARCOURS = os.environ.get("PARCOURS", "droit")
CONTROLEUR = {"virtio": ["-device", "virtio-blk-pci,drive=systeme,bootindex=1"],
              "sata": ["-device", "ide-hd,drive=systeme,bus=ide.0,bootindex=1"],
              "sas": ["-device", "mptsas1068,id=sas", "-device", "scsi-hd,drive=systeme,bus=sas.0,bootindex=1"]}[DISQUE]
NOM_DISQUE = "/dev/vda" if DISQUE == "virtio" else "/dev/sda"


class Machine:
    def __init__(self, nom, options):
        self.nom = nom
        kvm = ["-accel", "kvm", "-cpu", "host"] if os.access("/dev/kvm", os.W_OK) else ["-accel", "tcg"]
        self.qmp_chemin, self.agent_chemin = f"{travail}/{nom}.qmp", f"{travail}/{nom}.qga"
        commande = [
            "qemu-system-x86_64", *kvm, "-machine", "q35", "-m", "4096", "-smp", "2", "-vga", "std", "-display", "none",
            "-device", "qemu-xhci", "-device", "usb-tablet",
            "-drive", f"file={disque},if=none,id=systeme,format=qcow2", *CONTROLEUR,
            "-qmp", f"unix:{self.qmp_chemin},server,nowait",
            "-chardev", f"socket,path={self.agent_chemin},server=on,wait=off,id=qga",
            "-device", "virtio-serial", "-device", "virtserialport,chardev=qga,name=org.qemu.guest_agent.0",
            "-audiodev", f"wav,id=son,path={travail}/{nom}.wav",  # ce que l'ordinateur ferait entendre
            "-device", "intel-hda", "-device", "hda-output,audiodev=son",
            "-serial", f"file:{sortie}/console-{nom}.log", *options]
        if mode == "uefi":
            vars_ = f"{travail}/vars.fd"
            if not os.path.exists(vars_):
                shutil.copy("/usr/share/OVMF/OVMF_VARS_4M.fd", vars_)
            commande += ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
                         "-drive", f"if=pflash,format=raw,file={vars_}"]
        self.processus = subprocess.Popen(commande)
        for _ in range(50):
            time.sleep(0.2)
            if os.path.exists(self.qmp_chemin):
                break
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(self.qmp_chemin)
        self.f = self.s.makefile("rw")
        self.f.readline()
        self.qmp("qmp_capabilities")

    def qmp(self, commande, **arguments):
        self.f.write(json.dumps({"execute": commande, "arguments": arguments}) + "\n")
        self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "return" in r:
                return r["return"]
            if "error" in r:
                raise RuntimeError(f"{commande} : {r['error']}")

    def capture(self, nom):
        ppm = f"{travail}/c.ppm"
        self.qmp("screendump", filename=ppm)
        time.sleep(1)
        image = Image.open(ppm).convert("RGB")
        image.save(f"{sortie}/{nom}.png")
        print("capture", nom, image.size, flush=True)
        return image

    def touche(self, touches):
        self.qmp("send-key", keys=[{"type": "qcode", "data": t} for t in touches.split("-")])
        time.sleep(0.15)

    def ecrire(self, texte):
        # Lettres placées au même endroit en AZERTY et en QWERTY seulement
        assert not set(texte) & set("aqzwm"), texte
        for c in texte:
            self.touche(c)

    def clic(self, x, y, largeur=1280, hauteur=800):
        self.qmp("input-send-event", events=[
            {"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / largeur)}},
            {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / hauteur)}}])
        time.sleep(0.4)
        for bas in (True, False):
            self.qmp("input-send-event", events=[{"type": "btn", "data": {"down": bas, "button": "left"}}])
            time.sleep(0.15)
        time.sleep(1)

    def agent(self, commande, delai=60):
        """Exécute une commande dans la machine (agent invité QEMU, droits root)."""
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(15)
        s.connect(self.agent_chemin)
        f = s.makefile("rw")

        def demander(nom, **arguments):
            f.write(json.dumps({"execute": nom, "arguments": arguments}) + "\n")
            f.flush()
            r = json.loads(f.readline())
            if "error" in r:
                raise RuntimeError(r["error"])
            return r["return"]

        pid = demander("guest-exec", path="/bin/sh", arg=["-c", commande], **{"capture-output": True})["pid"]
        for _ in range(delai):
            etat = demander("guest-exec-status", pid=pid)
            if etat["exited"]:
                s.close()
                texte = base64.b64decode(etat.get("out-data", "")) + base64.b64decode(etat.get("err-data", ""))
                return etat.get("exitcode", -1), texte.decode(errors="replace")
            time.sleep(1)
        s.close()
        return -1, "délai dépassé"

    def attendre_agent(self, delai):
        fin = time.time() + delai
        while time.time() < fin:
            try:
                return self.agent("echo pret")
            except (OSError, RuntimeError, ValueError) as e:
                erreur = repr(e)
                time.sleep(5)
        self.capture(f"{self.nom}-sans-reponse")
        print(erreur)
        console = open(f"{sortie}/console-{self.nom}.log", errors="replace").read()
        print("\n".join(x for x in console.splitlines() if "qemu" in x.lower() or "agent" in x.lower()), console[-1500:])
        raise SystemExit(f"ÉCHEC ({self.nom}) : le système ne répond pas après {delai} s")

    def arreter(self):
        try:
            self.qmp("quit")
        except (OSError, ValueError, RuntimeError):
            pass
        self.processus.wait(30)


if os.environ.get("DISQUE_WINDOWS"):
    subprocess.run(["qemu-img", "convert", "-O", "qcow2", os.environ["DISQUE_WINDOWS"], disque], check=True)
else:
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disque, "25G"], check=True)
subprocess.run(["xorriso", "-osirrox", "on", "-indev", iso, "-extract", "/live/vmlinuz", f"{travail}/vmlinuz",
                "-extract", "/live/initrd.img", f"{travail}/initrd.img"], check=True, capture_output=True)
RESEAU = ["-nic", "user,model=virtio-net-pci"] if INTERNET else ["-nic", "none"]
MISE_A_JOUR = os.environ.get("MISE_A_JOUR", "")
JOURNAL = "/root/.cache/calamares/session.log"
MOT_DE_PASSE = "fleuvebruntortueverte"
print(f"== Installation complète ({mode}, disque {DISQUE}, {'avec' if INTERNET else 'sans'} Internet, parcours {PARCOURS})", flush=True)

m = Machine("live", [*RESEAU, "-cdrom", iso, "-kernel", f"{travail}/vmlinuz", "-initrd", f"{travail}/initrd.img",
                     "-append", "boot=live components username=teranga hostname=terangaos locales=fr_FR.UTF-8 "
                                "keyboard-layouts=fr terangaos.test-installateur console=ttyS0,115200"])
m.attendre_agent(240)
if os.environ.get("HOOKS_A_ESSAYER"):  # mise au point : essaie des hooks sur une ISO déjà construite
    for hook in os.environ["HOOKS_A_ESSAYER"].split():
        contenu = open(hook).read()
        for k in range(0, len(contenu), 3000):
            bloc = base64.b64encode(contenu[k:k + 3000].encode()).decode()
            m.agent(f"echo {bloc} | base64 -d >> /tmp/{os.path.basename(hook)}")
        print(m.agent(f"bash /tmp/{os.path.basename(hook)} 2>&1 | tail -5", 300)[1])
    print(m.agent("pkill calamares; sleep 2; systemd-run --machine=teranga@.host --user teranga-installer", 30))
for _ in range(60):
    if m.agent(f"grep -q 'All requirements have been checked' {JOURNAL}")[0] == 0:
        break
    time.sleep(3)
else:
    m.capture(f"{mode}-0-bloque")
    raise SystemExit("ÉCHEC : l'installateur ne s'est pas ouvert")
time.sleep(12)
m.agent("pkill -f teranga-welcome")  # l'Accueil peut s'ouvrir devant l'installateur
time.sleep(2)
m.capture(f"{mode}-1-bienvenue")
for nom in ("2-emplacement", "3-clavier", "4-partitions"):
    m.touche("alt-s")
    time.sleep(8)
    m.capture(f"{mode}-{nom}")
m.clic(390, 233)  # « Effacer le disque » ; avec un autre système, « Installer à côté »
time.sleep(3)
if PARCOURS == "a-cote":
    m.clic(956, 574 if mode == "uefi" else 565)  # la partition de Windows, à réduire
    time.sleep(3)
if PARCOURS == "sans-chargeur":
    m.clic(834, 699)  # « Emplacement du chargeur de démarrage » : dernier choix
    time.sleep(1)
    m.touche("end")
    m.touche("ret")
    time.sleep(2)
m.capture(f"{mode}-5-effacer")
m.touche("alt-s")
time.sleep(5)
if PARCOURS == "retour":  # l'utilisateur hésite : page précédente, puis suivante
    m.touche("alt-p")
    time.sleep(8)
    m.capture(f"{mode}-5-retour")
    m.touche("alt-s")
    time.sleep(5)
m.ecrire("testeur")
for _ in range(3):
    m.touche("tab")
m.ecrire(MOT_DE_PASSE)
m.touche("tab")
m.ecrire(MOT_DE_PASSE)
time.sleep(3)
m.capture(f"{mode}-6-utilisateurs")
m.touche("alt-s")
time.sleep(6)
m.capture(f"{mode}-7-resume")
m.touche("alt-i")
time.sleep(4)
m.touche("alt-i")
time.sleep(40)
m.capture(f"{mode}-8-copie")
if m.agent(f"grep -q 'Starting job' {JOURNAL}")[0]:
    raise SystemExit("ÉCHEC : la copie n'a pas commencé")
debut = time.time()
resultat = ""
while time.time() - debut < 1500 and not resultat:
    time.sleep(15)
    resultat = m.agent(f"grep -aoE 'completion: (succeeded|failed)' {JOURNAL}")[1].strip()
time.sleep(5)
m.capture(f"{mode}-9-fin")
print(f"{resultat or 'installation non terminée'} après {int(time.time() - debut)} s", flush=True)
if "succeeded" not in resultat:
    print(m.agent(f"grep -v libpwquality {JOURNAL} | tail -n 60")[1])
    raise SystemExit("ÉCHEC : l'installation ne s'est pas terminée")
print(m.agent(f"grep -aE 'QML component|KERNEL BUG|Kernel BUG|ckbcomp|No such file' {JOURNAL} | sort -u | head")[1])
print(m.agent(f"grep -aiE 'boot ?loader|grub|firmware' {JOURNAL} | grep -v 'ResetModel' | cut -c1-200 | tail -n 40")[1])
if mode == "bios" and m.agent(f"dd if={NOM_DISQUE} bs=446 count=1 2>/dev/null | grep -aq GRUB")[0]:
    raise SystemExit("ÉCHEC : le chargeur de démarrage n'a pas été écrit sur le disque")
m.agent("sync")
m.arreter()

print("== Démarrage du système installé, sans l'ISO", flush=True)
d = Machine("installe", RESEAU)
time.sleep(9)
d.capture(f"{mode}-demarrage")
d.attendre_agent(240)
time.sleep(40)
d.capture(f"{mode}-connexion")
d.touche("ret")
time.sleep(4)
d.capture(f"{mode}-connexion-mot-de-passe")
d.ecrire(MOT_DE_PASSE)
d.touche("ret")
time.sleep(45)
d.capture(f"{mode}-bureau")
# Aspect : fenêtres, menu rapide, calendrier, puis écran de verrouillage
d.touche("esc")
for nom, application in (("fichiers", "nautilus --new-window"), ("parametres", "gnome-control-center"),
                         ("terminal", "kgx -e fastfetch")):
    d.agent(f"systemd-run --machine=testeur@.host --user --setenv=WAYLAND_DISPLAY=wayland-0 {application}", 30)
    time.sleep(12)
    d.capture(f"{mode}-{nom}")
# Services Sénégal : les numéros d'urgence doivent s'afficher sans Internet
d.agent("systemd-run --machine=testeur@.host --user --unit=services --setenv=WAYLAND_DISPLAY=wayland-0 teranga-services", 30)
time.sleep(10)
d.capture(f"{mode}-services")
services_ouvert = d.agent("systemd-run --machine=testeur@.host --user --pipe --wait systemctl --user is-active services 2>/dev/null", 30)[1].strip()
d.agent("systemd-run --machine=testeur@.host --user --wait systemctl --user stop services", 30)
# Atelier, puis barre des tâches en bas : elle doit remplacer le dock sans erreur
d.agent("systemd-run --machine=testeur@.host --user --unit=atelier --setenv=WAYLAND_DISPLAY=wayland-0 teranga-atelier", 30)
time.sleep(10)
d.capture(f"{mode}-atelier")
atelier_ouvert = d.agent("systemd-run --machine=testeur@.host --user --pipe --wait systemctl --user is-active atelier 2>/dev/null", 30)[1].strip()
d.agent("systemd-run --machine=testeur@.host --user --wait systemctl --user stop atelier", 30)
d.agent("runuser -u testeur -- sh -c 'echo bas > ~/.config/terangaos/disposition'")
time.sleep(4)
bas = d.capture(f"{mode}-barre-en-bas")
barre_ok = max(bas.crop((1000, 750, 1270, 790)).convert("RGB").resize((1, 1)).getpixel((0, 0))) < 90
d.agent("runuser -u testeur -- sh -c 'echo gauche > ~/.config/terangaos/disposition'")
time.sleep(3)
# Guide consultable sans Internet : il doit rester ouvert, puis se fermer
d.agent("systemd-run --machine=testeur@.host --user --unit=guide --setenv=WAYLAND_DISPLAY=wayland-0 teranga-guide reseau", 30)
time.sleep(12)
d.capture(f"{mode}-guide")
guide_ouvert = d.agent("systemd-run --machine=testeur@.host --user --pipe --wait systemctl --user is-active guide 2>/dev/null", 30)[1].strip()
d.touche("alt-f4")
time.sleep(2)
d.touche("meta_l-s")
time.sleep(4)
d.capture(f"{mode}-menu-rapide")
d.touche("esc")
time.sleep(2)
d.touche("meta_l-v")
time.sleep(4)
d.capture(f"{mode}-calendrier")
d.touche("esc")
d.agent("loginctl lock-sessions")
time.sleep(6)
d.touche("shift")  # rallume l'écran sans quitter l'heure
time.sleep(1)
d.capture(f"{mode}-verrouillage")
d.touche("ret")
time.sleep(4)
d.capture(f"{mode}-verrouillage-mot-de-passe")
d.ecrire(MOT_DE_PASSE)
d.touche("ret")
time.sleep(8)
d.capture(f"{mode}-deverrouille")
print(d.agent("systemd-run --machine=testeur@.host --user --pipe --wait sh -c 'gsettings set org.gnome.desktop.interface color-scheme default; "
              "sleep 2; gsettings get org.gnome.desktop.interface color-scheme; ls -l ~/.config/gtk-4.0/gtk.css'", 30)[1])
time.sleep(4)
d.capture(f"{mode}-clair-bascule")  # la fenêtre déjà ouverte doit changer aussi
d.touche("alt-f4")
time.sleep(4)
d.capture(f"{mode}-clair")
d.agent("systemd-run --machine=testeur@.host --user --setenv=WAYLAND_DISPLAY=wayland-0 nautilus --new-window /usr", 30)
time.sleep(12)
# Fenêtre agrandie : elle ne doit pas passer sous le dock (bande visible à sa gauche)
BANDE = (1, 80, 8, 760)
avant = d.capture(f"{mode}-clair-fichiers").crop(BANDE)
d.touche("meta_l-up")
time.sleep(4)
apres = d.capture(f"{mode}-agrandie").crop(BANDE)
fenetre_ok = max(ImageStat.Stat(ImageChops.difference(avant, apres)).mean) < 6
SESSION = "systemd-run --machine=testeur@.host --user --pipe --wait "
print(d.agent(SESSION + "wpctl get-volume @DEFAULT_AUDIO_SINK@; " + SESSION +
              "pw-play /usr/share/sounds/freedesktop/stereo/service-login.oga; nmcli device; nmcli general", 60)[1])
print(d.agent("journalctl -b --no-pager | grep -i 'RTKit error' | head -5")[1])  # pour information
CONTROLES = {
    "identité TérangaOS": "grep -q '^NAME=\"TérangaOS\"' /etc/os-release",
    "système sur le disque": f"findmnt -n -o SOURCE / | grep -q {NOM_DISQUE}",
    "session ouverte avec le mot de passe": "loginctl list-sessions --no-legend | grep -q 'testeur.*seat0'",
    "bureau GNOME lancé": "pgrep -u testeur gnome-shell >/dev/null",
    "session déverrouillée": "loginctl show-session $(loginctl list-sessions --no-legend | awk '/testeur.*seat0/ {print $1}') "
                             "-p LockedHint | grep -q no",
    "écran de connexion TérangaOS sans erreur": "! journalctl -b _COMM=gnome-shell | grep 'TérangaOS Connexion :'",
    "couleurs des fenêtres": "test -e /home/testeur/.config/gtk-4.0/gtk.css",
    "rapport matériel": "runuser -u testeur -- teranga-check --materiel /tmp/r.md >/dev/null && grep -q '^- Processeur : .' /tmp/r.md",
    "dépôts contrib et non-free gardés": "grep -q '^deb .*trixie-security main contrib non-free' /etc/apt/sources.list",
    "capture Wireshark permise (cyber)": "! command -v dumpcap >/dev/null || runuser -u testeur -- dumpcap -D >/dev/null 2>&1",
    "services sénégalais": f"[ '{services_ouvert}' = active ]",
    "atelier": f"[ '{atelier_ouvert}' = active ]",
    "barre des tâches en bas": f"[ {barre_ok} = True ]",
    "extension sans erreur": "! journalctl -b _COMM=gnome-shell --no-pager | grep -A3 'JS ERROR' | grep terangaos",
    "fichiers .exe expliqués": "runuser -u testeur -- xdg-mime query default application/vnd.microsoft.portable-executable | grep -qx teranga-exe.desktop",
    "aucun fond d'écran Debian proposé": "[ \"$(ls /usr/share/gnome-background-properties)\" = terangaos.xml ]",
    "administration refusée sans mot de passe": "! id -nG testeur | grep -qw docker && ! runuser -u testeur -- sudo -n true 2>/dev/null",
    "pilotes vidéo": "ls /usr/lib/x86_64-linux-gnu/dri/iHD_drv_video.so /usr/lib/x86_64-linux-gnu/dri/i965_drv_video.so /usr/lib/x86_64-linux-gnu/dri/radeonsi_drv_video.so",
    "modes d'énergie": "systemctl is-enabled power-profiles-daemon",
    "Docker à la demande": "! systemctl is-enabled docker.service && { ! command -v dockerd || systemctl is-enabled docker.socket; }",
    "guide sans Internet": f"[ '{guide_ouvert}' = active ]",
    "tous les outils annoncés présents": "! teranga-check | grep MANQUANT",
    "AppArmor actif": "aa-enabled -q",
    "pare-feu actif": "firewall-cmd --state -q && ! firewall-cmd --zone=public --list-services | grep -qw ssh",
    "aucun port ouvert au réseau": "[ -z \"$(ss -tulnH | awk '{print $5}' | grep -vE '^(127\\.|\\[::1\\])' | grep -vE ':(68|546|5353)$')\" ]",
    "protocoles réseau rares désactivés": "! modprobe dccp 2>/dev/null && ! modprobe tipc 2>/dev/null",
    "mémoire des programmes protégée": "[ \"$(cat /proc/sys/kernel/yama/ptrace_scope)\" = 1 ]",
    "volume de départ": SESSION + "wpctl get-volume @DEFAULT_AUDIO_SINK@ | grep -q 'Volume: 0.70$'",
    "gestion du son en temps réel": "journalctl -b -u rtkit-daemon --no-pager | grep -q \"owned by '1000' RT\"",
    "clavier français": "grep -q 'XKBLAYOUT=\"\\?fr' /etc/default/keyboard",
    "aucun service en échec": "[ -z \"$(systemctl --failed --no-legend)\" ]",
    "shell zsh": "getent passwd testeur | grep -q zsh",
    "fuseau de Dakar": "[ \"$(readlink -f /etc/localtime)\" = \"$(readlink -f /usr/share/zoneinfo/Africa/Dakar)\" ]",
    "formats en français": ". /etc/default/locale; case \"${LC_TIME:-$LANG}\" in fr_*) ;; *) exit 1 ;; esac",
    "langue comprise par Python": "set -a; . /etc/default/locale; python3 -c 'import locale; "
                                  "locale.setlocale(locale.LC_ALL, \"\"); [locale.getlocale(c) for c in range(6)]'",
    "logo TérangaOS au démarrage": "cd /tmp && unmkinitramfs /boot/initrd.img-$(uname -r) i && "
                                   "cmp $(find i -name watermark.png) /usr/share/terangaos/branding/terangaos-plymouth.png",
    "espace d'échange": "[ -n \"$(swapon --show --noheadings | grep -v zram)\" ]",
    "installateur retiré": "! command -v calamares >/dev/null",
    "pas de connexion automatique": "! grep -qE '^AutomaticLoginEnable *= *true' /etc/gdm3/daemon.conf",
    "pas de sudo sans mot de passe": "! grep -rq NOPASSWD /etc/sudoers.d",
    "dépôts Debian": "grep -rqE 'deb.debian.org' /etc/apt/sources.list /etc/apt/sources.list.d",
}
if PARCOURS == "a-cote":
    # Ce mode ne crée pas de partition d'échange : la mémoire compressée (zram) suffit
    CONTROLES["espace d'échange"] = "[ -n \"$(swapon --show --noheadings)\" ]"
    CONTROLES |= {
        "Windows au menu de démarrage": "grep -q \"^menuentry 'Windows\" /boot/grub/grub.cfg",
        "documents de Windows intacts": "mkdir -p /mnt/w && mount -t ntfs-3g -o ro /dev/disk/by-label/Windows /mnt/w && "
                                        "cd /mnt/w/Users/Awa/Documents && sha256sum -c memoire.sha256",
        "démarrage de Windows gardé": "[ -n \"$(find /boot/efi/EFI/Microsoft -name bootmgfw.efi 2>/dev/null)\" ]" if mode == "uefi"
                                      else "mount -t ntfs-3g -o ro /dev/disk/by-label/Reserve /mnt && [ -f /mnt/bootmgr ]; r=$?; umount /mnt; exit $r",
    }
if INTERNET:
    CONTROLES["connexion Internet"] = "nmcli networking connectivity check | grep -qx full"
echecs = [] if fenetre_ok else ["fenêtre agrandie sous le dock"]
# Édition ia : les outils doivent servir à un compte ordinaire, sans Internet
if d.agent("grep -qE '^(ia|full)$' /etc/terangaos/variant")[0] == 0:
    U = "runuser -l testeur -c "
    CONTROLES["IA : PyTorch et Transformers"] = U + "'teranga-ia etat && /opt/terangaos/ai/bin/python -c \"import torch, transformers, langchain; assert torch.ones(3).sum() == 3\"'"
    CONTROLES["IA : Ollama répond"] = "systemctl is-active ollama && " + U + "'ollama list'"
    CONTROLES["IA : JupyterLab répond"] = (
        "systemd-run --uid=testeur --setenv=HOME=/home/testeur --unit=jup teranga-ia jupyter; "
        "for i in $(seq 40); do wget -qO /dev/null http://localhost:8888/login && break; sleep 1; done; "
        "wget -qO /dev/null http://localhost:8888/login; r=$?; systemctl stop jup; exit $r")
for nom, commande in CONTROLES.items():
    bon = d.agent(commande, 150 if nom.startswith("IA") else 60)[0] == 0
    print("  OK   " if bon else "  NON  ", nom, flush=True)
    if not bon:
        echecs.append(nom)
if echecs:
    if any(nom.startswith("IA") for nom in echecs):
        for nom in [n for n in echecs if n.startswith("IA")]:
            print(nom, d.agent(CONTROLES[nom], 150)[1][-1500:])
    print(d.agent("cat /etc/default/locale; ls -l /etc/localtime; systemctl --failed --no-legend; getent passwd testeur; "
                  "swapon --show; loginctl list-sessions; cat /etc/gdm3/daemon.conf | grep -v '^#'; cat /etc/fstab")[1])
    print(d.agent("runuser -u testeur -- teranga-check --materiel /tmp/r2.md 2>&1 | tail -40")[1])
    print(d.agent("dpkg-query -W os-prober; cat /etc/default/grub /etc/default/grub.d/*; lsblk -f; os-prober; grep -a '^menuentry' /boot/grub/grub.cfg; ls -R /boot/efi/EFI | head -30")[1])
    print(d.agent("journalctl -b _COMM=gnome-shell --no-pager | grep -A6 -iE 'TérangaOS|JS ERROR' | tail -n 60")[1])
    raise SystemExit(f"ÉCHEC : {', '.join(echecs)}")

if MISE_A_JOUR:
    print("== Mise à jour vers la version suivante", flush=True)
    subprocess.Popen([sys.executable, "-m", "http.server", "8765", "--directory", MISE_A_JOUR],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(d.agent("cat /etc/os-release | head -4; dpkg-query -W 'terangaos-*'; dpkg -V $(dpkg-query -W -f '${Package} ' 'terangaos-*')")[1])
    code, texte = d.agent(
        "set -e; export DEBIAN_FRONTEND=noninteractive; cd /tmp; "
        "wget -q http://10.0.2.2:8765/apt/terangaos-depot.deb; apt-get install -y ./terangaos-depot.deb; "
        "apt-get update; apt-cache policy terangaos-desktop; "
        "apt-get install -y --only-upgrade $(dpkg-query -W -f '${Package} ' 'terangaos-*')", 600)
    print(texte[-3500:])
    if code:
        raise SystemExit("ÉCHEC : la mise à jour ne s'est pas installée")
    attendue = open(f"{MISE_A_JOUR}/version").read().strip()
    d.agent("systemd-run --on-active=3 systemctl reboot")
    time.sleep(30)
    d.attendre_agent(240)
    time.sleep(40)
    d.capture(f"{mode}-apres-mise-a-jour")
    d.touche("ret")
    time.sleep(4)
    d.ecrire(MOT_DE_PASSE)
    d.touche("ret")
    time.sleep(45)
    d.capture(f"{mode}-apres-mise-a-jour-bureau")
    etat = d.agent(f"grep -qx 'VERSION_ID=\"{attendue}\"' /etc/os-release && grep -q '{attendue}' /etc/issue "
                   "&& loginctl list-sessions --no-legend | grep -q 'testeur.*seat0' "
                   "&& [ -z \"$(systemctl --failed --no-legend)\" ]; r=$?; head -4 /etc/os-release; cat /etc/issue; "
                   "dpkg-query -W 'terangaos-*'; systemctl --failed --no-legend; dpkg -V $(dpkg-query -W -f '${Package} ' 'terangaos-*'); exit $r")
    print(etat[1])
    if etat[0]:
        raise SystemExit("ÉCHEC : système incorrect après la mise à jour")
    import base64 as b64
    def voir(t, c, dl=60):
        r = d.agent(c, dl); print("####", t, "code", r[0], "\n" + r[1][-3000:], flush=True); return r
    def poser(chemin, texte):
        d.agent(f"echo {b64.b64encode(texte.encode()).decode()} | base64 -d > {chemin}; chmod 755 {chemin}")
    def session(t, texte, dl=60):
        poser("/tmp/etape.sh", "#!/bin/bash\n" + texte); return voir(t, SESSION + "/tmp/etape.sh", dl)
    ETAT = 'echo "style $(gsettings get org.gnome.desktop.interface color-scheme) theme $(gsettings get org.gnome.desktop.interface gtk-theme) memoire $(cat ~/.config/terangaos/theme-auto) heure $(date +%H:%M)"\n'
    voir("extension", "journalctl -b _COMM=gnome-shell --no-pager | grep -iE 'JS ERROR|terangaos' | tail -20; grep -c isRealInterface /usr/share/gnome-shell/extensions/terangaos-shell@terangaos.org/extension.js")
    # 90 : thème
    session("90 minuteur", ETAT + "systemctl --user list-timers --all --no-pager | grep teranga; systemctl --user show-environment | grep XDG_CURRENT")
    d.agent("timedatectl set-ntp false; timedatectl set-time '2026-12-30 17:59:30'")
    session("90 avant 18 h", "teranga-theme-engine --heure\n" + ETAT)
    time.sleep(75); session("90 apres 18 h (attendu sombre)", ETAT + "systemctl --user status teranga-theme.service --no-pager | tail -8"); d.capture("ctr-90-soir")
    session("90 choix clair le soir", "gsettings set org.gnome.desktop.interface color-scheme default; teranga-theme-engine --quiet\n" + ETAT)
    d.agent("timedatectl set-time '2026-12-31 05:59:30'"); time.sleep(75)
    session("90 choix garde a 6 h (clair)", ETAT)
    session("90 choix sombre le jour, garde", "gsettings set org.gnome.desktop.interface color-scheme prefer-dark; teranga-theme-engine --quiet\n" + ETAT)
    # 85 : economie de donnees, avec un pont comme celui de Docker et un nom avec « : »
    voir("85 preparation", "nmcli connection add type bridge ifname docker0 con-name docker0 ipv4.method manual ipv4.addresses 172.17.0.1/16 ipv6.method disabled bridge.stp no; nmcli connection up docker0; "
         "u=$(nmcli -t -f UUID,DEVICE connection show --active | grep -vE ':(lo|docker0)$' | head -1 | cut -d: -f1); nmcli connection modify $u connection.id 'Box:4G'; sleep 3; nmcli -t -f NAME,DEVICE connection show --active; ip route")
    M = 'nmcli -t -f NAME,UUID connection show | cat; for u in $(nmcli -t -f UUID connection show --active); do echo "$(nmcli -g connection.id,connection.metered connection show $u | tr "\\n" " ")"; done\n'
    session("85 activer", "teranga-data-saver toggle; echo code $?; teranga-data-saver status\n" + M)
    d.capture("ctr-85")
    session("85 desactiver", "teranga-data-saver toggle; echo code $?; teranga-data-saver status\n" + M)
    # 87 : debit
    poser("/tmp/debit.js", """const {GLib} = imports.gi;
const lire = f => new TextDecoder().decode(GLib.file_get_contents(f)[1]);
const src = lire('/usr/share/gnome-shell/extensions/terangaos-shell@terangaos.org/extension.js');
const f = n => src.match(new RegExp('^function ' + n + '\\\\([^]*?^}', 'm'))[0];
const net = new Function('GLib', 'readText', f('isRealInterface') + '\\n' + f('netBytes') + '\\nreturn netBytes();');
print(JSON.stringify(net(GLib, lire))); print(lire('/proc/net/dev'));
""")
    voir("87 debit", "ls -d /sys/class/net/*/device; gjs /tmp/debit.js")
    # 86 : terminal
    poser("/tmp/zshrc", open("config/includes.chroot/etc/skel/.zshrc").read())
    voir("86 terminal", "mkdir -p /tmp/z; cp /tmp/zshrc /tmp/z/.zshrc; chmod -R a+rX /tmp/z; for l in en_US.UTF-8 fr_SN.UTF-8; do runuser -u testeur -- env HOME=/home/testeur LANG=$l ZDOTDIR=/tmp/z zsh -ic 'echo LANG=$LANG; type ai update docs' 2>&1; done")
    # 89 : logo au clavier
    d.agent("pkill -f org.terangaos.Welcome; pkill -f teranga-welcome"); time.sleep(3)
    voir("89 avant", "ps -u testeur -o args | grep -iE 'welcome|accueil' | grep -v grep")
    d.touche("esc"); time.sleep(2); d.touche("ctrl-alt-tab"); time.sleep(3); d.capture("ctr-89-focus"); d.touche("ret"); time.sleep(12); d.capture("ctr-89-apres")
    voir("89 apres", "ps -u testeur -o args | grep -iE 'welcome|accueil' | grep -v grep")
    d.agent("pkill -f teranga-welcome"); time.sleep(3)
    # 88 : changement de definition
    d.capture("ctr-88-avant")
    session("88 definition", "gdctl show --modes | head -40; e=$(gdctl show | grep -oE 'Virtual-[0-9]+' | head -1); m=$(gdctl show --modes | grep -oE '1024x768@[0-9.]+' | head -1); echo $e $m; gdctl set --logical-monitor --primary --monitor $e --mode $m; echo code $?")
    time.sleep(10); d.capture("ctr-88-apres")
    voir("erreurs", "journalctl -b _COMM=gnome-shell --no-pager | grep -A6 -E 'JS ERROR|terangaos-shell' | tail -30; systemctl --failed --no-legend; dpkg -V terangaos-desktop")
    if d.agent(CONTROLES["langue comprise par Python"])[0]:
        raise SystemExit("ÉCHEC : langue du système après la mise à jour")
    print("  OK    mise à jour installée et session ouverte", flush=True)
d.arreter()
# Le son est-il vraiment sorti ? (un fichier vide ou à zéro = ordinateur muet)
try:
    with wave.open(f"{travail}/installe.wav") as son:
        niveau = max(son.readframes(son.getnframes()), default=0) if son.getnframes() else 0
except (EOFError, OSError, wave.Error):
    niveau = 0
print("  OK    son entendu" if niveau else "  NON   son entendu", flush=True)
if not niveau:
    raise SystemExit("ÉCHEC : aucun son")
shutil.rmtree(travail)
print(f"OK — installation complète validée ({mode})")
