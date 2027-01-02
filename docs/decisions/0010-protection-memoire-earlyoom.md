# 0010 — Protection mémoire : earlyoom

Date : 2027-01-02
Statut : accepté

## Contexte

TerangaOS cible des machines avec 4 Go de RAM minimum. Le système utilise déjà
zram (`zstd`, 50 %, `vm.swappiness=100`), mais sans politique d'OOM en espace
utilisateur : sous forte pression mémoire, la session peut se figer longtemps
avant que le noyau ne récupère la situation.

## Décision

Installer et activer `earlyoom` avec des seuils prudents :

- déclenchement quand la mémoire disponible passe sous 5 % **et** le swap sous 10 % ;
- service systemd activé par le hook `0350-earlyoom.hook.chroot` ;
- configuration dans `/etc/default/earlyoom`.

## Pourquoi earlyoom (et pas systemd-oomd)

- **Simple et prévisible** sur une cible 4 Go : seuils mémoire/swap explicites.
- **Indépendant des cgroups/PSI utilisateur** : fonctionne même si la session
  desktop n'expose pas une pression PSI exploitable de façon fiable.
- **Déjà empaqueté dans Debian 13** et léger.

`systemd-oomd` reste une option future si la gestion par pression PSI/cgroups
devient la référence sur les sessions GNOME ciblées.

## Conséquences

- Réduit les blocages complets en cas de saturation mémoire.
- Un processus peut être terminé en dernier recours (comportement attendu pour
  préserver la réactivité du système).
- Les seuils devront être ajustés après mesures réelles (QEMU + matériel 4 Go).
