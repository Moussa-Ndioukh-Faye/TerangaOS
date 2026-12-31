#!/bin/bash
# TérangaOS Serveur — essai complet dans une vraie machine Debian 13.
#
# Usage : tests/test-serveur.sh <image Debian 13 .qcow2> <uefi|bios> [dossier_journal]
#
# Transforme Debian, essaie chaque commande, casse volontairement des choses,
# met à jour vers une version plus récente, redémarre, puis revient à Debian.
# Prérequis : qemu-system-x86, qemu-utils, ovmf, cloud-image-utils, sshpass, python3, python3-yaml
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
IMAGE=$(realpath "$1") MODE=$2 JOURNAL=$(realpath -m "${3:-build/essai-serveur-$2}")
T=$(mktemp -d)
PORT=2222 REUSSIS=0
rm -rf "$JOURNAL"; mkdir -p "$JOURNAL"

fin() {
    [ ! -f "$T/pid" ] || kill "$(cat "$T/pid")" 2>/dev/null || true
    [ -z "${WEB:-}" ] || kill "$WEB" 2>/dev/null || true
    rm -rf "$T"
}
trap fin EXIT
ECHECS=()
# L'essai continue après une erreur : un seul passage les montre toutes
echec() { ECHECS+=("$*"); echo "[ÉCHEC] $*"; }
arret() {
    echo "[ARRÊT] $*"
    tail -40 "$JOURNAL/console.log"
    exit 1
}

# --- Machine -----------------------------------------------------------------
ssh-keygen -q -t ed25519 -N '' -f "$T/cle"
OPTIONS=(-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5)
ssh_() { ssh "${OPTIONS[@]}" -i "$T/cle" -o BatchMode=yes -p "$PORT" admin@127.0.0.1 "$@"; }
sudo_() { ssh_ "sudo bash -c $(printf %q "$1")"; }

cat > "$T/user-data" <<EOF
#cloud-config
hostname: ndar
users:
  - name: admin
    sudo: ALL=(ALL) NOPASSWD:ALL
    shell: /bin/bash
    lock_passwd: false
    plain_text_passwd: essai-1234
    ssh_authorized_keys: ["$(cat "$T/cle.pub")"]
ssh_pwauth: true
EOF
echo '{}' > "$T/meta-data"
cloud-localds "$T/seed.img" "$T/user-data" "$T/meta-data"
qemu-img create -q -f qcow2 -b "$IMAGE" -F qcow2 "$T/disque.qcow2" 20G

demarrer() {
    local firmware=()
    if [ "$MODE" = uefi ]; then
        [ -f "$T/vars.fd" ] || cp /usr/share/OVMF/OVMF_VARS_4M.ms.fd "$T/vars.fd"
        # Secure Boot actif : seul le chargeur signé de Debian peut démarrer
        # shellcheck disable=SC2054  # virgules attendues par QEMU
        firmware=(-machine q35,smm=on -global driver=cfi.pflash01,property=secure,value=on
            -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd
            -drive "if=pflash,format=raw,file=$T/vars.fd")
    fi
    qemu-system-x86_64 -enable-kvm -cpu host -m 4096 -smp 2 -display none -daemonize -pidfile "$T/pid" \
        "${firmware[@]}" -serial "file:$JOURNAL/console-$1.log" \
        -drive "file=$T/disque.qcow2,if=virtio" -drive "file=$T/seed.img,if=virtio,format=raw" \
        -nic "user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:$PORT-:22,hostfwd=tcp:127.0.0.1:8080-:80,hostfwd=tcp:127.0.0.1:9000-:9000"
    ln -sf "console-$1.log" "$JOURNAL/console.log"
    attendre
}
attendre() {
    for _ in $(seq 60); do ! ssh_ true 2>/dev/null || return 0; sleep 3; done
    arret "la machine ne répond pas en SSH"
}
redemarrer() {
    local avant
    avant=$(ssh_ cat /proc/sys/kernel/random/boot_id)
    ssh_ sudo reboot 2>/dev/null || true
    for _ in $(seq 60); do
        sleep 3
        [ "$(ssh_ cat /proc/sys/kernel/random/boot_id 2>/dev/null || echo "$avant")" = "$avant" ] || return 0
    done
    arret "la machine n'a pas redémarré"
}

# --- Vérifications -------------------------------------------------------------
titre() { echo; echo "=== $*"; }
ok() { REUSSIS=$((REUSSIS + 1)); echo "[OK] $*"; }
# verifie <description> <commande lancée en administrateur>
verifie() { if sudo_ "set -o pipefail; $2" >"$JOURNAL/derniere.log" 2>&1; then ok "$1"; else cat "$JOURNAL/derniere.log"; echec "$1"; fi; }
refuse() { if sudo_ "$2" >"$JOURNAL/derniere.log" 2>&1; then cat "$JOURNAL/derniere.log"; echec "$1 (aurait dû échouer)"; else ok "$1"; fi; }
montre() { verifie "$1" "$2"; sed 's/^/    /' "$JOURNAL/derniere.log" | tail -"${3:-30}"; }
# Répond comme une personne devant un vrai terminal
terminal() { python3 tests/terminal-ssh.py "$T/cle" "$PORT" "$@" >"$JOURNAL/terminal.log" 2>&1; }

# --- Site d'essai : deux versions du paquet, servies à la machine --------------
VERSION=$(tr -d '[:space:]' < serveur/VERSION)
NOUVELLE=99.0
for v in "$VERSION" "$NOUVELLE"; do
    VERSION=$v serveur/construire-deb.sh "$T/web/$v" >/dev/null
    sed -e "s/^VERSION=.*/VERSION=$v/" -e "s|^BASE=.*|BASE=http://10.0.2.2:8000/$v|" site/public/serveur.sh > "$T/web/$v/serveur.sh"
done
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$T/web" >/dev/null 2>&1 & WEB=$!
installation="wget -qO- http://10.0.2.2:8000/$VERSION/serveur.sh"

titre "Debian 13 d'origine ($MODE)"
demarrer origine
ssh_ 'cloud-init status --wait' >/dev/null || true
montre "Debian 13" 'grep PRETTY_NAME /etc/os-release; cat /etc/debian_version'
sudo_ 'command -v wget >/dev/null || (apt-get update -qq && apt-get install -y -qq wget)' >/dev/null
[ "$MODE" != uefi ] || montre "Secure Boot actif" 'od -An -tx1 /sys/firmware/efi/efivars/SecureBoot-* | grep "01$"'
sudo_ 'cp /etc/issue /root/issue; cp /etc/motd /root/motd; cp /usr/lib/os-release /root/os-release; ss -Hlntu | awk "{print \$1,\$5}" | sort > /root/ports; echo témoin > /home/admin/fichier; chown admin: /home/admin/fichier'

titre "Transformation"
montre "Vérification sans rien changer" "$installation | bash -s -- --verifier"
verifie "Rien n'a changé" 'cmp /etc/os-release /root/os-release && ! dpkg -s terangaos-serveur'
sudo_ "sed -i 's/VERSION_ID=\"13\"/VERSION_ID=\"12\"/' /usr/lib/os-release"
refuse "Debian 12 refusé" "$installation | bash -s -- --oui"
sudo_ 'cp /root/os-release /usr/lib/os-release'
refuse "Sans accord ni terminal : refusé" "$installation | setsid bash"
# Paquet modifié en chemin
cp "$T/web/$VERSION/SHA256SUMS" "$T/sommes"
sed -i 's/^......../00000000/' "$T/web/$VERSION/SHA256SUMS"
refuse "Paquet modifié refusé" "$installation | bash -s -- --oui"
cp "$T/sommes" "$T/web/$VERSION/SHA256SUMS"
montre "Installation" "$installation | bash -s -- --oui" 25
verifie "Nom du système" "grep -q 'TérangaOS Serveur $VERSION' /etc/os-release && grep -q VERSION_CODENAME=trixie /etc/os-release && hostnamectl | grep 'TérangaOS Serveur'"
verifie "Aucun port ouvert ou fermé" 'ss -Hlntu | awk "{print \$1,\$5}" | sort | diff /root/ports -'
verifie "Fichiers gardés" 'grep -q témoin /home/admin/fichier'
verifie "Réglages du noyau appliqués" '[ "$(sysctl -n kernel.dmesg_restrict)$(sysctl -n net.ipv4.conf.all.accept_redirects)" = 10 ]'
verifie "Correctifs automatiques" 'apt-config dump | grep "Unattended-Upgrade \"1\"" && unattended-upgrade --dry-run -v | grep -i "origins"'
verifie "Relancer ne change rien" "$installation | bash -s -- --oui | grep 'dernière version'"
verifie "Paquet intact" 'dpkg -V terangaos-serveur && dpkg --audit | (! grep .)'

titre "Accueil et état"
terminal "exit"
sed 's/^/    /' "$JOURNAL/terminal.log"
if grep -q "Dalal ak diam" "$JOURNAL/terminal.log" && grep -q "Pare-feu" "$JOURNAL/terminal.log"; then ok "Accueil affiché à la connexion"; else echec "accueil absent"; fi
if grep -q "The programs included" "$JOURNAL/terminal.log"; then echec "texte de Debian encore affiché"; else ok "Texte de Debian remplacé"; fi
montre "État" 'teranga-serveur etat'
if ssh_ teranga-serveur etat >/dev/null; then ok "État sans droits d'administrateur"; else echec "État sans droits d'administrateur"; fi
verifie "État sans couleurs dans un fichier" 'teranga-serveur etat | (! grep "$(printf "\033")")'
if ssh_ teranga-serveur proteger >/dev/null 2>&1; then echec "proteger sans sudo"; else ok "Commande protégée : sudo exigé"; fi
refuse "Commande inconnue refusée" 'teranga-serveur nimporte'
verifie "Aide et manuel" 'teranga-serveur aide | grep sauvegarder && test -e /usr/share/man/man1/teranga-serveur.1.gz'

titre "Pare-feu"
sudo_ 'systemd-run -q --unit=essai9000 python3 -m http.server 9000'; sleep 2
if curl -sf -m 5 -o /dev/null http://127.0.0.1:9000/; then ok "Port 9000 joignable avant"; else echec "Port 9000 joignable avant"; fi
# Sans confirmation, l'administrateur ne doit pas rester dehors
terminal "sudo teranga-serveur proteger" "9000/tcp est utilisé=n" "Tapez oui=non" || true
sed 's/^/    /' "$JOURNAL/terminal.log" | tail -12
verifie "Sans confirmation : pare-feu désactivé" 'ufw status | grep inactive'
terminal "sudo teranga-serveur proteger" "9000/tcp est utilisé=n" "Tapez oui=oui" || echec "proteger"
sed 's/^/    /' "$JOURNAL/terminal.log" | tail -12
verifie "Confirmé : pare-feu actif" 'ufw status | grep "Status: active" && ufw status | grep "^22/tcp.*ALLOW"'
verifie "Pas de retour en arrière programmé" '! systemctl is-active teranga-retour.timer'
if ssh_ true; then ok "SSH toujours joignable"; else echec "SSH toujours joignable"; fi
if curl -sf -m 5 -o /dev/null http://127.0.0.1:9000/; then echec "le port 9000 est encore ouvert"; else ok "Port 9000 fermé"; fi
verifie "fail2ban surveille SSH" 'sleep 3; fail2ban-client status sshd'
# Le réseau simulé n'a qu'une adresse : bloquer l'attaquant nous bloque aussi.
# La machine note le blocage, puis le lève toute seule.
cat > "$T/deblocage" <<'S'
for _ in $(seq 90); do
    if fail2ban-client status sshd | grep 'Currently banned:.*[1-9]'; then touch /root/bloque; sleep 2; nft list ruleset > /root/regles 2>&1; sleep 45; break; fi
    sleep 1
done
fail2ban-client unban --all
S
ssh_ 'sudo tee /root/deblocage.sh >/dev/null' < "$T/deblocage"
sudo_ 'systemd-run -q --unit=essai-deblocage bash /root/deblocage.sh'
par_mot_de_passe() {  # par_mot_de_passe <mot de passe> <commande>
    sshpass -p "$1" ssh "${OPTIONS[@]}" -o PubkeyAuthentication=no -o NumberOfPasswordPrompts=1 -p "$PORT" admin@127.0.0.1 "$2"
}
for _ in 1 2 3 4 5 6 7; do par_mot_de_passe faux true 2>/dev/null || true; done
bloque=non
for _ in $(seq 30); do
    if ! ssh_ true 2>/dev/null; then bloque=oui; break; fi
    sleep 1
done
if [ "$bloque" = oui ]; then ok "Attaque par mots de passe bloquée"; else echec "attaque SSH non bloquée"; fi
attendre
verifie "Blocage noté par fail2ban" 'test -e /root/bloque'
verifie "Règle réellement posée dans le pare-feu" 'grep -A4 addr-set-sshd /root/regles | grep 10.0.2.2 && (! grep ERROR /var/log/fail2ban.log)'

titre "SSH par clé seulement"
if par_mot_de_passe essai-1234 true; then ok "Mot de passe accepté avant"; else echec "mot de passe refusé avant"; fi
sudo_ 'mv /home/admin/.ssh/authorized_keys /home/admin/cles'
if par_mot_de_passe essai-1234 'sudo teranga-serveur proteger --ssh-cles --oui' >"$JOURNAL/derniere.log" 2>&1; then echec "accepté sans clé"; fi
if grep -q "aucune clé SSH" "$JOURNAL/derniere.log"; then ok "Sans clé : refus, aucune porte fermée"; else echec "message attendu : aucune clé SSH"; fi
par_mot_de_passe essai-1234 'sudo mv /home/admin/cles /home/admin/.ssh/authorized_keys'
montre "SSH par clé" 'SUDO_USER=admin teranga-serveur proteger --ssh-cles --oui'
if par_mot_de_passe essai-1234 true 2>/dev/null; then echec "mot de passe encore accepté"; else ok "Mot de passe refusé après"; fi
if ssh_ true; then ok "La clé fonctionne"; else echec "la clé ne marche plus"; fi

titre "Services"
# nginx applique ses réglages juste après la commande : on lui laisse une seconde
page() { sleep 1; curl -s -m 10 --retry 3 --retry-connrefused -H 'Host: ecole.sn' "http://127.0.0.1:8080/$1"; }
montre "Web : ajout" 'teranga-serveur ajouter web' 3
montre "Site : création" 'teranga-serveur site ecole.sn'
if page '' | grep 'ecole.sn est en ligne' >/dev/null; then ok "Site joignable à travers le pare-feu"; else echec "site injoignable"; fi
sudo_ 'echo secret > /srv/sites/ecole.sn/.env'
if page .env | grep secret >/dev/null; then echec "fichier caché servi"; else ok "Fichier caché non servi"; fi
sudo_ 'echo ma-page > /srv/sites/ecole.sn/index.html; teranga-serveur site ecole.sn'
if page '' | grep ma-page >/dev/null; then ok "Recréer un site garde ses fichiers"; else echec "page remplacée"; fi
refuse "Nom de site dangereux refusé" "teranga-serveur site '../../etc'"
montre "Base : ajout" 'teranga-serveur ajouter base' 3
verifie "PostgreSQL répond" "cd /; sudo -u postgres psql -qc 'create table eleves(nom text)' -c \"insert into eleves values ('Awa')\""
verifie "PostgreSQL fermé au réseau" 'ss -Hlnt | grep 5432 | (! grep -vE "127.0.0.1|\[::1\]")'
montre "Fichiers : ajout" 'teranga-serveur ajouter fichiers' 5
verifie "Accès pour une personne" 'printf "awa-1234\nawa-1234\n" | teranga-serveur acces awa'
verifie "awa n'entre pas sur le serveur" 'getent passwd awa | grep nologin'
refuse "Nom de personne incorrect refusé" "teranga-serveur acces 'Awa Fall'"
verifie "Client de partage installé" 'apt-get install -y -qq smbclient'
verifie "Dépôt et lecture d'un fichier" 'cd /tmp; echo bonjour > note.txt; smbclient //127.0.0.1/partage -U awa%awa-1234 -c "put note.txt" && grep -q bonjour /srv/partage/note.txt'
refuse "Mauvais mot de passe refusé" 'smbclient //127.0.0.1/partage -U awa%faux -c ls'
refuse "Partage sans compte refusé" 'smbclient //127.0.0.1/partage -N -c ls'
verifie "Partage fermé à Internet" 'ufw status | grep "^445/tcp" | (! grep Anywhere) && ufw status | grep "445/tcp.*192.168.0.0/16"'
montre "Conteneurs : ajout" 'teranga-serveur ajouter conteneurs' 5
verifie "Docker et Compose" 'docker info | grep "Logging Driver: local" && docker compose version'
verifie "Un conteneur démarre" 'docker run --rm hello-world | grep "Hello from Docker"'
refuse "Service inconnu refusé" 'teranga-serveur ajouter ../../../etc/passwd'
montre "Liste des services" 'teranga-serveur services'
verifie "Les quatre sont présents" '[ "$(teranga-serveur services | grep -c "\[OK\]")" = 4 ]'

titre "Applications : git push"
# Projets d'essai, un par langage
P=$T/projets; mkdir -p "$P"/{vitrine,boutique,notes,lycee,paie,react,perso}
echo '<h1>vitrine v1</h1>' > "$P/vitrine/index.html"; echo secret > "$P/vitrine/.env"
cat > "$P/boutique/package.json" <<'S'
{"name":"boutique","version":"1.0.0","scripts":{"start":"node serveur.js"}}
S
cat > "$P/boutique/serveur.js" <<'S'
const http = require("http");
if (process.env.PANNE) process.exit(1);
http.createServer((q, r) => r.end(`boutique v1 message=${process.env.MESSAGE || "vide"} uid=${process.getuid()}\n`)).listen(process.env.PORT, "0.0.0.0");
process.on("SIGTERM", () => process.exit(0));
S
printf 'flask\npsycopg[binary]\n' > "$P/notes/requirements.txt"
cat > "$P/notes/app.py" <<'S'
import os
import pathlib
import flask
import psycopg
app = flask.Flask(__name__)
@app.get("/")
def accueil():
    if "DATABASE_URL" not in os.environ:
        return "notes sans base"
    with psycopg.connect(os.environ["DATABASE_URL"]) as c:
        c.execute("create table if not exists visites(n int)")
        c.execute("insert into visites values (1)")
        n = c.execute("select count(*) from visites").fetchone()[0]
    pathlib.Path(os.environ["DOSSIER_DONNEES"], "trace.txt").write_text("gardé")
    return f"notes avec base visites={n}"
S
mkdir "$P/lycee/public"; echo '<?php echo "lycee php ", PHP_MAJOR_VERSION, extension_loaded("pdo_pgsql") ? " pgsql" : "";' > "$P/lycee/public/index.php"; echo '<?php echo "caché";' > "$P/lycee/secret.php"
mkdir -p "$P/paie/src/main/java"
cat > "$P/paie/src/main/java/Paie.java" <<'S'
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
public class Paie {
    public static void main(String[] a) throws Exception {
        HttpServer s = HttpServer.create(new InetSocketAddress(Integer.getInteger("server.port")), 0);
        s.createContext("/", e -> { byte[] b = "paie java".getBytes(); e.sendResponseHeaders(200, b.length); e.getResponseBody().write(b); e.close(); });
        s.start();
    }
}
S
cat > "$P/paie/pom.xml" <<'S'
<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>
<groupId>sn</groupId><artifactId>paie</artifactId><version>1</version>
<properties><maven.compiler.release>21</maven.compiler.release><project.build.sourceEncoding>UTF-8</project.build.sourceEncoding></properties>
<build><plugins><plugin><artifactId>maven-jar-plugin</artifactId><version>3.4.2</version>
<configuration><archive><manifest><mainClass>Paie</mainClass></manifest></archive></configuration></plugin></plugins></build></project>
S
cat > "$P/react/package.json" <<'S'
{"name":"react","version":"1.0.0","scripts":{"build":"mkdir -p dist && echo '<h1>page construite</h1>' > dist/index.html"}}
S
# Dockerfile du développeur, sans EXPOSE : le port vient de l'image de base
printf 'FROM nginx:stable-alpine\nRUN echo "page perso" > /usr/share/nginx/html/index.html\n' > "$P/perso/Dockerfile"
export GIT_SSH_COMMAND="ssh ${OPTIONS[*]} -i $T/cle-dev -o BatchMode=yes"
ssh-keygen -q -t ed25519 -N '' -C awa -f "$T/cle-dev"
pousser() {  # pousser <application> : envoie le projet et garde ce que voit le développeur
    git -C "$P/$1" init -q -b main 2>/dev/null || true
    git -C "$P/$1" add -A
    git -C "$P/$1" -c user.name=Awa -c user.email=awa@example.org commit -qm essai --allow-empty
    git -C "$P/$1" push "ssh://deploiement@127.0.0.1:$PORT/$1" HEAD:main >"$JOURNAL/push.log" 2>&1
}
voir() { curl -s -m 15 -H "Host: $1.sn" "http://127.0.0.1:8080/${2:-}"; }
# deploie <application> <texte attendu> <description>
deploie() {
    if pousser "$1" && sleep 1 && voir "$1" | grep -F "$2" >/dev/null; then
        ok "$3"; grep -E 'OK\]|==' "$JOURNAL/push.log" | sed 's/^/    /'
    else
        tail -40 "$JOURNAL/push.log"; voir "$1" | head -5; echec "$3"
    fi
}
montre "Création" 'teranga-serveur app creer vitrine vitrine.sn' 14
for a in boutique notes lycee paie react perso; do sudo_ "teranga-serveur app creer $a $a.sn" >/dev/null; done
if pousser vitrine; then echec "git push accepté sans clé"; else ok "git push refusé sans clé autorisée"; fi
refuse "Clé privée refusée" 'printf "%s\n" "-----BEGIN OPENSSH PRIVATE KEY-----" | teranga-serveur app cle'
ssh_ 'sudo teranga-serveur app cle' < "$T/cle-dev.pub" | grep 'awa peut déployer' >/dev/null && ok "Clé du développeur ajoutée" || echec "ajout de la clé"
dev() { ssh "${OPTIONS[@]}" -i "$T/cle-dev" -o BatchMode=yes -p "$PORT" deploiement@127.0.0.1 "$@"; }
if dev id >/dev/null 2>&1; then echec "le développeur a un terminal"; else ok "Pas de terminal pour le développeur"; fi
if dev "git-receive-pack '../../../etc'" </dev/null >/dev/null 2>&1; then echec "chemin dangereux accepté"; else ok "Chemin dangereux refusé"; fi
refuse "Le compte de déploiement ne peut rien d'autre" 'runuser -u deploiement -- sudo -n teranga-serveur app liste'
refuse "Le compte de déploiement ne peut pas lire les variables" 'runuser -u deploiement -- cat /var/lib/terangaos/apps/notes/variables'
deploie vitrine "vitrine v1" "Site statique"
if voir vitrine .env | grep secret >/dev/null; then echec "fichier .env servi"; else ok "Fichier .env non servi"; fi
deploie boutique "boutique v1 message=vide uid=1000" "Node.js, sans droits d'administrateur"
deploie notes "notes sans base" "Python (Flask)"
deploie lycee "lycee php 8 pgsql" "PHP, dossier public"
deploie react "page construite" "Site construit (React, Vue)"
deploie paie "paie java" "Java (Maven)"
deploie perso "page perso" "Dockerfile du projet"
if voir lycee secret.php | grep caché >/dev/null; then echec "fichier PHP hors de public servi"; else ok "PHP : seul le dossier public est servi"; fi
montre "Liste" 'teranga-serveur app liste'

refuse "Domaine déjà pris refusé" 'teranga-serveur app creer autre ecole.sn'

titre "Applications : sans coupure et retour arrière"
sed -i 's/boutique v1/boutique v2/' "$P/boutique/serveur.js"
# Un visiteur recharge la page sans arrêt pendant la mise en ligne
( : > "$T/visites"; while [ ! -e "$T/fini" ]; do curl -s -o /dev/null -m 5 -w '%{http_code}\n' -H 'Host: boutique.sn' http://127.0.0.1:8080/ >> "$T/visites" || true; sleep 0.05; done ) & VISITEUR=$!
deploie boutique "boutique v2" "Nouvelle version"
sleep 5; touch "$T/fini"; wait $VISITEUR
if grep -v '^200$' "$T/visites" | sort | uniq -c | grep .; then echec "visites perdues"; else ok "Aucune coupure sur $(wc -l < "$T/visites") visites"; fi
sed -i 's/boutique v2/boutique v3/; s/^if (process.env.PANNE).*/process.exit(1);/' "$P/boutique/serveur.js"
if pousser boutique; then echec "version cassée annoncée comme réussie"; else ok "Version cassée : git push signale l'échec"; fi
grep "L'ancienne reste en ligne" "$JOURNAL/push.log" | sed 's/^/    /'
if voir boutique | grep "boutique v2" >/dev/null; then ok "L'ancienne version reste en ligne"; else echec "site cassé par une mauvaise version"; fi
montre "Retour en arrière" 'teranga-serveur app revenir boutique'
sleep 1; if voir boutique | grep "boutique v1" >/dev/null; then ok "Version 1 de nouveau en ligne"; else echec "retour en arrière"; fi
git -C "$P/boutique" checkout -q HEAD~1 -- serveur.js; sed -i 's/boutique v2/boutique v4/' "$P/boutique/serveur.js"
deploie boutique "boutique v4" "Version corrigée après le retour"
verifie "Variable enregistrée" 'teranga-serveur app variable boutique "MESSAGE=Jërëjëf = merci"'
sleep 1; if voir boutique | grep "message=Jërëjëf = merci" >/dev/null; then ok "Variable lue par l'application"; else voir boutique; echec "variable"; fi
verifie "Valeur jamais affichée" 'teranga-serveur app variable boutique | grep -x MESSAGE && teranga-serveur app variable boutique | (! grep merci)'
refuse "Mauvais réglage refusé" 'teranga-serveur app variable boutique PANNE=1'
if voir boutique | grep "boutique v4" >/dev/null; then ok "L'application tient malgré le mauvais réglage"; else echec "application coupée par un réglage"; fi
sudo_ 'teranga-serveur app variable boutique PANNE=' >/dev/null

titre "Applications : base de données"
montre "Création de la base" 'teranga-serveur app base notes'
sleep 1; if voir notes | grep "notes avec base visites=" >/dev/null; then ok "L'application utilise sa base"; else voir notes | head; echec "base inaccessible"; fi
verifie "Fichiers gardés hors du conteneur" 'grep gardé /srv/apps/notes/trace.txt'
verifie "PostgreSQL reste fermé à l'extérieur" 'ss -Hlnt | grep 5432 | (! grep -vE "127.0.0.1|\[::1\]|172.31.250.1")'
refuse "Une application n'atteint pas la base d'une autre" 'docker exec $(docker ps -qf label=terangaos.app=notes) python -c "import os,psycopg; psycopg.connect(os.environ[\"DATABASE_URL\"].rsplit(\"/\",1)[0]+\"/postgres\")"'
refuse "Conteneurs injoignables sans passer par nginx" 'docker ps --format "{{.Ports}}" --filter label=terangaos.app | grep -E "0\.0\.0\.0|\[::\]"'
verifie "Déploiement depuis GitHub préparé" 'teranga-serveur app github vitrine > /root/github; grep "BEGIN OPENSSH PRIVATE KEY" /root/github && grep "git push --force deploiement@10.0.2.15:vitrine HEAD:main" /root/github && [ $(grep -c "^command=.*restrict" /var/lib/terangaos/deploiement/.ssh/authorized_keys) = 2 ]'
sudo_ "sed -n '/^name: Déployer/,/^3\\. /p' /root/github | sed '\$d'" > "$T/github.yml"
if python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))['jobs']['deployer']" "$T/github.yml"; then ok "Fichier GitHub Actions valide"; else echec "fichier GitHub Actions"; fi

titre "Gestes courants"
verifie "Journal d'un service" 'teranga-serveur journal web'
verifie "Relancer un service" 'teranga-serveur relancer web'
refuse "Configuration fausse : rien n'est relancé" 'echo "faux" > /etc/nginx/conf.d/faux.conf; teranga-serveur relancer web'
verifie "nginx tourne toujours" 'rm /etc/nginx/conf.d/faux.conf; systemctl is-active nginx'
montre "Place sur le disque" 'teranga-serveur place'

titre "Sauvegardes"
montre "Sauvegarde" 'teranga-serveur sauvegarder'
verifie "Lisible par l'administrateur seul" '[ "$(stat -c %a /var/backups/terangaos/*.tar.zst)" = 600 ]'
sudo_ 'rm -rf /srv/sites/ecole.sn; cd /; sudo -u postgres psql -qc "drop table eleves"'
montre "Restauration à part" 'teranga-serveur restaurer /var/backups/terangaos/*.tar.zst /root/retour'
verifie "Site retrouvé" 'grep ma-page /root/retour/srv/sites/ecole.sn/index.html && cp -a /root/retour/srv/sites/ecole.sn /srv/sites/'
verifie "Base retrouvée" 'cd /; cat /root/retour/bases/postgresql.sql | sudo -u postgres psql -q; sudo -u postgres psql -Atc "select nom from eleves" | grep -x Awa'
refuse "Restaurer par-dessus un dossier : refusé" 'teranga-serveur restaurer /var/backups/terangaos/*.tar.zst /etc'
verifie "Archives anciennes effacées, 7 gardées" 'for i in $(seq 8); do teranga-serveur sauvegarder >/dev/null; sleep 1; done; [ "$(ls /var/backups/terangaos/*.tar.zst | wc -l)" = 7 ]'
sudo_ 'cp "$(ls /var/backups/terangaos/*.tar.zst | head -1)" /root/abimee.tar.zst; truncate -s 1000 /root/abimee.tar.zst'
refuse "Archive abîmée refusée" 'teranga-serveur restaurer /root/abimee.tar.zst /root/retour2'
verifie "Aucun reste de travail" '! ls -d /var/backups/terangaos/.encours*'
verifie "Sauvegarde chaque nuit" 'teranga-serveur sauvegarder --chaque-jour && systemctl is-enabled teranga-sauvegarde.timer && systemctl start teranga-sauvegarde.service'

titre "Mise à jour de TérangaOS Serveur"
sudo_ "sed -i -e 's/^SAUVEGARDE_NOMBRE=.*/SAUVEGARDE_NOMBRE=5/' -e 's|^SITE=.*|SITE=http://10.0.2.2:8000/$NOUVELLE|' /etc/terangaos/serveur.conf"
montre "Vérification" 'teranga-serveur maj --verifier'
montre "Mise à jour vers $NOUVELLE" 'teranga-serveur maj --oui' 8
verifie "Nouvelle version affichée" "grep 'Serveur $NOUVELLE' /etc/os-release"
verifie "Réglage modifié gardé" 'grep "^SAUVEGARDE_NOMBRE=5" /etc/terangaos/serveur.conf'
verifie "Mise à jour de base-files : le nom reste" "apt-get install -y -qq --reinstall base-files && grep 'TérangaOS Serveur' /etc/os-release && grep Debian /usr/lib/os-release.debian"

titre "Démarrage"
if [ "$MODE" = uefi ]; then
    # Le piège des dérivées : GRUB réinstallé sous un autre nom ne démarre plus
    verifie "GRUB et son chargeur signé réinstallés" 'apt-get install -y -qq --reinstall grub-efi-amd64-signed shim-signed && grub-install && update-grub'
    montre "Dossier de démarrage inchangé" 'ls /boot/efi/EFI; test -d /boot/efi/EFI/debian; [ -z "$(ls /boot/efi/EFI | grep -viE "^(debian|boot)$")" ]'
else
    verifie "GRUB réinstallé" 'grub-install "/dev/$(lsblk -ndo PKNAME "$(findmnt -no SOURCE /)")" && update-grub'
fi
redemarrer
ok "La machine redémarre"
verifie "Aucun service en panne" 'systemctl is-system-running --wait; systemctl list-units --failed --plain --no-legend | (! grep .)'
verifie "Pare-feu actif après le redémarrage" 'ufw status | grep "Status: active"'
if page '' | grep ma-page >/dev/null; then ok "Site en ligne après le redémarrage"; else echec "site hors ligne après le redémarrage"; fi
for a in vitrine:"vitrine v1" boutique:"boutique v4" notes:"avec base" lycee:"lycee php" paie:"paie java"; do
    for _ in $(seq 20); do ! voir "${a%%:*}" | grep -F "${a#*:}" >/dev/null || break; sleep 2; done
    if voir "${a%%:*}" | grep -F "${a#*:}" >/dev/null; then ok "Application ${a%%:*} revenue après le redémarrage"; else echec "application ${a%%:*} absente après le redémarrage"; fi
done
sed -i 's/vitrine v1/vitrine v2/' "$P/vitrine/index.html"
deploie vitrine "vitrine v2" "Déploiement après une mise à jour et un redémarrage"
montre "Application retirée" 'teranga-serveur app retirer react --oui'
verifie "Son adresse ne répond plus, son code est gardé" '! docker ps -a --format "{{.Names}}" | grep app-react && ls -d /var/lib/terangaos/apps/.retirees/react-*/code.git && nginx -t'
verifie "Services actifs" 'systemctl is-active nginx smbd docker fail2ban ssh teranga-sauvegarde.timer'
montre "État final" 'teranga-serveur etat --accueil'
verifie "Accueil affiché en moins d'une seconde" 's=$(date +%s%N); teranga-serveur etat --accueil >/dev/null; [ $((($(date +%s%N) - s) / 1000000)) -lt 1000 ]'

titre "Retraits et retour à Debian"
for s in web fichiers base conteneurs; do montre "Retrait : $s" "teranga-serveur retirer $s --oui" 1; done
verifie "Données gardées" 'test -f /srv/partage/note.txt && test -f /srv/sites/ecole.sn/index.html && ls -d /var/lib/postgresql/*/main'
verifie "Ports refermés" 'ufw status | (! grep -E "^(80|443|445)/tcp")'
verifie "Retrait de TérangaOS Serveur" 'apt-get purge -y -qq terangaos-serveur'
verifie "Debian retrouvé à l'identique" 'cmp /etc/os-release /root/os-release && cmp /etc/issue /root/issue && cmp /etc/motd /root/motd && dpkg-divert --list | (! grep terangaos) && [ ! -e /usr/bin/teranga-serveur ] && [ ! -e /usr/lib/os-release.debian ]'
verifie "Pare-feu et sauvegardes gardés" 'ufw status | grep "Status: active" && ls /var/backups/terangaos/*.tar.zst'
verifie "Debian en bon état" 'dpkg --audit | (! grep .) && apt-get check'
redemarrer
ok "Debian redémarre"
verifie "Fichiers personnels intacts" 'grep témoin /home/admin/fichier'
montre "Réinstallation" "$installation | bash -s -- --oui" 3

echo
if [ ${#ECHECS[@]} -gt 0 ]; then
    echo "[RATÉ] ${#ECHECS[@]} sur $((REUSSIS + ${#ECHECS[@]})) ($MODE) :"
    printf '  - %s\n' "${ECHECS[@]}"
    exit 1
fi
echo "[RÉUSSI] $REUSSIS vérifications ($MODE)"
