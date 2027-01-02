// Téléchargements de l'édition IA, par version, d'après l'API publique de
// SourceForge (Download Stats API). Le navigateur ne parle qu'à terangaos.com,
// et SourceForge n'est interrogé que toutes les 15 minutes.
// Réponse : { "versions": { "1.5": 12 } }, ou 502 si un chiffre manque.
import { VERSIONS_IA, SOURCEFORGE } from "../src/data/site.js";

const DEBUT = "2026-12-01"; // avant la première ISO envoyée

async function compter(version) {
  const fin = new Date().toISOString().slice(0, 10);
  const url = `${SOURCEFORGE}/${version}/terangaos-${version}-ia-amd64.iso/stats/json?start_date=${DEBUT}&end_date=${fin}&os_by_country=false`;
  const r = await fetch(url, { signal: AbortSignal.timeout(7000), headers: { Accept: "application/json" } });
  if (!r.ok) throw new Error(`SourceForge ${r.status} (${version})`);
  const { total } = await r.json();
  if (!Number.isInteger(total)) throw new Error(`Total absent (${version})`);
  return [version, total];
}

export async function GET() {
  try {
    const versions = Object.fromEntries(await Promise.all(VERSIONS_IA.map(compter)));
    return Response.json({ versions }, { headers: { "Cache-Control": "public, max-age=0, s-maxage=900, stale-while-revalidate=60" } });
  } catch (e) {
    console.error(e.message);
    return Response.json({ erreur: "SourceForge ne répond pas" }, { status: 502, headers: { "Cache-Control": "no-store" } });
  }
}
