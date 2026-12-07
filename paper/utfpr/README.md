<!-- SPDX-FileCopyrightText: 2026 Vitor Mattos -->
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Artigo da disciplina Engenharia de Software Empírica — UTFPR

O artigo em article.tex é uma versão acadêmica com resultados de RQ1/RQ2, não um relato de RQ3/RQ4/RQ5 concluídas.

## Modelo

Usa uma adaptação editorial não oficial de [exemplo de artigo UTFPR](https://github.com/arthurgregorio/artigo-pos/blob/master/latex/modelo_utfpr.tex), preservando título, identificação institucional, resumo, abstract, seções e referências. Há também o template comunitário [UTFPR-Article](https://www.overleaf.com/latex/templates/federal-university-of-technology-parana-utfpr-article/fjhmwnppwsfc). Não afirmamos que a classe seja oficial: a tarefa fornecida lista tópicos metodológicos, não impõe um layout.

## Compilação

Requisitos: TeX Live (pdflatex, latexmk, bibtex), pacotes lmodern, microtype, geometry, setspace, booktabs, tabularx, amsmath, hyperref, babel Português e abntex2cite (texlive-lang-portuguese, texlive-publishers); Python 3.

Da raiz do projeto:

    make -C paper/utfpr pdf

Resultado local opcional: paper/utfpr/build/article.pdf. O PDF não é versionado no Git: GitHub Actions compila o LaTeX, publica o PDF como artefato do workflow [UTFPR article PDF](https://github.com/vitormattos/privacy-evidence/actions/workflows/utfpr-article.yml) e faz o deploy no GitHub Pages, juntamente com os formulários de revisão, em https://vitormattos.github.io/privacy-evidence/utfpr/article.pdf.

Verifique os resultados:

    python3 scripts/research/verify-utfpr-paper.py
    python3 scripts/research/verify-utfpr-links.py --pdf

Os URLs do artigo e da bibliografia não contêm parâmetros UTM. A verificação verifica tanto os arquivos fonte quanto os hiperlinks embutidos no PDF gerado. A CI e a publicação no Pages falham caso sejam encontrados parâmetros de rastreamento como utm_source, utm_medium ou utm_campaign.

O preparo do TeX na CI usa scripts/ci/setup-utfpr-latex.sh: instala apenas as ferramentas basicas e extrai os arquivos de idioma e ABNT em diretorio temporario do runner, evitando a reconfiguracao de todas as fontes da distribuicao. O workflow UTFPR article PDF valida as contagens, compila e entrega o PDF como artefato baixável no GitHub Actions. O workflow Publish reviewer forms também compila o PDF no runner e o publica no GitHub Pages. Nenhum PDF compilado integra os commits.

## Bibliografia com estilo ABNT

As 21 referencias sao mantidas exclusivamente em paper/utfpr/references.bib; as citacoes usam cite e citeonline do pacote abntex2cite, com o estilo abntex2-alf. E a mesma ferramenta utilizada no trabalho academico do Seminario Simonton de 2025. O BibTeX gera o arquivo .bbl na CI, e o validador scripts/research/verify-utfpr-bibliography.py confere as chaves e a compilacao. A formatacao segue a convencao do abntex2cite da monografia, embora essa ferramenta nao garanta integralmente a edicao mais recente das normas ABNT.

## Revisão editorial final

O título emprega **levantamento manual**, e não **amostra manual**, porque a pesquisa de 2025 examinou os registros disponíveis no cadastro, sem amostragem probabilística. Na versão de dezembro de 2026, a introdução apresenta problema, lacuna, QP1/QP2, artefato e contribuição em uma página; a descrição detalhada dos agentes de IA permanece no método, como protocolo ainda não avaliado empiricamente. As proporções da QP2 representam uma análise de sensibilidade aos denominadores, não uma mudança observada na conduta das igrejas.

O verificador scripts/research/verify-utfpr-typesetting.py, executado pelo Makefile e pelos workflows de PDF e Pages, confere o texto extraído da versão compilada, inclusive a integridade da expressão "URLs normalizadas" na tabela. O arquivo Tarefa-1.pdf não estabelece limite obrigatório de páginas; não se reduz a fundamentação metodológica apenas para alcançar uma contagem arbitrária.

## Origem empirica e comparabilidade

O estudo de 2025 foi concluido em 20 de junho de 2025 e publicado na monografia A comunhao dos santos frente aos dilemas da etica digital (https://github.com/vitormattos/monografia-teologia). O instrumento atual processou uma nova coleta do diretorio publico relacionado ao Anuario IPB, obtido via iCalvinus em 5 de outubro de 2026. O quadro amostral e os criterios de sites ativos ou mensuraveis diferem entre as duas observacoes; 219 e 205 sao quantitativos proximos, nao uma concordancia caso a caso.

A qualificacao estrutural de URLs e sites na execucao de 2026 utilizou regras deterministicas e detectores automatizados, sem classificacao por modelos generativos. A qualificacao semantica de evidencias por agentes de IA e um protocolo de pesquisa distinto: A0 (modelo sugere), H0 (humano decide sem previsoes) e HA (humano avalia sugestoes). A avaliacao humana H0/A0/HA e um protocolo de pesquisa preparado e ainda nao executado com os requisitos de validacao independente. O artigo descreve resultados de extracao e deteccao automatizada e separa-os das futuras decisoes humanas.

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
