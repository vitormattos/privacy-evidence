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

Resultado local opcional: paper/utfpr/build/article.pdf. O PDF não é versionado no Git: GitHub Actions compila o LaTeX, publica o PDF como artefato do workflow [UTFPR article PDF](https://github.com/vitormattos/privacy-evidence/actions/workflows/utfpr-article.yml) e faz o deploy no GitHub Pages, juntamente com os formulários de revisão, em https://vitormattos.github.io/privacy-evidence/utfpr/article.pdf.

Verifique os resultados:

    python3 scripts/research/verify-utfpr-paper.py

O workflow UTFPR article PDF valida as contagens, compila e entrega o PDF como artefato baixável no GitHub Actions. O workflow Publish reviewer forms também compila o PDF no runner e o publica no GitHub Pages. Nenhum PDF compilado integra os commits.

## Bibliografia BibTeX

As referencias bibliograficas tem uma unica origem versionada: paper/utfpr/references.bib. O artigo usa comandos de citacao BibTeX (citep via natbib, bibliographystyle plainnat e bibliography references). O arquivo build/article.bbl e gerado automaticamente pelo latexmk no GitHub Actions e nunca entra no Git.

O validador scripts/research/verify-utfpr-bibliography.py confere as chaves citadas contra as referencias, exige os autores metodologicos da Tarefa 1 e, apos a compilacao, confere cada bibitem gerado pelo BibTeX. A integracao falha caso uma referencia fique sem citacao ou uma citacao fique sem entrada bibliografica.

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

Para baixar pela CI, abra a execução concluída de **UTFPR article PDF** na aba Actions e selecione o artefato **privacy-evidence-utfpr-article**. Para acesso público direto, use a URL do GitHub Pages acima. O PDF **não** deve ser adicionado em commits nem na pasta site: ele será copiado para a publicação somente durante o workflow.
