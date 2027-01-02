# 0011 — Compression du rootfs squashfs : xz par défaut, zstd en option

Date : 2027-01-02
Statut : accepté
Ticket : #102

## Contexte

L'ISO live embarque un rootfs `squashfs` construit par live-build avec des
blocs de 1 Mio (`MKSQUASHFS_OPTIONS=-b 1M`). La compression était fixée à `xz`
dans `build.sh`. `xz` donne l'ISO la plus petite, mais sa décompression est
lente : sur un live USB ou en QEMU, chaque lecture de fichier (noyau,
bibliothèques de GNOME, Firefox, Nautilus) paie ce coût, y compris sur des
machines avec seulement 4 Go de RAM.

Le projet vise une session réactive et un démarrage rapide (docs/QUALITE.md),
tout en gardant chaque ISO sous la limite de 2 Gio par fichier des releases
GitHub.

## Options envisagées

| Algorithme | Taille | Décompression | Verdict |
| :--- | :--- | :--- | :--- |
| `xz` | meilleure | lente (LZMA2) | **retenu** : sous 2 Gio, moins de données à télécharger |
| `zstd` | +5 à +12 % (mesuré) | rapide | en option : construction et session d'essai plus rapides |
| `lz4` / `lzo` | nettement plus grosse | très rapide | trop pénalisant pour le débit réseau et les clés USB de 8–16 Go |
| `gzip` | ~15 % plus grosse que xz | moyenne | sans avantage décisif sur zstd |

## Éléments mesurés par des tiers (références, pas des mesures TerangaOS)

Ces chiffres proviennent de benchmarks publics sur des arborescences Debian
comparables ; ils servent à motiver le choix par défaut et doivent être
confirmés sur les ISO TerangaOS avec `tests/benchmark-squashfs.sh`.

| Source | Taille xz | Taille zstd | Δ taille | Décompression / boot |
| :--- | ---: | ---: | ---: | :--- |
| [baryluk/squashfs-benchmarks](https://gist.github.com/baryluk/128a6c31d821060d11184814911567c0) (chroot ~72,9 Gio, blocs 128 Kio, mksquashfs 4.7.5) | 22,75 Gio | 24,19 Gio (niv. 15) | +6,3 % | 100 lectures 4 Kio : 0,663 s → 0,064 s (**~10×**) ; compression 671 s → 473 s (−30 %) |
| [Slackware liveslak](https://blog.slackware.nl/liveslak-1-3-0-with-speed-improvements/) (ISO live en VM) | référence | ~+10 % | ~+10 % | démarrage VM réduit de 20 à 80 % |
| [Snapcraft](https://snapcraft.io/blog/why-lzo-was-chosen-as-the-new-compression-method) (lancement à froid de snaps) | pire cas | bien plus rapide | — | xz identifié comme le principal facteur de lenteur au lancement des applications |

D'autres distributions ont fait le même arbitrage : NixOS compresse ses ISO
avec `zstd` (niveau 19), et live-build trixie propose
`--chroot-squashfs-compression-type zstd`.

### Tableau avant/après — mesure TerangaOS réelle (core, 2027-01-02, WSL2/KVM)

Mesure exécutée sur Debian 13 (trixie) dans WSL2 (`6.18.58.1-microsoft-standard-WSL2`, KVM activé, `qemu-system-x86_64 -accel kvm -cpu host -m 4096 -smp 2`). Commande : `sudo ./tests/benchmark-squashfs.sh --variant core --reuse` (après build xz initial). Rapport brut : `build/bench-core/rapport.md`.

| Métrique | xz (avant) | zstd (après) | Δ |
| :--- | ---: | ---: | ---: |
| Taille ISO | 2 066 153 472 o (1 970 Mio) | 2 308 145 152 o (2 201 Mio) | **+11,7 %** |
| Temps de construction ISO | 2 699 s (45 min) | 1 404 s (23 min) | **−48 %** |
| `systemd-analyze` (kernel + userspace = total) | 7,514 s + 2 min 53,590 s = **3 min 1,105 s** | 9,085 s + 2 min 29,946 s = **2 min 39,031 s** | **−22 s (−12 %)** |
| `systemd-analyze blame` (top services) | non capturé (service bench : session X11 non détectée) | non capturé (idem) | à refaire |
| QEMU → bureau GNOME | non capturé (idem) | non capturé (idem) | à refaire |
| Lancement Firefox ESR (froid) | non capturé (idem) | non capturé (idem) | à refaire |
| Lancement Nautilus (froid) | non capturé (idem) | non capturé (idem) | à refaire |

Notes :
- Le hook de mesure (`TERANGA_BENCH=1`) a bien démarré en session live, mais a échoué à détecter une session X11 GNOME (`wmctrl`/DISPLAY) dans ce run QEMU ; la ligne `Startup finished` du système (PID 1) a été relevée directement depuis la console série.

### Tailles mesurées sur GitHub Actions (1.6.1, 2027-01-02)

Limite GitHub : 2 048 Mio par fichier.

| Variante | xz | zstd niveau 15 | zstd niveau 22 |
| :--- | ---: | ---: | ---: |
| `core` | 1 972 Mio | 2 203 Mio | 2 071 Mio |
| `cyber` | 2 026 Mio | 2 272 Mio | 2 133 Mio |

## Décision

- **`xz` reste la compression par défaut** de toutes les variantes : avec zstd,
  même au niveau 22, `core` et `cyber` dépassent la limite de 2 Gio et il
  faudrait couper les ISO ou changer d'hébergement.
- Le gain de zstd ne concerne que la session d'essai sur clé USB : une fois
  installé, le système ne lit plus l'image squashfs. En face, chaque
  téléchargement pèserait environ 230 Mio de plus, un coût réel pour les
  utilisateurs qui paient leurs données au Mo.
- **`SQUASHFS_COMPRESSION=zstd` reste disponible** (avec
  `SQUASHFS_COMPRESSION_LEVEL`) : utile pour les essais, la construction étant
  deux fois plus rapide. `build-docker.sh` et la CI transmettent ces variables.
- À revoir si l'ISO maigrit assez pour que zstd tienne sous 2 Gio : il manque
  environ 25 Mio pour `core` au niveau 22.

## Méthode de mesure reproductible

Sur Debian 13 (trixie) avec ext4, qemu-system-x86 et KVM :

```bash
sudo ./tests/benchmark-squashfs.sh --variant core
```

Sur Ubuntu (ou tout hôte Linux avec Docker et QEMU), le script construit les
ISO via `build-docker.sh` et lance la mesure QEMU sur l'hôte. Le workflow
`.github/workflows/benchmark-squashfs.yml` exécute exactement ce protocole sur
le runner KVM de GitHub Actions (onglet Actions → Benchmark squashfs → Run
workflow).

Le script construit les deux ISO avec `TERANGA_BENCH=1` (hook
`config/hooks/bench/0355-perf-bench.hook.chroot`, absent des ISO publiques),
démarre chacune dans QEMU, collecte `systemd-analyze`,
`systemd-analyze blame`, le temps jusqu'au bureau GNOME et le lancement à
froid de Firefox ESR et Nautilus, puis écrit un tableau avant/après dans
`build/bench-<variante>/rapport.md`.

En l'absence de KVM, les temps QEMU (TCG) ne sont pas représentatifs du
matériel : seul le comparatif relatif xz/zstd dans les mêmes conditions reste
exploitable.

## Conséquences

- Aucun changement pour les utilisateurs : même taille, même hébergement.
- Les contributeurs peuvent construire plus vite avec zstd, et refaire la
  comparaison à chaque version avec le même protocole.
