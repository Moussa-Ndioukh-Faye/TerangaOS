// Recherche dans la page de dépannage, sans tenir compte des accents
(() => {
  const champ = document.getElementById("recherche-panne");
  if (!champ) return;
  const simple = (t) => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/wi-fi/g, "wifi");
  const pannes = [...document.querySelectorAll("[data-panne]")].map((e) => [e, simple(e.textContent)]);
  document.querySelector("[data-recherche]").hidden = false;
  champ.addEventListener("input", () => {
    const mots = simple(champ.value).split(/\s+/).filter(Boolean);
    let total = 0;
    for (const [element, texte] of pannes) {
      element.hidden = !mots.every((m) => texte.includes(m));
      total += !element.hidden;
    }
    for (const theme of document.querySelectorAll("[data-theme-panne]"))
      theme.hidden = !theme.querySelector("[data-panne]:not([hidden])");
    document.querySelector("[data-aucun]").hidden = total > 0;
  });
})();
