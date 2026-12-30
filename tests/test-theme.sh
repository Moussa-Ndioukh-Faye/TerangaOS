#!/bin/bash
# Thème selon l'heure : change à 6 h et 18 h, mais garde le choix de l'utilisateur.
# Faux gsettings et fausse date : aucun réglage de l'ordinateur n'est touché.
set -euo pipefail
cd "$(dirname "$0")/.."
SCRIPT=config/includes.chroot/usr/local/bin/teranga-theme-engine
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir "$T/bin"
cat > "$T/bin/gsettings" <<'F'
#!/bin/bash
f="$FAUX/$3"
if [ "$1" = set ]; then echo "$4" > "$f"; else echo "'$(cat "$f")'"; fi
F
# shellcheck disable=SC2016  # $FAUX est lu par le faux programme
printf '#!/bin/bash\ncat "$FAUX/heure"\n' > "$T/bin/date"
printf '#!/bin/bash\necho "Dakar, Sénégal"\n' > "$T/bin/teranga-calendar"
printf '#!/bin/bash\n' > "$T/bin/notify-send"
chmod +x "$T/bin/"*
export FAUX=$T XDG_CONFIG_HOME=$T/config PATH=$T/bin:$PATH

echo default > "$T/color-scheme"; echo Yaru > "$T/gtk-theme"; echo blue > "$T/accent-color"
verifier() {  # verifier <cas> <heure> <option> <style attendu>
    echo "$2" > "$T/heure"
    bash "$SCRIPT" "$3"
    [ "$(cat "$T/color-scheme")" = "$4" ] || { echo "ÉCHEC : $1 : $(cat "$T/color-scheme")"; exit 1; }
}
verifier "session ouverte le jour" 17 --quiet default
verifier "18 h, session ouverte" 18 --heure prefer-dark
verifier "6 h, session ouverte" 6 --heure default
echo prefer-dark > "$T/color-scheme"
verifier "sombre choisi le jour" 10 --quiet prefer-dark
verifier "sombre gardé le lendemain" 8 --heure prefer-dark
echo default > "$T/color-scheme"
verifier "automatique repris" 19 --quiet prefer-dark
[ "$(cat "$T/accent-color")" = blue ] || { echo "ÉCHEC : couleur d'accentuation remplacée"; exit 1; }
echo "OK : thème selon l'heure, 6 cas"
