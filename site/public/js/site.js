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
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("ouverte")) { fermer(); bouton.focus(); } });
  window.matchMedia("(min-width: 1025px)").addEventListener("change", fermer);

  // Volets du menu : un clic ailleurs ou Échap les referme
  const volets = [...nav.querySelectorAll(".volet")];
  document.addEventListener("click", (e) => { volets.forEach((v) => { if (!v.contains(e.target)) v.open = false; }); });
  document.addEventListener("keydown", (e) => {
    const ouvert = volets.find((v) => v.open);
    if (e.key === "Escape" && ouvert) { ouvert.open = false; ouvert.querySelector("summary").focus(); }
  });
});
