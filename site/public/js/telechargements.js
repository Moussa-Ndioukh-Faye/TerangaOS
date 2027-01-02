// TérangaOS — nombre de téléchargements des ISO, lu sur GitHub (Core et
// Cyber) et sur SourceForge (IA, par /api/telechargements-ia).
// Sans JavaScript ou si GitHub ne répond pas, la page donne le lien vers GitHub.
(function () {
  "use strict";
  const page = document.querySelector("[data-compteur-api]");
  if (!page || !window.fetch) return;
  const nombre = (n) => n.toLocaleString("fr-FR");
  const etat = page.querySelector("[data-etat]");

  const lire = (url) => fetch(url, { headers: { Accept: "application/json" } }).then((r) => (r.ok ? r.json() : Promise.reject(r.status)));

  Promise.all([
    lire(page.getAttribute("data-compteur-api") + "/releases?per_page=100"),
    lire("/api/telechargements-ia").then((d) => d.versions).catch(() => null), // null : SourceForge ne répond pas
  ])
    .then(([versions, ia]) => {
      const total = { core: 0, cyber: 0, ia: 0 };
      const lignes = [];
      versions.filter((v) => !v.draft).forEach((v) => {
        const ligne = { nom: v.tag_name.replace(/^v/, ""), date: v.published_at };
        v.assets.forEach((a) => {
          // Les premières versions étaient en deux morceaux : on compte le premier
          const m = /-(core|cyber)-(?:amd64|arm64)\.iso(\.part0)?$/.exec(a.name);
          if (!m) return;
          ligne[m[1]] = (ligne[m[1]] || 0) + a.download_count; // la version Mac compte avec Core
          total[m[1]] += a.download_count;
        });
        if (ia && ligne.nom in ia) {
          ligne.ia = ia[ligne.nom];
          total.ia += ligne.ia;
        }
        if ("core" in ligne || "cyber" in ligne) lignes.push(ligne);
      });
      if (!lignes.length) return Promise.reject("aucune ISO");

      const valeurs = { total: total.core + total.cyber + total.ia, core: total.core, cyber: total.cyber, ia: ia ? total.ia : null };
      page.querySelectorAll("[data-nombre]").forEach((e) => { 
        const n = valeurs[e.getAttribute("data-nombre")];
        e.textContent = n === null ? "–" : nombre(n);
      });
      page.querySelector("[data-sans-ia]").hidden = !!ia;
      const corps = page.querySelector("tbody");
      lignes.forEach((l) => {
        const tr = corps.insertRow();
        const th = document.createElement("th");
        th.scope = "row";
        th.textContent = l.nom;
        tr.append(th);
        const jour = new Date(l.date).toLocaleDateString("fr-FR", { day: "numeric", month: "short", year: "numeric" });
        const cases = [jour].concat(["core", "cyber", "ia"].map((e) => (e in l ? nombre(l[e]) : "–")), nombre((l.core || 0) + (l.cyber || 0) + (l.ia || 0)));
        cases.forEach((texte) => { tr.insertCell().textContent = texte; });
      });
      page.querySelector("[data-resultat]").hidden = false;
      etat.hidden = true;
    })
    .catch(() => { etat.textContent = "GitHub ne répond pas pour le moment. Réessayez dans quelques minutes."; });
})();
