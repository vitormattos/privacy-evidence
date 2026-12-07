# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
LATEXMK ?= latexmk
PYTHON ?= python3

.PHONY: all pdf verify clean
all: pdf

verify:
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-paper.py
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-links.py
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-bibliography.py

pdf: verify
	mkdir -p build
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build article.tex
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-bibliography.py --compiled
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-links.py --pdf
	cd ../.. && $(PYTHON) scripts/research/verify-utfpr-typesetting.py

clean:
	$(LATEXMK) -C -output-directory=build article.tex
