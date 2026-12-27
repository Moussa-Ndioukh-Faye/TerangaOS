#!/bin/bash
# Prépare un disque qui ressemble à celui d'un ordinateur sous Windows : partition
# de démarrage, partition NTFS et un document. Sert à vérifier que l'installation
# « à côté » garde Windows. Les fichiers de Windows sont de simples imitations.
# Usage : sudo tests/preparer-disque-windows.sh <image.raw> <bios|uefi>
set -euo pipefail
IMAGE=$1
MODE=$2
rm -f "$IMAGE"
truncate -s 60G "$IMAGE"
if [ "$MODE" = uefi ]; then
    printf '%s\n' 'label: gpt' \
        'size=200M, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B' \
        'size=16M, type=E3C9E316-0B5C-4DB8-817D-F92DF00215AE' \
        'type=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7' | sfdisk -q "$IMAGE"
else
    printf '%s\n' 'label: dos' 'size=100M, type=7, bootable' 'type=7' | sfdisk -q "$IMAGE"
fi
BOUCLE=$(losetup --find --show --partscan "$IMAGE")
MONTAGE=$(mktemp -d)
trap 'umount "$MONTAGE" 2>/dev/null || true; losetup -d "$BOUCLE"; rmdir "$MONTAGE"' EXIT
udevadm settle || sleep 2
# Le détecteur cherche « Windows » suivi d'un numéro, en UTF-16, dans le fichier BCD
bcd() { printf 'Windows 10' | iconv -t UTF-16LE > "$1/BCD"; }
if [ "$MODE" = uefi ]; then
    mkfs.vfat -F 32 -n SYSTEM "${BOUCLE}p1" >/dev/null
    mount "${BOUCLE}p1" "$MONTAGE"
    mkdir -p "$MONTAGE/EFI/Microsoft/Boot"
    printf 'imitation' > "$MONTAGE/EFI/Microsoft/Boot/bootmgfw.efi"
    bcd "$MONTAGE/EFI/Microsoft/Boot"
    umount "$MONTAGE"
    PRINCIPALE=${BOUCLE}p3
else
    mkfs.ntfs -Q -q -L Reserve "${BOUCLE}p1"
    mount -t ntfs-3g "${BOUCLE}p1" "$MONTAGE"
    mkdir -p "$MONTAGE/Boot"
    printf 'imitation' > "$MONTAGE/bootmgr"
    bcd "$MONTAGE/Boot"
    umount "$MONTAGE"
    PRINCIPALE=${BOUCLE}p2
fi
sleep 1  # deux partitions NTFS créées dans la même seconde auraient le même identifiant
mkfs.ntfs -Q -q -L Windows "$PRINCIPALE"
mount -t ntfs-3g "$PRINCIPALE" "$MONTAGE"
mkdir -p "$MONTAGE/Windows/System32" "$MONTAGE/Users/Awa/Documents"
printf 'imitation' > "$MONTAGE/Windows/System32/winload.exe"
head -c 200M /dev/urandom > "$MONTAGE/Users/Awa/Documents/memoire.bin"
(cd "$MONTAGE/Users/Awa/Documents" && sha256sum memoire.bin > memoire.sha256)
umount "$MONTAGE"
chmod 0666 "$IMAGE"
