// TérangaOS — liens de téléchargement vers la dernière version publiée sur GitHub.
// Sans JavaScript ou si l'API GitHub ne répond pas, les boutons mènent à la
// page des versions GitHub : rien n'est cassé.
(function () {
  "use strict";
  const section = document.querySelector("[data-depot-api]");
  if (!section || !window.fetch) return;
  const api = section.getAttribute("data-depot-api");

  const taille = (octets) => {
    const go = octets / 1024 ** 3;
    return go >= 1 ? go.toFixed(2).replace(".", ",") + " Go" : Math.round(octets / 1024 ** 2) + " Mo";
  };
  const date = (iso) => new Date(iso).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });

  fetch(api + "/releases?per_page=10", { headers: { Accept: "application/vnd.github+json" } })
    .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
    .then((versions) => {
      const version = versions.find((v) => !v.draft && v.assets && v.assets.some((a) => /\.iso(\.part\d+)?$/.test(a.name)));
      if (!version) return;
      const info = document.querySelector("[data-version-info]");
      if (info) {
        info.textContent = version.name + (version.prerelease ? " (pré-version)" : "") + " · publiée le " + date(version.published_at);
      }
      const sommes = version.assets.find((a) => a.name === "SHA256SUMS");
      const lienSommes = document.querySelector("[data-lien-sommes]");
      if (sommes && lienSommes) lienSommes.href = sommes.browser_download_url;

      document.querySelectorAll("[data-variante]").forEach((carte) => {
        const id = carte.getAttribute("data-variante");
        const lien = carte.querySelector("[data-lien-iso]");
        const etat = carte.querySelector("[data-etat]");
        if (!lien) return;
        const motif = new RegExp("-" + id + "-amd64\\.iso(\\.part\\d+)?$");
        const fichiers = version.assets.filter((a) => motif.test(a.name)).sort((a, b) => a.name.localeCompare(b.name));
        if (!fichiers.length) {
          if (etat) etat.textContent = "Pas encore publiée dans cette version.";
          return;
        }
        const total = fichiers.reduce((s, a) => s + a.size, 0);
        const tailleCase = carte.querySelector("[data-taille]");
        if (tailleCase) tailleCase.textContent = taille(total);
        if (fichiers.length === 1) {
          lien.href = fichiers[0].browser_download_url;
          lien.setAttribute("download", "");
          if (etat) etat.textContent = fichiers[0].name;
        } else {
          lien.href = version.html_url;
          if (etat) etat.textContent = fichiers.length + " morceaux à rassembler (voir « Vérifier le téléchargement »).";
        }
      });
    })
    .catch(() => {
      /* On garde les liens vers la page des versions GitHub. */
    });
})();
