<!-- SPDX-FileCopyrightText: 2026 Vitor Mattos -->
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Privacy Evidence

**Open-source research software for auditable measurement of publicly observable privacy evidence on websites.**

**Academic article (Portuguese, UTFPR, 2026):** [*Do levantamento manual à medição auditável: qualificação de sites e evidências de privacidade em igrejas da IPB* — PDF](https://vitormattos.github.io/privacy-evidence/utfpr/article.pdf) · [LaTeX source](paper/utfpr/article.tex) · [BibTeX references](paper/utfpr/references.bib)

Canonical PDF address (without tracking parameters):

```text
https://vitormattos.github.io/privacy-evidence/utfpr/article.pdf
```

## Abstract

Empirical studies of public websites may lose substantial portions of their intended populations through absent or malformed URLs, protocol exclusions, duplicates, network failures and unobservable evidence. If these outcomes are silently discarded or interpreted as negative findings, the resulting estimates can be misleading.

Privacy Evidence is a research instrument that preserves source records and the provenance of each transformation, applies a versioned acquisition protocol, distinguishes observable evidence from missing observations, and prepares evidence for independent human assessment. It supports empirical investigation of **measurement attrition, missingness, reproducibility and detector validity**. The object of measurement is what a website exposes under a specified protocol—not the legal compliance of the organization behind it.

The software originates from a 2025 study of digital resources declared by churches of the Igreja Presbiteriana do Brasil (IPB). Its measurement model is intended to be applicable to other web populations, although cross-population transfer has not yet been established empirically. The research program also prepares a separate **AI-assisted semantic evidence-qualification experiment**; generative AI did not produce the reported 2026 population or detector statistics.

## Research questions and contributions

The first UTFPR article reports completed analyses for two questions:

1. **RQ1 — Measurement attrition:** How does a declared set of digital resources become an eligible, canonical and technically measurable population, and why are units lost?
2. **RQ2 — Missingness sensitivity:** How do unresolved observations and alternative denominator choices affect estimates of publicly visible privacy signals?

The main contribution is an auditable sequence of measurement decisions, rather than another website crawler or a general-purpose legal-compliance score. The broader program also investigates independent replication, human-reference reliability, detector error, transferability and longitudinal change; these require their own evidence before results can be claimed. See the [research model](docs/research/research-model.md) and [contribution and claim boundaries](docs/research/research-contribution.md).

## Study design

The evaluated population comes from directory records associated with the IPB Anuário and obtained through the public iCalvinus interface. The frozen collection took place on **5 October 2026**. The analytical unit changes across stages: an original church record is not necessarily an eligible website, and more than one record may refer to the same canonical website.

The measurement pipeline preserves the transitions:

```text
source records and original URLs
  -> URL normalization and resource classification
  -> eligibility decisions and deduplication
  -> bounded HTTP acquisition / browser escalation
  -> observation and evidence states with provenance
  -> derived aggregates, review packets and reports
```

The protocol keeps `present`, `absent`, `unknown`, `unavailable`, `invalid`, `excluded` and `not-applicable` distinct. In particular, inability to retrieve a site is **not** evidence that it lacks a privacy notice.

## AI-assisted evidence qualification and human reference

**Two kinds of qualification must not be conflated.** In the evaluated pipeline, URL normalization, website-type classification, eligibility and deduplication use versioned deterministic rules (see [`ResourceClassifier`](src/Source/ResourceClassifier.php)). The five published privacy-signal outcomes come from the project's automated detectors, **not from a generative model**.

A complementary, **prepared but not yet scientifically validated** protocol studies whether AI agents can semantically qualify *preserved website evidence* by suggesting labels, evidence excerpts and rationales, and whether they help prioritize ambiguous cases for review. It defines three distinct conditions:

| Condition | Who decides the evidence label? | Role in evaluation |
| --- | --- | --- |
| **H0 — independent human** | A person, blinded to detector and model predictions | Human-reference observations; a conversational AI, if used, merely presents scripted cases and transcribes explicit human decisions |
| **A0 — AI-only** | A named language model using the frozen rubric and permitted evidence packet | Model-generated candidate labels, stored as `ai_suggestion`, **never as human ground truth** |
| **HA — AI-assisted human** | A person who sees and may revise AI suggestions | Separate assisted-review condition; susceptible to anchoring, not a substitute for H0 |

The planned comparison requires the *same authorized, minimized evidence packets* across conditions, versioned prompts, model identifiers, input hashes, cited evidence spans, abstentions and recorded human changes. Two independent H0 reviews and agreement measurement must precede adjudication. Restricted HTML, cookies, screenshots or incidental personal data cannot be sent to external models without explicit research authorization.

The [LLM/human annotation comparison proposal](docs/research/ai-annotation-comparison-proposal.md), [H0 conversational pilot](docs/research/conversational-review-pilot.md) and [human-review validation methodology](docs/research/gold-dataset.md) describe the design and its gates. Only a **synthetic conversational rehearsal** is currently prepared; no independent human validation, AI-vs-human accuracy estimate or real-data comparison is claimed.

## Empirical findings: frozen IPB run (2026)

The [frozen population analysis](docs/research/results/ipb-2026-10-05-attrition-summary.json) reports:

| Stage or outcome | Count |
| --- | ---: |
| Source records | 2,993 |
| Normalizable resource addresses | 658 |
| Website-eligible references | 589 |
| Canonical website units after deduplication | 566 |
| Fully measurable website units | 193 |
| Partially measurable website units | 12 |
| Not measurable under the protocol | 361 |

The pipeline produced **205 fully or partly measurable websites (36.22% of 566 canonical units)**. This is descriptively close to the **219 active addresses** identified in the 2025 monograph, but the source snapshots, inclusion rules and definitions differ: it is **not** a per-website agreement test or a measured longitudinal trend.

In the derived detector output, **41 privacy-notice** and **40 cookie-notice** signals were positive. For each of five predeclared privacy signals, **264 of 566 canonical units had a resolved evidence state** and 302 remained unresolved. Treating unresolved cases as negative lowers prevalence estimates by **53.36% relative to the resolved-case analysis**. The 264 resolved evidence classifications and 205 measurable acquisition outcomes are different layers of the analysis and should not be conflated.

These figures describe **automated, non-LLM observations**, not confirmed detector precision, model accuracy or organization-level legal compliance. **No A0/HA model predictions contributed to the 205-site, 41-notice or 40-cookie counts.** Complete tables, definitions and sensitivity analyses are available in the article and the versioned research results.

## Research artifacts and reproducibility

The frozen run is identified as `01a10a29-cf8d-7711-8e6d-ec954e592cc2`. The primary materials are:

- [Research protocol](docs/research/protocol.md), [measurement definitions](docs/research/data-dictionary.md) and [RQ-to-evidence traceability](docs/research/research-model.md)
- [Population attrition](docs/research/results/ipb-2026-10-05-attrition-summary.json), [missingness sensitivity](docs/research/results/ipb-2026-10-05-missingness-sensitivity.json) and [selective-measurability analysis](docs/research/results/ipb-2026-10-05-selective-measurability.json)
- [Article source and compilation instructions](paper/utfpr/README.md), [GitHub Actions PDF build](.github/workflows/utfpr-article.yml) and [2026 IPB workflow execution](https://github.com/vitormattos/privacy-evidence/actions/runs/37260583969)
- [2025 Simonton monograph and historical baseline](https://github.com/vitormattos/monografia-teologia)

The October 2026 attrition results were deterministically reconstructed from preserved outputs of the historical run, **without fetching the websites again**. The repository provides versioned aggregate results and checks of their consistency. A new live collection constitutes a new observation, not an exact replay of historical HTTP responses. Full independent reproduction and the final publication-grade replication package remain separate research tasks.

The PDF is **compiled and published by GitHub Actions**, not committed to Git. To verify published aggregates and build the article from source locally (with the listed TeX dependencies), use:

```sh
python3 scripts/research/verify-utfpr-paper.py
python3 scripts/research/verify-utfpr-links.py
make -C paper/utfpr pdf
```

## Validity, ethics and current research status

The repository includes a synthetic rehearsal, AI-oriented qualification prompts and an instrument for independent human review, but a completed non-implementer human-reference study, real-data A0/HA comparison and adjudicated gold dataset are **not** claimed. External WEC comparison, independent reproduction and second-population transferability require further scientific validation. The status of these gates is documented in the [research roadmap](https://github.com/vitormattos/privacy-evidence/issues/88).

Website evidence cannot establish legal compliance, effective exercise of data-subject rights, internal organizational processes or the absence of a document from every channel. Raw research artifacts may contain personal data, cookies or untrusted content and are not indiscriminately redistributed. See the [validity guidance](docs/research/validity-threats.md) and [security policy](SECURITY.md).

## Citation and scholarly metadata

When referring to the instrument, cite the **software** using [CITATION.cff](CITATION.cff) or the [BibTeX/CSL/RIS exports](paper/citation/). When referring to the 2026 empirical results, cite the **academic article** and distinguish the reported run from later experimental work. Do not attribute unperformed human validation or independent replication to the current paper. An archival DOI should not be assumed until a citable deposited release exists.

## Collaboration and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for research- and code-contribution requirements; changes to measurement semantics require methodological review. The project is licensed under **AGPL-3.0-or-later** ([LICENSE](LICENSE)). Other experiments, including the [2026 Hacktoberfest challenge](docs/challenge/hacktoberfest-weekend-2026.md), are documented separately from the primary scientific results.
