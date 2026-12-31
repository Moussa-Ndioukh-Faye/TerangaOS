# shellcheck shell=bash disable=SC2034
DESCRIPTION="Dossier partagé pour Windows, Mac et Linux (Samba)"
PAQUETS="samba"
RETRAIT="samba"
PORTS="445/tcp"
# Un partage de fichiers ne s'ouvre jamais à Internet
RESEAU=local
apres() {
    getent group partage >/dev/null || groupadd --system partage
    if [ ! -d /srv/partage ]; then
        install -d -m 2770 -g partage /srv/partage
    fi
    cat > /etc/samba/terangaos.conf <<'CONF'
# TérangaOS Serveur — dossier partagé, réservé au réseau local
[global]
   smb ports = 445
   disable netbios = yes
   hosts allow = 127.0.0.0/8 10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 ::1 fe80::/10 fc00::/7
   hosts deny = 0.0.0.0/0 ::/0

[partage]
   comment = Dossier partagé
   path = /srv/partage
   valid users = @partage
   force group = partage
   read only = no
   create mask = 0660
   directory mask = 2770
CONF
    grep -q '^include = /etc/samba/terangaos.conf$' /etc/samba/smb.conf \
        || printf '\ninclude = /etc/samba/terangaos.conf\n' >> /etc/samba/smb.conf
    testparm -s >/dev/null 2>&1 || erreur "configuration Samba refusée : lancez testparm."
    systemctl restart smbd
    echo "Donner accès à quelqu'un : sudo teranga-serveur acces awa"
    printf 'Adresse du dossier : \\\\%s\\partage\n' "$(adresse)"
}
