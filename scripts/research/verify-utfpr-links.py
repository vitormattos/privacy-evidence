#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Reject UTM tracking parameters in public research docs and clickable PDF links.

The repository is the source of truth for clean URLs; external applications
may modify the browser address when opening a link, which this cannot control.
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
PDF = PAPER / "build" / "article.pdf"
CANONICAL_PDF = "https://vitormattos.github.io/privacy-evidence/utfpr/article.pdf"
PUBLIC_GLOBS = (
    "README.md",
    "CITATION.cff",
    "docs/**/*.md",
    "paper/**/*.md",
    "paper/**/*.tex",
    "paper/**/*.bib",
    "site/**/*.html",
)

URL_RE = re.compile(r"https?://[^\s{}<>\\]+")


def public_sources() -> list[Path]:
    """Check all maintained research/publication documentation, not test fixtures."""
    return sorted({
        path for pattern in PUBLIC_GLOBS for path in ROOT.glob(pattern)
        if path.is_file()
    })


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
    parser.add_argument("--self-test", action="store_true", help="verify UTM detection cases")
    args = parser.parse_args()

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"]({CANONICAL_PDF})" not in readme:
        raise AssertionError("Research README must link to the canonical published PDF")
    expected_copyable = chr(96) * 3 + "text\n" + CANONICAL_PDF + "\n" + chr(96) * 3
    if expected_copyable not in readme:
        raise AssertionError("Research README must present a copyable canonical PDF URL")

    source_count = 0
    for path in public_sources():
        urls = URL_RE.findall(path.read_text(encoding="utf-8"))
        source_count += check(urls, str(path.relative_to(ROOT)))

    if args.self_test:
        for url in (
            CANONICAL_PDF + "?utm_source=chatgpt.com#cite.basili1994",
            "https://example.org/?UTM_campaign=research",
            "https://example.org/?utm%5Fmedium=email",
            "https://example.org/?x=1&amp;utm_term=privacy",
            "https://example.org/#utm_content=link",
        ):
            if not tracker_names(url):
                raise AssertionError(f"UTM regression test failed: {url}")
        if tracker_names(CANONICAL_PDF + "#cite.basili1994"):
            raise AssertionError("Clean PDF URL falsely flagged")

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
