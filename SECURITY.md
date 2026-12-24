# Security Policy — TérangaOS

## Reporting a Vulnerability

Si vous découvrez une vulnérabilité dans TérangaOS, merci de la signaler par email à l'équipe de sécurité plutôt que de créer une issue publique.

**Email** : (à définir — ouvrir une issue GitHub pour être contacté)

Ne pas divulguer la vulnérabilité publiquement avant qu'un correctif ne soit disponible.

## Supply Chain

- Les paquets Debian proviennent des dépôts officiels signés.
- Les dépendances externes du build sont épinglées : commits précis pour Oh My Zsh et ses plugins, version fixe pour Ollama (`OLLAMA_VERSION`), versions figées dans `/opt/terangaos/requirements-ai.txt` et `requirements-torch-cpu.txt`.
- Les téléchargements externes restants (installeur Ollama, index PyTorch/pip) passent par HTTPS mais ne font pas encore l'objet d'une vérification SHA256 systématique.
- Metasploit provient d'un dépôt Rapid7 historique (`buster`) sans dépôt officiel pour Debian 13 : son installation est optionnelle et peut échouer sur `trixie` sans bloquer l'ISO.

L'ISO produite est accompagnée de :
- un checksum SHA256 (`terangaos-1.0-<variante>-amd64.iso.sha256`) ;
- une signature GPG détachée optionnelle, activée avec `GPG_KEY=<id> sudo -E ./build.sh`.

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | ✅ Active          |
| < 1.0   | ❌ Pre-release     |
