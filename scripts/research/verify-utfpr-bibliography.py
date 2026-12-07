#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Enforce an actual, reproducible BibTeX bibliography for the UTFPR paper.

The .bib database is the sole reference source. After latexmk, the generated
.bbl must contain exactly the citations used by the manuscript (no placeholders,
silently dropped references, or manual \\bibitem entries).
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper" / "utfpr"
TEX = PAPER / "article.tex"
BIB = PAPER / "references.bib"
BBL = PAPER / "build" / "article.bbl"
AUX = PAPER / "build" / "article.aux"
BLG = PAPER / "build" / "article.blg"

REQUIRED_COURSE = {
    "felderer2020",
    "hove2005",
    "cruzes2011",
    "stol2016",
    "linaker2015",
    "gomez2010",
    "carver2010",
    "shull2008",
    "brooks2008",
}


def require(condition: bool, explanation: str) -> None:
    if not condition:
        raise AssertionError(explanation)


def keys_from_tex(tex: str) -> set[str]:
    citations = re.findall(
        r"\\cite(?:online|p|t|author|year|yearpar)?(?:\[[^\]]*\])*\{([^{}]+)\}",
        tex,
    )
    result: set[str] = set()
    for group in citations:
        result.update(k.strip() for k in group.split(",") if k.strip())
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--compiled", action="store_true",
        help="also verify that BibTeX resolved every citation into the generated .bbl",
    )
    args = parser.parse_args()

    tex = TEX.read_text(encoding="utf-8")
    bib = BIB.read_text(encoding="utf-8")
    bib_keys_list = re.findall(
        r"(?mi)^@\s*(?!comment\b|preamble\b|string\b)[a-z]+\s*\{\s*([^,\s]+)\s*,",
        bib,
    )
    bib_keys = set(bib_keys_list)
    cited_keys = keys_from_tex(tex)

    require(len(bib_keys_list) == len(bib_keys), "Duplicate keys in references.bib")
    require(cited_keys, "Manuscript has no BibTeX citations")
    require(
        bib_keys == cited_keys,
        f".bib and manuscript citation keys differ; missing from .bib: "
        f"{sorted(cited_keys - bib_keys)}; uncited in .bib: "
        f"{sorted(bib_keys - cited_keys)}",
    )
    require(REQUIRED_COURSE.issubset(cited_keys), "Tarefa-1 required bibliographic literature missing")
    require(r"\bibliography{references}" in tex, "Manuscript not linked to references.bib")
    require(r"\usepackage[alf,abnt-emphasize=bf]{abntex2cite}" in tex, "Missing abntex2cite ABNT citation setup")
    require(r"\begin{thebibliography}" not in tex, "Do not embed bibliography manually")
    require(r"\bibitem" not in tex, "Do not embed bibliography entries manually")
    require(r"\nocite{*}" not in tex, "Do not indiscriminately list uncited references")

    if args.compiled:
        require(BBL.is_file(), "Missing build/article.bbl: BibTeX has not executed")
        require(AUX.is_file(), "Missing build/article.aux")
        require(BLG.is_file(), "Missing build/article.blg")
        bbl = BBL.read_text(encoding="utf-8")
        aux = AUX.read_text(encoding="utf-8")
        blg = BLG.read_text(encoding="utf-8")
        bibitem_keys = set(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", bbl))
        require(bibitem_keys == cited_keys, f"BibTeX output disagrees with manuscript: {bibitem_keys ^ cited_keys}")
        require(r"\bibstyle{abntex2-alf}" in aux, "Generated .aux does not use ABNT citation style")
        require(
            r"\bibdata{abntex2-options,references}" in aux
            or r"\bibdata{references,abntex2-options}" in aux,
            "Generated .aux does not use references.bib and abntex2-options",
        )
        require(not re.search(r"(?m)^Warning--", blg), "BibTeX warnings in build/article.blg")
        require(r"\begin{thebibliography}" in bbl, "Generated BibTeX bibliography is empty")

    print(
        f"PASS: {len(bib_keys)} entries in references.bib; "
        f"{len(cited_keys)} manuscript citation keys resolved"
        + ("; compiled BibTeX .bbl verified" if args.compiled else "")
    )


if __name__ == "__main__":
    main()
