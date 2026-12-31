// Données communes du site TérangaOS
export const VERSION = "1.4.1";
export const NOM_CODE = "Djolof";
export const DATE_VERSION = "2026-12-30";
export const COURRIEL = "contact@terangaos.com";
export const DEPOT = "https://github.com/Moussa-Ndioukh-Faye/TerangaOS";
export const DEPOT_API = "https://api.github.com/repos/Moussa-Ndioukh-Faye/TerangaOS";
export const VERSIONS_GITHUB = `${DEPOT}/releases`;
export const SOURCEFORGE = "https://sourceforge.net/projects/terangaos/files";
// Lien de téléchargement d'une édition (voir VARIANTES)
export const lienEdition = (v) => v.lien ?? lienIso(v.id);
// Lien direct vers l'ISO entière (un seul fichier, moins de 2 Gio)
export const lienIso = (id) => `${DEPOT}/releases/download/v${VERSION}/terangaos-${VERSION}-${id}-amd64.iso`;
export const LIEN_SOMMES = `${DEPOT}/releases/download/v${VERSION}/SHA256SUMS`;
export const DEPOT_APT = "https://terangaos.com/apt";

export const VARIANTES = [
  {
    id: "core",
    public: "Pour tout le monde",
    usage: "Internet, études, vidéos, documents et programmation.",
    icone: "bureau",
    nom: "TérangaOS Core",
    resume: "Le bureau complet et les outils de développement.",
    pour: "Études, bureautique, programmation",
    contenu: ["Bureau GNOME 48, dock ou barre en bas", "Geany, DB Browser, Meld, gitg", "Python, Node.js, Git, Docker, C/C++", "Atelier : VSCodium, LibreOffice, IA en un clic"],
    taille: "1,8 Go",
    memoire: "4 Go",
    disque: "25 Go",
    recommande: true,
    publiee: true,
  },
  {
    id: "cyber",
    public: "Pour apprendre la cybersécurité",
    usage: "La version Core, avec les outils de sécurité en plus.",
    icone: "bouclier",
    nom: "TérangaOS Cyber",
    resume: "Core et une boîte à outils de cybersécurité.",
    pour: "Étudiants et professionnels de la sécurité",
    contenu: ["Tout Core", "Wireshark, Zenmap, nmap, sqlmap, hashcat, hydra", "Une icône et des exemples pour chaque outil", "Metasploit (conteneur officiel)"],
    taille: "2 Go",
    memoire: "4 Go",
    disque: "30 Go",
    publiee: true,
  },
  {
    id: "ia",
    public: "Pour l'intelligence artificielle",
    usage: "La version Core, avec les outils d'IA en plus. Il faut 8 Go de mémoire.",
    icone: "ia",
    nom: "TérangaOS IA",
    resume: "Core et l'intelligence artificielle sur votre ordinateur.",
    pour: "IA et science des données",
    contenu: ["Tout Core", "Ollama pour les modèles locaux", "JupyterLab, PyTorch (processeur), Transformers", "Prête sans Internet, sauf les modèles à télécharger"],
    taille: "2,3 Go",
    memoire: "8 Go",
    disque: "40 Go",
    publiee: true,
    // Plus de 2 Gio, la limite de GitHub : hébergée sur SourceForge
    lien: `${SOURCEFORGE}/${VERSION}/terangaos-${VERSION}-ia-amd64.iso/download`,
    somme: `${SOURCEFORGE}/${VERSION}/terangaos-${VERSION}-ia-amd64.iso.sha256/download`,
  },
];

export const NAVIGATION = [
  { href: "/fonctionnalites", texte: "Fonctionnalités" },
  { href: "/documentation", texte: "Documentation" },
  { href: "/depannage", texte: "Dépannage" },
  { href: "/communaute", texte: "Communauté" },
  { href: "/securite", texte: "Sécurité" },
  { href: "/a-propos", texte: "À propos" },
];
