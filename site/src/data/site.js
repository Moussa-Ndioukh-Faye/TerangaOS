// Données communes du site TérangaOS
export const VERSION = "1.6.2";
export const NOM_CODE = "Djolof";
// L'ISO IA est construite et envoyée à part (SourceForge) : elle peut suivre plus tard
export const VERSION_IA = "1.5";
// Versions de l'ISO IA envoyées sur SourceForge (nombre de téléchargements)
export const VERSIONS_IA = [VERSION_IA, "1.4.1"];
export const DATE_VERSION = "2027-01-02";
export const COURRIEL = "contact@terangaos.com";
export const CHAINE_WHATSAPP = "https://whatsapp.com/channel/0029VbEbOoE2ZjCjAHuR0y44";
export const DEPOT = "https://github.com/Moussa-Ndioukh-Faye/TerangaOS";
export const DEPOT_API = "https://api.github.com/repos/Moussa-Ndioukh-Faye/TerangaOS";
export const VERSIONS_GITHUB = `${DEPOT}/releases`;
export const SOURCEFORGE = "https://sourceforge.net/projects/terangaos/files";
// Lien de téléchargement d'une édition (voir VARIANTES)
export const lienEdition = (v) => v.lien ?? lienIso(v.id);
// Lien direct vers l'ISO entière (un seul fichier, moins de 2 Gio)
export const lienIso = (id) => `${DEPOT}/releases/download/v${VERSION}/terangaos-${VERSION}-${id}-amd64.iso`;
// ISO pour processeurs ARM (Mac à puce Apple, dans une machine virtuelle) : bêta, ajoutée à la 1.6.1
export const VERSION_MAC = "1.6.2";
export const LIEN_MAC = `${DEPOT}/releases/download/v${VERSION_MAC}/terangaos-${VERSION_MAC}-core-arm64.iso`;
export const TAILLE_MAC = "1,9 Go";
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
    contenu: ["Bureau GNOME 48, dock ou barre en bas", "Geany, DB Browser, Meld, gitg", "Python, Node.js, Git, Docker, C/C++", "Téranga One : textes, tableaux, présentations", "Atelier : VSCodium, VLC, IA en un clic"],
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
    usage: `La version Core, avec les outils d'IA en plus. Il faut 8 Go de mémoire.${VERSION_IA === VERSION ? "" : ` C'est la ${VERSION_IA} : passez à la ${VERSION} après l'installation, sans réinstaller.`}`,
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
    lien: `${SOURCEFORGE}/${VERSION_IA}/terangaos-${VERSION_IA}-ia-amd64.iso/download`,
    somme: `${SOURCEFORGE}/${VERSION_IA}/terangaos-${VERSION_IA}-ia-amd64.iso.sha256/download`,
  },
];

// Version serveur : publiée à part (voir serveur/VERSION)
export const VERSION_SERVEUR = "1.0";
export const COMMANDE_SERVEUR = "wget -qO- https://terangaos.com/serveur.sh | sudo bash";

// Fin des correctifs de Debian 13 : https://www.debian.org/releases/trixie/
export const FIN_DEBIAN = "9 août 2028";
export const FIN_DEBIAN_LTS = "30 juin 2030";

// Un rapport par ordinateur essayé : ticket « Rapport de test matériel » ou message
// reçu, avec l'accord de la personne. Ce qu'elle n'a pas dit reste « Non précisé ».
// { modele, memoire, version, demarrage, wifi, son, veille, secureBoot, ticket | par }
export const ORDINATEURS_TESTES = [
  { modele: "MSI CR70", memoire: "4 Go", version: "1.5 IA", demarrage: "Oui, rapide", par: "Jean Jacques Boucheret" },
];

export const NAVIGATION = [
  {
    texte: "Produits",
    liens: [
      { href: "/fonctionnalites", texte: "Ordinateur", detail: "Le bureau complet, pour tous" },
      { href: "/mac", texte: "Mac M1, M2 et suivants", detail: "Dans une machine virtuelle (bêta)" },
      { href: "/teranga-one", texte: "Téranga One", detail: "Textes, tableaux et présentations" },
      { href: "/telecharger#cyber", texte: "Cybersécurité", detail: "Les outils pour apprendre à protéger" },
      { href: "/telecharger#ia", texte: "Intelligence artificielle", detail: "Des modèles sur votre machine" },
      { href: "/serveur", texte: "Serveur", detail: "Applications, sites et fichiers" },
    ],
  },
  {
    texte: "Support",
    liens: [
      { href: "/documentation", texte: "Documentation", detail: "Installer, utiliser, mettre à jour" },
      { href: "/depannage", texte: "Dépannage", detail: "Les erreurs fréquentes et leurs solutions" },
      { href: "/support", texte: "Durée de support", detail: "Jusqu'à quand chaque version est corrigée" },
      { href: "/materiel", texte: "Ordinateurs testés", detail: "Ce qui marche, et ce qu'il faut essayer" },
      { href: "/securite", texte: "Sécurité", detail: "Protections et signalement d'une faille" },
    ],
  },
  {
    texte: "Le projet",
    liens: [
      { href: "/a-propos", texte: "À propos", detail: "Mission, histoire et licence" },
      { href: "/actualites", texte: "Actualités", detail: "Les nouveautés, version par version" },
      { href: "/systeme-exploitation-senegalais", texte: "Pourquoi au Sénégal", detail: "Un système pensé pour nos réalités" },
      { href: "/venir-de-windows", texte: "Venir de Windows", detail: "Retrouver ses repères et ses fichiers" },
    ],
  },
  { href: "/communaute", texte: "Communauté" },
];

// Actualités, de la plus récente à la plus ancienne
export const ACTUALITES = [
  { date: "2027-01-02", titre: "TérangaOS 1.6.2", texte: "Un démarrage plus court depuis la clé USB et une façon simple de désinstaller une application.", href: "/notes-de-version/1.6.2" },
  { date: "2027-01-02", titre: "TérangaOS pour Mac M1, M2 et suivants (bêta)", texte: "Une ISO pour les puces Apple, à ouvrir dans une machine virtuelle, à côté de macOS.", href: "/mac" },
  { date: "2027-01-02", titre: "TérangaOS 1.6.1", texte: "Téranga One pour écrire, calculer et présenter, et un rangement automatique des téléchargements.", href: "/notes-de-version/1.6.1" },
  { date: "2027-01-01", titre: "TérangaOS 1.6", texte: "Un nouveau bureau : dock en bas, modes clair et sombre complets, et des icônes que tout le monde reconnaît.", href: "/notes-de-version/1.6" },
  { date: "2026-12-31", titre: "TérangaOS Serveur 1.0", texte: "Une commande transforme un Debian 13 en serveur, et git push met vos applications en ligne.", href: "/serveur" },
  { date: "2026-12-31", titre: "TérangaOS 1.5", texte: "La mise à jour se lance depuis le bureau, et six défauts sont corrigés par un premier contributeur extérieur.", href: "/notes-de-version/1.5" },
  { date: "2026-12-30", titre: "TérangaOS 1.4.1", texte: "Correction de la langue du système : JupyterLab et d'autres outils Python démarrent.", href: "/notes-de-version/1.4.1" },
  { date: "2026-12-29", titre: "TérangaOS 1.4", texte: "Des logiciels pour chaque métier, de nouvelles icônes et une transition plus facile depuis Windows.", href: "/notes-de-version/1.4" },
  { date: "2026-12-28", titre: "TérangaOS 1.3", texte: "L'installation fonctionne sans Internet et le système est mieux protégé.", href: "/notes-de-version/1.3" },
  { date: "2026-12-26", titre: "TérangaOS 1.2.1", texte: "Une correction importante de l'installation sur les ordinateurs en mode BIOS.", href: "/notes-de-version/1.2.1" },
  { date: "2026-12-26", titre: "TérangaOS 1.2", texte: "Un nouveau design, du bureau à l'écran de connexion.", href: "/notes-de-version/1.2" },
  { date: "2026-12-25", titre: "TérangaOS 1.1", texte: "Mises à jour de sécurité automatiques et interface en anglais et en wolof.", href: "/notes-de-version/1.1" },
];
export const dateLongue = (d) => new Date(d).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
