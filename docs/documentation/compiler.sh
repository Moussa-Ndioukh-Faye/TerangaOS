#!/bin/bash
# Compile les documents TérangaOS en PDF (XeLaTeX, deux passes).
# Usage : ./compiler.sh            (tous les documents)
#         ./compiler.sh conception (un seul)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
command -v xelatex >/dev/null || { echo "Installez XeLaTeX : sudo apt install texlive-xetex texlive-lang-french texlive-latex-extra" >&2; exit 1; }

docs=("${@:-conception cahier-des-charges presentation serveur}")
# shellcheck disable=SC2206
docs=(${docs[*]})
mkdir -p pdf _build
for d in "${docs[@]}"; do
    echo "[TERANGA] Compilation de $d..."
    for _ in 1 2; do
        xelatex -interaction=nonstopmode -halt-on-error -output-directory=_build "$d/$d.tex" >/dev/null \
            || { tail -n 30 "_build/$d.log"; exit 1; }
    done
    cp "_build/$d.pdf" "pdf/TerangaOS-$d.pdf"
    echo "[OK] pdf/TerangaOS-$d.pdf"
done
