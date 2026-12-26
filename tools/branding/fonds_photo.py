#!/usr/bin/env python3
"""TérangaOS — fonds d'écran photographiques fournis par Moussa Ndioukh Faye.

Usage : python3 fonds_photo.py importer nom=image [nom=image …]
        python3 fonds_photo.py composer

« importer » recadre les images en 2560x1440 ; « composer » refait, à partir du
baobab doré, le fond par défaut (avec le logo) et celui de la connexion.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

PARTAGE = Path(__file__).resolve().parents[2] / "config/includes.chroot/usr/share"
FONDS = PARTAGE / "backgrounds/terangaos"
W, H = 2560, 1440


def importer(nom, source):
    image = Image.open(source).convert("RGB")
    k = max(W / image.width, H / image.height)
    agrandie = k > 1.1
    image = image.resize((round(image.width * k), round(image.height * k)), Image.LANCZOS)
    x, y = (image.width - W) // 2, (image.height - H) // 2
    image = image.crop((x, y, x + W, y + H))
    if agrandie:
        image = image.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    image.save(FONDS / f"terangaos-{nom}.jpg", quality=86, optimize=True, progressive=True)


def composer():
    fond = Image.open(FONDS / "terangaos-baobab-dore.jpg").convert("RGB")
    logo = Image.open(PARTAGE / "terangaos/branding/terangaos-logo-full.png")
    hauteur = int(0.195 * H)
    logo = logo.resize((round(logo.width * hauteur / logo.height), hauteur), Image.LANCZOS)
    px = np.asarray(logo).copy()                  # « OS » en crème, lisible sur le ciel
    texte = px[int(px.shape[0] * 0.62):int(px.shape[0] * 0.86)]
    texte[(texte[..., 0] > 190) & (texte[..., 2] < 110), :3] = (255, 244, 226)
    logo = Image.fromarray(px)
    signe = fond.copy()
    signe.paste(logo, (int(0.87 * W) - logo.width // 2, int(0.45 * H)), logo)
    signe.save(FONDS / "terangaos-baobab-dore-signe.jpg", quality=88, optimize=True, progressive=True)

    petit = cv2.resize(np.asarray(fond), (960, 540), interpolation=cv2.INTER_AREA)
    petit = cv2.GaussianBlur(petit, (0, 0), 8)
    grand = cv2.resize(petit, (1920, 1080), interpolation=cv2.INTER_CUBIC)
    teinte = np.array([0.74, 0.64, 0.62], np.float32)
    Image.fromarray((grand * teinte).astype(np.uint8)).save(FONDS / "terangaos-login.jpg", quality=92)


if len(sys.argv) > 2 and sys.argv[1] == "importer":
    for argument in sys.argv[2:]:
        importer(*argument.split("=", 1))
elif sys.argv[1:] == ["composer"]:
    composer()
else:
    sys.exit(__doc__)
