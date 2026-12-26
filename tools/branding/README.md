# Sources graphiques TérangaOS

Toutes les images de TérangaOS sont des créations originales, dessinées par code
(aucune image externe). Prérequis : `pip install cairocffi numpy opencv-python pillow`.

- `logo_croissant.py` : logo « croissant et baobab » (SVG + PNG) : emblème, versions
  claires, logo complet avec « Innover. Partager. Avancer. » et « Notre Linux, notre fierté ».
- `fonds_dores.py` : fonds « Baobab doré » (bureau, bureau signé, connexion et verrouillage) ;
  accepte une photo en argument.
- `icones_dossiers.py` : dossiers orange (thème d'icônes « TerangaOS »).
- `wallpaper_savane.py` : fond d'écran « Savane », en version violette ou dorée.
- `wallpaper.py` : fond d'écran « Baobab au coucher du soleil » en 4K
  (`python3 wallpaper.py terangaos-baobab-4k.png 7`).
- `accueil_icon.py` : icône « Accueil » (maison orange) du dock.

Les fichiers prêts à l'emploi sont dans `config/includes.chroot/usr/share/`
(`backgrounds/terangaos`, `icons/hicolor/*/apps/`, `terangaos/branding`).
