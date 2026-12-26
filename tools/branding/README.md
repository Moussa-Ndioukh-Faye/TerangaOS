# Sources graphiques TérangaOS

Le logo, les icônes et les fonds « Savane » et « Baobab » sont dessinés par code. Les fonds
photographiques sont des images fournies par l'auteur du projet ; le manchot Tux qui y figure
est une création de Larry Ewing (lewing@isc.tamu.edu), réalisée avec GIMP. Prérequis : `pip install cairocffi numpy opencv-python pillow`.

- `logo_croissant.py` : logo « croissant et baobab » (SVG + PNG) : emblème, versions
  claires, logo complet avec « Innover. Partager. Avancer. » et « Notre Linux, notre fierté ».
- `fonds_photo.py` : fonds photographiques fournis par Moussa Ndioukh Faye ; compose le fond
  par défaut « Baobab doré » (avec le logo) et celui de la connexion et du verrouillage.
- `icones_dossiers.py` : dossiers orange (thème d'icônes « TerangaOS »).
- `wallpaper_savane.py` : fond d'écran « Savane », version signée.
- `wallpaper.py` : fond d'écran « Baobab au coucher du soleil » en 4K
  (`python3 wallpaper.py terangaos-baobab-4k.png 7`).
- `accueil_icon.py` : icône « Accueil » (maison orange) du dock.

Les fichiers prêts à l'emploi sont dans `config/includes.chroot/usr/share/`
(`backgrounds/terangaos`, `icons/hicolor/*/apps/`, `terangaos/branding`).
