// Vérifie que tous les liens et ressources internes du site construit existent.
// Usage : npm run build && npm run check:liens
import { readdirSync, readFileSync, statSync, existsSync } from "node:fs";
import { join } from "node:path";

const DIST = new URL("../dist/", import.meta.url).pathname;
const pages = [];
const parcourir = (d) => readdirSync(d).forEach((f) => {
  const p = join(d, f);
  if (statSync(p).isDirectory()) parcourir(p);
  else if (f.endsWith(".html")) pages.push(p);
});
parcourir(DIST);

const existe = (chemin) => {
  const c = decodeURI(chemin.split("#")[0].split("?")[0]);
  if (c === "" || c === "/") return true;
  return [c, `${c}.html`, join(c, "index.html")].some((x) => existsSync(join(DIST, x)));
};

let erreurs = 0;
for (const page of pages) {
  const html = readFileSync(page, "utf8");
  for (const [, attr] of html.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
    if (!existe(attr)) { console.error(`${page.replace(DIST, "")} : lien cassé ${attr}`); erreurs++; }
  }
  for (const [, ancre] of html.matchAll(/href="#([^"]+)"/g)) {
    if (!html.includes(`id="${ancre}"`)) { console.error(`${page.replace(DIST, "")} : ancre absente #${ancre}`); erreurs++; }
  }
}
console.log(`${pages.length} pages vérifiées, ${erreurs} erreur(s).`);
process.exit(erreurs ? 1 : 0);
