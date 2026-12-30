// Problèmes fréquents et solutions (page /depannage). Le HTML est permis dans « r ».
const CMD = (t) => `<pre><code>${t}</code></pre>`;
export const PROBLEMES = [
  { theme: "Clé USB et installation", id: "installation", cas: [
    { q: "L'ordinateur démarre sur Windows, pas sur la clé USB", r: `<p>Il faut choisir la clé au démarrage. Éteignez, rallumez, et appuyez plusieurs fois sur la touche du menu de démarrage : <kbd>F12</kbd> (Lenovo, Dell, Acer), <kbd>F9</kbd> (HP), <kbd>Échap</kbd> ou <kbd>F8</kbd> (Asus). Dans Windows, désactivez aussi le « démarrage rapide ».</p>` },
    { q: "« Security violation » ou « Verification failed » au démarrage", r: `<p>Secure Boot refuse le démarrage. L'ISO contient un chargeur signé : écrivez la clé à nouveau avec balenaEtcher ou Rufus en mode « image DD ». Si le message reste, désactivez Secure Boot dans les réglages du BIOS le temps de l'installation.</p>` },
    { q: "La clé démarre puis l'écran reste noir", r: `<p>C'est souvent la carte graphique. Dans le menu de démarrage, choisissez « Essayer TérangaOS (mode sans échec) ». Elle utilise un affichage simple, suffisant pour installer.</p>`, },
    { q: "L'installateur ne voit pas mon disque", r: `<p>Beaucoup de portables récents règlent le disque en mode « RAID » ou « Intel RST ». Dans le BIOS, passez le contrôleur SATA/NVMe en <strong>AHCI</strong>. Si Windows est installé, suivez d'abord la procédure de Microsoft pour passer en AHCI, sinon Windows ne démarrera plus.</p>` },
    { q: "« Pas assez d'espace disque »", r: `<p>Il faut 25 Go au moins. À côté de Windows, libérez de la place depuis Windows (Gestion des disques &gt; Réduire le volume), puis relancez l'installateur.</p>` },
    { q: "Après l'installation, l'ordinateur revient sur la clé", r: `<p>Retirez la clé USB (ou, dans VMware et VirtualBox, déconnectez le fichier ISO du lecteur CD), puis redémarrez.</p>` },
    { q: "Windows n'apparaît plus au démarrage", r: `<p>Démarrez TérangaOS, ouvrez le terminal, puis refaites le menu :</p>${CMD("sudo update-grub")}<p>La liste affichée doit contenir « Windows Boot Manager ». Vos fichiers Windows ne sont pas effacés par ce menu.</p>` },
  ] },
  { theme: "Démarrage et connexion", id: "demarrage", cas: [
    { q: "Quel est le mot de passe de la session d'essai ?", r: `<p>Il n'y en a pas : la session d'essai s'ouvre seule (utilisateur <code>teranga</code>). Sur le système installé, c'est celui que vous avez choisi pendant l'installation.</p>` },
    { q: "J'ai oublié mon mot de passe", r: `<p>Démarrez sur la clé USB, choisissez « Essayer », ouvrez le terminal et repérez la partition du système (la plus grande en <code>ext4</code>) :</p>${CMD("lsblk -f")}<p>Remplacez <code>sda2</code> par cette partition et <code>awa</code> par votre nom d'utilisateur :</p>${CMD("sudo mount /dev/sda2 /mnt\nsudo chroot /mnt passwd awa")}<p>Redémarrez sans la clé. Si le disque est chiffré, la phrase secrète est indispensable : sans elle, personne ne peut lire les fichiers.</p>` },
    { q: "Mon mot de passe est refusé alors qu'il est juste", r: `<p>Le clavier est peut-être dans une autre disposition. Sur l'écran de connexion, vérifiez la langue du clavier en haut à droite, et la touche <kbd>Verr. Maj</kbd>.</p>` },
    { q: "Le bureau ne répond plus", r: `<p><kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>F3</kbd> ouvre une console. Connectez-vous, puis relancez l'écran de connexion. Les fenêtres ouvertes seront fermées.</p>${CMD("sudo systemctl restart gdm3")}` },
    { q: "L'heure est fausse quand je passe de Windows à TérangaOS", r: `<p>Windows et Linux ne notent pas l'heure de la même façon. Cette commande suffit :</p>${CMD("sudo timedatectl set-local-rtc 1")}` },
  ] },
  { theme: "Internet et Wi-Fi", id: "internet", cas: [
    { q: "Aucun réseau Wi-Fi n'apparaît", r: `<p>Vérifiez que le mode avion est désactivé. Sinon, cherchez votre carte dans ce rapport :</p>${CMD("teranga-check --materiel")}<p>La ligne « aucun pilote » montre une carte non reconnue. En attendant, branchez un téléphone Android en USB et activez son partage de connexion par USB.</p>` },
    { q: "Le Wi-Fi est connecté mais les pages ne s'ouvrent pas", r: `<p>Coupez puis réactivez le Wi-Fi. Dans un hôtel ou une école, ouvrez <code>http://neverssl.com</code> pour faire apparaître la page de connexion du réseau. Sinon, relancez le réseau :</p>${CMD("sudo systemctl restart NetworkManager")}` },
    { q: "La clé 4G n'est pas reconnue", r: `<p>Attendez une minute après le branchement, puis ouvrez Paramètres &gt; Réseau mobile et choisissez l'opérateur. Si la carte SIM a un code, essayez-la d'abord dans un téléphone.</p>` },
    { q: "Mon forfait part trop vite", r: `<p>Activez <strong>Économie de données</strong> dans le menu Système : les mises à jour et les téléchargements en arrière-plan attendent une autre connexion.</p>` },
  ] },
  { theme: "Affichage, vidéo et son", id: "affichage", cas: [
    { q: "YouTube saccade ou le bureau est lent", r: `<p>Dans une machine virtuelle, l'accélération 3D est presque toujours désactivée. Éteignez-la complètement, puis dans VMware : <strong>Settings &gt; Display &gt; Accelerate 3D graphics</strong> ; dans VirtualBox : <strong>Affichage &gt; Activer l'accélération 3D</strong>. Donnez aussi 4 processeurs et 4 Go de mémoire.</p><p>Si la vidéo s'arrête pour charger, le problème vient de la connexion : choisissez 480p.</p>` },
    { q: "Pas de son", r: `<p>Cliquez sur les icônes en haut à droite, puis sur la flèche à côté du volume, et choisissez la bonne sortie (haut-parleurs, casque, HDMI). Toujours rien ? Relancez le son :</p>${CMD("systemctl --user restart wireplumber pipewire pipewire-pulse")}` },
    { q: "Le deuxième écran ou le vidéoprojecteur reste noir", r: `<p><kbd>Super</kbd> + <kbd>P</kbd> choisit entre dupliquer et étendre. Réglez aussi la fréquence à 60 Hz dans Paramètres &gt; Écrans.</p>` },
    { q: "Tout est trop petit, ou trop grand", r: `<p>Paramètres &gt; Écrans &gt; Échelle. Pour le texte seul : Paramètres &gt; Accessibilité &gt; Vision &gt; Grand texte.</p>` },
    { q: "Mes accents ne sortent pas, le clavier est en anglais", r: `<p>Paramètres &gt; Clavier &gt; Sources de saisie : ajoutez « Français » et placez-le en premier.</p>` },
  ] },
  { theme: "Logiciels et mises à jour", id: "logiciels", cas: [
    { q: "Le script dit « déjà à jour », mais je suis sur une ancienne version", r: `<p>Vous lancez sans doute un ancien script : <code>wget</code> ne remplace pas un fichier existant, il en crée un second nommé <code>mettre-a-jour.sh.1</code>. Remplacez-le, puis relancez :</p>${CMD("wget -O mettre-a-jour.sh https://terangaos.vercel.app/mettre-a-jour.sh\nsudo bash mettre-a-jour.sh")}<p>Pour connaître votre version : <code>cat /etc/terangaos/version</code>.</p>` },
    { q: "« Impossible de trouver le paquet »", r: `<p>La liste des logiciels est vide ou ancienne. Rechargez-la, puis recommencez :</p>${CMD("sudo apt update")}` },
    { q: "« Impossible d'obtenir le verrou »", r: `<p>Une mise à jour automatique est en cours. Attendez quelques minutes, puis recommencez. Ne supprimez pas le fichier de verrou : vous pourriez abîmer le système.</p>` },
    { q: "« dpkg a été interrompu » ou paquets cassés", r: `<p>L'ordinateur s'est sans doute éteint pendant une installation. Réparez :</p>${CMD("sudo dpkg --configure -a\nsudo apt --fix-broken install")}` },
    { q: "Un fichier .exe ne s'ouvre pas", r: `<p>Un <code>.exe</code> est fait pour Windows. Cherchez d'abord le même logiciel dans <strong>Logiciels</strong>. Sinon, <strong>Bottles</strong> fait marcher une partie des programmes Windows. Les jeux avec anti-triche et certains logiciels de Microsoft ou d'Adobe ne marchent pas.</p>` },
    { q: "Une application ne répond plus", r: `<p>Ouvrez Moniteur système, sélectionnez-la, puis « Terminer le processus ».</p>` },
    { q: "Le disque est plein", r: `<p>Analyseur d'utilisation des disques montre les gros dossiers. Pour libérer de la place :</p>${CMD("sudo apt clean\nsudo apt autoremove\nflatpak uninstall --unused")}` },
  ] },
  { theme: "Développement et cybersécurité", id: "developpement", cas: [
    { q: "JupyterLab ne s'ouvre pas (« unknown locale: fr_SN »)", r: `<p>C'est un défaut de la 1.4 et des versions précédentes, sur un système installé. Passez à la 1.4.1, puis redémarrez :</p>${CMD("wget -O mettre-a-jour.sh https://terangaos.vercel.app/mettre-a-jour.sh\nsudo bash mettre-a-jour.sh")}` },
    { q: "Docker : « permission denied »", r: `<p>Mettez <code>sudo</code> devant la commande. Pour l'éviter, ajoutez-vous au groupe <code>docker</code>, puis reconnectez-vous. Attention : ce groupe donne les mêmes pouvoirs que l'administrateur.</p>${CMD('sudo usermod -aG docker "$USER"')}` },
    { q: "pip : « externally-managed-environment »", r: `<p>Debian protège le Python du système. Créez un environnement pour votre projet :</p>${CMD("python3 -m venv .venv\nsource .venv/bin/activate\npip install flask")}` },
    { q: "Mon site n'est pas visible depuis un autre appareil", r: `<p>Le pare-feu bloque les connexions entrantes. Ouvrez le port de votre site, ici 3000, jusqu'au redémarrage :</p>${CMD("sudo firewall-cmd --add-port=3000/tcp")}<p>Le serveur doit aussi écouter sur <code>0.0.0.0</code>, pas seulement sur <code>localhost</code>.</p>` },
    { q: "Wireshark ne montre aucune carte réseau", r: `<p>Votre compte n'est pas dans le groupe <code>wireshark</code>. Remplacez NOM par votre nom d'utilisateur, puis reconnectez-vous :</p>${CMD("sudo adduser NOM wireshark")}` },
    { q: "hashcat ou un modèle d'IA est très lent dans VMware", r: `<p>Une machine virtuelle n'a pas accès à la carte graphique pour le calcul : tout passe par le processeur. Installez TérangaOS sur le disque pour l'utiliser.</p>` },
  ] },
];
