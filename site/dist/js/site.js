// TérangaOS — menu mobile (amélioration progressive : sans JavaScript, le menu reste visible)
document.documentElement.classList.add("js");
document.addEventListener("DOMContentLoaded", () => {
  const bouton = document.querySelector(".menu-bouton");
  const nav = document.getElementById("navigation-principale");
  if (!bouton || !nav) return;
  const fermer = () => { nav.classList.remove("ouverte"); bouton.setAttribute("aria-expanded", "false"); };
  bouton.addEventListener("click", () => {
    const ouvert = nav.classList.toggle("ouverte");
    bouton.setAttribute("aria-expanded", String(ouvert));
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { fermer(); bouton.focus(); } });
  window.matchMedia("(min-width: 981px)").addEventListener("change", fermer);
});
