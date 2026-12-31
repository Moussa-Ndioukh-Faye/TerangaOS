// TérangaOS — choix de la version : les boutons « Télécharger » ouvrent les trois
// versions, puis la marche à suivre. Sans JavaScript, ils mènent à /telecharger.
(function () {
  "use strict";
  const fenetre = document.getElementById("choix-version");
  if (!fenetre || !fenetre.showModal) return;
  const vues = { choix: fenetre.querySelector('[data-vue="choix"]'), suite: fenetre.querySelector('[data-vue="suite"]') };
  const titre = document.getElementById("choix-suite");
  const reessayer = fenetre.querySelector("[data-reessayer]");

  const montrer = (nom) => {
    vues.choix.hidden = nom !== "choix";
    vues.suite.hidden = nom !== "suite";
    fenetre.setAttribute("aria-labelledby", nom === "choix" ? "choix-titre" : "choix-suite");
    if (!fenetre.open) fenetre.showModal();
    fenetre.scrollTop = 0;
    if (nom === "suite") titre.focus();
  };

  document.addEventListener("click", (e) => {
    if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    const lien = e.target.closest("a");
    if (!lien) return;
    if (lien.hasAttribute("data-iso")) {
      // Le navigateur suit le lien : on ajoute seulement la marche à suivre.
      // SourceForge affiche une page : on garde le site ouvert à côté.
      if (lien.hostname === "sourceforge.net") { lien.target = "_blank"; lien.rel = "noopener"; }
      fenetre.querySelector("[data-nom]").textContent = lien.getAttribute("data-iso");
      reessayer.href = lien.href;
      reessayer.target = lien.target;
      reessayer.rel = lien.rel;
      setTimeout(() => montrer("suite"), 150);
    } else if (lien.getAttribute("href") === "/telecharger" && !fenetre.contains(lien)) {
      e.preventDefault();
      montrer("choix");
    } else if (lien.hasAttribute("data-page")) {
      fenetre.close();
    }
  });
  fenetre.addEventListener("click", (e) => {
    if (e.target === fenetre || e.target.closest("[data-fermer]")) fenetre.close();
    else if (e.target.closest("[data-retour]")) montrer("choix");
  });

  // Lien vers une réponse repliée (« Autres cas ») : on l'ouvre
  const ouvrir = () => {
    const cible = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (cible && cible.tagName === "DETAILS") cible.open = true;
  };
  window.addEventListener("hashchange", ouvrir);
  ouvrir();
})();
