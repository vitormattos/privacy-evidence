#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
# Unpack ABNT/Portuguese TeX resources in a temporary Actions runner directory.
set -euo pipefail

if [[ "${UTFPR_SKIP_SYSTEM_TEX_INSTALL:-0}" != "1" ]]; then
    sudo apt-get update
    sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        latexmk texlive-latex-base texlive-latex-recommended lmodern poppler-utils
fi

tex_temp="$(mktemp -d "${RUNNER_TEMP:-/tmp}/utfpr-tex.XXXXXXXX")"
mkdir -p "$tex_temp/extracted"
(
    cd "$tex_temp"
    apt-get download texlive-publishers texlive-lang-portuguese
    for deb in texlive-publishers_*.deb texlive-lang-portuguese_*.deb; do
        dpkg-deb -x "$deb" extracted
    done
)

tex_tree="$tex_temp/extracted/usr/share/texlive/texmf-dist"
test -s "$tex_tree/tex/latex/abntex2/abntex2cite.sty"
test -s "$tex_tree/bibtex/bst/abntex2/abntex2-alf.bst"
test -s "$tex_tree/bibtex/bib/abntex2/abntex2-options.bib"
test -s "$tex_tree/tex/generic/babel-portuges/brazil.ldf"

echo "Using unpacked ABNT and Brazilian Portuguese TeX resources"
if [[ -n "${GITHUB_ENV:-}" ]]; then
    {
        printf 'TEXINPUTS=%s/tex//:\n' "$tex_tree"
        printf 'BSTINPUTS=%s/bibtex/bst//:\n' "$tex_tree"
        printf 'BIBINPUTS=%s/bibtex/bib//:\n' "$tex_tree"
    } >> "$GITHUB_ENV"
else
    printf 'TEXINPUTS=%s/tex//:\n' "$tex_tree"
    printf 'BSTINPUTS=%s/bibtex/bst//:\n' "$tex_tree"
    printf 'BIBINPUTS=%s/bibtex/bib//:\n' "$tex_tree"
fi
