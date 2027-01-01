// TérangaOS — nombre de téléchargements des ISO, lu en direct sur GitHub.
// Sans JavaScript ou si GitHub ne répond pas, la page donne le lien vers GitHub.
(function () {
  "use strict";
  const page = document.querySelector("[data-compteur-api]");
  if (!page || !window.fetch) return;
  const nombre = (n) => n.toLocaleString("fr-FR");
  const etat = page.querySelector("[data-etat]");

  fetch(page.getAttribute("data-compteur-api") + "/releases?per_page=100", { headers: { Accept: "application/vnd.github+json" } })
    .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
    .then((versions) => {
      const total = { core: 0, cyber: 0 };
      const lignes = [];
      versions.filter((v) => !v.draft).forEach((v) => {
        const ligne = { nom: v.tag_name.replace(/^v/, ""), date: v.published_at };
        v.assets.forEach((a) => {
          // Les premières versions étaient en deux morceaux : on compte le premier
          const m = /-(core|cyber)-amd64\.iso(\.part0)?$/.exec(a.name);
          if (!m) return;
          ligne[m[1]] = a.download_count;
          total[m[1]] += a.download_count;
        });
        if ("core" in ligne || "cyber" in ligne) lignes.push(ligne);
      });
      if (!lignes.length) return Promise.reject("aucune ISO");

      const valeurs = { total: total.core + total.cyber, core: total.core, cyber: total.cyber };
      page.querySelectorAll("[data-nombre]").forEach((e) => { e.textContent = nombre(valeurs[e.getAttribute("data-nombre")]); });
      const corps = page.querySelector("tbody");
      lignes.forEach((l) => {
        const tr = corps.insertRow();
        const th = document.createElement("th");
        th.scope = "row";
        th.textContent = l.nom;
        tr.append(th);
        const jour = new Date(l.date).toLocaleDateString("fr-FR", { day: "numeric", month: "short", year: "numeric" });
        const cases = [jour].concat(["core", "cyber"].map((e) => (e in l ? nombre(l[e]) : "–")), nombre((l.core || 0) + (l.cyber || 0)));
        cases.forEach((texte) => { tr.insertCell().textContent = texte; });
      });
      page.querySelector("[data-resultat]").hidden = false;
      etat.hidden = true;
    })
    .catch(() => { etat.textContent = "GitHub ne répond pas pour le moment. Réessayez dans quelques minutes."; });
})();
