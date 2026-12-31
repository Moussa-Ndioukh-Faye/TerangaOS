# shellcheck shell=bash
# TérangaOS Serveur — applications mises en ligne avec « git push ».
#
# Chaque application est un conteneur Docker derrière nginx. Rien n'est caché :
#   $APPS/<nom>/reglages     domaine, ports, version en ligne
#   $APPS/<nom>/variables    réglages secrets donnés à l'application
#   ~deploiement/<nom>.git   le code reçu
#   /srv/apps/<nom>          fichiers gardés d'une version à l'autre (/donnees)
#   /etc/nginx/…             un site par application
# Pousser du code, c'est l'exécuter sur ce serveur : ne donnez une clé qu'à des
# personnes de confiance.

APPS=/var/lib/terangaos/apps
COMPTE=deploiement
DEPOTS=/var/lib/terangaos/deploiement
MODELES=/usr/lib/terangaos-serveur/modeles
RESEAU_APPS=172.31.250
VERSIONS_GARDEES=3
ATTENTE=120

app_aide() {
    cat <<'TEXTE'
teranga-serveur app <commande>

  creer <nom> [domaine] [--https]   prépare une application
  cle [fichier.pub]                 autorise un développeur à déployer
  liste                             les applications et leur état
  journal <nom> [--suivre]          ce que l'application écrit
  variable <nom> [CLE[=valeur]]     réglages et mots de passe de l'application
  base <nom>                        crée une base PostgreSQL et la relie
  revenir <nom>                     remet la version précédente en ligne
  relancer <nom>                    redémarre l'application
  github <nom>                      déploiement automatique depuis GitHub
  retirer <nom>                     retire l'application, garde ses données

Langages reconnus : site statique, Node.js, Python, PHP, Java, ou un Dockerfile.
TEXTE
}

app() {
    local action=${1:-liste}
    [ $# = 0 ] || shift
    case "$action" in
        creer|cle|liste|journal|variable|base|revenir|relancer|github|retirer|livrer) "app_$action" "$@" ;;
        aide|--aide|-h|--help) app_aide ;;
        *) echo "Commande inconnue : app $action" >&2; app_aide >&2; exit 2 ;;
    esac
}

nom_app() {
    [[ "${1:-}" =~ ^[a-z][a-z0-9-]{0,30}$ ]] || erreur "donnez un nom simple en minuscules, par exemple : boutique"
}
# charge les réglages d'une application existante
app_charger() {
    nom_app "${1:-}"
    admin
    [ -r "$APPS/$1/reglages" ] || erreur "application inconnue : $1. Liste : teranga-serveur app liste"
    NOM=$1 DOMAINE='' PORT_A='' ENLIGNE=0
    # shellcheck source=/dev/null
    . "$APPS/$1/reglages"
}
app_noter() {
    printf 'DOMAINE=%q\nPORT_A=%q\nENLIGNE=%q\n' "$DOMAINE" "$PORT_A" "$ENLIGNE" > "$APPS/$NOM/reglages.neuf"
    mv "$APPS/$NOM/reglages.neuf" "$APPS/$NOM/reglages"
}
# Deux ports par application : la nouvelle version démarre à côté de l'ancienne
app_port() { echo $((PORT_A + $1 % 2)); }
app_conteneur() { echo "app-$NOM-$1"; }

# --- Préparation du serveur (une seule fois) ---------------------------------
apps_preparer() {
    local s
    for s in web conteneurs; do
        service_present "$s" || (charger "$s"; ajouter "$s")
    done
    apt_installer git sudo curl docker-buildx >/dev/null
    install -d -m 755 /var/lib/terangaos
    install -d -m 700 "$APPS"
    if ! docker network inspect teranga >/dev/null 2>&1; then
        docker network create --subnet "$RESEAU_APPS.0/24" --gateway "$RESEAU_APPS.1" \
            -o com.docker.network.bridge.name=teranga0 teranga >/dev/null \
            || erreur "le réseau $RESEAU_APPS.0/24 est déjà utilisé sur ce serveur."
    fi
    if ! id "$COMPTE" >/dev/null 2>&1; then
        useradd --system --create-home --home-dir "$DEPOTS" --shell /bin/sh "$COMPTE"
        usermod -p '*' "$COMPTE"  # connexion par clé seulement, jamais par mot de passe
    fi
    chmod 750 "$DEPOTS"
    install -d -m 700 -o "$COMPTE" -g "$COMPTE" "$DEPOTS/.ssh"
    [ -e "$DEPOTS/.ssh/authorized_keys" ] \
        || install -m 600 -o "$COMPTE" -g "$COMPTE" /dev/null "$DEPOTS/.ssh/authorized_keys"
    # Seul droit de ce compte : demander la mise en ligne d'une application
    printf '# TérangaOS Serveur\n%s ALL=(root) NOPASSWD: /usr/bin/teranga-serveur ^app livrer [a-z][a-z0-9-]*$\n' \
        "$COMPTE" > /etc/sudoers.d/terangaos-deploiement.neuf
    chmod 440 /etc/sudoers.d/terangaos-deploiement.neuf
    visudo -cqf /etc/sudoers.d/terangaos-deploiement.neuf || { rm -f /etc/sudoers.d/terangaos-deploiement.neuf; erreur "réglage sudo refusé."; }
    mv /etc/sudoers.d/terangaos-deploiement.neuf /etc/sudoers.d/terangaos-deploiement
    cat > /etc/nginx/conf.d/terangaos-apps.conf <<'CONF'
# TérangaOS Serveur — connexions WebSocket des applications
map $http_upgrade $teranga_connexion {
    default upgrade;
    ''      close;
}
CONF
}

app_creer() {
    local nom='' domaine='' https=0 a port ip
    for a in "$@"; do
        case "$a" in
            --https) https=1 ;;
            -*) erreur "option inconnue : $a" ;;
            *) if [ -z "$nom" ]; then nom=$a; else domaine=$a; fi ;;
        esac
    done
    nom_app "$nom"
    [ -z "$domaine" ] || domaine_valide "$domaine"
    admin
    [ ! -e "$APPS/$nom" ] || erreur "l'application $nom existe déjà."
    [ -z "$domaine" ] || [ ! -e "/etc/nginx/sites-available/$domaine" ] || erreur "$domaine sert déjà à un autre site."
    apps_preparer
    # Sans domaine : une adresse gratuite qui contient celle du serveur
    ip=$(adresse)
    [ -n "$domaine" ] || domaine="$nom.${ip//./-}.sslip.io"
    port=20000
    while grep -qsx "PORT_A=$port" "$APPS"/*/reglages; do port=$((port + 2)); done

    NOM=$nom DOMAINE=$domaine PORT_A=$port ENLIGNE=0
    install -d -m 700 "$APPS/$nom"
    install -m 600 /dev/null "$APPS/$nom/variables"
    install -d -m 755 /srv/apps
    install -d -m 750 -o 1000 -g 1000 "/srv/apps/$nom"
    app_noter

    git init -q --bare -b main "$DEPOTS/$nom.git"
    cat > "$DEPOTS/$nom.git/hooks/post-receive" <<HOOK
#!/bin/sh
# TérangaOS Serveur — met en ligne la branche main (ou master)
# « echec » : lu par la commande reception, pour que git push signale l'erreur
rm -f echec
while read -r _ _ branche; do
    case "\$branche" in
        refs/heads/main|refs/heads/master) sudo -n /usr/bin/teranga-serveur app livrer $nom || touch echec ;;
        *) echo "Reçu. Seules les branches main et master sont mises en ligne." ;;
    esac
done
HOOK
    chmod 755 "$DEPOTS/$nom.git/hooks/post-receive"
    chown -R "$COMPTE:$COMPTE" "$DEPOTS/$nom.git"

    app_nginx "$port"
    cat > "/etc/nginx/sites-available/$domaine" <<CONF
# TérangaOS Serveur — application $nom
server {
    listen 80;
    listen [::]:80;
    server_name $domaine;
    client_max_body_size 50m;

    location / {
        proxy_pass http://app_${nom//-/_};
        proxy_http_version 1.1;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection \$teranga_connexion;
        proxy_read_timeout 120s;
    }
}
CONF
    ln -sfn "/etc/nginx/sites-available/$domaine" "/etc/nginx/sites-enabled/$domaine"
    nginx -t 2>/dev/null || erreur "nginx refuse la configuration : lancez sudo nginx -t"
    systemctl reload nginx
    [ "$https" = 0 ] || site_https "$domaine"

    echo
    echo "[OK] $nom est prête à recevoir du code."
    grep -qs . "$DEPOTS/.ssh/authorized_keys" || echo "
Autorisez d'abord votre ordinateur :
  1. dessus, affichez sa clé publique : cat ~/.ssh/id_ed25519.pub
     (si elle n'existe pas : ssh-keygen -t ed25519)
  2. sur ce serveur, lancez : sudo teranga-serveur app cle"
    echo "
Puis, dans le dossier de votre projet :
  git remote add serveur $COMPTE@$ip:$nom
  git push serveur main

Adresse : http://$domaine"
}

app_nginx() {  # app_nginx <port> : dirige les visiteurs vers ce port
    printf '# TérangaOS Serveur — application %s\nupstream app_%s {\n    server 127.0.0.1:%s;\n}\n' \
        "$NOM" "${NOM//-/_}" "$1" > "/etc/nginx/conf.d/app-$NOM.conf"
}

app_cle() {
    local cle commentaire
    admin
    if [ -n "${1:-}" ]; then
        [ -f "$1" ] || erreur "fichier introuvable : $1"
        cle=$(head -n 1 "$1")
    else
        [ ! -t 0 ] || echo "Collez la clé publique (id_ed25519.pub), puis Entrée :"
        read -r cle || true
    fi
    [[ "$cle" != *"PRIVATE KEY"* ]] || erreur "ceci est une clé PRIVÉE : ne l'envoyez à personne. Il faut le fichier qui finit par .pub"
    ssh-keygen -lf - <<<"$cle" >/dev/null 2>&1 || erreur "ceci n'est pas une clé publique SSH."
    [[ "$cle" =~ ^(ssh-|ecdsa-|sk-) ]] || erreur "ceci n'est pas une clé publique SSH."
    apps_preparer
    commentaire=$(cut -d' ' -f3- <<<"$cle")
    if grep -qF "$(cut -d' ' -f2 <<<"$cle")" "$DEPOTS/.ssh/authorized_keys"; then
        echo "[OK] Cette clé est déjà autorisée."
        return 0
    fi
    # Cette clé sert à envoyer du code, pas à ouvrir un terminal
    echo "command=\"/usr/lib/terangaos-serveur/reception\",restrict $cle" >> "$DEPOTS/.ssh/authorized_keys"
    echo "[OK] ${commentaire:-Cette personne} peut déployer sur ce serveur."
}

# --- Mise en ligne -------------------------------------------------------------
# Langage du projet ; écrit un Dockerfile s'il n'y en a pas
app_detecter() {
    local d=$1 modele='' docroot demarrage version module
    [ ! -f "$d/Dockerfile" ] || { echo "Dockerfile du projet"; return 0; }
    if [ -f "$d/package.json" ]; then
        version=$(sed -n 's/.*"node" *: *"[^0-9]*\([0-9][0-9]*\).*/\1/p' "$d/package.json" | head -1)
        if grep -q '"start" *:' "$d/package.json"; then modele=node; else modele=node-statique; fi
        grep -q '"\(start\|build\)" *:' "$d/package.json" || modele=''
        [ -n "$modele" ] || erreur "package.json n'a ni script « start » ni script « build »."
        sed "s/@NODE@/${version:-24}/" "$MODELES/$modele.Dockerfile" > "$d/Dockerfile"
        [ "$modele" = node ] || cp "$MODELES/statique.conf" "$d/.teranga-nginx.conf"
        echo "Node.js ${version:-24}"
    elif [ -f "$d/requirements.txt" ] || [ -f "$d/manage.py" ]; then
        [ -f "$d/requirements.txt" ] || touch "$d/requirements.txt"
        demarrage=$(sed -n 's/^web: *//p' "$d/Procfile" 2>/dev/null | head -1)
        if [ -z "$demarrage" ] && [ -f "$d/manage.py" ]; then
            module=$(cd "$d" && find . -maxdepth 3 -name wsgi.py | head -1 | sed -e 's|^\./||' -e 's|/|.|g' -e 's|\.py$||')
            [ -n "$module" ] || erreur "projet Django sans wsgi.py."
            demarrage="python manage.py migrate --noinput && gunicorn $module --bind 0.0.0.0:\$PORT --access-logfile -"
        elif [ -z "$demarrage" ]; then
            for module in app main wsgi server; do [ ! -f "$d/$module.py" ] || break; done
            [ -f "$d/$module.py" ] || erreur "aucun fichier app.py ou main.py. Ajoutez un Procfile : web: <commande>"
            if grep -qi '^fastapi' "$d/requirements.txt"; then
                demarrage="uvicorn $module:app --host 0.0.0.0 --port \$PORT"
            else
                demarrage="gunicorn $module:app --bind 0.0.0.0:\$PORT --access-logfile -"
            fi
        fi
        printf '%s\n' "$demarrage" > "$d/.teranga-demarrage"
        cp "$MODELES/python.Dockerfile" "$d/Dockerfile"
        echo "Python"
    elif [ -f "$d/composer.json" ] || [ -f "$d/index.php" ] || [ -f "$d/public/index.php" ]; then
        docroot=/app
        [ ! -f "$d/public/index.php" ] || docroot=/app/public
        [ -f "$d/composer.json" ] || printf '{}\n' > "$d/composer.json"
        sed "s|@DOCROOT@|$docroot|g" "$MODELES/php.Dockerfile" > "$d/Dockerfile"
        echo "PHP"
    elif [ -f "$d/pom.xml" ]; then
        cp "$MODELES/java.Dockerfile" "$d/Dockerfile"
        echo "Java (Maven)"
    elif [ -f "$d/index.html" ]; then
        cp "$MODELES/statique.Dockerfile" "$d/Dockerfile"
        cp "$MODELES/statique.conf" "$d/.teranga-nginx.conf"
        echo "site statique"
    else
        erreur "projet non reconnu. Ajoutez index.html, package.json, requirements.txt, composer.json, pom.xml ou un Dockerfile."
    fi
    # Le code ne doit pas emporter les secrets ni l'historique dans l'image
    [ -f "$d/.dockerignore" ] || printf '.git\nnode_modules\n.env\n.env.*\n__pycache__\nvendor\ntarget\n' > "$d/.dockerignore"
}

app_demarrer() {  # app_demarrer <version> : lance le conteneur de cette version
    local v=$1 image port interne
    image="teranga-app/$NOM:$v" port=$(app_port "$v")
    # Port noté à la construction, sinon celui de l'image de base, sinon 8080
    interne=$(docker image inspect -f '{{index .Config.Labels "terangaos.port"}}' "$image")
    [ -n "$interne" ] || interne=$(docker image inspect -f '{{range $p, $_ := .Config.ExposedPorts}}{{$p}}{{"\n"}}{{end}}' "$image" | sed -n 's|/tcp$||p' | head -1)
    interne=${interne:-8080}
    docker rm -f "$(app_conteneur "$v")" >/dev/null 2>&1 || true
    docker run -d --name "$(app_conteneur "$v")" --network teranga --restart unless-stopped \
        --security-opt no-new-privileges --label "terangaos.app=$NOM" \
        --env-file "$APPS/$NOM/variables" -e "PORT=$interne" -e DOSSIER_DONNEES=/donnees \
        -v "/srv/apps/$NOM:/donnees" -p "127.0.0.1:$port:$interne" "$image" >/dev/null
}

app_repond() {  # app_repond <version> : attend une réponse correcte
    local v=$1 port code etat fin
    port=$(app_port "$v") fin=$((SECONDS + ATTENTE))
    while [ "$SECONDS" -lt "$fin" ]; do
        code=$(curl -s -o /dev/null -m 5 -w '%{http_code}' -H "Host: $DOMAINE" "http://127.0.0.1:$port/" || true)
        if [[ "$code" =~ ^[234] ]]; then
            [[ ! "$code" =~ ^4 ]] || echo "Attention : la page d'accueil répond par une erreur $code. Normal pour une API, à vérifier sinon."
            return 0
        fi
        etat=$(docker inspect -f '{{.State.Status}} {{.RestartCount}}' "$(app_conteneur "$v")" 2>/dev/null || true)
        # Arrêtée plusieurs fois de suite : inutile d'attendre davantage
        [[ ! "$etat" =~ (exited|dead|[3-9]$) ]] || return 1
        sleep 1
    done
    return 1
}

app_basculer() {  # app_basculer <version> : les visiteurs passent à cette version
    local ancienne=$ENLIGNE v=$1
    app_nginx "$(app_port "$v")"
    if ! nginx -t 2>/dev/null; then
        app_nginx "$(app_port "$ancienne")"
        erreur "nginx refuse la configuration : l'ancienne version reste en ligne."
    fi
    systemctl reload nginx
    ENLIGNE=$v
    app_noter
    if [ "$ancienne" != 0 ] && [ "$ancienne" != "$v" ]; then
        sleep 3  # les visites en cours se terminent
        docker stop -t 10 "$(app_conteneur "$ancienne")" >/dev/null 2>&1 || true
        docker rm "$(app_conteneur "$ancienne")" >/dev/null 2>&1 || true
    fi
}

app_essayer() {  # app_essayer <version> : démarre, vérifie, puis bascule
    local v=$1
    app_demarrer "$v" || { docker rm -f "$(app_conteneur "$v")" >/dev/null 2>&1 || true; erreur "l'application n'a pas pu démarrer."; }
    echo "== Vérification"
    if ! app_repond "$v"; then
        echo "--- Derniers messages de l'application :"
        docker logs --tail 30 "$(app_conteneur "$v")" 2>&1 || true
        echo "---"
        docker rm -f "$(app_conteneur "$v")" >/dev/null 2>&1 || true
        if [ "$ENLIGNE" = 0 ]; then
            erreur "l'application ne répond pas correctement. Elle doit écouter sur 0.0.0.0 et le port \$PORT."
        fi
        erreur "la nouvelle version ne répond pas correctement. L'ancienne reste en ligne."
    fi
    app_basculer "$v"
}

app_versions() {  # numéros des versions gardées, la plus récente d'abord
    docker image ls --format '{{.Tag}}' "teranga-app/$NOM" | grep -x '[0-9]*' | sort -rn || true
}

app_livrer() {
    local depot branche v d langage port debut=$SECONDS
    app_charger "${1:-}"
    exec 8> "$APPS/$NOM/.verrou"
    flock -n 8 || erreur "une mise en ligne de $NOM est déjà en cours."
    depot=$DEPOTS/$NOM.git
    branche=main
    # Le dépôt appartient à un autre compte : Git est lancé avec ce compte
    runuser -u "$COMPTE" -- git -C "$depot" rev-parse -q --verify refs/heads/main >/dev/null || branche=master
    v=$(app_versions | head -1)
    v=$(( ${v:-0} >= ENLIGNE ? ${v:-0} + 1 : ENLIGNE + 1 ))
    # Même parité que la version en ligne (après un retour) : même port, donc on saute
    [ "$ENLIGNE" = 0 ] || [ $(( (v - ENLIGNE) % 2 )) != 0 ] || v=$((v + 1))
    d=$(mktemp -d "$APPS/$NOM/construction.XXXXXX")
    # shellcheck disable=SC2064
    trap "rm -rf '$d'" EXIT
    runuser -u "$COMPTE" -- git -C "$depot" archive "refs/heads/$branche" | tar -x -C "$d" --no-same-owner
    langage=$(app_detecter "$d")
    echo "== $NOM : $langage"
    echo "== Construction"
    # Le Dockerfile l'emporte sur les ports hérités de l'image de base
    port=$(sed -n 's/^[[:space:]]*EXPOSE[[:space:]]\+\([0-9]\+\).*/\1/Ip' "$d/Dockerfile" | tail -1)
    if ! docker build --progress=plain --label "terangaos.app=$NOM" --label "terangaos.port=$port" -t "teranga-app/$NOM:$v" "$d" > "$APPS/$NOM/construction.log" 2>&1; then
        tail -25 "$APPS/$NOM/construction.log"
        erreur "la construction a échoué. $([ "$ENLIGNE" = 0 ] || echo "La version en ligne ne change pas.")"
    fi
    if ! (app_essayer "$v"); then
        docker image rm "teranga-app/$NOM:$v" >/dev/null 2>&1 || true
        exit 1
    fi
    app_versions | tail -n "+$((VERSIONS_GARDEES + 1))" | while read -r a; do
        [ "$a" = "$v" ] || docker image rm "teranga-app/$NOM:$a" >/dev/null 2>&1 || true
    done
    # Restes de construction : seulement ceux des applications
    docker image prune -f --filter label=terangaos.app >/dev/null 2>&1 || true
    docker builder prune -f --keep-storage 3GB >/dev/null 2>&1 || true
    echo "[OK] $NOM version $v en ligne en $((SECONDS - debut)) s : $(app_url)"
}

app_url() {
    if grep -qs 'listen 443\|:443 ssl' "/etc/nginx/sites-available/$DOMAINE"; then echo "https://$DOMAINE"; else echo "http://$DOMAINE"; fi
}

app_revenir() {
    local v abandonnee
    app_charger "${1:-}"
    exec 8> "$APPS/$NOM/.verrou"
    flock -n 8 || erreur "une mise en ligne de $NOM est déjà en cours."
    abandonnee=$ENLIGNE
    v=$(app_versions | awk -v e="$ENLIGNE" '$1 < e {print; exit}')
    [ -n "$v" ] || erreur "aucune version précédente gardée pour $NOM."
    # Même port que la version en ligne : la bascule demanderait une coupure
    if [ $(( (ENLIGNE - v) % 2 )) = 0 ]; then
        docker tag "teranga-app/$NOM:$v" "teranga-app/$NOM:$((v + 1))"
        v=$((v + 1))
    fi
    echo "== Retour de la version $ENLIGNE à la version $v"
    app_essayer "$v"
    # La version abandonnée ne doit pas revenir au prochain retour en arrière
    docker image rm "teranga-app/$NOM:$abandonnee" >/dev/null 2>&1 || true
    echo "[OK] $NOM version $v en ligne : $(app_url)"
    echo "Votre code Git n'a pas changé : corrigez-le avant le prochain git push."
}

app_relancer() {
    local ancienne
    app_charger "${1:-}"
    [ "$ENLIGNE" != 0 ] || erreur "$NOM n'a pas encore reçu de code."
    # Même code sous un nouveau numéro : l'ancien conteneur sert jusqu'au bout
    ancienne=$ENLIGNE
    docker tag "teranga-app/$NOM:$ancienne" "teranga-app/$NOM:$((ancienne + 1))"
    app_essayer "$((ancienne + 1))"
    docker image rm "teranga-app/$NOM:$ancienne" >/dev/null 2>&1 || true
    echo "[OK] $NOM relancée avec ses réglages actuels."
}

app_liste() {
    local f etat
    admin
    compgen -G "$APPS/*/reglages" >/dev/null || { echo "Aucune application. Créer : sudo teranga-serveur app creer boutique"; return 0; }
    for f in "$APPS"/*/reglages; do
        app_charger "$(basename "$(dirname "$f")")"
        if [ "$ENLIGNE" = 0 ]; then
            etat="en attente du premier git push"
        elif [ "$(docker inspect -f '{{.State.Running}}' "$(app_conteneur "$ENLIGNE")" 2>/dev/null)" = true ]; then
            etat="${VERT}en ligne$FIN, version $ENLIGNE"
        else
            etat="${ROUGE}arrêtée$FIN : sudo teranga-serveur app relancer $NOM"
        fi
        echo "$GRAS$NOM$FIN  $(app_url)  $etat"
    done
}

app_journal() {
    app_charger "${1:-}"
    [ "$ENLIGNE" != 0 ] || erreur "$NOM n'a pas encore reçu de code."
    if [ "${2:-}" = --suivre ]; then
        docker logs --tail 50 -f "$(app_conteneur "$ENLIGNE")"
    else
        docker logs --tail 100 "$(app_conteneur "$ENLIGNE")"
    fi
}

app_variable() {
    local cle valeur f
    app_charger "${1:-}"
    f=$APPS/$NOM/variables
    if [ -z "${2:-}" ]; then
        # Les noms seulement : un mot de passe ne s'affiche pas à l'écran
        if [ -s "$f" ]; then cut -d= -f1 "$f"; else echo "Aucune variable."; fi
        return 0
    fi
    cle=${2%%=*}
    [[ "$cle" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || erreur "nom de variable incorrect : $cle"
    if [[ "$2" = *=* ]]; then
        valeur=${2#*=}
    elif [ -t 0 ]; then
        read -r -s -p "Valeur de $cle (rien ne s'affiche ; vide pour la retirer) : " valeur; echo
    else
        read -r valeur || true
    fi
    [[ "$valeur" != *$'\n'* ]] || erreur "une valeur tient sur une seule ligne."
    variable_noter "$cle" "$valeur"
    if [ -n "$valeur" ]; then echo "[OK] $cle est enregistrée."; else echo "[OK] $cle est retirée."; fi
    [ "$ENLIGNE" = 0 ] || app_relancer "$NOM"
}
variable_noter() {  # variable_noter <clé> <valeur>
    local f=$APPS/$NOM/variables
    (umask 077; { grep -v "^$1=" "$f" || true; [ -z "$2" ] || printf '%s=%s\n' "$1" "$2"; } > "$f.neuf")
    mv "$f.neuf" "$f"
}

# Les applications joignent PostgreSQL par leur réseau privé (aussi appelé par proteger)
apps_pare_feu() {
    compgen -G '/etc/postgresql/*/main/conf.d/terangaos.conf' >/dev/null || return 0
    pare_feu_actif || [ "${1:-}" = --preparer ] || return 0
    ufw allow in on teranga0 proto tcp from "$RESEAU_APPS.0/24" to "$RESEAU_APPS.1" port 5432 comment "Bases des applications" >/dev/null
}

app_base() {
    local base passe conf version
    app_charger "${1:-}"
    grep -q '^DATABASE_URL=' "$APPS/$NOM/variables" && erreur "$NOM a déjà une base (variable DATABASE_URL)."
    service_present base || (charger base; ajouter base)
    base="app_${NOM//-/_}"
    version=$(pg_lsclusters -h | awk '$3 == 5432 {print $1; exit}')
    [ -n "$version" ] || erreur "PostgreSQL ne répond pas sur le port 5432."
    conf=/etc/postgresql/$version/main
    # PostgreSQL écoute aussi sur le réseau privé des applications, jamais ailleurs
    if [ ! -e "$conf/conf.d/terangaos.conf" ]; then
        printf "# TérangaOS Serveur\nlisten_addresses = 'localhost,%s.1'\n" "$RESEAU_APPS" > "$conf/conf.d/terangaos.conf"
        # Ce réseau n'existe qu'une fois Docker démarré
        install -d /etc/systemd/system/postgresql@.service.d
        printf '[Unit]\nAfter=docker.service\nWants=docker.service\n' > /etc/systemd/system/postgresql@.service.d/terangaos.conf
        systemctl daemon-reload
        systemctl restart "postgresql@$version-main"
    fi
    apps_pare_feu
    passe=$(openssl rand -hex 24)
    (cd / && runuser -u postgres -- psql -q -v ON_ERROR_STOP=1 >/dev/null) <<SQL || erreur "création de la base impossible."
CREATE ROLE "$base" LOGIN PASSWORD '$passe';
CREATE DATABASE "$base" OWNER "$base";
REVOKE CONNECT ON DATABASE "$base" FROM PUBLIC;
SQL
    # Chaque application n'atteint que sa propre base
    printf 'host %s %s %s.0/24 scram-sha-256\n' "$base" "$base" "$RESEAU_APPS" >> "$conf/pg_hba.conf"
    systemctl reload "postgresql@$version-main"
    variable_noter DATABASE_URL "postgresql://$base:$passe@$RESEAU_APPS.1:5432/$base"
    variable_noter DB_HOST "$RESEAU_APPS.1"
    variable_noter DB_PORT 5432
    variable_noter DB_NAME "$base"
    variable_noter DB_USER "$base"
    variable_noter DB_PASSWORD "$passe"
    echo "[OK] Base $base créée et reliée à $NOM."
    echo "L'application lit DATABASE_URL, ou DB_HOST, DB_PORT, DB_NAME, DB_USER et DB_PASSWORD."
    [ "$ENLIGNE" = 0 ] || app_relancer "$NOM"
}

app_github() {
    local d ip
    app_charger "${1:-}"
    ip=$(adresse)
    d=$(mktemp -d)
    # shellcheck disable=SC2064
    trap "rm -rf '$d'" EXIT
    ssh-keygen -q -t ed25519 -N '' -C "github-$NOM" -f "$d/cle"
    app_cle "$d/cle.pub"
    cat <<TEXTE

1. Sur GitHub, dans votre dépôt : Settings > Secrets and variables > Actions.
   Créez le secret CLE_SERVEUR avec ce texte. Il ne sera plus affiché.

$(cat "$d/cle")

2. Ajoutez ce fichier à votre projet : .github/workflows/deployer.yml

name: Déployer
on:
  push:
    branches: [main]
concurrency: deployer
jobs:
  deployer:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - name: Mettre en ligne
        env:
          CLE: \${{ secrets.CLE_SERVEUR }}
        run: |
          mkdir -p ~/.ssh
          printf '%s\\n' "\$CLE" > ~/.ssh/cle
          chmod 600 ~/.ssh/cle
          echo '$ip $(cut -d' ' -f1,2 /etc/ssh/ssh_host_ed25519_key.pub)' > ~/.ssh/known_hosts
          GIT_SSH_COMMAND='ssh -i ~/.ssh/cle' git push --force $COMPTE@$ip:$NOM HEAD:main

3. Chaque git push sur GitHub met l'application en ligne.
TEXTE
    [[ ! "$ip" =~ ^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.) ]] \
        || echo "Attention : $ip est une adresse privée. GitHub doit pouvoir joindre ce serveur : remplacez-la par l'adresse publique."
}

app_retirer() {
    local v
    app_charger "${1:-}"
    demander "Retirer « $NOM » ($DOMAINE) ? Ses fichiers et sa base restent sur le serveur." || { echo "Rien n'a été changé."; return 0; }
    docker ps -aq --filter "label=terangaos.app=$NOM" | xargs -r docker rm -f >/dev/null
    for v in $(app_versions); do docker image rm "teranga-app/$NOM:$v" >/dev/null 2>&1 || true; done
    rm -f "/etc/nginx/sites-enabled/$DOMAINE" "/etc/nginx/sites-available/$DOMAINE" "/etc/nginx/conf.d/app-$NOM.conf"
    systemctl reload nginx
    # Gardés à part : les réglages contiennent le mot de passe de la base
    v=$APPS/.retirees/$NOM-$(date +%Y%m%d-%H%M%S)
    install -d -m 700 "$v"
    mv "$APPS/$NOM" "$v/reglages"
    mv "$DEPOTS/$NOM.git" "$v/code.git"
    echo "[OK] $NOM est retirée. Code et réglages : $v. Fichiers : /srv/apps/$NOM"
}
