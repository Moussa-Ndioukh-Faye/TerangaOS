// TérangaOS — mode clair ou sombre. Chargé avant l'affichage pour éviter un flash.
// Sans choix de la personne, le site suit le réglage de l'appareil.
(function () {
  "use strict";
  const racine = document.documentElement;
  const appareil = window.matchMedia("(prefers-color-scheme: dark)");
  const lire = () => { try { return localStorage.getItem("theme"); } catch { return null; } };
  const retenir = (theme) => { try { localStorage.setItem("theme", theme); } catch { /* navigation privée */ } };

  const appliquer = () => {
    const choix = lire();
    const theme = choix === "clair" || choix === "sombre" ? choix : appareil.matches ? "sombre" : "clair";
    racine.dataset.theme = theme;
    const couleur = document.querySelector('meta[name="theme-color"]');
    if (couleur) couleur.content = theme === "sombre" ? "#1f1208" : "#faf5ea";
    const bouton = document.querySelector(".theme-bouton");
    if (bouton) {
      const texte = theme === "sombre" ? "Passer en mode clair" : "Passer en mode sombre";
      bouton.hidden = false;
      bouton.title = texte;
      bouton.setAttribute("aria-label", texte);
    }
  };

  appliquer();
  appareil.addEventListener("change", appliquer);
  window.addEventListener("storage", appliquer);
  document.addEventListener("DOMContentLoaded", () => {
    appliquer();
    const bouton = document.querySelector(".theme-bouton");
    if (!bouton) return;
    bouton.addEventListener("click", () => {
      const theme = racine.dataset.theme === "sombre" ? "clair" : "sombre";
      retenir(theme);
      racine.dataset.theme = theme;  // même si le choix n'a pas pu être retenu
      if (lire() === theme) appliquer();
    });
  });
})();
