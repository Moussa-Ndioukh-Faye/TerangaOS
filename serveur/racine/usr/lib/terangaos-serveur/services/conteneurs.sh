# shellcheck shell=bash disable=SC2034
DESCRIPTION="Applications en conteneurs (Docker et Compose)"
PAQUETS="docker.io docker-cli docker-compose"
RETRAIT="docker.io docker-cli docker-compose"
PORTS=""
apres() {
    # Journaux limités : sans cela, un conteneur bavard remplit le disque
    if [ ! -e /etc/docker/daemon.json ]; then
        mkdir -p /etc/docker
        printf '{\n  "log-driver": "local"\n}\n' > /etc/docker/daemon.json
        systemctl restart docker
    fi
    echo "Attention : un port publié par Docker (-p 8080:80) passe à travers le pare-feu."
    echo "Pour le garder sur ce serveur : -p 127.0.0.1:8080:80"
}
