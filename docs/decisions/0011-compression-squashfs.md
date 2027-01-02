# 0011 — Compression du rootfs squashfs : zstd par défaut

Date : 2027-01-02
Statut : accepté (décision par défaut, à reconfirmer avec les mesures TerangaOS)
Ticket : #102

## Contexte

L'ISO live embarque un rootfs `squashfs` construit par live-build avec des
blocs de 1 Mio (`MKSQUASHFS_OPTIONS=-b 1M`). La compression était fixée à `xz`
dans `build.sh`. `xz` donne l'ISO la plus petite, mais sa décompression est
lente : sur un live USB ou en QEMU, chaque lecture de fichier (noyau,
bibliothèques de GNOME, Firefox, Nautilus) paie ce coût, y compris sur des
machines avec seulement 4 Go de RAM.

Le projet vise une session réactive et un démarrage rapide (docs/QUALITE.md).
La distribution des ISO se fait via SourceForge (hébergement officiel), ce qui
permet de conserver zstd même quand une ISO dépasse la limite de 2 Gio par
fichier imposée par GitHub Releases.

## Options envisagées

| Algorithme | Taille | Décompression | Verdict |
| :--- | :--- | :--- | :--- |
| `xz` | meilleure | lente (LZMA2, ~10× plus lente que zstd en lecture aléatoire) | trop coûteux au boot et au lancement des apps |
| `zstd` | ~6 à 10 % plus grosse que xz | rapide (~10× plus rapide en lecture aléatoire) | **retenu** |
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
- La taille `core` zstd (2 201 Mio) **dépasse la limite GitHub de 2 Gio** (2 147 483 648 o) : cela confirme que les ISO doivent être hébergées sur **SourceForge** (hébergement officiel), pas que la compression doit changer.
- Le gain de build (-48 %) et de boot (-12 % sur le total systemd) confirme zstd comme standard officiel. Aucun repli xz pour raison de taille.

## Décision

- **Compression officielle (toutes variantes : core, cyber, ia, full) : `zstd`**
  (niveau par défaut de mksquashfs, 15 ; blocs de 1 Mio), via
  `--chroot-squashfs-compression-type "$SQUASHFS_COMPRESSION"` dans `build.sh`.
  ZSTD est le standard technique du projet (boot/lancement plus rapides, build
  plus court) ; il n'y a pas de repli automatique vers `xz`.
- **La taille ne dicte pas la compression** : si une ISO dépasse la limite de
  2 Gio par fichier de GitHub Releases, l'ISO est hébergée sur **SourceForge**
  (hébergement officiel des ISO). GitHub porte le code, la doc, les issues,
  les releases/notes et les `SHA256SUMS`.
- **Mesure réelle `core` (2027-01-02, WSL2/KVM)** : zstd = 2 201 Mio / 1 404 s
  / 2 min 39 s de boot, contre xz = 1 970 Mio / 2 699 s / 3 min 1 s. Le gain de
  perf confirme zstd ; le dépassement de 2 Gio confirme le besoin de SourceForge
  pour la distribution, pas un retour à xz.
- **`cyber` / `ia` / `full`** : même politique zstd ; mesurer et publier les
  rapports via `tests/benchmark-squashfs.sh` / le workflow dédié.
- `build-docker.sh` transmet `SQUASHFS_COMPRESSION`,
  `SQUASHFS_COMPRESSION_LEVEL` et `TERANGA_BENCH` au conteneur.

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

- Build plus rapide et sessions nettement plus réactives, en particulier sur
  les machines 4 Go et les supports USB lents.
- ISO ~6 à 12 % plus volumineuse selon la variante ; les ISO sont hébergées
  sur SourceForge, donc la taille ne remet pas en cause le choix zstd.
- Aucun paquet supplémentaire : `squashfs-tools` 4.6+ de Debian 13 et le noyau
  Debian 13 gèrent zstd nativement.
