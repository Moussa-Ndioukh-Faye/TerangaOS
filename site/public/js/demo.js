// TérangaOS — animations : bureau de l'accueil et terminal du serveur.
// Sans JavaScript ou avec « réduire les animations », tout reste visible et fixe.
document.addEventListener("DOMContentLoaded", () => {
  const calme = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const demo = document.querySelector("[data-demo]");
  if (demo) {
    const onglets = [...demo.querySelectorAll("[data-fenetre]")];
    const fenetres = [...demo.querySelectorAll(".demo__fenetre")];
    const pause = demo.querySelector("[data-pause]");
    let rang = 0;
    let minuteur = null;
    let visible = false;
    let arret = calme;
    const montrer = (n) => {
      rang = n;
      fenetres.forEach((f, i) => f.classList.toggle("visible", i === n));
      onglets.forEach((o, i) => o.setAttribute("aria-pressed", String(i === n)));
    };
    const regler = () => {
      clearInterval(minuteur);
      minuteur = !arret && visible ? setInterval(() => montrer((rang + 1) % fenetres.length), 4500) : null;
      pause.textContent = arret ? "Lancer la visite" : "Pause";
    };
    demo.classList.add("demo--prete");
    onglets.forEach((o, i) => o.addEventListener("click", () => { arret = true; montrer(i); regler(); }));
    pause.addEventListener("click", () => { arret = !arret; regler(); });
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; regler(); }, { threshold: 0.35 }).observe(demo);
    montrer(0);
    regler();
  }

  const terminal = document.querySelector("[data-terminal]");
  if (terminal && !calme) {
    const lignes = [...terminal.querySelectorAll(".t-l")];
    lignes.forEach((l) => l.classList.add("cache"));
    const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
    const jouer = async () => {
      for (const l of lignes) {
        l.classList.remove("cache");
        if (!l.classList.contains("t-c")) { await attendre(90); continue; }
        const texte = l.textContent;
        l.classList.add("ecrit");
        for (let i = 1; i <= texte.length; i++) { l.textContent = texte.slice(0, i); await attendre(38); }
        await attendre(450);
        l.classList.remove("ecrit");
      }
    };
    const vue = new IntersectionObserver(([e]) => { if (e.isIntersecting) { vue.disconnect(); jouer(); } }, { threshold: 0.4 });
    vue.observe(terminal);
  }

  // Boutons « Copier » : cachés si le navigateur ne le permet pas
  document.querySelectorAll("[data-copier]").forEach((b) => {
    if (!navigator.clipboard) return;
    b.hidden = false;
    b.addEventListener("click", async () => {
      await navigator.clipboard.writeText(b.dataset.copier);
      b.textContent = "Copié";
      setTimeout(() => { b.textContent = "Copier"; }, 2000);
    });
  });
});
