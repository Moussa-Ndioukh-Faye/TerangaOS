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
