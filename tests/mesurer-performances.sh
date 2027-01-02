#!/bin/bash
# TérangaOS — mesure le démarrage, la mémoire et le réseau, pour comparer
# avant et après un changement. Le fichier fonctionne seul : on peut le copier
# sur une session d'essai ou un système installé. Il ne modifie aucun réglage.
#
#   ./mesurer-performances.sh [--debit] [--sans-reseau] [--duree SECONDES] [fichier.md]
#
# Le rapport ne contient ni nom d'utilisateur ou de machine, ni adresse réseau,
# ni numéro de série, ni identifiant de disque.
set -euo pipefail
export LC_ALL=C

# Serveur des paquets Debian, déjà utilisé par le système pour ses mises à jour
SERVEUR=deb.debian.org
FICHIER_DEBIT="http://$SERVEUR/debian/dists/trixie/main/Contents-amd64.gz"
TAILLE_DEBIT=10000000

aide() {
    cat <<'FIN'
Usage : mesurer-performances.sh [options] [fichier.md]

  --debit          mesure aussi le débit (télécharge 10 Mo)
  --sans-reseau    n'envoie rien sur le réseau
  --duree N        observe la mémoire pendant N secondes (10 par défaut)
  --aide           affiche cette aide

Sans fichier, le rapport s'affiche dans le terminal.
FIN
}

erreur() { echo "Erreur : $1" >&2; exit 2; }

debit=non reseau=oui duree=10 sortie=
while [ $# -gt 0 ]; do
    case "$1" in
        --debit) debit=oui ;;
        --sans-reseau) reseau=non ;;
        --duree)
            [[ "${2:-}" =~ ^[1-9][0-9]{0,3}$ ]] || erreur "--duree demande un nombre de secondes (1 à 9999)"
            duree=$2; shift ;;
        --aide|-h|--help) aide; exit 0 ;;
        -*) erreur "option inconnue : $1 (voir --aide)" ;;
        *) [ -z "$sortie" ] || erreur "un seul fichier de sortie est possible"; sortie=$1 ;;
    esac
    shift
done
[ "$debit" = non ] || [ "$reseau" = oui ] || erreur "--debit et --sans-reseau sont incompatibles"

# Première ligne d'un fichier, ou « indisponible »
lire() { { [ -r "$1" ] && sed -n 1p "$1" 2>/dev/null; } || echo indisponible; }

mediane() { sort -n | awk '{ v[NR] = $1 } END { if (NR) print (NR % 2) ? v[(NR + 1) / 2] : (v[NR / 2] + v[NR / 2 + 1]) / 2 }'; }

# Le nom d'une instance (foo@NOM.service) peut contenir un disque, un compte ou un VPN
masquer() { sed -E 's/@[^ ]+\.service/@….service/'; }

image() {
    local version
    version=$(sed -n 's/^PRETTY_NAME="\{0,1\}\([^"]*\).*/\1/p' /etc/os-release)
    echo "## Image"
    echo
    echo "- Système : ${version:-inconnu}"
    echo "- Version TérangaOS : $(lire /etc/terangaos/version), édition $(lire /etc/terangaos/variant)"
    echo "- Session : $(grep -q 'boot=live' /proc/cmdline && echo essai || echo 'système installé')"
    echo "- Machine : $(systemd-detect-virt --quiet 2>/dev/null && echo virtuelle || echo réelle), $(nproc) cœurs"
    echo "- Noyau : $(uname -r)"
    echo "- Allumée depuis : $(awk '{ printf "%d min", $1 / 60 }' /proc/uptime)"
}

demarrage() {
    local temps
    echo "## Démarrage"
    echo
    if ! temps=$(systemd-analyze time 2>/dev/null); then
        echo "Indisponible : le démarrage n'est pas terminé, ou systemd n'est pas utilisé."
        return
    fi
    echo '```'
    echo "$temps"
    echo '```'
    echo
    echo "Services les plus longs depuis l'allumage (ils se lancent en parallèle : ne pas additionner) :"
    echo
    echo '```'
    systemd-analyze blame --no-pager 2>/dev/null | grep '\.service$' | masquer | sed -n 1,15p || true
    echo '```'
}

memoire() {
    local i total mediane_dispo swap_total swap_libre z orig compresse f
    echo "## Mémoire"
    echo
    total=$(awk '/^MemTotal:/ { print $2 }' /proc/meminfo)
    mediane_dispo=$(for ((i = 0; i < duree; i++)); do
        awk '/^MemAvailable:/ { print $2 }' /proc/meminfo
        sleep 1
    done | mediane)
    read -r swap_total swap_libre < <(awk '/^SwapTotal:/ { t = $2 } /^SwapFree:/ { l = $2 } END { print t, l }' /proc/meminfo)
    awk -v t="$total" -v d="$mediane_dispo" -v st="$swap_total" -v sl="$swap_libre" -v n="$duree" 'BEGIN {
        printf "- Mémoire totale : %d Mo\n", t / 1024
        printf "- Mémoire utilisée : %d Mo (médiane sur %d s)\n", (t - d) / 1024, n
        printf "- Swap utilisé : %d Mo sur %d Mo\n", (st - sl) / 1024, st / 1024 }'
    for z in /sys/block/zram*; do
        [ -r "$z/mm_stat" ] || continue
        read -r orig compresse _ < "$z/mm_stat"
        awk -v nom="${z##*/}" -v o="$orig" -v c="$compresse" \
            -v algo="$(sed -n 's/.*\[\(.*\)\].*/\1/p' "$z/comp_algorithm")" 'BEGIN {
            printf "- %s (%s) : %d Mo de données dans %d Mo de mémoire\n", nom, algo, o / 1048576, c / 1048576 }'
    done
    echo
    echo "Attente due au manque de ressources (PSI, en % du temps) :"
    echo
    echo "| Ressource | 10 s | 60 s | 300 s |"
    echo "| :--- | ---: | ---: | ---: |"
    for f in cpu memory io; do
        awk -v nom="$f" '/^some/ { gsub(/avg[0-9]+=/, ""); printf "| %s | %s | %s | %s |\n", nom, $2, $3, $4; vu = 1 }
            END { if (!vu) printf "| %s | indisponible | | |\n", nom }' "/proc/pressure/$f" 2>/dev/null \
            || echo "| $f | indisponible | | |"
    done
}

reglages() {
    local cle
    echo "## Réglages du noyau"
    echo
    echo "| Réglage | Valeur |"
    echo "| :--- | :--- |"
    for cle in vm.swappiness vm.vfs_cache_pressure vm.page-cluster vm.watermark_boost_factor \
        net.core.default_qdisc net.core.somaxconn net.core.rmem_max net.core.wmem_max \
        net.ipv4.tcp_congestion_control net.ipv4.tcp_mtu_probing net.ipv4.tcp_fastopen \
        net.ipv4.tcp_slow_start_after_idle net.ipv4.tcp_rmem net.ipv4.tcp_wmem; do
        echo "| $cle | $(lire "/proc/sys/${cle//.//}" | tr '\t' ' ') |"
    done
}

mesure_reseau() {
    local resultat
    echo "## Réseau"
    echo
    if [ "$reseau" = non ]; then
        echo "Non mesuré (--sans-reseau)."
        return
    fi
    # Seul le résumé est gardé : les autres lignes de ping contiennent des adresses
    if ! command -v ping >/dev/null; then
        echo "- Latence : non mesurée (ping absent)"
    else
        resultat=$(ping -n -c 10 -i 0.2 -w 10 "$SERVEUR" 2>/dev/null | awk -F'[ /]' '
            /packet loss/ { for (i = 1; i <= NF; i++) if ($i ~ /%$/) perte = $i }
            /^rtt/ { printf "%s ms en moyenne (de %s à %s), %s de perte", $8, $7, $9, perte }' || true)
        echo "- Latence vers $SERVEUR : ${resultat:-pas de réponse}"
    fi
    if [ "$debit" = non ]; then
        echo "- Débit : non mesuré (ajouter --debit, qui télécharge 10 Mo)"
    elif ! command -v curl >/dev/null; then
        echo "- Débit : non mesuré (curl absent)"
    else
        # Le résultat n'est gardé que si les 10 Mo sont arrivés
        resultat=$(curl -fsL --max-time 60 -r "0-$((TAILLE_DEBIT - 1))" -o /dev/null \
            -w '%{size_download} %{speed_download}' "$FICHIER_DEBIT" 2>/dev/null \
            | awk -v attendu="$TAILLE_DEBIT" '$1 == attendu { printf "%.1f Mbit/s", $2 * 8 / 1000000 }' || true)
        echo "- Débit descendant : ${resultat:-échec du téléchargement}"
    fi
}

rapport() {
    echo "# Mesures de performance TérangaOS"
    echo
    image; echo
    demarrage; echo
    memoire; echo
    reglages; echo
    mesure_reseau
}

if [ "$(awk '{ print int($1) }' /proc/uptime)" -lt 120 ]; then
    echo "Attention : ordinateur allumé depuis moins de 2 minutes, la mémoire n'est pas encore stable." >&2
fi
if [ -n "$sortie" ]; then
    rapport > "$sortie"
    echo "Rapport enregistré dans $sortie" >&2
else
    rapport
fi
