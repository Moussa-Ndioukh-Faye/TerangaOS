# Guide de TérangaOS

Bienvenue dans TérangaOS, la distribution Linux libre basée sur Debian 13 et
pensée au Sénégal. Ce guide est disponible sans connexion Internet. La
version en ligne, plus complète, est sur <https://terangaos.vercel.app/documentation>.

## 1. Premiers pas

- **Accueil** : présentation du système, ouverte au premier démarrage et à
  tout moment avec `Super + F1`.
- **Rechercher une application** : appuyez sur `Super` et tapez son nom.
- **Installer un logiciel** : application **Logiciels** (paquets Debian et
  Flathub), ou dans un terminal : `sudo apt install nom-du-paquet`.
- **Menus de la barre du haut** : *Applications*, *Raccourcis* et *Système*
  (réglages, économie de données, verrouillage, extinction).

## 2. Raccourcis clavier

| Raccourci | Action |
| :--- | :--- |
| `Super` | Vue d'ensemble et recherche |
| `Ctrl + Alt + T` | Terminal |
| `Super + Alt + S` | Services sénégalais |
| `Super + F1` | Application Accueil |
| `Super + L` | Verrouiller l'écran |

## 3. Services sénégalais

`Super + Alt + S` (ou l'application **Services Sénégal**) ouvre une liste de
services en ligne : service-public.gouv.sn, Teledac, Senelec, Sen'Eau, Wave,
ESP/UCAD et RTS. Le choix s'ouvre dans le navigateur.

## 4. Économie de données

Avant d'utiliser un forfait mobile ou un partage de connexion, activez
**Économie de données** (menu *Système* ou application du même nom). La
connexion est alors marquée « limitée » : les mises à jour et GNOME Logiciels
ne téléchargent plus en arrière-plan.

```bash
teranga-data-saver status   # état actuel
teranga-data-saver toggle   # activer / désactiver
```

## 5. Jours fériés

Le calendrier de la barre du haut signale les jours fériés du Sénégal.

```bash
teranga-calendar --liste      # jours fériés de l'année
teranga-calendar --prochain   # prochain jour férié
```

Les dates des fêtes musulmanes (Tamkharit, Magal, Gamou, Korité, Tabaski)
sont indicatives : elles peuvent varier d'un jour selon l'observation de la lune.

## 6. Mises à jour

Les correctifs de sécurité de Debian s'installent automatiquement chaque jour,
sauf sur une connexion limitée. Pour tout mettre à jour, y compris les
paquets TérangaOS :

```bash
sudo apt update && sudo apt upgrade
```

## 7. Développement

Python 3, Node.js, Git, Docker et les compilateurs C/C++ sont installés.
Docker démarre automatiquement ; vérifiez avec `docker ps`. Pour l'utiliser
sans `sudo`, ajoutez-vous au groupe `docker` puis reconnectez-vous :

```bash
sudo usermod -aG docker "$USER"
```

## 8. Cybersécurité (éditions *cyber* et *full*)

nmap, Wireshark, tcpdump, hashcat, John, hydra, sqlmap, nikto, gobuster,
aircrack-ng et binwalk sont installés. Metasploit tourne dans son conteneur
officiel (le premier lancement télécharge l’image Docker, une seule fois) :

```bash
msfconsole                   # ou : teranga-msf
teranga-msf --mettre-a-jour  # télécharger la dernière version
```

N'utilisez ces outils que sur des systèmes qui vous appartiennent ou pour
lesquels vous avez une autorisation écrite.

## 9. Intelligence artificielle (édition *full*)

Ollama fait tourner des modèles de langage sur votre ordinateur. Le modèle se
télécharge au premier lancement (connexion Internet nécessaire, plusieurs Go) :

```bash
ollama run llama3.1
```

PyTorch, Jupyter, Transformers et LangChain sont dans l'environnement
`/opt/terangaos/ai`, déjà dans le PATH. Lancez Jupyter avec `jupyter-lab`.

## 10. Installer TérangaOS sur le disque

1. Sauvegardez vos fichiers importants.
2. Dans la session d'essai, cliquez sur **Installer TérangaOS** dans le dock.
3. Choisissez la langue, le fuseau horaire et le clavier.
4. Choisissez le disque : *Effacer le disque*, *Installer à côté* (garder
   Windows : cliquez ensuite sur sa partition dans la barre « Actuel ») ou
   *Partitionnement manuel*. Cochez « Chiffrer le système » pour
   protéger vos données en cas de vol.
5. Créez votre compte et votre mot de passe.
6. Redémarrez et retirez la clé USB quand l'installateur le demande.

La session d'essai s'ouvre sans mot de passe (utilisateur `teranga`). Sur le
système installé, c'est le mot de passe que vous avez choisi.

## 11. Optimisations

- **ZRAM** : mémoire d'échange compressée en RAM, utile avec 4 Go de mémoire.
- **Réglages réseau et mémoire** adaptés : `/etc/sysctl.d/99-terangaos.conf`.

## 12. En cas de problème

```bash
teranga-check   # vérifie les outils de votre édition
teranga-check --materiel   # décrit l'ordinateur, pour signaler un problème
man teranga-check
```

Signalez un problème ou posez une question :
<https://github.com/Moussa-Ndioukh-Faye/TerangaOS/issues>

---
*TérangaOS — Innover. Partager. Avancer. — Licence GPL-3.0*
