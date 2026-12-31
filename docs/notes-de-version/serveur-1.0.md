## TérangaOS Serveur 1.0 « Walo »

Une commande transforme un Debian 13 en serveur TérangaOS. Debian, vos services, vos comptes et vos fichiers restent en place.

### Installer

Sur un Debian 13 sans bureau (ordinateur, VPS ou machine virtuelle) :

```bash
wget -qO- https://terangaos.com/serveur.sh | sudo bash
```

Puis activez le pare-feu :

```bash
sudo teranga-serveur proteger
```

### Ce que vous obtenez

- **Un accueil utile** : à chaque connexion, l'état de la mémoire, du disque, du pare-feu, des services et des sauvegardes.
- **Un pare-feu qui ne vous enferme pas dehors** : sans confirmation de votre part, il se désactive seul.
- **Quatre services au choix** : sites web, dossier partagé, base de données, conteneurs.
- **Des sauvegardes vérifiées**, bases de données comprises, et une restauration qui ne remplace rien sans vous.
- **Les correctifs de sécurité de Debian** chaque jour, sans redémarrage surprise.

### Revenir à Debian

```bash
sudo apt purge terangaos-serveur
```

### À savoir

- Première version : essayez-la d'abord sur une machine sans données importantes.
- Elle est testée en machine virtuelle (UEFI avec Secure Boot, et BIOS), pas encore chez chaque hébergeur.
- Les ports publiés par Docker passent à travers le pare-feu ; la commande explique comment l'éviter.
- Les volumes Docker ne sont pas dans les sauvegardes.
