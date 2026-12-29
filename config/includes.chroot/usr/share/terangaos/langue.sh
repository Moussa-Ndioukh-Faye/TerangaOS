#!/bin/sh
# TérangaOS — nom complet de la langue du système : « fr_SN.UTF-8 ».
# L'installateur ne reconnaît que « fr_SN », nom que Python refuse (« unknown
# locale ») : JupyterLab, entre autres, ne démarrait pas. Lancé dans le système
# installé, à la fin de l'installation puis par la mise à jour du bureau.
set -e
grep -qs '=\"\?fr_SN\"\?$' /etc/default/locale /etc/locale.conf || exit 0
sed -i 's/^\(# *\)\?fr_SN UTF-8.*/fr_SN.UTF-8 UTF-8/' /etc/locale.gen
grep -q '^fr_SN.UTF-8 UTF-8' /etc/locale.gen || echo 'fr_SN.UTF-8 UTF-8' >> /etc/locale.gen
locale-gen >/dev/null
for f in /etc/default/locale /etc/locale.conf /var/lib/AccountsService/users/*; do
    [ ! -f "$f" ] || sed -i --follow-symlinks 's/=\("\?\)fr_SN\("\?\)$/=\1fr_SN.UTF-8\2/' "$f"
done
