# Guide de TérangaOS

Bienvenue dans TérangaOS, la distribution Linux libre basée sur Debian 13 et
pensée au Sénégal. Ce guide est disponible sans connexion Internet. La
version en ligne est sur <https://terangaos.com/documentation>.

## 1. Premiers pas

- **Accueil** : choix du dock ou de la barre en bas, premiers réglages. Ouverte au
  premier démarrage et à tout moment avec `Super + F1`.
- **Guide** : ce document, dans le dock (**Aide**) ou le menu *Applications > Système*. La
  recherche fonctionne sans accents.
- **Rechercher une application** : appuyez sur `Super` et tapez son nom.
- **Installer un logiciel** : **Atelier** propose les plus utiles par métier.
  **Logiciels** contient tous les autres (paquets Debian et Flathub). Dans un
  terminal : `sudo apt install nom-du-paquet`.
- **Menu Applications**, en haut à gauche : les logiciels par métier, vos dossiers,
  le système (mise à jour, économie de données) et la place du dock.
- **En haut à droite** : Wi-Fi, son, style sombre, verrouillage et extinction.

## 2. Raccourcis clavier

| Raccourci | Action |
| :--- | :--- |
| `Super` | Vue d'ensemble et recherche |
| `Ctrl + Alt + T` | Terminal |
| `Super + Alt + S` | Services sénégalais |
| `Super + F1` | Application Accueil |
| `Super + L` | Verrouiller l'écran |
| `Super + E` | Fichiers |
| `Super + D` | Afficher le bureau |
| `Super + I` | Paramètres |
| `Super + ← / →` | Fenêtre sur la moitié de l'écran |
| `Alt + Tab` | Passer d'une fenêtre à l'autre |
| `Super + Maj + S` ou `Impr. écran` | Capture d'écran |
| `Ctrl + Maj + Échap` | Moniteur système |
| `Alt + F4` | Fermer la fenêtre |

## 3. Vous venez de Windows

La touche `Super` est la touche Windows du clavier. Pour retrouver la barre des
tâches en bas de l'écran : **Accueil**, puis **Barre en bas, comme Windows**.

| Sous Windows | Dans TérangaOS |
| :--- | :--- |
| Menu Démarrer | Touche `Super`, puis tapez un nom |
| Explorateur de fichiers | **Fichiers** (`Super + E`) |
| Panneau de configuration | **Paramètres** (`Super + I`) |
| Gestionnaire des tâches | **Moniteur système** (`Ctrl + Maj + Échap`) |
| Microsoft Store | **Atelier** et **Logiciels** |
| Invite de commandes | **Terminal** (`Ctrl + Alt + T`) |
| Disque `C:` | Votre dossier personnel, dans **Fichiers** |
| Windows Update | Automatique ; ou **Logiciels**, page **Mises à jour** |

### Logiciels équivalents

| Logiciel Windows | À la place |
| :--- | :--- |
| Word, Excel, PowerPoint | **Téranga One** (ouvre et enregistre les mêmes fichiers) |
| Outlook | **Thunderbird** |
| Edge, Chrome | **Firefox**, déjà installé ; Chrome est dans **Logiciels** |
| Visual Studio Code | **VSCodium** (même éditeur) |
| Photoshop | **GIMP** |
| Bloc-notes | **Éditeur de texte** |

### Un fichier .exe ne s'ouvre pas

Un `.exe` est fait pour Windows. Cherchez d'abord le même logiciel dans
**Logiciels**. Sinon, **Bottles** (dans l'Atelier) fait marcher une partie des
programmes Windows. Les jeux avec anti-triche et certains logiciels de
Microsoft ou d'Adobe ne marchent pas.

### Documents, tableaux et présentations

**Téranga One** (dans le dock) crée un document, part d'un modèle (CV, lettre, rapport,
facture, budget, exposé) et montre vos derniers fichiers. Les documents s'enregistrent
aux formats Word, Excel et PowerPoint. Le moteur est LibreOffice.

**Écrire**, **Corriger** et **Résumer** utilisent une IA qui tourne sur votre ordinateur.
Installez d'abord **Alpaca** depuis l'Atelier. Relisez toujours le résultat : l'IA peut
se tromper.

### Ranger les téléchargements

Les nouveaux fichiers du dossier **Téléchargements** vont dans le bon dossier quelques
minutes après leur arrivée. Un dossier qui existe déjà, ici ou dans **Documents**, est
utilisé. Pour corriger, annuler ou couper le rangement, ouvrez **Rangement**. Dans un
terminal :

```bash
teranga-ranger --desactiver   # ou --activer
```

## 4. Internet, Wi-Fi et 4G

- **Wi-Fi** : cliquez sur les icônes en haut à droite, puis sur la flèche à côté
  de **Wi-Fi**, et choisissez votre réseau.
- **Câble** : la connexion est automatique.
- **Clé 4G** : branchez-la, puis choisissez l'opérateur dans *Paramètres*, page
  **Réseau mobile**.
- **Partager votre connexion** : *Paramètres*, page **Wi-Fi**, menu à trois points,
  **Activer le point d'accès Wi-Fi**. Il faut une autre connexion à partager
  (câble ou 4G) et une carte Wi-Fi compatible.

Si aucun réseau n'apparaît, vérifiez que le mode avion est désactivé. Sinon,
la carte Wi-Fi n'est peut-être pas reconnue. Cette commande donne son nom :

```bash
teranga-check --materiel
```

Vous pouvez aussi brancher un téléphone Android en USB et activer sur le
téléphone le partage de connexion par USB.

## 5. Son, écran et imprimante

- **Pas de son** : icônes en haut à droite, flèche à côté du volume, puis choisissez
  la bonne sortie (haut-parleurs, casque ou HDMI).
- **Deuxième écran ou vidéoprojecteur** : `Super + P` choisit entre dupliquer
  et étendre l'affichage. Les réglages sont dans *Paramètres*, page **Écrans**.
- **Texte trop petit** : *Paramètres*, page **Accessibilité**, puis **Vision** et
  **Grand texte**.
- **Imprimante** : branchez-la, puis *Paramètres*, page **Imprimantes**, et
  **Ajouter une imprimante**. Une imprimante réseau est souvent trouvée seule.

## 6. Services sénégalais

`Super + Alt + S` (ou l'application **Services Sénégal**) ouvre une liste de
services en ligne : e-Sénégal, Teledac, Senelec, Sen'Eau, Wave,
ESP/UCAD et RTS. Le choix s'ouvre dans le navigateur :
une connexion Internet est donc nécessaire.

## 7. Économie de données

Avant d'utiliser un forfait mobile ou un partage de connexion, activez
**Économie de données** (menu *Applications > Système* ou application du même nom). La
connexion est alors marquée « limitée » : les mises à jour et GNOME Logiciels
ne téléchargent plus en arrière-plan.

```bash
teranga-data-saver status   # état actuel
teranga-data-saver toggle   # activer / désactiver
```

## 8. Jours fériés

Le calendrier de la barre du haut signale les jours fériés du Sénégal.

```bash
teranga-calendar --liste      # jours fériés de l'année
teranga-calendar --prochain   # prochain jour férié
```

Les dates des fêtes musulmanes (Tamkharit, Magal, Gamou, Korité, Tabaski)
sont indicatives : elles peuvent varier d'un jour selon l'observation de la lune.

## 9. Mises à jour

### Correctifs et logiciels

Les correctifs de sécurité de Debian s'installent automatiquement chaque jour,
sauf sur une connexion limitée. Pour tout mettre à jour, y compris les
paquets TérangaOS :

```bash
sudo apt update && sudo apt upgrade
```

### Nouvelle version de TérangaOS

Un message vous prévient quand une version sort. Cliquez sur **Mettre à jour**,
ou ouvrez le menu **Applications > Système > Mettre à jour TérangaOS**. Dans un terminal :

```bash
teranga-maj              # met à jour
teranga-maj --verifier   # dit seulement ce qui est à jour
```

Sauvegardez vos fichiers avant, puis redémarrez à la fin. Il n'est pas
nécessaire de réinstaller : vos fichiers, vos comptes et vos réglages sont gardés.

## 10. Sécurité

- **Pare-feu** : les connexions qui viennent du réseau sont bloquées. Votre
  navigation n'est pas gênée.
- **AppArmor** : certaines applications sensibles sont limitées à ce dont elles
  ont besoin.
- **Verrouillage** : `Super + L`, ou automatiquement après cinq minutes.

Pour montrer à un autre appareil un site en développement, par exemple sur le
port 3000 :

```bash
sudo firewall-cmd --add-port=3000/tcp   # jusqu'au redémarrage
sudo firewall-cmd --list-ports          # ports ouverts
```

### Sauvegarder ses fichiers

Copiez régulièrement votre dossier personnel sur un disque ou une clé USB, et
gardez-le ailleurs que près de l'ordinateur. Une sauvegarde ne protège que si
vous avez vérifié qu'elle s'ouvre.

## 11. Développement

**Atelier** (dans le dock) montre les outils de chaque métier : *Ouvrir* s'ils sont
installés, *Installer* sinon. Dans la grille d'applications, ils sont réunis dans
le dossier **Développer**.

- Prêts sans Internet : Geany (éditeur de code), Meld, gitg, DB Browser for
  SQLite, Python 3, Node.js, Git, Docker, PostgreSQL (client), gcc et g++.
- En un clic : VSCodium, Android Studio, IntelliJ IDEA, DBeaver, Bruno.

Docker se lance à la première commande ; vérifiez avec `docker ps`. Si vos
conteneurs doivent démarrer avec l'ordinateur : `sudo systemctl enable docker`.
Pour l'utiliser
sans `sudo`, ajoutez-vous au groupe `docker` puis reconnectez-vous. Attention : ce
groupe donne les mêmes pouvoirs que l'administrateur.

```bash
sudo usermod -aG docker "$USER"
```

## 12. Cybersécurité (éditions *cyber* et *full*)

nmap, Wireshark, tcpdump, hashcat, John, hydra, sqlmap, nikto, gobuster,
aircrack-ng et binwalk sont installés. Metasploit tourne dans son conteneur
officiel (le premier lancement télécharge l’image Docker, une seule fois) :

```bash
msfconsole                   # ou : teranga-msf
teranga-msf --mettre-a-jour  # télécharger la dernière version
```

N'utilisez ces outils que sur des systèmes qui vous appartiennent ou pour
lesquels vous avez une autorisation écrite.

Wireshark capture le trafic sans être administrateur. Pour un compte ajouté
après l'installation, remplacez NOM par son nom, puis reconnectez-vous :

```bash
sudo adduser NOM wireshark
```

## 13. Intelligence artificielle

Dans **Atelier**, page **Intelligence artificielle** :

- **Alpaca** : discuter avec un modèle qui tourne sur votre ordinateur, sans envoyer
  vos données. Le modèle se télécharge une fois (plusieurs Go).
- **JupyterLab** : cahiers Python avec PyTorch, Transformers et LangChain.

Les mêmes bibliothèques en ligne de commande :

```bash
teranga-ia installer   # une seule fois, environ 3 Go
teranga-ia jupyter     # ouvre JupyterLab
teranga-ia supprimer   # libère la place
```

Prévoyez 8 Go de mémoire pour un petit modèle, 16 Go pour être à l'aise.

## 14. Installer TérangaOS sur le disque

1. Sauvegardez vos fichiers importants.
2. Dans la session d'essai, cliquez sur **Installer TérangaOS** dans le dock.
3. Choisissez la langue, le fuseau horaire et le clavier.
4. Choisissez le disque : *Effacer le disque*, *Installer à côté* (garder
   Windows : cliquez ensuite sur sa partition dans la barre « Actuel ») ou
   *Partitionnement manuel*. Cochez « Chiffrer le système » pour
   protéger vos données en cas de vol.
5. Créez votre compte et votre mot de passe.
6. Redémarrez et retirez la clé USB quand l'installateur le demande.

### À côté de Windows

1. Sauvegardez vos fichiers.
2. Dans Windows, désactivez BitLocker (ou le chiffrement de l'appareil) et le
   démarrage rapide, puis éteignez complètement l'ordinateur.
3. Dans l'installateur, choisissez *Installer à côté*, cliquez sur la partition de
   Windows dans la barre « Actuel », puis réglez la place dans la barre « Après ».
   Laissez au moins 25 Go à TérangaOS.
4. Au démarrage, choisissez TérangaOS ou Windows dans le menu.

La session d'essai s'ouvre sans mot de passe (utilisateur `teranga`). Sur le
système installé, c'est le mot de passe que vous avez choisi.

## 15. Optimisations

- **ZRAM** : mémoire d'échange compressée en RAM, utile avec 4 Go de mémoire.
- **Réglages réseau et mémoire** adaptés : `/etc/sysctl.d/99-terangaos.conf`.

## 16. En cas de problème

### Machine virtuelle ou vidéos lentes

Dans VMware ou VirtualBox, éteignez la machine, puis dans ses réglages :

- **Affichage** : activez l'**accélération 3D** ;
- **Processeurs** : donnez 4 cœurs si l'ordinateur en a 8 ;
- **Mémoire** : 4 Go au moins.

Si une vidéo saccade encore, choisissez 480p ou 720p dans ses réglages.

### « Impossible de trouver le paquet »

La liste des logiciels est vide ou ancienne. Rechargez-la, puis recommencez :

```bash
sudo apt update
```

### Une mise à jour s'est arrêtée (« dpkg a été interrompu »)

```bash
sudo dpkg --configure -a
sudo apt --fix-broken install
```

### « Impossible d'obtenir le verrou » pendant une installation

Une mise à jour automatique est en cours. Attendez quelques minutes, puis
recommencez : ne supprimez pas le fichier de verrou.

### Le bureau ne répond plus

`Ctrl + Alt + F3` ouvre une console. Connectez-vous, puis relancez l'écran de
connexion (les fenêtres ouvertes sont fermées) :

```bash
sudo systemctl restart gdm3
```

### Mot de passe oublié

Démarrez sur la clé USB de TérangaOS, choisissez *Essayer*, ouvrez **Terminal** et
repérez la partition du système (la plus grande en `ext4`) :

```bash
lsblk -f
```

Remplacez `sda2` par cette partition et `awa` par votre nom d'utilisateur :

```bash
sudo mount /dev/sda2 /mnt
sudo chroot /mnt passwd awa
```

Redémarrez sans la clé. Si le disque est chiffré, il faut d'abord sa phrase
secrète : sans elle, personne ne peut lire les fichiers.

### L'heure est fausse après être passé par Windows

```bash
sudo timedatectl set-local-rtc 1
```

### L'ordinateur est lent

Ouvrez **Moniteur système** (menu *Applications > Système*) pour voir l'application qui utilise
le plus de mémoire ou de processeur. Avec 4 Go de mémoire, fermez les onglets du
navigateur que vous n'utilisez pas.

### Le disque est plein

L'application **Analyseur d'utilisation des disques** montre les gros dossiers. Pour libérer
de la place :

```bash
sudo apt clean             # paquets déjà installés
sudo apt autoremove        # paquets devenus inutiles
flatpak uninstall --unused # composants Flatpak inutiles
```

### Une application ne répond plus

Attendez quelques secondes : GNOME propose de la forcer à quitter. Sinon, ouvrez
**Moniteur système**, sélectionnez l'application et choisissez **Terminer le processus**.

### Vérifier le système

```bash
teranga-check   # vérifie les outils de votre édition
teranga-check --materiel   # décrit l'ordinateur, pour signaler un problème
man teranga-check
```

Signalez un problème ou posez une question :
<https://github.com/Moussa-Ndioukh-Faye/TerangaOS/issues>

---
*TérangaOS — Innover. Partager. Avancer. — Licence GPL-3.0*
