# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
LATEXMK ?= latexmk
PYTHON ?= python3

.PHONY: all pdf verify clean
all: pdf

verify:
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-paper.py

pdf: verify
	mkdir -p build
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build article.tex

clean:
	$(LATEXMK) -C -output-directory=build article.tex
