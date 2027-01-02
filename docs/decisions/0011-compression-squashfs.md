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

Le projet vise une session réactive et un démarrage rapide (docs/QUALITE.md),
tout en gardant chaque ISO sous la limite de 2 Gio par fichier des releases
GitHub.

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

### Tableau avant/après à compléter sur les ISO TerangaOS

| Métrique | xz (avant) | zstd (après) | Mesure TerangaOS |
| :--- | :--- | :--- | :--- |
| Taille ISO | référence | ~+6 à +10 % (estimé) | `build/bench-<variante>/rapport.md` |
| Temps de compression | référence | ~−30 % (estimé) | idem |
| `systemd-analyze` (total) | référence | à mesurer | idem |
| `systemd-analyze blame` | référence | à mesurer | idem |
| QEMU → bureau GNOME | référence | à mesurer | idem |
| Lancement Firefox ESR | référence | à mesurer | idem |
| Lancement Nautilus | référence | à mesurer | idem |

## Décision

- **Défaut : `zstd`** (niveau par défaut de mksquashfs, 15 ; blocs de 1 Mio)
  pour toutes les variantes (`core`, `cyber`, `ia`, `full`), par
  `--chroot-squashfs-compression-type "$SQUASHFS_COMPRESSION"` dans `build.sh`.
- **Garde-fou taille** : chaque ISO doit rester sous 2 Gio (limite GitHub). Si
  une variante — typiquement `full` — dépasse cette limite avec zstd, la
  reconstruire avec `SQUASHFS_COMPRESSION=xz` (ou augmenter le niveau avec
  `SQUASHFS_COMPRESSION_LEVEL=19`) ; le rapport de benchmark signale
  explicitement le dépassement.
- `build-docker.sh` transmet `SQUASHFS_COMPRESSION`,
  `SQUASHFS_COMPRESSION_LEVEL` et `TERANGA_BENCH` au conteneur, afin que la CI
  et les contributeurs obtiennent exactement le même comportement.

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
- ISO ~6 à 10 % plus volumineuse ; à vérifier variante par variante au regard
  de la limite de 2 Gio.
- Aucun paquet supplémentaire : `squashfs-tools` 4.6+ de Debian 13 et le noyau
  Debian 13 gèrent zstd nativement.
