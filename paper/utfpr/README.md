<!-- SPDX-FileCopyrightText: 2026 Vitor Mattos -->
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Artigo da disciplina Engenharia de Software Empírica — UTFPR

O artigo em article.tex é uma versão acadêmica com resultados de RQ1/RQ2, não um relato de RQ3/RQ4/RQ5 concluídas.

## Modelo

Usa uma adaptação editorial não oficial de [exemplo de artigo UTFPR](https://github.com/arthurgregorio/artigo-pos/blob/master/latex/modelo_utfpr.tex), preservando título, identificação institucional, resumo, abstract, seções e referências. Há também o template comunitário [UTFPR-Article](https://www.overleaf.com/latex/templates/federal-university-of-technology-parana-utfpr-article/fjhmwnppwsfc). Não afirmamos que a classe seja oficial: a tarefa fornecida lista tópicos metodológicos, não impõe um layout.

## Compilação

Requisitos: TeX Live (pdflatex, latexmk, bibtex), pacotes lmodern, microtype, geometry, setspace, booktabs, tabularx, amsmath, natbib, hyperref; Python 3.

Da raiz do projeto:

    make -C paper/utfpr pdf

Resultado: paper/utfpr/build/article.pdf. Uma cópia da versão de entrega também é versionada em paper/utfpr/article.pdf.

Verifique os resultados:

    python3 scripts/research/verify-utfpr-paper.py

O workflow UTFPR article PDF valida as contagens, compila o arquivo e publica artifact do GitHub Actions, sem publicar dados brutos.

## Fontes

- ResearchRun 01a10a29-cf8d-7711-8e6d-ec954e592cc2;
- docs/research/results/ipb-2026-10-05-attrition-summary.json;
- docs/research/results/ipb-2026-10-05-missingness-sensitivity.json;
- docs/research/results/ipb-2026-10-05-selective-measurability.json.

## Tarefa-1.pdf

O documento da UTFPR lista coleta qualitativa, análise temática, Grounded Theory, surveys, replicações e empacotamento. Não exige que todas essas técnicas sejam utilizadas na mesma pesquisa. O artigo apresenta estudo observacional quantitativo e explicita como tratou replicação, validade e pacote. Entrevistas, surveys e outras técnicas qualitativas não realizadas não são declaradas como resultados.

Ver docs/research/utfpr-task1-methodological-audit.md para a matriz de aderência.

## Limites

A pesquisa não comprova conformidade legal. RQ3 (reprodução independente), RQ4 (validade humana) e RQ5 (segunda população) continuam pendentes. O CI verifica compilação e consistência dos agregados versionados, não equivalendo à revisão por pares ou à reprodução externa integral.
