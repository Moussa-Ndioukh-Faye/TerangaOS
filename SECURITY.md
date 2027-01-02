# Politique de sécurité

## Versions suivies

| Version | Correctifs de sécurité |
| :--- | :--- |
| 1.6, 1.6.1 et 1.6.2 « Djolof » | Oui |
| 1.5 « Djolof » | Oui |
| 1.4 et 1.4.1 « Djolof » | Oui |
| 1.3 « Djolof » | Oui |
| 1.2.1 et antérieures | Correctifs Debian seulement |

TérangaOS repose sur Debian 13 : les failles des paquets Debian sont corrigées par l'[équipe sécurité de Debian](https://www.debian.org/security/) et arrivent par les mises à jour normales (`sudo apt update && sudo apt upgrade`). Cette politique concerne les éléments propres à TérangaOS (scripts de build, hooks, applications `teranga-*`, extension GNOME, configuration).

## Signaler une faille

**Ne créez pas de ticket public.** Utilisez le signalement privé de GitHub :

1. onglet **Security** du dépôt ;
2. **Report a vulnerability** ;
3. décrivez la faille, les versions touchées, les étapes pour la reproduire et son impact.

Si ce bouton n'est pas disponible, contactez le mainteneur principal en message privé ([@Moussa-Ndioukh-Faye](https://github.com/Moussa-Ndioukh-Faye)).

## Ce qui se passe ensuite

| Étape | Délai indicatif |
| :--- | :--- |
| Accusé de réception | 7 jours |
| Évaluation de la gravité | 14 jours |
| Correctif publié (faille grave) | 30 jours |

Merci de ne pas divulguer la faille avant la publication du correctif. Les personnes qui signalent une faille de façon responsable sont remerciées dans le CHANGELOG, si elles le souhaitent.

## Chaîne d'approvisionnement

- Les paquets Debian proviennent des dépôts officiels, vérifiés par la signature de Debian.
- Les composants externes du build sont épinglés : commits précis pour Oh My Zsh et ses extensions, version et empreinte SHA256 pour le script d'installation d'Ollama, versions figées dans `/opt/terangaos/requirements-ai.txt` et `requirements-torch-cpu.txt`.
- Metasploit provient du dépôt Rapid7 historique (`buster`), sans version officielle pour Debian 13 : installation optionnelle, qui peut échouer sans bloquer l'ISO.
- Chaque ISO est accompagnée de son empreinte SHA256 (`terangaos-1.0-<variante>-amd64.iso.sha256`), d'une signature GPG optionnelle (`GPG_KEY=<id> sudo -E ./build.sh`) et de l'inventaire de ses paquets (`/etc/terangaos-sbom.json`).

Vérifier une ISO :

```bash
sha256sum -c terangaos-1.0-core-amd64.iso.sha256
```
