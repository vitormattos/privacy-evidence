#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Validate frozen aggregate evidence used by the UTFPR paper.

This verifies published aggregate arithmetic and provenance IDs.
It does not claim to reproduce the original live-Web acquisition.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "docs" / "research" / "results"
PREFIX = "ipb-2026-10-05-"
RUN = "01a10a29-cf8d-7711-8e6d-ec954e592cc2"
DATASET_HASH = "094e991b22293d78a11bc18ec2fb191d612b66ecad65145466d22108db4bf022"

def load(name: str) -> dict:
    data = json.loads((DIR / (PREFIX + name + ".json")).read_text(encoding="utf-8"))
    assert data["researchRun"] == RUN, name
    assert data["datasetHash"] == DATASET_HASH, name
    return data

def close(value: float, expected: float, description: str) -> None:
    if not math.isclose(value, expected, abs_tol=1e-10):
        raise AssertionError(f"{description}: {value} != {expected}")

def main() -> None:
    attr = load("attrition-summary")
    miss = load("missingness-sensitivity")
    sel = load("selective-measurability")
    s = attr["summary"]
    assert s["sourcePopulation"] == 2993
    assert s["normalizedResources"] == 658
    assert s["websiteEligibleResources"] == 589
    assert s["canonicalWebsiteUnits"] == 566
    assert s["fullyMeasuredUnits"] == 193
    assert s["partiallyMeasuredUnits"] == 12
    assert s["observedUnits"] == 205
    assert s["notMeasurableUnits"] == 361
    assert sum(s["terminalStages"].values()) == 2993
    assert sum(s["canonicalFailureReasons"].values()) == 361
    assert s["terminalStages"]["normalization_unavailable"] == 2335
    assert s["terminalStages"]["protocol_excluded"] == 69
    assert s["terminalStages"]["duplicate_eligible_reference"] == 23
    assert 193 + 12 + 361 == 566
    assert 589 - 23 == 566
    close(s["observedUnits"] / s["canonicalWebsiteUnits"], 0.3621908127208481, "measurability")

    expected = {
        "privacy_notice": (41, 223, 302),
        "privacy_law_reference": (18, 246, 302),
        "privacy_contact": (10, 254, 302),
        "rights_disclosure": (11, 253, 302),
        "cookie_notice": (40, 224, 302),
    }
    assert len(miss["outcomes"]) == 5
    assert miss["canonicalWebsiteUnits"] == 566
    for row in miss["outcomes"]:
        name = row["evidenceType"]
        assert name in expected
        p, a, u = expected[name]
        assert (row["present"], row["absent"], row["unresolved"]) == (p, a, u)
        assert p + a + u == 566
        close(row["completeCasePrevalence"], p / (p + a), name + " complete")
        close(row["naiveNegativePrevalence"], p / 566, name + " naive")
        close(row["provenanceLowerBound"], p / 566, name + " lower")
        close(row["provenanceUpperBound"], (p + u) / 566, name + " upper")
        close(row["relativeNaiveVsCompleteCase"], -302 / 566, name + " relative")
    # The 2025 comparison must remain grounded in the immutable published
    # appendix documented by the repository, not in inferred longitudinal trends.
    legacy = (ROOT / "docs" / "research" / "legacy-2025-ipb.md").read_text(encoding="utf-8")
    for marker in (
        "2,935 IPB churches analyzed",
        "640 churches with a site/address informed",
        "532 addresses after excluding social networks",
        "219 valid/active addresses showing content",
        "15 with privacy policy",
        "16 with cookie notice",
    ):
        assert marker in legacy, f"historical baseline changed: {marker}"
    assert 2993 - 2935 == 58
    assert 658 - 640 == 18
    assert 566 - 532 == 34
    assert abs(s["observedUnits"] - 219) == 14
    assert sel["population"]["canonicalUnits"] == 566
    assert sel["population"]["measurable"] == 205
    rows = {x["category"]: x for x in sel["predictors"]}
    assert rows["institutional_website"]["support"] == 512
    assert rows["institutional_website"]["measurable"] == 190
    assert rows["third_party_hosted_page"]["support"] == 54
    assert rows["third_party_hosted_page"]["measurable"] == 15
    close(rows["institutional_website"]["holmAdjustedPValue"], 0.7373102061333745, "Holm")

    article = (ROOT / "paper" / "utfpr" / "article.tex").read_text(encoding="utf-8")
    assert r"\bibliography{references}" in article
    # The software artifact must be directly accessible at its first appearances
    # and formally cited; the bibliography entry supplies authorship and access date.
    repository = "https://github.com/vitormattos/privacy-evidence"
    assert article.count(r"\href{" + repository + "}{Privacy Evidence}") >= 2
    assert (
        r"\href{" + repository + r"}{\emph{Privacy Evidence}} \cite{privacyevidence2026}"
        in article
    )
    bibliography = (ROOT / "paper" / "utfpr" / "references.bib").read_text(encoding="utf-8")
    assert "@misc{privacyevidence2026," in bibliography
    assert "url         = {" + repository + "}" in bibliography
    assert r"Do levantamento manual à medição auditável" in article
    assert r"Do levantamento manual à medição auditável" in (ROOT / "README.md").read_text(encoding="utf-8")
    # The first paper's quantitative findings must not be attributed to AI agents.
    for fragment in (
        "não utilizaram modelos generativos",
        "qualificação semântica",
        "Dois julgamentos humanos independentes",
        "nenhuma métrica de acurácia",
        "A0 não é referência humana",
        "HA não é independente",
        r"p{3.8cm}rX",
    ):
        assert fragment in article, f"AI/measurement boundary missing: {fragment}"
    for ref in ("gilardi2023", "bavaresco2025", "schroeder2025"):
        assert r"\cite{" + ref + "}" in article, f"AI bibliography not cited: {ref}"
    assert r"\section{Método}" in article
    assert r"\section{Ameaças à validade e controles adotados}" in article
    for fragment in ["2.993", "566", "36,22", "53,36", "46,64", "0,7373", "2.935", "219", "2025", "5 de outubro de 2026", "41", "40", "302", "264"]:
        assert fragment in article, f"paper missing {fragment}"
    print("PASS: 2,993 declared; 566 canonical; 205 measurable; 5 signals; frozen RQ1/RQ2 arithmetic and provenance.")

if __name__ == "__main__":
    main()
