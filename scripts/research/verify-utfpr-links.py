#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Reject UTM tracking parameters in UTFPR article sources and clickable PDF links.

Source checks run before LaTeX; --pdf also examines the final PDF annotations.
The actual article uses clean URLs already, so this guards against regressions.
"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper" / "utfpr"
FILES = (PAPER / "article.tex", PAPER / "references.bib")
PDF = PAPER / "build" / "article.pdf"

URL_RE = re.compile(r"https?://[^\s{}<>\\]+")


def tracker_names(url: str) -> list[str]:
    """Identify tracking keys, including percent-encoded and HTML-escaped keys."""
    normalized = unquote(html.unescape(url))
    parsed = urlsplit(normalized)
    names: set[str] = set()
    for part in (parsed.query, parsed.fragment):
        for name, _ in parse_qsl(part.replace(";", "&"), keep_blank_values=True):
            if name.lower().startswith("utm_"):
                names.add(name)
    return sorted(names)


def check(urls: list[str], origin: str) -> int:
    for url in urls:
        names = tracker_names(url)
        if names:
            raise AssertionError(f"{origin}: tracking parameter(s) {names} in {url}")
    return len(urls)


def pdf_urls() -> list[str]:
    if not PDF.is_file():
        raise AssertionError(f"Missing compiled PDF: {PDF}")
    output = subprocess.check_output(
        ["pdfinfo", "-url", str(PDF)], text=True, encoding="utf-8"
    )
    return URL_RE.findall(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", action="store_true", help="also check PDF hyperlinks")
    args = parser.parse_args()

    source_count = 0
    for path in FILES:
        urls = URL_RE.findall(path.read_text(encoding="utf-8"))
        if not urls:
            raise AssertionError(f"No URLs were found in {path}")
        source_count += check(urls, str(path.relative_to(ROOT)))

    pdf_count = 0
    if args.pdf:
        urls = pdf_urls()
        if not urls:
            raise AssertionError("Compiled PDF does not contain clickable URLs")
        pdf_count = check(urls, "compiled PDF")

    print(
        f"PASS: {source_count} source URLs"
        + (f" and {pdf_count} clickable PDF links" if args.pdf else "")
        + "; no UTM query parameters"
    )


if __name__ == "__main__":
    main()
