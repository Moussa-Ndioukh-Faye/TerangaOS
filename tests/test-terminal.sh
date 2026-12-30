#!/bin/bash
# Terminal : la langue du système est gardée, et « ai » n'existe qu'avec Ollama.
set -euo pipefail
cd "$(dirname "$0")/.."
ZSHRC=config/includes.chroot/etc/skel/.zshrc
if grep -nE '^ *(export +)?(LANG|LC_[A-Z]+)=' "$ZSHRC"; then
    echo "ÉCHEC : $ZSHRC impose une langue"; exit 1
fi
if grep -n "alias ai=" "$ZSHRC" | grep -v 'command -v ollama'; then
    echo "ÉCHEC : alias « ai » proposé sans vérifier Ollama"; exit 1
fi
echo "OK : terminal"
