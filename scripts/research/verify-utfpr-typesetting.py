#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Detect specific published UTFPR article typesetting regressions.

Text checks complement visual PDF review, and run against the CI-compiled PDF.
No arbitrary page limit is imposed: the course rubric did not specify one.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "paper" / "utfpr" / "build" / "article.pdf"


def main() -> None:
    if not PDF.is_file():
        raise FileNotFoundError(f"Compiled article not found: {PDF}")
    text = subprocess.check_output(
        ["pdftotext", "-layout", str(PDF), "-"],
        text=True,
        encoding="utf-8",
    )
    pages = [page for page in text.split("\f") if page.strip()]
    if not pages:
        raise AssertionError("Article PDF has no extractable text")
    if "Do levantamento manual à medição" not in pages[0]:
        raise AssertionError("Incorrect title in article PDF")
    if "URLs normalizadas" not in text:
        raise AssertionError("Population table no longer renders 'URLs normalizadas' together")
    if re.search(r"URLs\s+normal-\s*izadas", text, re.IGNORECASE):
        raise AssertionError("Invalid hyphenation 'URLs normal-izadas' in published PDF")
    if "Introdução" not in pages[1] or "Fundamentação teórica" not in pages[1]:
        raise AssertionError("The introduction must retain a concise, readable opening page")
    if "Qualificação semântica por IA" not in text:
        raise AssertionError("Missing the methodological AI-review subsection")
    print(
        f"PASS: {len(pages)} A4 article pages; introduction and theory begin on p. 2; "
        "no 'URLs normal-izadas' break; AI-methodology present"
    )


if __name__ == "__main__":
    main()
