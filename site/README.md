# Site officiel de TérangaOS

Site statique construit avec [Astro](https://astro.build) et hébergé sur Vercel
(dossier racine du projet Vercel : `site/`). Chaque fusion dans `main` le
redéploie ; chaque pull request reçoit un aperçu.

```bash
cd site
npm ci
npm run dev            # http://localhost:4321
npm run build          # génère dist/
npm run check:liens    # vérifie les liens internes du site construit
```

## Principes

- **Accessibilité** WCAG 2.1 AA : contrastes vérifiés, lien d'évitement,
  navigation au clavier, textes alternatifs, `prefers-reduced-motion`.
- **Vie privée** : aucun cookie, aucun pisteur, polices et images servies
  par le site lui-même.
- **Sécurité** : en-têtes HTTP stricts (`vercel.json`) avec une CSP sans
  `unsafe-inline` ; tout le JavaScript est dans `public/js/`.
- **Référencement** : URL canoniques, Open Graph, données structurées
  schema.org, `sitemap.xml`, `robots.txt`, `/.well-known/security.txt`
  (RFC 9116).
- **Téléchargements** : les ISO sont dans les versions GitHub ;
  `public/js/telechargement.js` lit la dernière version via l'API GitHub, avec
  un lien de secours vers la page des versions.

Pour une nouvelle version : mettre à jour `src/data/site.js` et ajouter
`src/pages/notes-de-version/<version>.astro`.
