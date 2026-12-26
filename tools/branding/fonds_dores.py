#!/usr/bin/env python3
"""TérangaOS — fonds d'écran dorés : bureau, bureau signé, connexion et verrouillage.

Usage : python3 fonds_dores.py [photo.jpg]
Sans argument, le fond est dessiné par wallpaper_savane.py ; avec une photo (16:9),
c'est elle qui sert de fond.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
PARTAGE = ICI.parents[1] / "config/includes.chroot/usr/share"
FONDS = PARTAGE / "backgrounds/terangaos"
W, H = 3840, 2160

if len(sys.argv) > 1:
    source = Image.open(sys.argv[1]).convert("RGB")
    k = max(W / source.width, H / source.height)
    source = source.resize((round(source.width * k), round(source.height * k)), Image.LANCZOS)
    x, y = (source.width - W) // 2, (source.height - H) // 2
    fond = source.crop((x, y, x + W, y + H))
else:
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, ICI / "wallpaper_savane.py", f"{d}/f.png", "21", "doree"], check=True)
        fond = Image.open(f"{d}/f.png").convert("RGB")
fond.save(FONDS / "terangaos-dore.jpg", quality=86)

logo = Image.open(PARTAGE / "terangaos/branding/terangaos-logo-full.png")
hauteur = int(0.27 * H)
logo = logo.resize((round(logo.width * hauteur / logo.height), hauteur), Image.LANCZOS)
px = np.asarray(logo).copy()                       # « OS » plus soutenu, lisible sur le ciel doré
texte = px[int(px.shape[0] * 0.62):int(px.shape[0] * 0.86)]
orange = (texte[..., 0] > 190) & (texte[..., 2] < 110)
texte[orange, :3] = (190, 88, 6)
logo = Image.fromarray(px)
signe = fond.copy()
signe.paste(logo, (int(0.745 * W) - logo.width // 2, int(0.105 * H)), logo)
signe.save(FONDS / "terangaos-dore-signe.jpg", quality=86)

# Connexion et verrouillage : même scène, floue et un peu plus sombre
petit = cv2.resize(np.asarray(fond), (960, 540), interpolation=cv2.INTER_AREA)
petit = cv2.GaussianBlur(petit, (0, 0), 9)
grand = cv2.resize(petit, (1920, 1080), interpolation=cv2.INTER_CUBIC)
teinte = np.array([0.78, 0.66, 0.60], np.float32)
Image.fromarray((grand * teinte).astype(np.uint8)).save(FONDS / "terangaos-login.jpg", quality=92)
print("OK", *(p.name for p in sorted(FONDS.glob("*.jpg"))))
