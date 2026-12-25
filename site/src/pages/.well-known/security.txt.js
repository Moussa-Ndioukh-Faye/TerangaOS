// RFC 9116 — la date d'expiration est recalculée à chaque construction (1 an)
const DEPOT = "https://github.com/Moussa-Ndioukh-Faye/TerangaOS";

export function GET({ site }) {
  const expire = new Date(Date.now() + 365 * 24 * 3600 * 1000).toISOString().replace(/\.\d+Z$/, "Z");
  const corps = [
    `Contact: ${DEPOT}/security/advisories/new`,
    `Expires: ${expire}`,
    "Preferred-Languages: fr, en",
    `Canonical: ${new URL("/.well-known/security.txt", site).href}`,
    `Policy: ${DEPOT}/blob/main/SECURITY.md`,
    "",
  ].join("\n");
  return new Response(corps, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
