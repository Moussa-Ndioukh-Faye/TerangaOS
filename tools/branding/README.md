# Sources graphiques TérangaOS

- `wallpaper.py` : génère le fond d'écran « baobab au coucher du soleil » en 4K
  (dessin vectoriel original, aucune image externe). `pip install cairocffi`, puis
  `python3 wallpaper.py terangaos-baobab-4k.png 7`.
- `logo-matte.py` : détoure le logo (`docs/brand/terangaos-logo-source.png`) en
  supprimant uniquement le fond relié aux bords de l'image.

Les fichiers prêts à l'emploi sont dans `config/includes.chroot/usr/share/`
(`backgrounds/terangaos`, `icons/hicolor/*/apps/terangaos-logo.png`, `terangaos/branding`).
