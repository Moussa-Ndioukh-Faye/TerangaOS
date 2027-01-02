#!/bin/bash
# TérangaOS — le script de mesures donne un rapport complet et sans donnée privée.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
echec() { echo "$1"; exit 1; }

# Rapport complet, sans réseau
./mesurer-performances.sh --sans-reseau --duree 1 "$tmp/rapport.md" 2>/dev/null
for titre in Image Démarrage Mémoire 'Réglages du noyau' Réseau; do
    grep -qx "## $titre" "$tmp/rapport.md" || echec "Partie absente du rapport : $titre"
done
grep -Eq '^- Mémoire utilisée : [1-9][0-9]* Mo' "$tmp/rapport.md" || echec "Mémoire utilisée non mesurée"
grep -Eq '^\| vm.swappiness \| [0-9]+ \|$' "$tmp/rapport.md" || echec "Réglage du noyau non lu"

# Faux outils : valeurs connues, avec des données privées à ne pas recopier
mkdir "$tmp/bin"
cat > "$tmp/bin/systemd-analyze" <<'FIN'
#!/bin/bash
if [ "$1" = time ]; then
    echo "Startup finished in 2s (kernel) + 8s (userspace) = 10s"
else
    echo "1min 2.100s systemd-fsck@dev-disk-by\x2duuid-SECRET.service"
    echo "     1.500s NetworkManager.service"
    echo "      900ms dev-disk-SECRET.device"
fi
FIN
cat > "$tmp/bin/ping" <<'FIN'
#!/bin/bash
echo "PING deb.debian.org (192.0.2.7) 56(84) bytes of data."
echo "64 bytes from 192.0.2.7: icmp_seq=1 ttl=50 time=81.0 ms"
echo "10 packets transmitted, 9 received, 10% packet loss, time 1800ms"
echo "rtt min/avg/max/mdev = 80.1/95.2/120.3/5.0 ms"
FIN
cat > "$tmp/bin/curl" <<'FIN'
#!/bin/bash
echo "${FAUX_CURL:-10000000 1250000}"
FIN
chmod +x "$tmp/bin/"*
export PATH="$tmp/bin:$PATH"
./mesurer-performances.sh --debit --duree 1 > "$tmp/faux.md" 2>/dev/null
grep -qF '95.2 ms en moyenne (de 80.1 à 120.3), 10% de perte' "$tmp/faux.md" || echec "Latence mal lue"
grep -qF '10.0 Mbit/s' "$tmp/faux.md" || echec "Débit mal calculé"
grep -qF '1min 2.100s systemd-fsck@….service' "$tmp/faux.md" || echec "Service non affiché ou non masqué"
! grep -qE 'SECRET|192\.0\.2\.7' "$tmp/faux.md" || echec "Donnée privée dans le rapport"

# Un téléchargement incomplet ne donne pas de débit
FAUX_CURL="4000 900" ./mesurer-performances.sh --debit --duree 1 "$tmp/coupe.md" 2>/dev/null
grep -qF 'échec du téléchargement' "$tmp/coupe.md" || echec "Téléchargement incomplet accepté"

# Options refusées
for options in --inconnue '--duree 0' '--duree abc' '--debit --sans-reseau'; do
    # shellcheck disable=SC2086
    if ./mesurer-performances.sh $options >/dev/null 2>&1; then echec "Options acceptées à tort : $options"; fi
done
echo "Mesures de performance : OK"
