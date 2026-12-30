#!/bin/bash
# TérangaOS — essaie teranga-data-saver avec de faux nmcli, ip et notify-send :
# le réseau de l'ordinateur n'est pas touché.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
FAUX=$(mktemp -d)
trap 'rm -rf "$FAUX"' EXIT

cat > "$FAUX/nmcli" <<'N'
#!/bin/bash
case "$*" in
    *"--active"*) printf '%s\n' "uuid-docker:docker0" "uuid-wifi:wlan0" "uuid-lo:lo" ;;
    *"connection.id"*) echo "Box:4G" ;;
    *"-g connection.metered"*uuid-wifi) cat "$FAUX/etat" ;;
    "connection modify uuid-wifi connection.metered "*) [ -z "${REFUS:-}" ] && echo "${@: -1}" > "$FAUX/etat" ;;
    *) exit 10 ;;
esac
N
printf '#!/bin/bash\n[ -n "${HORS_LIGNE:-}" ] || echo "default via 192.168.1.1 dev wlan0 proto dhcp"\n' > "$FAUX/ip"
printf '#!/bin/bash\necho "${@: -1}" > "$FAUX/message"\n' > "$FAUX/notify-send"
printf '#!/bin/bash\n' > "$FAUX/pkill"
chmod +x "$FAUX"/*
export FAUX PATH="$FAUX:$PATH" LC_ALL=C.UTF-8 LANGUAGE=fr
OUTIL=config/includes.chroot/usr/local/bin/teranga-data-saver

attendre() { # attendre <description> <état> <message>
    if [ "$(cat "$FAUX/etat")" != "$2" ] || [ "$(cat "$FAUX/message")" != "$3" ]; then
        echo "Échec : $1 (état $(cat "$FAUX/etat"), message « $(cat "$FAUX/message") »)"
        exit 1
    fi
    echo "OK $1"
}

echo no > "$FAUX/etat"
bash "$OUTIL" toggle
attendre "activation, nom avec deux-points, Docker présent" yes "Économie de données activée (Box:4G)"
[ "$(bash "$OUTIL" status)" = "📡 ÉCO" ]
bash "$OUTIL" toggle
attendre "désactivation" no "Économie de données désactivée (Box:4G)"
! REFUS=1 bash "$OUTIL" toggle || { echo "Échec : refus non signalé"; exit 1; }
attendre "refus de NetworkManager signalé" no "Réglage de la connexion impossible (Box:4G)"
! HORS_LIGNE=1 bash "$OUTIL" toggle || { echo "Échec : absence de réseau non signalée"; exit 1; }
attendre "sans réseau" no "Aucune connexion active"
