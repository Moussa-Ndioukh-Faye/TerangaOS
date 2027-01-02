// Plan du site pour les moteurs de recherche (généré à la construction)
const PAGES = [
  ["/", "1.0", "weekly"],
  ["/telecharger", "0.9", "weekly"],
  ["/systeme-exploitation-senegalais", "0.9", "monthly"],
  ["/teranga-one", "0.9", "monthly"],
  ["/mac", "0.9", "monthly"],
  ["/serveur", "0.9", "monthly"],
  ["/fonctionnalites", "0.8", "monthly"],
  ["/documentation", "0.8", "monthly"],
  ["/depannage", "0.8", "monthly"],
  ["/venir-de-windows", "0.8", "monthly"],
  ["/notes-de-version/1.6.2", "0.7", "yearly"],
  ["/notes-de-version/1.6.1", "0.7", "yearly"],
  ["/notes-de-version/1.6", "0.5", "yearly"],
  ["/notes-de-version/1.5", "0.5", "yearly"],
  ["/notes-de-version/1.4.1", "0.5", "yearly"],
  ["/notes-de-version/1.4", "0.5", "yearly"],
  ["/notes-de-version/1.3", "0.5", "yearly"],
  ["/notes-de-version/1.2.1", "0.5", "yearly"],
  ["/notes-de-version/1.2", "0.5", "yearly"],
  ["/notes-de-version/1.1.3", "0.5", "yearly"],
  ["/notes-de-version/1.1.2", "0.5", "yearly"],
  ["/notes-de-version/1.1.1", "0.5", "yearly"],
  ["/notes-de-version/1.1", "0.5", "yearly"],
  ["/communaute", "0.6", "monthly"],
  ["/support", "0.6", "monthly"],
  ["/materiel", "0.6", "weekly"],
  ["/actualites", "0.6", "weekly"],
  ["/telechargements", "0.4", "weekly"],
  ["/securite", "0.6", "monthly"],
  ["/a-propos", "0.5", "yearly"],
  ["/mentions-legales", "0.2", "yearly"],
  ["/confidentialite", "0.2", "yearly"],
];

export function GET({ site }) {
  const date = new Date().toISOString().slice(0, 10);
  const urls = PAGES.map(([chemin, priorite, frequence]) =>
    `  <url><loc>${new URL(chemin, site).href}</loc><lastmod>${date}</lastmod><changefreq>${frequence}</changefreq><priority>${priorite}</priority></url>`
  ).join("\n");
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`, {
    headers: { "Content-Type": "application/xml; charset=utf-8" },
  });
}
