# shellcheck shell=bash disable=SC2034
DESCRIPTION="Serveur web nginx, pour héberger des sites"
PAQUETS="nginx"
RETRAIT="nginx nginx-common"
PORTS="80/tcp 443/tcp"
apres() { echo "Créer un site : sudo teranga-serveur site exemple.sn"; }
