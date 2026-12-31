#!/usr/bin/env python3
"""Traductions de référence anglais / wolof, et génération des fichiers .po et .mo.

Usage (depuis la racine du dépôt) :
    python3 tools/i18n/extraire.py      # met à jour po/terangaos.pot
    python3 tools/i18n/traductions.py   # met à jour po/en.po, po/wo.po et les .mo

Le wolof est une première proposition : il doit être relu par des locuteurs
natifs (ticket « Traduction » sur GitHub). Les corrections se font directement
dans po/wo.po ; ce script ne remplace pas une traduction déjà relue
(entrées sans le drapeau « fuzzy »).
"""
import pathlib
import polib

EN = {
    "Mettre à jour": "Update",
    "Une nouvelle version est disponible. Vos fichiers sont gardés.": "A new version is available. Your files are kept.",
    "Session d'essai : la mise à jour se fait sur le système installé.": "Trial session: updates are done on the installed system.",
    "Le site ne répond pas. Vérifiez Internet, puis relancez.": "The website is not responding. Check your Internet connection, then try again.",
    "Mise à jour de TérangaOS. Vos fichiers sont gardés.": "Updating TérangaOS. Your files are kept.",
    "Tapez votre mot de passe, puis Entrée (rien ne s'affiche pendant la saisie).": "Type your password, then press Enter (nothing is shown while you type).",
    "Appuyez sur Entrée pour fermer.": "Press Enter to close.",
    "Réglage de la connexion impossible": "Could not change the connection setting",
    "Quotidien": "Everyday",
    "Seulement sur vos machines, ou avec une autorisation écrite.": "Only on your own machines, or with written permission.",
    "Logiciels s'ouvre : cliquez sur « Installer ».": "Software is opening: click “Install”.",
    "Textes, tableaux, présentations. Ouvre Word, Excel et PowerPoint.": "Documents, spreadsheets, presentations. Opens Word, Excel and PowerPoint files.",
    "Lit toutes les vidéos et musiques": "Plays every video and music file",
    "Courrier, comme Outlook": "Email, like Outlook",
    "Retouche de photos": "Photo editing",
    "Fait marcher certains programmes Windows (.exe)": "Runs some Windows programs (.exe)",
    "Éditeur de code complet : VS Code sans le suivi de Microsoft": "Full code editor: VS Code without Microsoft tracking",
    "Éditeur de code léger, prêt sans Internet": "Lightweight code editor, ready offline",
    "Créer et lire des bases de données": "Create and read databases",
    "Historique Git en images": "Git history as a graph",
    "Comparer deux fichiers ou deux dossiers": "Compare two files or folders",
    "Console interactive, pip et environnements virtuels": "Interactive console, pip and virtual environments",
    "JavaScript et npm": "JavaScript and npm",
    "Conteneurs et Docker Compose": "Containers and Docker Compose",
    "gcc, g++ et make": "gcc, g++ and make",
    "Client en ligne de commande": "Command-line client",
    "Applications Android": "Android apps",
    "Java et Kotlin": "Java and Kotlin",
    "Toutes les bases de données : MySQL, PostgreSQL, Oracle…": "All databases: MySQL, PostgreSQL, Oracle…",
    "Tester des API, comme Postman": "Test APIs, like Postman",
    "Voir le trafic du réseau": "See network traffic",
    "Machines et ports ouverts d'un réseau": "Machines and open ports on a network",
    "Nmap avec des fenêtres": "Nmap with windows",
    "Tests d'intrusion (téléchargé au premier lancement)": "Penetration testing (downloaded on first launch)",
    "Injections SQL": "SQL injection",
    "Failles connues d'un site web": "Known flaws of a website",
    "Pages cachées d'un site": "Hidden pages of a site",
    "Robustesse des mots de passe, avec la carte graphique": "Password strength, using the graphics card",
    "Robustesse des mots de passe": "Password strength",
    "Robustesse d'une page de connexion": "Login page strength",
    "Sécurité du Wi-Fi": "Wi-Fi security",
    "Contenu d'un fichier binaire": "Contents of a binary file",
    "Débogueur de programmes": "Program debugger",
    "Audit d'un site web": "Website audit",
    "Rétro-ingénierie": "Reverse engineering",
    "Discuter avec une IA sur votre ordinateur, sans envoyer vos données": "Chat with an AI on your computer, without sending your data",
    "Cahiers Python avec PyTorch et Transformers (environ 3 Go)": "Python notebooks with PyTorch and Transformers (about 3 GB)",
    "Console Python avec les bibliothèques d'IA": "Python console with the AI libraries",
    "Ouvrir": "Open",
    "Installer": "Install",
    "Atelier": "Workshop",
    "Pas d'Internet : seuls les logiciels déjà installés s'ouvriront.": "No Internet: only software already installed will open.",
    "Programme Windows": "Windows program",
    "Cherchez d'abord le même logiciel dans Logiciels : beaucoup existent pour TérangaOS. Sinon, Bottles fait marcher une partie des programmes Windows.": "First look for the same software in Software: many exist for TérangaOS. Otherwise, Bottles runs some Windows programs.",
    "Ouvrir Logiciels": "Open Software",
    "Équivalents des logiciels Windows": "Equivalents of Windows software",
    "Outil inconnu": "Unknown tool",
    "Pas installé": "Not installed",
    "Ouvrir Bottles": "Open Bottles",
    "Installer Bottles": "Install Bottles",
    "« {} » est fait pour Windows": "“{}” is made for Windows",
    "Casier judiciaire, certificat de nationalité et autres démarches": "Criminal record, nationality certificate and other procedures",
    "Autorisation de construire": "Building permit",
    "Impôts et domaines": "Taxes and land",
    "Déclarations et paiements (DGID)": "Declarations and payments (DGID)",
    "Fonction publique": "Civil service",
    "Informations du ministère": "Ministry information",
    "La Poste": "Post office",
    "Envois et suivi de colis": "Shipping and parcel tracking",
    "Orientation des bacheliers": "University placement for graduates",
    "Office du bac": "Baccalaureate office",
    "Inscriptions et résultats": "Registration and results",
    "Université Cheikh Anta Diop": "Cheikh Anta Diop University",
    "Bibliothèque de l'UCAD": "UCAD library",
    "Livres, mémoires et thèses": "Books, dissertations and theses",
    "École Supérieure Polytechnique": "Polytechnic School",
    "Université Gaston Berger": "Gaston Berger University",
    "Université numérique Cheikh Hamidou Kane": "Cheikh Hamidou Kane Digital University",
    "Formations au numérique": "Digital skills training",
    "Emploi des jeunes": "Youth employment",
    "Financement des femmes et des jeunes": "Funding for women and young people",
    "Couverture sanitaire universelle": "Universal health coverage",
    "Info santé": "Health information",
    "Ministère de la Santé : numéro vert": "Ministry of Health: toll-free number",
    "Train Dakar - Diamniadio": "Dakar - Diamniadio train",
    "Aéroport de Dakar": "Dakar airport",
    "Météo": "Weather",
    "Radiodiffusion Télévision Sénégalaise": "National radio and television",
    "Agence de Presse Sénégalaise": "National press agency",
    "Quotidien national": "National daily",
    "Bien démarrer": "Get started",
    "Où voulez-vous vos applications ?": "Where do you want your apps?",
    "Le changement est immédiat, et vous pouvez revenir en arrière ici.": "The change is immediate, and you can switch back here.",
    "Dock en bas": "Dock at the bottom",
    "Dock à gauche": "Dock on the left",
    "Barre en bas, comme Windows": "Taskbar at the bottom, like Windows",
    "Et ensuite ?": "What next?",
    "Installer vos logiciels": "Install your software",
    "Bureautique, développement, cybersécurité, IA : l'Atelier les réunit.": "Office, development, cybersecurity, AI: all in the Workshop.",
    "Vous venez de Windows ?": "Coming from Windows?",
    "Où sont les choses, les raccourcis et les logiciels équivalents.": "Where things are, shortcuts and equivalent software.",
    "Numéros d'urgence, démarches et factures.": "Emergency numbers, procedures and bills.",
    "Wi-Fi, imprimante, son, pannes : les réponses, même hors ligne.": "Wi-Fi, printer, sound, problems: answers, even offline.",
    "Geany, Python, Node.js, Git et Docker prêts à l'emploi, et VSCodium en un clic.": "Geany, Python, Node.js, Git and Docker ready to use, and VSCodium in one click.",
    "JupyterLab, PyTorch et modèles locaux : à installer depuis l'Atelier.": "JupyterLab, PyTorch and local models: install them from the Workshop.",
    "TérangaOS est un logiciel libre distribué sous licence GNU GPL version 3. Il est basé sur Debian GNU/Linux et intègre de nombreux logiciels libres, chacun sous sa propre licence (voir /usr/share/doc/*/copyright).\n\nLe logo « croissant et baobab » et les fonds d'écran sont des créations originales du projet TérangaOS. Les symboles des icônes viennent de Phosphor Icons (licence MIT).": "TérangaOS is free software distributed under the GNU GPL version 3. It is based on Debian GNU/Linux and includes many free programs, each under its own licence (see /usr/share/doc/*/copyright).\n\nThe “crescent and baobab” logo and the wallpapers are original creations of the TérangaOS project. The icon symbols come from Phosphor Icons (MIT licence).",
    "Accueil": "Home",
    "Bienvenue dans TérangaOS": "Welcome to TérangaOS",
    "Rechercher un service": "Search a service",
    "Urgences": "Emergencies",
    "À composer sur un téléphone. Visible sans Internet.": "Dial from a phone. Available offline.",
    "Toutes les urgences": "All emergencies",
    "Police, gendarmerie et pompiers": "Police, gendarmerie and fire brigade",
    "SAMU": "Ambulance (SAMU)",
    "Urgence médicale": "Medical emergency",
    "Sapeurs-pompiers": "Fire brigade",
    "Incendie, accident": "Fire, accident",
    "Police secours": "Police",
    "Gendarmerie": "Gendarmerie",
    "Appel gratuit, ou 800 00 20 20": "Free call, or 800 00 20 20",
    "Pas d'Internet : les sites ne s'ouvriront pas.": "No Internet: websites will not open.",
    "Impossible d'ouvrir le navigateur": "Cannot open the browser",
    "Démarches": "Public services",
    "Factures et argent": "Bills and money",
    "Études": "Education",
    "Emploi et entreprise": "Jobs and business",
    "Santé": "Health",
    "Transports et météo": "Transport and weather",
    "Actualités": "News",
    "Électricité": "Electricity",
    "Eau : appel gratuit": "Water: free call",
    "Paiement mobile": "Mobile payment",
    "Bienvenue": "Welcome",
    "Guide": "Guide",
    "Guide de TérangaOS": "TérangaOS guide",
    "Guide (sans Internet)": "Guide (offline)",
    "Ouvrir le guide": "Open the guide",
    "Guide introuvable": "Guide not found",
    "Le fichier du guide est absent : {}": "The guide file is missing: {}",
    "Rechercher dans le guide": "Search the guide",
    "Aucun résultat": "No results",
    "Copier": "Copy",
    "Commande copiée": "Command copied",
    "Jour de l'An": "New Year's Day",
    "Fête de l'Indépendance": "Independence Day",
    "Fête du Travail": "Labour Day",
    "Assomption": "Assumption Day",
    "Toussaint": "All Saints' Day",
    "Noël": "Christmas Day",
    "Lundi de Pâques": "Easter Monday",
    "Ascension": "Ascension Day",
    "Lundi de Pentecôte": "Whit Monday",
    "Tamkharit (Achoura)": "Tamkharit (Ashura)",
    "Magal de Touba": "Grand Magal of Touba",
    "Gamou (Maouloud)": "Gamou (Mawlid)",
    "Korité (Aïd el-Fitr)": "Korité (Eid al-Fitr)",
    "Tabaski (Aïd el-Kébir)": "Tabaski (Eid al-Adha)",
    "(date indicative)": "(estimated date)",
    "Férié :": "Public holiday:",
    "inconnue": "unknown",
    "MANQUANT": "MISSING",
    "variante :": "variant:",
    "Interface": "Desktop",
    "Développement": "Development",
    "Cybersécurité": "Cybersecurity",
    "Intelligence artificielle": "Artificial intelligence",
    "ÉCO": "SAVER",
    "NORMAL": "NORMAL",
    "Aucune connexion active": "No active connection",
    "Économie de données désactivée": "Data saver off",
    "Économie de données activée": "Data saver on",
    "Usage :": "Usage:",
    "Services Sénégal": "Senegal Services",
    "Choisissez un service :": "Choose a service:",
    "Service": "Service",
    "Adresse": "Address",

    "Teledac (urbanisme)": "Teledac (building permits)",
    "Senelec (électricité)": "Senelec (electricity)",
    "Sen'Eau (eau)": "Sen'Eau (water)",
    "Actualités (RTS)": "News (RTS)",
    "Djolof (jour)": "Djolof (day)",
    "Harmattan (soir)": "Harmattan (evening)",
    "Mode activé :": "Mode enabled:",
    "À propos": "About",
    "Fonctionnalités": "Features",
    "Licence": "License",
    "Accueil — TérangaOS": "Welcome — TérangaOS",
    "Une distribution Linux africaine, pensée pour vous.": "An African Linux distribution, designed for you.",
    "TérangaOS allie performance, simplicité et identité africaine pour une expérience numérique souveraine.":
        "TérangaOS combines performance, simplicity and African identity for a sovereign digital experience.",
    "Performances optimales": "Optimised performance",
    "Sécurité renforcée": "Stronger security",
    "Personnalisation avancée": "Advanced customisation",
    "Communauté active": "Active community",
    "Découvrir plus →": "Learn more →",
    "Les piliers de TérangaOS": "The pillars of TérangaOS",
    "Variante installée : {}": "Installed variant: {}",
    "Python, Node.js, Git et Docker prêts à l'emploi.": "Python, Node.js, Git and Docker ready to use.",
    "nmap, Wireshark, hashcat, sqlmap, Metasploit (variantes cyber et full).":
        "nmap, Wireshark, hashcat, sqlmap, Metasploit (cyber and full variants).",
    "Ollama pour les modèles locaux, Jupyter et PyTorch (variante full).":
        "Ollama for local models, Jupyter and PyTorch (full variant).",
    "Services sénégalais": "Senegalese services",
    "Accès rapide aux services publics : SUPER + ALT + S.": "Quick access to public services: SUPER + ALT + S.",
    "Économie de données": "Data saver",
    "Marque la connexion comme limitée pour stopper les téléchargements en arrière-plan.":
        "Marks the connection as metered to stop background downloads.",
    "Thème Djolof / Harmattan": "Djolof / Harmattan theme",
    "Clair le jour, sombre le soir, et les jours fériés du Sénégal.":
        "Light by day, dark in the evening, and Senegal's public holidays.",
    "Raccourcis": "Shortcuts",
    "Vérifier le système": "Check the system",
    "Logiciels": "Software",
    "TérangaOS est un logiciel libre distribué sous licence GNU GPL version 3. Il est basé sur Debian GNU/Linux et intègre de nombreux logiciels libres, chacun sous sa propre licence (voir /usr/share/doc/*/copyright).\n\nLe logo « croissant et baobab », les fonds d'écran et les icônes sont des créations originales du projet TérangaOS.":
        "TérangaOS is free software distributed under the GNU GPL version 3. It is based on Debian GNU/Linux and includes many free software packages, each under its own licence (see /usr/share/doc/*/copyright).\n\nThe “crescent and baobab” logo, the wallpapers and the icons are original works of the TérangaOS project.",
    "Texte de la licence GPL-3.0": "GPL-3.0 licence text",
    "Code source de TérangaOS": "TérangaOS source code",
    "Installer TérangaOS": "Install TérangaOS",
}

# Wolof — première proposition, à relire par des locuteurs natifs.
WO = {
    "Jour de l'An": "Bésu at bu bees",
    "Fête de l'Indépendance": "Bésu Moom-sa-bopp",
    "Fête du Travail": "Bésu Liggéey",
    "Assomption": "Assomption",
    "Toussaint": "Toussaint",
    "Noël": "Noowel",
    "Lundi de Pâques": "Altine Paak",
    "Ascension": "Ascension",
    "Lundi de Pentecôte": "Altine Pantakoot",
    "Tamkharit (Achoura)": "Tamxarit (Ashura)",
    "Magal de Touba": "Màggal Tuubaa",
    "Gamou (Maouloud)": "Gàmmu (Mawlid)",
    "Korité (Aïd el-Fitr)": "Kori (Aïd el-Fitr)",
    "Tabaski (Aïd el-Kébir)": "Tabaski (Aïd el-Kébir)",
    "(date indicative)": "(bës bi dafay mënn a soppiku)",
    "Férié :": "Bésu noflaay :",
    "inconnue": "xamuñu ko",
    "MANQUANT": "AMUL",
    "variante :": "xeet :",
    "Interface": "Biro",
    "Développement": "Defar porogaraam",
    "Cybersécurité": "Kaarange ordinatëer",
    "Intelligence artificielle": "Xel mu ñu defar (IA)",
    "ÉCO": "ÉKO",
    "NORMAL": "NORMAL",
    "Aucune connexion active": "Amul benn connexion bu dox",
    "Économie de données désactivée": "Denc doone yi dafa fey",
    "Économie de données activée": "Denc doone yi dafa taal",
    "Usage :": "Jëfandikoo :",
    "Services Sénégal": "Liggéeyu Senegaal",
    "Choisissez un service :": "Tannal benn liggéey :",
    "Service": "Liggéey",
    "Adresse": "Adrees",

    "Teledac (urbanisme)": "Teledac (tabax)",
    "Senelec (électricité)": "Senelec (kuuraŋ)",
    "Sen'Eau (eau)": "Sen'Eau (ndox)",
    "Actualités (RTS)": "Xibaar (RTS)",
    "Djolof (jour)": "Jolof (bëccëg)",
    "Harmattan (soir)": "Harmattan (ngoon)",
    "Mode activé :": "Anam bi taal na :",
    "À propos": "Ci mbir mi",
    "Fonctionnalités": "Li mu mën a def",
    "Licence": "Lisaas",
    "Accueil — TérangaOS": "Dalal — TérangaOS",
    "Une distribution Linux africaine, pensée pour vous.": "Linux bu Afrig, ñu defar ko ngir yaw.",
    "TérangaOS allie performance, simplicité et identité africaine pour une expérience numérique souveraine.":
        "TérangaOS boole na gaaw, yomb ak cosaanu Afrig, ngir nga moom sa jëfandikoo numerik.",
    "Performances optimales": "Gaaw bu baax",
    "Sécurité renforcée": "Kaarange bu dëgër",
    "Personnalisation avancée": "Nga soppi ko ni nga ko bëgge",
    "Communauté active": "Mbooloo mu dox",
    "Découvrir plus →": "Gis leneen →",
    "Les piliers de TérangaOS": "Kenu TérangaOS yi",
    "Variante installée : {}": "Xeet bi ñu samp : {}",
    "Python, Node.js, Git et Docker prêts à l'emploi.": "Python, Node.js, Git ak Docker pare nañu.",
    "nmap, Wireshark, hashcat, sqlmap, Metasploit (variantes cyber et full).":
        "nmap, Wireshark, hashcat, sqlmap, Metasploit (xeet cyber ak full).",
    "Ollama pour les modèles locaux, Jupyter et PyTorch (variante full).":
        "Ollama ngir modeel yi ci sa ordinatëer, Jupyter ak PyTorch (xeet full).",
    "Services sénégalais": "Liggéeyu Senegaal",
    "Accès rapide aux services publics : SUPER + ALT + S.": "Agsi gaaw ci liggéeyu nguur yi : SUPER + ALT + S.",
    "Économie de données": "Denc doone yi",
    "Marque la connexion comme limitée pour stopper les téléchargements en arrière-plan.":
        "Dafay wone ne connexion bi dafa am dayo, ngir taxawal yebbi yi ci ginnaaw.",
    "Thème Djolof / Harmattan": "Melo Jolof / Harmattan",
    "Clair le jour, sombre le soir, et les jours fériés du Sénégal.":
        "Leer bëccëg, lëndëm ngoon, ak bési noflaay yu Senegaal.",
    "Raccourcis": "Yoon yu gàtt",
    "Vérifier le système": "Seet sistem bi",
    "Logiciels": "Lojisiyel yi",
    "TérangaOS est un logiciel libre distribué sous licence GNU GPL version 3. Il est basé sur Debian GNU/Linux et intègre de nombreux logiciels libres, chacun sous sa propre licence (voir /usr/share/doc/*/copyright).\n\nLe logo « croissant et baobab », les fonds d'écran et les icônes sont des créations originales du projet TérangaOS.":
        "TérangaOS lojisiyel bu ubbeeku la, ñu koy tasaare ci lisaas GNU GPL version 3. Mu ngi tege ci Debian GNU/Linux te boole na ay lojisiyel yu ubbeeku yu bare, ku nekk ak sa lisaas (seetal /usr/share/doc/*/copyright).\n\nLogo « weer ak guy », nataal yi ci biro bi ak ikoon yi, ñoom ñépp porojee TérangaOS moo leen defar.",
    "Texte de la licence GPL-3.0": "Mbindum lisaas GPL-3.0",
    "Code source de TérangaOS": "Kodu TérangaOS",
    "Installer TérangaOS": "Samp TérangaOS",
}

LANGUES = {"en": ("English", EN, False), "wo": ("Wolof", WO, True)}


def main():
    pot = polib.pofile("po/terangaos.pot")
    for code, (nom, table, a_relire) in LANGUES.items():
        chemin = pathlib.Path(f"po/{code}.po")
        ancien = polib.pofile(str(chemin)) if chemin.exists() else None
        po = polib.POFile()
        po.metadata = dict(pot.metadata)
        po.metadata.update({"Language": code, "Language-Team": nom,
                            "Plural-Forms": "nplurals=2; plural=(n != 1);"})
        manquants = []
        for e in pot:
            existant = ancien.find(e.msgid) if ancien else None
            if existant and existant.msgstr and "fuzzy" not in existant.flags:
                msgstr, flags = existant.msgstr, []          # traduction relue : conservée
            else:
                msgstr = table.get(e.msgid, "")
                flags = ["fuzzy"] if (a_relire and msgstr) else []
                if not msgstr:
                    manquants.append(e.msgid)
            po.append(polib.POEntry(msgid=e.msgid, msgstr=msgstr, occurrences=e.occurrences, flags=flags))
        po.save(str(chemin))
        # Le .mo inclut aussi les entrées « fuzzy » (première proposition affichée)
        mo = polib.POFile(); mo.metadata = po.metadata
        for e in po:
            if e.msgstr:
                mo.append(polib.POEntry(msgid=e.msgid, msgstr=e.msgstr))
        dest = pathlib.Path(f"config/includes.chroot/usr/share/locale/{code}/LC_MESSAGES")
        dest.mkdir(parents=True, exist_ok=True)
        mo.save_as_mofile(str(dest / "terangaos.mo"))
        print(f"{code} : {len(po) - len(manquants)}/{len(po)} traduits" + (f", manquants : {manquants}" if manquants else ""))


if __name__ == "__main__":
    main()
