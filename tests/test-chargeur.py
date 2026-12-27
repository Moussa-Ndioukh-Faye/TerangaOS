#!/usr/bin/env python3
"""Vérifie, sans machine virtuelle, les décisions du module « terangaos-chargeur »."""
import pathlib
import re
import types
from unittest import mock

hook = pathlib.Path(__file__).parent.parent / "config/hooks/common/0310-chargeur.hook.chroot"
code = re.search(r"^module terangaos-chargeur <<'PY'\n(.*?)^PY$", hook.read_text(), re.S | re.M)[1]

RACINE = {"device": "/dev/sda1", "mountPoint": "/", "fs": "ext4"}
WINDOWS = {"device": "/dev/sda2", "mountPoint": "", "fs": "ntfs"}


def essai(partitions, choix=None, reponse=False, efi=False):
    donnees = {"partitions": partitions, "bootLoader": choix}
    gs = types.SimpleNamespace(value=donnees.get, contains=donnees.__contains__, insert=donnees.__setitem__)
    utils = types.SimpleNamespace(debug=lambda t: None, warning=lambda t: None)
    module = {}
    with mock.patch.dict("sys.modules", libcalamares=types.SimpleNamespace(globalstorage=gs, utils=utils)):
        exec(code, module)  # noqa: S102 — code du dépôt
    module["disque_de"] = lambda partition: partition.rstrip("0123456789")
    module["accord"] = lambda disque, autres: reponse
    with mock.patch("os.path.isdir", return_value=efi):
        erreur = module["run"]()
    return erreur, (donnees["bootLoader"] or {}).get("installPath"), "terangaosSansChargeur" in donnees


assert essai([RACINE], {"installPath": "/dev/sdb"}) == (None, "/dev/sdb", False), "choix de l'utilisateur gardé"
assert essai([RACINE]) == (None, "/dev/sda", False), "disque du système choisi par défaut"
assert essai([RACINE, WINDOWS]) == (None, None, True), "autre système : rien n'est remplacé sans accord"
assert essai([RACINE, WINDOWS], reponse=True) == (None, "/dev/sda", False), "autre système, accord donné"
assert essai([RACINE, {**WINDOWS, "device": "/dev/sdb1"}])[1] == "/dev/sda", "autre système sur un autre disque"
assert essai([RACINE], efi=True) == (None, None, False), "UEFI : rien à faire"
assert essai([])[0], "racine introuvable : erreur visible"
print("OK — choix du chargeur de démarrage")
