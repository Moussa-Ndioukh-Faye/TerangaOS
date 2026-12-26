// Données communes du site TérangaOS
export const VERSION = "1.1.1";
export const NOM_CODE = "Djolof";
export const DATE_VERSION = "2026-12-25";
export const DEPOT = "https://github.com/Moussa-Ndioukh-Faye/TerangaOS";
export const DEPOT_API = "https://api.github.com/repos/Moussa-Ndioukh-Faye/TerangaOS";
export const VERSIONS_GITHUB = `${DEPOT}/releases`;
// Projet SourceForge qui héberge les ISO entières (ex. "terangaos").
// Vide : les ISO viennent de GitHub, en deux parties.
export const PROJET_SOURCEFORGE = "";
export const lienIso = (id) =>
  `https://sourceforge.net/projects/${PROJET_SOURCEFORGE}/files/${VERSION}/terangaos-${VERSION}-${id}-amd64.iso/download`;
export const DEPOT_APT = "https://moussa-ndioukh-faye.github.io/TerangaOS/apt";

export const VARIANTES = [
  {
    id: "core",
    nom: "TérangaOS Core",
    resume: "Le bureau complet et les outils de développement.",
    pour: "Études, bureautique, programmation",
    contenu: ["Bureau GNOME 48 « Djolof »", "Firefox, GNOME Logiciels et Flathub", "Python, Node.js, Git, Docker"],
    taille: "≈ 2 Go",
    memoire: "4 Go",
    disque: "25 Go",
    recommande: true,
    publiee: true,
  },
  {
    id: "cyber",
    nom: "TérangaOS Cyber",
    resume: "Core et une boîte à outils de cybersécurité.",
    pour: "Étudiants et professionnels de la sécurité",
    contenu: ["Tout Core", "nmap, Wireshark, hashcat, sqlmap, hydra", "Metasploit (conteneur officiel)"],
    taille: "≈ 3 Go",
    memoire: "4 Go",
    disque: "30 Go",
    publiee: true,
  },
  {
    id: "full",
    nom: "TérangaOS Full",
    resume: "Cyber et l'intelligence artificielle locale.",
    pour: "IA et science des données",
    contenu: ["Tout Cyber", "Ollama pour les modèles locaux", "Jupyter, PyTorch (CPU), pandas"],
    taille: "≈ 7 Go",
    memoire: "8 Go",
    disque: "40 Go",
    publiee: false,
  },
];

export const NAVIGATION = [
  { href: "/fonctionnalites", texte: "Fonctionnalités" },
  { href: "/telecharger", texte: "Télécharger" },
  { href: "/documentation", texte: "Documentation" },
  { href: "/communaute", texte: "Communauté" },
  { href: "/securite", texte: "Sécurité" },
  { href: "/a-propos", texte: "À propos" },
];
