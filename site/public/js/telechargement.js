// TérangaOS — liens de téléchargement vers la dernière version publiée sur GitHub.
// Sans JavaScript ou si l'API GitHub ne répond pas, les boutons mènent à la
// version indiquée dans la page : rien n'est cassé.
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

  fetch(api + "/releases?per_page=100", { headers: { Accept: "application/vnd.github+json" } })
    .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
    .then((versions) => {
      const total = document.querySelector("[data-total-iso]");
      if (total) {
        // Les premières versions étaient en deux morceaux : on compte le premier
        const n = versions.filter((v) => !v.draft).flatMap((v) => v.assets)
          .reduce((s, a) => s + (/-(core|cyber)-(?:amd64|arm64)\.iso(\.part0)?$/.test(a.name) ? a.download_count : 0), 0);
        const afficher = (nombre, texte) => {
          total.querySelector("strong").textContent = nombre.toLocaleString("fr-FR");
          total.querySelector("span").textContent = texte;
          total.hidden = false;
        };
        if (n) {
          fetch("/api/telechargements-ia")
            .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
            .then((d) => afficher(Object.values(d.versions).reduce((s, x) => s + x, n), "téléchargements"))
            .catch(() => afficher(n, "téléchargements de Core et Cyber"));
        }
      }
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
        if (fichiers.length === 1) {
          lien.href = fichiers[0].browser_download_url;
          lien.setAttribute("download", "");
          if (etat) etat.textContent = "Un seul fichier : " + fichiers[0].name;
        } else {
          // Un bouton par morceau : le fichier se télécharge sans quitter le site.
          let precedent = lien;
          fichiers.forEach((f, i) => {
            const bouton = i === 0 ? lien : lien.cloneNode(true);
            bouton.href = f.browser_download_url;
            bouton.lastChild.textContent = " Partie " + (i + 1) + " sur " + fichiers.length + " (" + taille(f.size) + ")";
            bouton.setAttribute("aria-label", "Télécharger l'ISO " + id + ", partie " + (i + 1) + " sur " + fichiers.length);
            if (i > 0) precedent.after(bouton);
            precedent = bouton;
          });
          if (etat) {
            const guide = document.createElement("a");
            guide.href = version.html_url;
            guide.textContent = "rassemblez-les en un seul fichier";
            etat.replaceChildren("Téléchargez les " + fichiers.length + " parties, puis ", guide, ".");
          }
        }
      });
    })
    .catch(() => {
      /* On garde les liens vers la page des versions GitHub. */
    });
})();
