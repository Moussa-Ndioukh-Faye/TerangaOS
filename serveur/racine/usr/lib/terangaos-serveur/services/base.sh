# shellcheck shell=bash disable=SC2034
DESCRIPTION="Base de données PostgreSQL"
PAQUETS="postgresql"
RETRAIT="postgresql postgresql-[0-9]*"
# Aucun port ouvert : PostgreSQL n'écoute que sur ce serveur
PORTS=""
apres() { echo "Ouvrir la base : sudo -u postgres psql"; }
