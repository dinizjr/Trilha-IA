# Documentação de testes - Assistente Corporativo RAG

> Documento complementar à [Documentação
> Detalhada](DOCUMENTACAO_DETALHADA.md). Aqui ficam registrados os
> experimentos, as métricas, os diagnósticos, os problemas técnicos e as
> decisões tomadas durante a avaliação do RAG.

## Navegação pela documentação

> **Visão geral:** [README.md](README.md) --- resumo do projeto para
> leitura rápida.\
> **Documentação detalhada:**
> [DOCUMENTACAO_DETALHADA.md](DOCUMENTACAO_DETALHADA.md) --- histórico
> técnico completo, decisões de arquitetura e evolução da
> implementação.\
> **Documentação original do desafio:**
> [README_DESAFIO.md](README_DESAFIO.md) --- enunciado, requisitos e
> exemplos fornecidos para o desafio.

------------------------------------------------------------------------

## Índice hierárquico dos capítulos e subseções, com acesso direto aos títulos correspondentes.

-   [1. Objetivo e escopo](#1-objetivo-e-escopo-)
-   [2. Ambiente e componentes
    avaliados](#2-ambiente-e-componentes-avaliados-)
-   [3. Organização dos scripts](#3-organização-dos-scripts-)
-   [4. Testes iniciais](#4-testes-iniciais-)
    -   [4.1. Teste 01 - `retriever.py`](#41-teste-01---retriever-)
    -   [4.2. Teste 02 - `reranker.py`](#42-teste-02---reranker-)
    -   [4.3. Teste 03 - Avaliação semântica com múltiplos
        documentos](#43-teste-03---avaliação-semântica-com-múltiplos-documentos)
        -   [4.3.1. Matriz de relevância](#431-matriz-de-relevância-)
        -   [4.3.2. Resultados do Retriever - Top
            10](#432-resultados-do-retriever---top-10-)
        -   [4.3.3. Resultados do Reranker - Top 3 e Top
            5](#433-resultados-do-reranker---top-3-e-top-5-)
-   [5. Diagnóstico do Retriever e dos
    documentos](#5-diagnóstico-do-retriever-e-dos-documentos-)
    -   [5.1. Teste 04 - Formulações abrangentes e
        específicas](#51-teste-04---formulações-abrangentes-e-específicas-)
    -   [5.2. Revisão de `embeddings.py` e
        `ingest.py`](#52-revisão-de-embeddingspy-e-ingestpy-)
-   [6. Experimentos com Multi-Query e
    Reranker](#6-experimentos-com-multi-query-e-reranker-)
    -   [6.1. Teste 05 - Multi-Query
        Retrieval](#61-teste-05---multi-query-retrieval-)
    -   [6.2. Teste 06 - Multi-Query com
        Reranker](#62-teste-06---multi-query-com-reranker-)
    -   [6.3. Observação sobre
        subconsultas](#63-observação-sobre-subconsultas-)
-   [7. Variações de formulação do
    Reranker](#7-variações-de-formulação-do-reranker-)
    -   [7.1. Teste 07 - Variações para comprovação de
        despesas](#71-teste-07---variações-para-comprovação-de-despesas-)
    -   [7.2. Análise do conteúdo
        documental](#72-análise-do-conteúdo-documental-)
    -   [7.3. Teste 08 - Comprovação](#73-teste-08---comprovação-)
-   [8. Comparação de modelos de embeddings - Teste
    09](#8-comparação-de-modelos-de-embeddings---teste-09-)
    -   [8.1. Objetivo](#81-objetivo-)
    -   [8.2. Dependência do BGE-M3 e solução do problema de
        importação](#82-dependência-do-bge-m3-e-solução-do-problema-de-importação-)
    -   [8.3. Resultados do teste 09](#83-resultados-do-teste-09-)
-   [9. Avaliação do `generator.py` - Teste
    10](#9-avaliação-do-generator---teste-10-)
    -   [9.1. Objetivo e metodologia](#91-objetivo-e-metodologia-)
    -   [9.2. Comparação de consumo de
        tokens](#92-comparação-de-consumo-de-tokens-)
    -   [9.3. Comparação de tempo](#93-comparação-de-tempo-)
    -   [9.4. Avaliação qualitativa das
        respostas](#94-avaliação-qualitativa-das-respostas-)
    -   [9.5. Reexecução seletiva - Top 5 nos casos 4, 5, 6 e
        9](#95-reexecução-seletiva---top-5-nos-casos-4-5-6-e-9-)
    -   [9.6. Teste adicional de formulação - uso do termo
        "transporte"](#96-teste-adicional-de-formulação---uso-do-termo-transporte-)
    -   [9.7. Decisão para a configuração
        V1](#97-decisão-para-a-configuração-v1-)
    -   [9.8. Limitações da comparação](#98-limitações-da-comparação-)
-   [10. Conclusões gerais](#10-conclusões-gerais-)
-   [11. Registro histórico da integração inicial da interface
    Streamlit](#11-registro-histórico-da-integração-inicial-da-interface-streamlit-)
    -   [11.1. Componentes da interface](#111-componentes-da-interface-)
    -   [11.2. Formatação dos textos nas
        laterais](#112-formatação-dos-textos-nas-laterais-)
    -   [11.3. Indicador personalizado de
        processamento](#113-indicador-personalizado-de-processamento-)
    -   [11.4. Integração da pergunta com o
        RAG](#114-integração-da-pergunta-com-o-rag-)
    -   [11.5. Diagnóstico pendente: demora na abertura
        inicial](#115-diagnóstico-pendente-demora-na-abertura-inicial-)
    -   [11.6. Limites da validação
        atual](#116-limites-da-validação-atual-)
-   [12. Registro da Etapa 9 - arquitetura de usuários e
    hospedagem](#12-registro-da-etapa-9---arquitetura-de-usuários-e-hospedagem-)
    -   [12.1. Escopo](#121-escopo-)
    -   [12.2. Arquitetura proposta (ainda não
        implementada)](#122-arquitetura-proposta-ainda-não-implementada-)
    -   [12.3. Configuração vigente do
        RAG](#123-configuração-vigente-do-rag-)
    -   [12.4. Plano de validação de
        segurança](#124-plano-de-validação-de-segurança-)
-   [13. Registro histórico da implementação inicial da persistência de
    métricas](#13-registro-histórico-da-implementação-inicial-da-persistência-de-métricas-)
    -   [13.1. Cliente Supabase](#131-cliente-supabase-)
    -   [13.2. Estrutura e funções de
        métricas](#132-estrutura-e-funções-de-métricas-)
    -   [13.3. Integração com Streamlit e
        LangGraph](#133-integração-com-streamlit-e-langgraph-)
    -   [13.4. Estado funcional e
        pendências](#134-estado-funcional-e-pendências-)
    -   [13.5. Funcionalidades da interface
        mantidas](#135-funcionalidades-da-interface-mantidas-)
-   [14. Validação estrutural do banco
    Supabase](#14-validação-estrutural-do-banco-supabase-)
    -   [14.1. Funções auxiliares](#141-funções-auxiliares-)
    -   [14.2. Políticas RLS](#142-políticas-rls-)
    -   [14.3. RLS e privilégios das
        tabelas](#143-rls-e-privilégios-das-tabelas-)
    -   [14.4. Atributos dos papéis
        PostgreSQL](#144-atributos-dos-papéis-postgresql-)
    -   [14.5. Primeiro usuário
        administrador](#145-primeiro-usuário-administrador-)
    -   [14.6. Resultado da validação
        estrutural](#146-resultado-da-validação-estrutural-)
-   [15. Registro histórico da validação inicial da autenticação e da
    sessão](#15-registro-histórico-da-validação-inicial-da-autenticação-e-da-sessão-)
    -   [15.1. Cenários executados](#151-cenários-executados-)
    -   [15.2. Regra de duração da
        sessão](#152-regra-de-duração-da-sessão-)
    -   [15.3. Preservação das funcionalidades
        existentes](#153-preservação-das-funcionalidades-existentes-)
    -   [15.4. Limitações e validações de segurança
        pendentes](#154-limitações-e-validações-de-segurança-pendentes-)
    -   [15.5. Conclusão da validação
        inicial](#155-conclusão-da-validação-inicial-)
-   [16. Padronização da documentação do código e definição do
    piloto](#16-padronização-da-documentação-do-código-e-definição-do-piloto-)
-   [17. Diagnóstico e correção da recuperação das métricas no
    histórico](#17-diagnóstico-e-correção-da-recuperação-das-métricas-no-histórico-)
    -   [17.1. Problema identificado](#171-problema-identificado-)
    -   [17.2. Causas identificadas](#172-causas-identificadas-)
    -   [17.3. Alteração estrutural no
        PostgreSQL](#173-alteração-estrutural-no-postgresql-)
    -   [17.4. Correções nos módulos
        Python](#174-correções-nos-módulos-python-)
    -   [17.5. Verificação sintática](#175-verificação-sintática-)
    -   [17.6. Validação funcional pela
        interface](#176-validação-funcional-pela-interface-)
    -   [17.7. Mensagens anteriores à
        implementação](#177-mensagens-anteriores-à-implementação-)
    -   [17.8. Decisões técnicas](#178-decisões-técnicas-)
    -   [17.9. Regras de acesso e validações
        complementares](#179-regras-de-acesso-e-validações-complementares-)
-   [18. Consolidação da implantação e operação da
    V1](#18-consolidação-da-implantação-e-operação-da-v1-)
    -   [18.1. Reorganização do Painel Estatístico e apresentação de
        horários](#181-reorganização-do-painel-estatístico-e-apresentação-de-horários-)
        -   [18.1.1. Validação e consistência do
            painel](#1811-validação-e-consistência-do-painel-)
    -   [18.2. Estabilização operacional após reinicialização do
        Streamlit
        Cloud](#182-estabilização-operacional-após-reinicialização-do-streamlit-cloud-)
    -   [18.3. Instrumentação diagnóstica
        preparada](#183-instrumentação-diagnóstica-preparada-)
    -   [18.4. Encerramento da implantação da
        V1](#184-encerramento-da-implantação-da-v1-)
    -   [18.5. Roadmap de evolução](#185-roadmap-de-evolução-)
    -   [18.6. Critério de registro dos
        resultados](#186-critério-de-registro-dos-resultados-)
-   [19. Integração MultiQuery no fluxo completo e
    observabilidade](#19-integração-multiquery-no-fluxo-completo-e-observabilidade-)
    -   [19.1. Metodologia dos testes
        integrados](#191-metodologia-dos-testes-integrados-)
    -   [19.2. Quantidade de documentos e
        roteamento](#192-quantidade-de-documentos-e-roteamento-)
    -   [19.3. Latências observadas](#193-latências-observadas-)
        -   [19.3.1. Interpretação do Top 10 por
            consulta](#1931-interpretação-do-top-10-por-consulta-)
    -   [19.4. Instrumentação da consulta de
        origem](#194-instrumentação-da-consulta-de-origem-)
    -   [19.5. Falha de persistência da métrica
        MultiQuery](#195-falha-de-persistência-da-métrica-multiquery-)
    -   [19.6. Limitações e interpretação dos
        resultados](#196-limitações-e-interpretação-dos-resultados-)
    -   [19.7. Decisão técnica](#197-decisão-técnica-)
-   [20. Teste de contingência do MultiQuery durante indisponibilidade
    do
    Gemini](#20-teste-de-contingência-do-multiquery-durante-indisponibilidade-do-gemini-)
    -   [20.1. Objetivo](#201-objetivo-)
    -   [20.2. Comportamento observado](#202-comportamento-observado-)
    -   [20.3. Interpretação](#203-interpretação-)
    -   [20.4. Resultado e decisão](#204-resultado-e-decisão-)
-   [21. Validação da identificação do runtime no Streamlit Community
    Cloud](#21-validação-da-identificação-do-runtime-no-streamlit-community-cloud-)`\n`{=tex}-
    [22. Validação final do Reranker com a consulta de origem do
    MultiQuery](#22-validação-final-do-reranker-com-a-consulta-de-origem-do-multiquery-)
    -   [21.1. Objetivo](#211-objetivo-)
    -   [21.2. Regra implementada](#212-regra-implementada-)
    -   [21.3. Resultado observado no ambiente
        hospedado](#213-resultado-observado-no-ambiente-hospedado-)
    -   [21.4. Interpretação e impacto
        funcional](#214-interpretação-e-impacto-funcional-)
    -   [21.5. Matriz de configuração a
        manter](#215-matriz-de-configuração-a-manter-)

## 1. Objetivo e escopo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A Etapa 7 avalia o comportamento do sistema de recuperação aumentada por
geração (RAG), considerando separadamente:

-   recuperação semântica pelo Retriever;
-   reordenação dos candidatos pelo Reranker;
-   cobertura de perguntas que dependem de vários documentos;
-   comportamento do threshold utilizado no roteamento do LangGraph;
-   estratégias experimentais para ampliar e melhorar a recuperação;
-   comparação de modelos de embeddings;
-   estabilidade das dependências necessárias aos experimentos;
-   registro da integração funcional da interface Streamlit com o fluxo
    RAG.

A base documental utilizada nos testes é composta por 15 arquivos TXT
sobre a política de viagens e despesas corporativas. Os resultados são
válidos para os conjuntos de perguntas e documentos definidos em cada
experimento; não representam garantia de desempenho para qualquer
pergunta.

## 2. Ambiente e componentes avaliados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Componente           Configuração utilizada
  -------------------- ----------------------------------
  Embeddings inicial   `intfloat/multilingual-e5-small`
                       \- 384 dimensões

Banco vetorial ChromaDB persistente

Métrica vetorial Distância cosseno

Reranker `BAAI/bge-reranker-v2-m3`

Arquitetura do Reranker Cross-Encoder

Threshold experimental `0.10`

Orquestração LangGraph

LLM Google Gemini, conforme configuração do projeto
(`gemini-3.5-flash-lite`)

Interface Streamlit, com execução do fluxo LangGraph a partir de
`app.py`

Prompts Instruções centralizadas em `src/prompts.py` por meio de
`build_prompt()` O E5 utiliza os prefixos `passage:` para documentos
indexados e `query:` para perguntas. Os scores do Cross-Encoder
observados nos experimentos são saídas do modelo com função de ativação
Sigmoid. Não devem ser interpretados como probabilidades calibradas.

## 3. Organização dos scripts [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os testes foram organizados cronologicamente em `tests/`: Script
Finalidade ----------------------------------------
----------------------------- `test_01_retrieval.py` Avaliação inicial
da recuperação semântica

`test_02_reranker.py` Avaliação do Reranker em perguntas diretas

`test_03_reranker_semantic.py` Avaliação semântica com múltiplos
documentos relevantes

`test_04_diagnostico_retriever.py` Diagnóstico de formulações
abrangentes e específicas

`test_05_multi_query_retrieval.py` Avaliação de recuperação com
múltiplas consultas

`test_06_multi_query_reranker.py` Comparação do reranking com pergunta
original e subconsultas

`test_07_reranker_query_variations.py` Comparação de formulações
alternativas para o Reranker

`test_08_reranker_comprovacao.py` Experimento focado na recuperação e
ordenação do documento de comprovação

`test_09_embedding_comparison.py` Comparação entre modelos de
embeddings; resultados registrados na seção 8

`test_10_generator_evaluation.py` Avaliação do Generator com Top 3 e Top
5 \## 4. Testes iniciais
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 4.1. Teste 01 - Retriever [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi utilizado um conjunto de 15 perguntas, cada uma associada a um
documento esperado. O Retriever consultou os dez documentos mais
próximos (`top_k=10`).

  Indicador                                                   Resultado
  --------------------------------------------------------- -----------
  Total de perguntas                                                 15
  Documentos esperados encontrados entre os 10 resultados            15
  Documentos esperados não encontrados                                0
  Recall@10                                                    **100%**

O resultado mostra que, nesse conjunto inicial, o Retriever incluiu o
documento esperado entre os dez resultados para todas as perguntas. A
posição variou; por exemplo, `015_responsabilidades_do_colaborador.txt`
apareceu na quarta posição.

**Limitação:** o resultado de 100% vale apenas para as 15 perguntas
utilizadas.

### 4.2. Teste 02 - Reranker [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O mesmo conjunto de 15 perguntas foi utilizado. Para cada pergunta, o
Retriever retornou até dez candidatos e o Reranker selecionou os três
primeiros.

  Indicador                             Resultado
  ---------------------------------- ------------
  Total de perguntas                           15
  Documento esperado no Top 3                  14
  Documento esperado fora do Top 3              1
  Hit Rate@3                           **93,33%**
  MRR@3                                **0,9000**

Distribuição observada: 13 documentos esperados em primeiro lugar, um em
segundo e um fora do Top 3.

A falha ocorreu na pergunta "Quais são as obrigações do colaborador
durante uma viagem?". O documento
`015_responsabilidades_do_colaborador.txt` havia aparecido em quarto
lugar no Retriever, mas não permaneceu no Top 3 após o reranking. Os
três primeiros foram:

  Documento                                     Score
  ------------------------------------------ --------
  `010_prazo_para_prestacao_de_contas.txt`     0,8613
  `001_objetivo_e_abrangencia.txt`             0,7949
  `012_adiantamento_de_despesas.txt`           0,7668

O caso demonstrou que o Retriever pode recuperar o documento correto,
mas o Reranker pode deixá-lo fora do contexto final quando há limite de
seleção.

### 4.3. Teste 03 - Avaliação semântica com múltiplos documentos [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi criado um conjunto de cinco perguntas amplas. Para cada pergunta,
foi definida uma lista de documentos essenciais e complementares.

#### 4.3.1. Matriz de relevância [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Pergunta Documentos essenciais Documentos complementares
----------------------- ----------------------- -----------------------
Como evitar problemas 008, 009, 010, 011 015 para receber meu\
reembolso?

Quais regras devo 002, 003 001, 012 observar antes de\
viajar?

Como funciona uma 002, 003, 014 Nenhum viagem de emergência?

Quais cuidados devo ter 004, 005, 006, 007, 015 com as despesas da 008,
009\
viagem?

O que preciso fazer 012, 013 Nenhum quando sobra dinheiro\
do adiantamento?

**Total de **17\*\* **4** associações\*\*\
\#### 4.3.2. Resultados do Retriever - Top 10
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Categoria                       Encontrados   Esperados   Recall global
  ----------------------------- ------------- ----------- ---------------
  Essenciais                               14          17          82,35%
  Essenciais + complementares              18          21          85,71%

O Recall macro foi de 90,00% para documentos essenciais e 91,43% para o
conjunto total.

Na pergunta sobre cuidados com despesas da viagem, o Retriever encontrou
somente três dos seis documentos essenciais entre os dez primeiros.
`004_passagens_aereas.txt`, `005_hospedagem.txt` e
`009_comprovacao_das_despesas.txt` ficaram fora do Top 10.

#### 4.3.3. Resultados do Reranker - Top 3 e Top 5 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Recall global**

  Categoria                               Top 3            Top 5
  ----------------------------- --------------- ----------------
  Essenciais                      47,06% (8/17)   58,82% (10/17)
  Essenciais + complementares     38,10% (8/21)   61,90% (13/21)

**Recall macro**

  Categoria                        Top 3    Top 5
  ----------------------------- -------- --------
  Essenciais                      63,33%   73,33%
  Essenciais + complementares     51,33%   74,86%

Neste conjunto, Top 5 aumentou o Recall macro em 10 pontos percentuais
para documentos essenciais e 23,52 pontos percentuais para o conjunto
total. Isso indica maior cobertura neste experimento, mas não prova que
Top 5 sempre produzirá respostas melhores. A qualidade da resposta e a
latência também precisam ser avaliadas.

## 5. Diagnóstico do Retriever e dos documentos [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 5.1. Teste 04 - Formulações abrangentes e específicas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O diagnóstico comparou perguntas abrangentes com consultas específicas
para investigar a ausência de determinados documentos nos resultados. Os
documentos `004_passagens_aereas.txt`, `005_hospedagem.txt` e
`009_comprovacao_das_despesas.txt` puderam ser recuperados por consultas
específicas.

Isso é evidência de que os documentos estavam disponíveis para
recuperação na coleção e de que a formulação da consulta influencia os
resultados. Não prova, isoladamente, uma causa interna única para a
falha nas perguntas abrangentes.

### 5.2. Revisão de `embeddings.py` e `ingest.py` [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implementação desses módulos contempla:

**`embeddings.py`** - carrega `SentenceTransformer` usando o modelo
definido em `EMBEDDING_MODEL`; - mantém o modelo carregado no módulo; -
`generate_embeddings()` transforma uma lista de textos em vetores; -
utiliza `normalize_embeddings=True`; - não acrescenta prefixos por conta
própria.

**`ingest.py`** - localiza e lê os arquivos TXT em `chunks`; - utiliza o
nome do arquivo como ID e grava `source` e `title` nos metadados; -
acrescenta `passage:` antes de gerar os embeddings; - armazena textos,
vetores e metadados no ChromaDB com distância cosseno; - utiliza
`upsert()` para inserir novos IDs ou atualizar IDs existentes.

O Retriever acrescenta `query:` à pergunta. Assim, os prefixos do E5 são
aplicados em pontos diferentes. `upsert()` não remove automaticamente
registros de arquivos excluídos da pasta; essa sincronização deverá ser
tratada em uma evolução futura.

A revisão isolada desses arquivos não demonstrou que a preparação dos
embeddings seja a causa da falha nas perguntas abrangentes.

## 6. Experimentos com Multi-Query e Reranker [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 6.1. Teste 05 - Multi-Query Retrieval [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi avaliada a utilização de três consultas pré-definidas para decompor
uma pergunta composta sobre despesas de viagem. A união dos resultados
produziu 13 documentos únicos.

Na primeira execução, o cálculo de recall indicou zero documentos
encontrados, mas foi identificado um problema no próprio script de
avaliação: havia divergência entre os nomes/IDs esperados e os
utilizados na associação do gabarito. Portanto, aquele resultado inicial
de 0/6 não deve ser interpretado como desempenho real da estratégia.

### 6.2. Teste 06 - Multi-Query com Reranker [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A comparação foi realizada sobre a pergunta composta relacionada a
despesas de viagem, cujo gabarito continha seis documentos essenciais.
\| Estratégia \| Recall dos essenciais no Top 10 \| Cobertura dos 6
essenciais \| \|---\|---:\|---:\| \| Busca única + Reranker \| 3/6 \|
--- \| \| Multi-Query + Reranker usando a pergunta original \| 4/6 \|
6/6 no Top 13 \| \| Multi-Query com agregação do maior score das
subconsultas \| 4/6 \| 6/6 no Top 13 \| A agregação do maior score por
documento melhorou a cobertura no Top 3 e Top 5 em relação à ordenação
pela pergunta original, mas não alterou o resultado no Top 10:

  Método de ordenação                Top 3   Top 5   Top 10   Top 13
  -------------------------------- ------- ------- -------- --------
  Pergunta original                    0/6     1/6      4/6      6/6
  Maior score entre subconsultas       2/6     3/6      4/6      6/6

Uma distinção importante: na estratégia em que o Reranker recebe a
pergunta original, ele ordena os candidatos com base nessa pergunta,
mesmo que os candidatos tenham sido reunidos por subconsultas. No
experimento com agregação, cada subconsulta foi avaliada e os maiores
scores por documento foram utilizados na ordenação final.

### 6.3. Observação sobre subconsultas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As subconsultas ajudam a separar intenções distintas. Em um dos
experimentos, os resultados mais relevantes por subconsulta foram:

-   Subconsulta sobre passagens e hospedagem: `004_passagens_aereas.txt`
    ficou em primeiro (score 0,6771) e `005_hospedagem.txt` em terceiro
    (0,1135).
-   Subconsulta sobre alimentação, transporte e despesas não
    reembolsáveis: `006_alimentacao.txt` ficou em primeiro (0,9704) e
    `008_despesas_nao_reembolsaveis.txt` em segundo (0,7418).
-   Subconsulta sobre documentos, comprovantes e prestação de contas:
    `010_prazo_para_prestacao_de_contas.txt` ficou em primeiro (0,7438)
    e `009_comprovacao_das_despesas.txt` em quinto (0,0752).

A agregação simples pelo maior score apresentou melhora no Top 3 e Top 5
nesse conjunto, mas ainda não resolveu toda a cobertura.

## 7. Variações de formulação do Reranker [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 7.1. Teste 07 - Variações para comprovação de despesas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi investigado o comportamento do documento
`009_comprovacao_das_despesas.txt` usando o mesmo conjunto de 13
candidatos e diferentes formulações. Formulação Posição do Score
Recall@5 do documento 009 gabarito de seis documentos ---------------
----------------- ----------------- ----------------- "Quais 5º 0,0752
1/6 (16,67%) documentos e\
comprovantes\
são necessários\
para prestar\
contas das\
despesas de uma\
viagem\
corporativa?"

"Quais notas 1º 0,9918 3/6 (50%) fiscais,\
recibos e\
comprovantes\
devem ser\
apresentados\
para solicitar\
reembolso?"

"Como comprovar 8º 0,0157 1/6 os gastos\
realizados\
durante uma\
viagem\
corporativa?"

"Quais são os 8º 0,0070 0/6 procedimentos e\
documentos\
exigidos para a\
prestação de\
contas de uma\
viagem?"\
A formulação com os termos "notas fiscais", "recibos", "comprovantes" e
"solicitar reembolso" melhorou significativamente a posição do documento
nesse experimento.

### 7.2. Análise do conteúdo documental [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os documentos relacionados apresentam sobreposição de vocabulário e de
assuntos:

-   `009_comprovacao_das_despesas.txt`: exige nota fiscal ou recibo
    válido, identificação do estabelecimento, data e valor; comprovantes
    ilegíveis ou incompletos podem ser rejeitados.
-   `008_despesas_nao_reembolsaveis.txt`: descreve despesas pessoais e
    outros gastos não reembolsáveis, incluindo despesas sem comprovação
    documental.
-   `007_transporte_terrestre.txt`: trata de modalidades de transporte,
    autorização e valores por quilômetro.
-   `010_prazo_para_prestacao_de_contas.txt`: estabelece o prazo de até
    cinco dias úteis após o retorno e a organização dos comprovantes e
    gastos por categoria.

A hipótese levantada é que o vocabulário da pergunta e a sobreposição
entre documentos influenciam a pontuação e a ordenação. Os resultados
não justificam, por si só, alterar os arquivos-fonte ou os modelos.

### 7.3. Teste 08 - Comprovação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O experimento utilizou Multi-Query para reunir candidatos antes de
comparar quatro formulações da pergunta. A união das três consultas
produziu 13 documentos únicos, incluindo os seis documentos definidos
como essenciais para o cenário.

**Resultados do Reranker:** Formulação Posição do Score do Recall@3
Recall@5 Recall@10 Recall@13 documento documento\
009 009\
-------------- ----------- ------------ ---------- ----------
------------ ----------- Original - 5º 0,0752 0/6 1/6 3/6 (50%) 6/6
documentos e (16,67%)\
comprovantes\
para prestar\
contas

Alternativa 1 **1º** **0,9918** 2/6 **3/6 **5/6 6/6 - notas (33,33%)
(50%)\*\* (83,33%)\*\* fiscais,\
recibos e\
comprovantes\
para solicitar\
reembolso

Alternativa 2 8º 0,0157 0/6 1/6 3/6 (50%) 6/6 - comprovar (16,67%)\
os gastos da\
viagem

Alternativa 3 8º 0,0070 0/6 0/6 3/6 (50%) 6/6 procedimentos e\
documentos para\
prestação de\
contas\
A Alternativa 1 apresentou o melhor resultado. O documento
`009_comprovacao_das_despesas` passou para a primeira posição, e a
cobertura dos seis documentos essenciais chegou a 5/6 no Top 10. As
demais formulações deixaram o documento 009 em oitavo lugar.

**Interpretação:** neste experimento, os termos "notas fiscais",
"recibos", "comprovantes" e "solicitar reembolso" aproximaram a consulta
do vocabulário do documento 009. O resultado reforça que a formulação
influencia a ordenação do Cross-Encoder. O Recall@5 considera o conjunto
completo de seis documentos essenciais, não apenas o documento 009.

O teste foi executado com:

``` powershell
python -m tests.test_08_reranker_comprovacao
```

A execução foi concluída sem necessidade de inserir ajustes manuais de
`sys.path` no script. O aviso de requisições não autenticadas ao Hugging
Face apareceu durante o carregamento, mas não impediu o experimento.

## 8. Comparação de modelos de embeddings - Teste 09 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 8.1. Objetivo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Comparar três modelos mantendo os mesmos 15 documentos e o mesmo
conjunto inicial de 15 perguntas, utilizando coleções separadas para
evitar mistura entre vetores de modelos diferentes.

  Modelo                               Dimensão esperada Prefixos
  ---------------------------------- ------------------- -----------------------
  `intfloat/multilingual-e5-small`                   384 `passage:` e `query:`
  `intfloat/multilingual-e5-base`                    768 `passage:` e `query:`
  `BAAI/bge-m3`                                     1024 Sem os prefixos E5

As métricas planejadas são Recall@5, Recall@10, MRR@10 e tempos de
carregamento, indexação e consulta. O teste utiliza coleções em memória
para manter o experimento isolado da coleção persistente utilizada pelo
projeto.

### 8.2. Dependência do BGE-M3 e solução do problema de importação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Para utilizar o BGE-M3 no experimento, foi instalada a biblioteca
`FlagEmbedding 1.4.2`. A instalação inicial apresentou o seguinte erro
ao importar `BGEM3FlagModel`:

``` text
ModuleNotFoundError: No module named 'transformers.modeling_attn_mask_utils'
```

A investigação foi conduzida sem alterar os módulos principais do
projeto:

1.  `pip show FlagEmbedding` confirmou a versão 1.4.2 e sua instalação
    dentro do ambiente virtual `.venv` do projeto.
2.  A consulta à versão e ao caminho do Transformers confirmou que o
    Python estava carregando `transformers 5.24.0` da própria `.venv`.
3.  A verificação dos módulos mostrou que
    `transformers.modeling_attn_mask_utils` não estava disponível,
    enquanto `transformers.masking_utils` estava presente.
4.  A busca textual nos arquivos instalados do FlagEmbedding localizou
    referências a `modeling_attn_mask_utils` em módulos de reranking
    decoder-only, incluindo arquivos do MiniCPM e Gemma.
5.  Mesmo uma tentativa de importação direta de `BGEM3FlagModel` passou
    primeiro pelo `FlagEmbedding/__init__.py`, que carregou módulos de
    reranking e reproduziu o erro.

A solução adotada foi atualizar pontualmente o Transformers, sem fazer
downgrade para a versão 4 e sem criar outro ambiente virtual:

``` powershell
pip install transformers==5.24.1
```

Após a atualização, os testes abaixo foram executados com sucesso:

``` powershell
python -c "import transformers; print(transformers.__version__); import transformers.modeling_attn_mask_utils; print('Módulo restaurado OK')"
```

Saída observada: versão `5.24.1` e mensagem `Módulo restaurado OK`.

``` powershell
python -c "from FlagEmbedding import BGEM3FlagModel; print('BGE-M3 importado com sucesso!')"
```

Saída observada: `BGE-M3 importado com sucesso!`.

Também foram validadas as dependências e a biblioteca utilizada pelos
modelos E5 e pelo Reranker:

``` powershell
pip check
```

Saída: `No broken requirements found.`

``` powershell
python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; print('SentenceTransformers OK')"
```

Saída: `SentenceTransformers OK`.

**Conclusão técnica:** a atualização para Transformers 5.24.1 resolveu o
erro de importação do FlagEmbedding no ambiente testado, e as
verificações realizadas não apontaram conflitos de dependências. A
comparação de desempenho dos três embeddings ainda precisa ser
executada; a importação bem-sucedida não representa resultado de
qualidade ou velocidade do BGE-M3.

### 8.3. Resultados do teste 09 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O experimento foi executado com os mesmos 15 documentos e 15 perguntas
para os três modelos. Cada modelo foi avaliado em uma coleção temporária
independente (`EphemeralClient`), sem alterar o banco vetorial
persistente do projeto.

**Resultados consolidados da execução:** Modelo Dimensões Recall@5
Recall@10 MRR@10 Geração dos Consulta embeddings / média indexação
------------------------- ----------- ---------- -----------
------------ ------------ ---------- `multilingual-e5-small` 384 100%
100% 0,8500 0,60 s **0,0581 s**

`multilingual-e5-base` 768 100% 100% 0,9133 3,44 s 0,1920 s

`bge-m3` 1024 100% 100% **0,9333** 11,99 s 0,5453 s Os três modelos
encontraram o documento esperado entre os cinco primeiros resultados
para todas as 15 perguntas. O MRR@10 diferenciou a posição dos
documentos: o BGE-M3 apresentou o maior valor (0,9333), seguido pelo
E5-base (0,9133) e pelo E5-small (0,8500).

O E5-small apresentou a menor latência média de consulta: 0,0581
segundo, contra 0,1920 segundo do E5-base e 0,5453 segundo do BGE-M3.
Nesta execução, o BGE-M3 levou aproximadamente 9,4 vezes o tempo médio
de consulta do E5-small.

**Interpretação e decisão provisória:** considerando que os três modelos
atingiram Recall@5 e Recall@10 de 100% neste conjunto, o ganho de MRR
dos modelos maiores deve ser ponderado contra o aumento de tempo. Para a
configuração atual, a decisão provisória é manter
`intfloat/multilingual-e5-small`, pelo equilíbrio entre recuperação e
velocidade. O E5-base permanece como alternativa intermediária; o BGE-M3
só deverá ser preferido se avaliações mais amplas demonstrarem ganho
relevante que justifique o custo adicional.

**Limitação:** o conjunto contém 15 perguntas diretas, cada uma
associada a um documento esperado. O experimento não mede, por si só, o
comportamento dos modelos em perguntas complexas que exigem recuperar
vários documentos. Os tempos também dependem do ambiente e das condições
de execução.

O teste foi executado com:

``` powershell
python -m tests.test_09_embedding_comparison
```

A mensagem final do script confirmou que o banco vetorial principal não
foi alterado.

## 9. Avaliação do Generator - Teste 10 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 9.1. Objetivo e metodologia [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi criado o script `tests/test_10_generator_evaluation.py` para avaliar
a resposta final do RAG em 15 perguntas distribuídas em cinco
categorias:

-   respostas diretas (perguntas 1 a 3);
-   perguntas que exigem múltiplos documentos (4 a 6);
-   respostas parcialmente disponíveis na documentação (7 a 9);
-   informações ausentes na base (10 a 12);
-   perguntas fora do escopo documental (13 a 15).

O teste foi executado duas vezes, mantendo as mesmas perguntas e
alterando somente a quantidade de documentos selecionados pelo Reranker:

-   **Top 3:** `retriever_top_k=10` e `reranker_top_k=3`;
-   **Top 5:** `retriever_top_k=10` e `reranker_top_k=5`.

Em ambas as execuções foram registrados os tokens de entrada, tokens de
saída, total de tokens e tempos do Retriever + Reranker, Generator e
pipeline completo. A instrumentação utiliza `response.usage_metadata`
retornado pela API do Gemini.

### 9.2. Comparação de consumo de tokens [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Indicador                        Top 3        Top 5    Diferença
  -------------------------- ----------- ------------ ------------
  Tokens de entrada                7.874       11.222       +42,5%
  Tokens de saída                  1.600        1.872       +17,0%
  **Total de tokens**          **9.474**   **13.094**   **+38,2%**
  Média total por pergunta         631,6        872,9       +241,3

O aumento do consumo está concentrado nos tokens de entrada, pois a
seleção Top 5 disponibiliza mais documentos ao Generator. Os tokens de
saída também aumentaram, mas em proporção menor, refletindo diferenças
no tamanho das respostas geradas.

Os valores são referentes às 15 perguntas executadas em cada
configuração. O consumo pode variar em outras execuções conforme o
contexto recuperado e o conteúdo das respostas.

### 9.3. Comparação de tempo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Tempo médio por etapa      Top 3    Top 5
  ----------------------- -------- --------
  Retriever + Reranker      5,85 s   6,10 s
  Generator                 1,31 s   1,25 s
  Pipeline completo         7,16 s   7,35 s

Nesta execução, o tempo médio total ficou próximo nas duas
configurações. O Top 5 consumiu mais tokens, mas não apresentou aumento
expressivo no tempo médio do pipeline. Os tempos são observações do
ambiente de execução e não garantias de latência.

### 9.4. Avaliação qualitativa das respostas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A análise foi feita comparando as respostas geradas com os pontos
esperados definidos no gabarito de cada pergunta. Teste Categoria
Observação - Top 3 Observação --- Top 5 (avaliação completa)
------------ ------------ ----------------------------- ----------------
1 Resposta Resposta correta sobre a Resposta correta direta exceção para
classe executiva

2 Resposta Informou corretamente o prazo Resposta correta direta de 5
dias úteis

3 Resposta Informou estabelecimento, Mesma omissão direta data e valor,
mas omitiu a\
possibilidade de rejeição de\
comprovantes\
ilegíveis/incompletos

4 Múltiplos Não recuperou o documento de Recuperou o documentos
solicitação; omitiu documento de antecedência mínima e campos
solicitação e obrigatórios respondeu esses pontos

5 Múltiplos Abordou alimentação, Incluiu documentos transporte e
comprovação, mas hospedagem e omitiu hospedagem, despesas despesas não
não reembolsáveis e prazos de reembolsáveis, prestação/análise/pagamento
mas ainda omitiu os prazos

6 Múltiplos Respondeu passagens, Resultado documentos hospedagem e
alimentação; não semelhante; recuperou o documento 007 também não
recuperou o documento 007

7 Resposta Resposta adequada sobre nota Resposta parcial fiscal/recibo e
declaração adequada, própria incluindo rejeição de comprovantes
incompletos

8 Resposta Resposta completa sobre Resposta parcial modalidades de
transporte, completa autorização, valor por km e\
ausência de limite máximo de\
quilômetros

9 Resposta Informou alimentação e Informou parcial hospedagem e ausência
de teto alimentação e mensal; omitiu passagens e hospedagem, mas
transporte também omitiu passagens e transporte

10 Informação Indicou hotéis conveniados e Indicou hotéis ausente
ausência de nome específico conveniados e ausência de nome específico

11 e 12 Informação Não inventou telefone ou Mesmo ausente sistema
interno comportamento

13 a 15 Fora de Recusou responder com base em Mesmo escopo conhecimento
externo comportamento \### 9.5. Reexecução seletiva - Top 5 nos casos 4,
5, 6 e 9
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após a avaliação completa, os casos compostos 4, 5, 6 e 9 foram
executados novamente com `reranker_top_k=5`, para examinar com mais
detalhe as respostas e os documentos efetivamente recuperados. Teste
Documentos recuperados no Top 5 Resultado da resposta --------
--------------------------------------- --------------------------------
4 `014_viagens_emergenciais.txt`, Resposta completa sobre
`003_aprovacao_de_viagens.txt`, antecedência de 7 dias corridos,
`012_adiantamento_de_despesas.txt`, dados necessários na
`002_solicitacao_de_viagens.txt`, solicitação, aprovação do
`001_objetivo_e_abrangencia.txt` gestor, aprovação da diretoria para
valores acima de R\$ 5.000 e exceção para viagens emergenciais.

5 `007_transporte_terrestre.txt`, Resposta ampliada: incluiu
`006_alimentacao.txt`, comprovação, despesas não
`009_comprovacao_das_despesas.txt`, reembolsáveis, alimentação,
`008_despesas_nao_reembolsaveis.txt`, hospedagem e transporte. Ainda
`005_hospedagem.txt` omitiu os prazos de prestação de contas, análise e
pagamento, pois os documentos 010 e 011 não foram recuperados.

6 `005_hospedagem.txt`, Respondeu corretamente sobre
`006_alimentacao.txt`, passagens, hospedagem e
`004_passagens_aereas.txt`, alimentação, mas informou não
`003_aprovacao_de_viagens.txt`, encontrar a regra de transporte.
`014_viagens_emergenciais.txt` O documento
`007_transporte_terrestre.txt` não apareceu no Top 10 inicial do
Retriever e, por isso, não pôde ser selecionado pelo Reranker.

9 `006_alimentacao.txt`, Informou os limites de
`008_despesas_nao_reembolsaveis.txt`, alimentação e hospedagem,
`005_hospedagem.txt`, modalidades de transporte, regra
`007_transporte_terrestre.txt`, para veículo particular e
`009_comprovacao_das_despesas.txt` ausência de teto mensal. Apesar de o
documento 008 estar no contexto, a resposta não detalhou as despesas não
reembolsáveis. A reexecução confirmou que o Top 5 melhora a cobertura em
alguns casos, mas não elimina as limitações do Retriever nem garante que
o Generator utilize todos os dados relevantes presentes no contexto.

No Teste 6, a falha ocorreu antes do Reranker: o documento 007 não
apareceu entre os dez candidatos iniciais. Portanto, aumentar apenas a
quantidade selecionada pelo Reranker não resolveria esse caso. Será
realizado um teste adicional alterando a formulação da pergunta para
usar "transporte", sem "terrestre", pois essa expressão corresponde
melhor ao vocabulário encontrado no corpo do documento. O resultado
desse teste será registrado somente após a execução.

### 9.6. Teste adicional de formulação - uso do termo "transporte" [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi repetido o Teste 6 com a pergunta:

> "Quais são os limites e as regras para passagens, hospedagem,
> alimentação e transporte?"

A expressão "transporte terrestre" foi substituída por "transporte".
Mesmo assim, os cinco documentos selecionados pelo Reranker foram:

    Posição Documento                           Score
  --------- -------------------------------- --------
          1 `005_hospedagem.txt`               0,5675
          2 `006_alimentacao.txt`              0,3265
          3 `004_passagens_aereas.txt`         0,1640
          4 `003_aprovacao_de_viagens.txt`     0,1446
          5 `014_viagens_emergenciais.txt`     0,0720

O documento `007_transporte_terrestre.txt` não apareceu entre os cinco
documentos finais. A resposta gerada cobriu passagens, hospedagem e
alimentação, mas informou que não havia informação sobre transporte no
contexto.

**Limite da conclusão:** o log desta execução apresenta somente os cinco
documentos finais após o Reranker. Portanto, não permite determinar se o
documento 007 ficou fora dos dez candidatos iniciais do Retriever ou se
foi recuperado, mas classificado abaixo da quinta posição pelo Reranker.
É necessário inspecionar os dez candidatos e a ordenação completa antes
de atribuir a falha a um dos componentes.

A comparação com os Testes 5 e 9 mostra que o documento 007 pode ser
recuperado em outras formulações: ele apareceu em primeiro lugar no
Teste 5 e em quarto lugar no Teste 9. Assim, não se trata de uma
indisponibilidade geral do documento na coleção; a consulta específica
do Teste 6 continua sendo o caso a investigar.

### 9.7. Decisão para a configuração V1 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O Top 5 aumentou o consumo total em 38,2% na avaliação completa de 15
perguntas. Em contrapartida, melhorou a resposta do Teste 4 e ampliou a
cobertura dos Testes 5 e 9. O Teste 6 permaneceu com uma lacuna de
recuperação.

**Decisão para a V1:** adotar como configuração-alvo
`retriever_top_k=10` e `reranker_top_k=5`. Essa escolha prioriza a
cobertura observada nas perguntas compostas, mantendo documentado o
aumento de consumo de tokens e as limitações identificadas. A
configuração deverá ser conferida nos pontos de chamada do fluxo
integrado com LangGraph para garantir que o Top 5 seja aplicado também
na execução principal.

Não serão adicionadas novas estratégias de recuperação, como
Multi-Query, nem substituídos os modelos nesta versão. A avaliação está
encerrada para o escopo atual e o desenvolvimento seguirá para a
interface Streamlit.

### 9.8. Limitações da comparação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

-   As execuções utilizaram as mesmas perguntas e a mesma configuração
    de Retriever, mas a geração do LLM pode variar entre chamadas.
-   A avaliação qualitativa foi realizada comparando as respostas com os
    pontos esperados do gabarito; não foi utilizada uma métrica
    automática de avaliação semântica.
-   O Top 5 aumenta a quantidade de contexto enviada ao Generator, mas
    não garante que todos os documentos necessários sejam recuperados
    nem que todas as informações do contexto sejam mencionadas na
    resposta.
-   No Teste 6, o documento 007 não entrou nos dez candidatos do
    Retriever; a limitação não foi causada pela seleção Top 5 do
    Reranker.
-   Os resultados são específicos para esta base documental e este
    conjunto de perguntas.

## 10. Conclusões gerais [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A avaliação experimental prevista para a versão V1 foi concluída. Os
resultados permitem registrar as seguintes observações:

1.  O Retriever teve resultado inicial de 100% de Recall@10 em 15
    perguntas diretas, mas a avaliação semântica mult documento revelou
    falhas de cobertura em perguntas abrangentes.
2.  O Reranker apresentou Hit Rate@3 de 93,33% no conjunto de perguntas
    diretas, mas pode deixar documentos essenciais fora do Top 3 em
    perguntas amplas.
3.  A seleção Top 5 elevou a cobertura no conjunto semântico e melhorou
    algumas respostas compostas na avaliação do Generator, com aumento
    de 38,2% no consumo total de tokens na execução completa.
4.  Formulações alternativas e subconsultas podem alterar
    significativamente a recuperação e a ordenação dos documentos.
5.  O threshold `0.10` é experimental. Scores do Reranker não são
    probabilidades calibradas, e o limite deve ser avaliado com exemplos
    positivos, negativos e parcialmente respondidos.
6.  Algumas perguntas não podem ser respondidas porque a documentação
    não contém o procedimento solicitado. Nesses casos, o sistema deve
    reconhecer a ausência de informação em vez de inventar uma
    orientação.
7.  No Teste 08, a formulação com "notas fiscais, recibos e
    comprovantes" e "solicitar reembolso" colocou o documento 009 em
    primeiro lugar e alcançou Recall@10 de 83,33% para o conjunto de
    seis documentos essenciais.
8.  No Teste 09, os três modelos alcançaram Recall@5 e Recall@10 de 100%
    nas 15 perguntas diretas avaliadas. O BGE-M3 obteve o maior MRR@10
    (0,9333), enquanto o E5-small apresentou a menor latência média de
    consulta (0,0581 s).
9.  A decisão é manter E5-small como modelo de embeddings principal,
    pois os ganhos de MRR dos modelos maiores não compensaram, neste
    conjunto limitado, o aumento de latência.
10. Para a V1, foi escolhida a configuração Retriever Top 10 + Reranker
    Top 5. A escolha melhora a cobertura de algumas perguntas compostas,
    mas não elimina falhas de recuperação nem garante respostas
    completas.
11. No Teste 6, o documento 007 não apareceu entre os cinco documentos
    finais, mesmo após substituir "transporte terrestre" por
    "transporte". Como o log não apresenta os dez candidatos do
    Retriever, ainda não é possível atribuir a falha ao Retriever ou ao
    Reranker.

## 11. Registro histórico da integração inicial da interface Streamlit [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

> **Contexto histórico:** este capítulo registra a etapa inicial de
> implementação da interface, antes da integração posterior da
> autenticação, da persistência relacional de conversas e mensagens e da
> recuperação do histórico. As descrições de `st.session_state` e as
> pendências abaixo representam o estado observado naquela etapa, não o
> estado atual da V1. As evoluções posteriores estão documentadas nos
> capítulos seguintes.

Após a conclusão da avaliação experimental da Etapa 7, foi implementada
a interface web em `app.py`. Esta seção registra a integração funcional
observada no código entregue e as validações visuais realizadas durante
o desenvolvimento. Ela não substitui uma bateria formal de testes
automatizados da interface.

### 11.1. Componentes da interface [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A página utiliza Streamlit em layout amplo e apresenta:

-   cabeçalho com o título **Assistente Corporativo** e uma mensagem
    inicial;
-   área principal de conversa, com mensagens do usuário e do
    assistente;
-   campo `st.chat_input()` para envio de perguntas;
-   botão **Nova conversa**, que cria uma nova conversa sem apagar as
    anteriores;
-   painel de **Perguntas recentes**, que lista até cinco perguntas
    únicas da conversa ativa, da mais recente para a mais antiga;
-   painel de **Conversas anteriores**, que permite recuperar uma
    conversa registrada em `st.session_state`.

As conversas e mensagens são mantidas no estado da sessão do Streamlit.
Portanto, o histórico descrito nesta implementação corresponde à sessão
ativa da aplicação; persistência entre sessões ou usuários não está
demonstrada no código analisado.

### 11.2. Formatação dos textos nas laterais [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os rótulos dos botões utilizados para apresentar perguntas recentes e
conversas anteriores são exibidos diretamente na interface, utilizando
os respectivos textos armazenados pela aplicação. Essa abordagem mantém
a identificação das interações clara e consistente na navegação lateral,
permitindo que o usuário reconheça e selecione rapidamente o conteúdo
desejado.

### 11.3. Indicador personalizado de processamento [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A função `mostrar_processamento()` utiliza `st.iframe()` para renderizar
o indicador em um iframe isolado. O conteúdo inclui HTML, CSS e
JavaScript responsáveis pela apresentação e pela solicitação de rolagem
automática da página durante o processamento. A API antiga
`streamlit.components.v1.html()` foi substituída por `st.iframe()`.

O indicador apresenta um avião posicionado à esquerda, rotação contínua
sobre o próprio eixo com duração de `1.7s`, texto "Analisando documentos
e preparando resposta..." e suporte à preferência
`prefers-reduced-motion`, que desativa a animação quando aplicável.

### 11.4. Integração da pergunta com o RAG [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Quando existe uma pergunta digitada ou selecionada no painel lateral, a
interface:

1.  identifica a conversa ativa;
2.  adiciona a pergunta ao histórico da conversa;
3.  define o título da conversa a partir da primeira pergunta;
4.  exibe o indicador de processamento;
5.  executa `rag_graph.invoke({"query": pergunta})`;
6.  recupera o campo `answer` do estado final;
7.  adiciona a resposta à conversa e atualiza a interface.

A execução do RAG permanece no LangGraph. A interface não substitui o
Retriever, o Reranker ou o Generator.

### 11.5. Diagnóstico pendente: demora na abertura inicial [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi relatada uma demora perceptível, estimada pelo usuário em
aproximadamente 10 a 15 segundos, entre iniciar a aplicação e visualizar
a interface. Esse intervalo ainda não foi medido com instrumentação,
portanto deve ser tratado como uma observação inicial, não como uma
métrica confirmada.

O fluxo de execução apresenta um possível motivo técnico:

-   `app.py` importa `app` de `src.graph` logo no início;
-   `src.graph` importa `src.retriever` e `src.generator`;
-   `src.retriever` importa `generate_embeddings` e `rerank_documents`;
-   `src.embeddings` instancia `SentenceTransformer(EMBEDDING_MODEL)` no
    escopo do módulo;
-   `src.reranker` instancia `CrossEncoder(RERANKER_MODEL)` no escopo do
    módulo.

Consequentemente, a importação do grafo pela interface pode provocar o
carregamento dos modelos de embeddings e reranking durante a
inicialização do aplicativo, antes de o colaborador enviar a primeira
pergunta. Essa cadeia de importações é uma hipótese fundamentada no
código, mas ainda é necessário medir o tempo de cada etapa para
confirmar o impacto real.

**Situação:** a otimização ainda não foi implementada. A próxima
atividade é instrumentar a inicialização e medir os tempos de
importação, carregamento dos modelos, conexão com o ChromaDB e primeira
consulta. Somente depois dessa medição serão avaliadas alternativas como
`st.cache_resource` e inicialização sob demanda.

### 11.6. Limites da validação atual [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

-   A implementação visual do indicador de processamento foi validada
    manualmente no navegador.
-   A criação de conversas, a seleção de perguntas recentes e a
    recuperação de conversas anteriores estão implementadas no código;
    ainda precisam de uma bateria sistemática de testes.
-   O tratamento de Markdown foi aplicado aos rótulos dos botões
    laterais, mas não está aplicado ao conteúdo das mensagens centrais.
-   O histórico de conversas permanece em `st.session_state`; a
    persistência nas tabelas `conversations` e `messages` está pendente.
-   A otimização do tempo de abertura deve ser acompanhada por medições
    no ambiente de implantação.
-   A dependência `streamlit` está declarada em `requirements.txt`.

## 12. Registro da Etapa 9 - arquitetura de usuários e hospedagem [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

> **Contexto histórico:** este capítulo registra a proposta e o estado
> inicial da arquitetura de usuários e hospedagem, antes da conclusão
> das integrações descritas nos capítulos posteriores. As pendências e
> os estados apresentados nas subseções 12.1 a 12.4 correspondem àquele
> momento e não representam o estado atual da V1. A evolução da
> estrutura Supabase, da autenticação, da persistência e da implantação
> está registrada nos capítulos 14 a 20.

### 12.1. Escopo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram definidos dois requisitos para a evolução do Assistente
Corporativo:

-   O cadastro e o gerenciamento de usuários serão exclusivos do
    administrador; não haverá cadastro público.
-   A hospedagem terá como objetivo uma demonstração pública, acessível
    pela internet, com autenticação obrigatória para utilizar o
    assistente.

A aplicação pública não significa acesso anônimo às conversas ou aos
recursos do RAG. O visitante deverá autenticar-se antes de acessar o
chat.

### 12.2. Arquitetura proposta (ainda não implementada) [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A proposta inicial considera Streamlit para a interface e hospedagem,
Supabase Auth para autenticação e PostgreSQL para perfis, conversas,
mensagens e registros administrativos. O LangGraph, o ChromaDB, os
modelos E5-small e BGE Reranker e a integração com Gemini permanecem
como componentes do RAG.

A separação de responsabilidades prevista é:

-   PostgreSQL: dados transacionais e histórico multiusuário.
-   Serviço de autenticação: identidade, credenciais e sessão.
-   ChromaDB: vetores e documentos usados na recuperação semântica.
-   LangGraph: orquestração das etapas Retrieve, Rerank e Generate.

A utilização de Supabase Auth é a opção preferencial a validar, não uma
integração concluída. A persistência do ChromaDB no ambiente de produção
também permanece como decisão técnica em aberto; o armazenamento local
da aplicação hospedada não será presumido como persistente.

### 12.3. Configuração vigente do RAG [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A aplicação utiliza as seguintes configurações:

-   `COLLECTION_NAME = "assistente_corporativo"`
-   `EMBEDDING_MODEL = "intfloat/multilingual-e5-small"`
-   `RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"`
-   `RERANKER_THRESHOLD = 0.10`

O threshold permanece experimental e deve ser avaliado em conjunto com
os resultados dos testes semânticos. Essas configurações são mantidas
como referência para a execução dos testes do RAG.

### 12.4. Plano de validação de segurança [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os testes abaixo ainda não foram executados. Deverão ser realizados após
a implementação:

-   [ ] Visitante não autenticado não consegue acessar o chat.
-   [ ] Nenhum usuário sem autorização administrativa consegue criar ou
    administrar contas; validar após a implementação do painel
    administrativo.
-   [ ] Após a implementação do painel administrativo, `admin` consegue
    criar, bloquear e reativar usuários.
-   [ ] Usuário comum acessa somente suas próprias conversas e
    mensagens.
-   [ ] Tentativas de acesso a registros de outro usuário são negadas no
    backend.
-   [ ] Sessão expirada exige nova autenticação.
-   [ ] Usuário bloqueado perde acesso conforme a regra definida.
-   [ ] Segredos não aparecem no GitHub, no navegador ou nos logs.
-   [ ] Reinicialização/redeploy não provoca perda dos documentos e
    vetores necessários ao RAG.

**Status da etapa:** a camada estrutural do Supabase foi criada e
auditada; a persistência inicial de métricas técnicas foi integrada ao
fluxo Streamlit/LangGraph. Ainda não há evidência de login, sessão
autenticada, painel administrativo, histórico multiusuário ou
implantação pública implementados ou testados.

## 13. Registro histórico da implementação inicial da persistência de métricas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

> **Contexto histórico:** este capítulo documenta a primeira integração
> da telemetria, quando a persistência de conversas, mensagens e
> associação entre execuções ainda não estava concluída. As pendências
> listadas refletem aquele momento do desenvolvimento. A evolução
> posterior da persistência e da recuperação está registrada nos
> capítulos 16 a 18.

### 13.1. Cliente Supabase [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O módulo `src/database.py` centraliza a conexão com o Supabase:

-   Lê `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` do ambiente ou dos
    Secrets do Streamlit.
-   Cria e mantém um cliente compartilhado em cache.
-   Permite renovar o cliente com `refresh=True`.
-   Oferece modo opcional (`required=False`) e obrigatório
    (`required=True`).
-   Evita expor credenciais nos logs.

A chave `service_role` ignora RLS e é utilizada somente nas operações
internas do backend. Ela não representa a autenticação de um usuário da
aplicação e não deve ser exposta ao navegador.

### 13.2. Estrutura e funções de métricas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O módulo `src/metrics.py` implementa:

-   `start_execution()`: cria uma execução em `rag_executions`, com
    UUID, horário UTC e estado inicial `running`.
-   `save_stage_metric()`: registra métricas das etapas Retriever,
    Reranker e Gemini em `rag_stage_metrics`.
-   `finish_execution()`: atualiza horário final, duração total e estado
    final (`success`, `error` ou `no_documents`).
-   `save_execution_owner()`: permite registrar separadamente a relação
    entre execução, usuário e conversa.
-   `is_metrics_enabled()`: verifica se as credenciais necessárias estão
    configuradas.

As métricas de etapa contemplam duração, quantidades de entrada e saída,
melhor score, tokens, modelo, estado e código de erro opcional. Os
horários são registrados em UTC e as durações em milissegundos.

As tabelas técnicas não armazenam o texto das perguntas, respostas ou
conteúdo dos chunks. A identificação do usuário fica separada na tabela
`rag_execution_owners`, permitindo restringir esse dado sem impedir o
acesso do perfil `support` às métricas técnicas.

### 13.3. Integração com Streamlit e LangGraph [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O fluxo de execução das métricas ficou organizado da seguinte forma:

1.  O `app.py` inicia o registro e obtém o `execution_id`.
2.  O grafo e os modelos são carregados sob demanda, no primeiro envio
    de pergunta.
3.  O identificador é encaminhado ao estado inicial do LangGraph.
4.  Os nós Retrieve, Rerank e Generate coletam suas métricas e as
    disponibilizam em `stage_metrics`.
5.  O `app.py` grava as métricas das etapas e finaliza o registro geral.
6.  Falhas na persistência da telemetria são tratadas sem interromper a
    resposta do RAG.

O tempo total da execução inclui a importação inicial do grafo e o
carregamento dos modelos, quando realizados na primeira pergunta. A
duração da etapa Gemini mede especificamente o intervalo da chamada à
API.

### 13.4. Estado funcional e pendências [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Implementado no fluxo:**

-   Registro inicial da execução.
-   Coleta de métricas de Retriever, Reranker e Gemini.
-   Persistência das métricas por etapa.
-   Finalização da execução com estado e duração total.
-   Tratamento de falhas de telemetria para não interromper o RAG.

**Pendências de integração:**

-   Chamar `save_execution_owner()` com o usuário autenticado e o ID da
    conversa.
-   Concluir os testes de autorização dos papéis e o isolamento
    multiusuário.
-   Persistir conversas e mensagens nas tabelas relacionais.
-   Testar falhas de conexão e gravação no Supabase.
-   Conferir os registros das três tabelas de métricas após execuções de
    sucesso, ausência de documentos e erro.
-   Comparar as durações persistidas com os tempos observados na
    execução.
-   Confirmar que perguntas, respostas e chunks não sejam gravados nas
    tabelas técnicas.

### 13.5. Funcionalidades da interface mantidas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implementação da telemetria mantém as funcionalidades existentes da
interface:

-   Conversas e alternância entre conversas durante a sessão.
-   Até cinco perguntas recentes únicas, com seleção para reutilização.
-   Escape de Markdown nos rótulos laterais.
-   Exibição imediata da pergunta enviada.
-   Respostas formatadas em Markdown.
-   Expander dos documentos utilizados e downloads disponíveis.
-   Indicador personalizado de processamento com animação.
-   Tentativa de rolagem automática.
-   Execução da recuperação e geração pelo LangGraph.

A persistência do histórico ainda é mantida em `st.session_state`; a
integração com `conversations` e `messages` permanece pendente.

## 14. Validação estrutural do banco Supabase [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 14.1. Funções auxiliares [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As funções auxiliares configuradas no banco são:

-   `public.is_active_user()`
-   `public.is_admin()`
-   `public.is_support()`
-   `public.is_collaborator()`

As consultas ao catálogo do PostgreSQL retornaram os seguintes
resultados:

-   As quatro funções pertencem a `postgres`.
-   As quatro utilizam `SECURITY DEFINER` e linguagem SQL `STABLE`.
-   `anon` não possui `EXECUTE`; `authenticated` possui `EXECUTE`.
-   Todas configuram `search_path` vazio (`SET search_path TO ''`).
-   As referências usam `public.profiles` e `auth.uid()` explicitamente.
-   As funções verificam `status = 'active'`; as funções de papel também
    verificam o respectivo valor de `role`.

A configuração estrutural das funções está concluída. Os testes
funcionais com sessões autenticadas permanecem pendentes.

### 14.2. Políticas RLS [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O banco possui 12 políticas distribuídas entre as sete tabelas: Tabela
Políticas identificadas Regra resumida ------------------------
------------------------------------------ ----------------- `profiles`
`profiles_admin_update`, Usuário consulta `profiles_select_own_or_admin`
o próprio perfil; admin consulta todos e atualiza perfis

`conversations` `conversations_select`, Admin opera sobre
`conversations_insert`, todas; `conversations_update`, colaborador opera
`conversations_delete` somente sobre as próprias

`messages` `messages_select`, `messages_insert` Admin consulta;
colaborador consulta/insere mensagens vinculadas às próprias conversas

`activity_logs` `activity_logs_admin_select` Somente admin consulta

`rag_execution_owners` `rag_execution_owners_admin_select` Somente admin
consulta a associação de identidade

`rag_executions` `rag_executions_admin_support_select` Admin e support
consultam métricas de execução

`rag_stage_metrics` `rag_stage_metrics_admin_support_select` Admin e
support consultam métricas por etapa A inspeção confirma a definição das
políticas no catálogo. Ainda é necessário testar o comportamento com
tokens/sessões reais de cada papel.

### 14.3. RLS e privilégios das tabelas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As sete tabelas estão com `relrowsecurity = true`:

-   `profiles`
-   `conversations`
-   `messages`
-   `activity_logs`
-   `rag_execution_owners`
-   `rag_executions`
-   `rag_stage_metrics`

Todas apresentaram `relforcerowsecurity = false`. Isso não desabilita
RLS para os papéis normais da aplicação; proprietários e papéis
privilegiados podem ter tratamento especial no PostgreSQL.

Privilégios observados:

-   `anon`: sem `SELECT`, `INSERT`, `UPDATE` ou `DELETE` nas sete
    tabelas.
-   `authenticated`: `SELECT` nas sete; `INSERT` em `conversations` e
    `messages`; `UPDATE` em `profiles` e `conversations`; `DELETE` em
    `conversations`.
-   As políticas RLS restringem as linhas e operações efetivamente
    permitidas a cada usuário.

Todas as sete tabelas apresentaram `postgres` como proprietário.

### 14.4. Atributos dos papéis PostgreSQL [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Papel               `rolsuper`   `rolbypassrls` Resultado observado
  ----------------- ------------ ---------------- -----------------------------------
  `anon`                   false            false Não é superuser e não ignora RLS
  `authenticated`          false            false Não é superuser e não ignora RLS
  `postgres`               false             true Papel privilegiado que ignora RLS
  `service_role`           false             true Papel de serviço que ignora RLS

O atributo `BYPASSRLS` de `service_role` é esperado no Supabase. Por
isso, qualquer operação com essa chave deve ocorrer somente no backend.

### 14.5. Verificação estrutural do papel administrador [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A estrutura do banco reconhece o papel `admin` e permite associá-lo a um
perfil ativo. Essa constatação confirma a existência do papel no modelo
de autorização, mas não comprova a existência de funcionalidades
administrativas exclusivas na interface. No piloto, `admin` e `support`
continuam com as mesmas permissões funcionais; o painel administrativo e
o gerenciamento de usuários permanecem planejados.

### 14.6. Resultado da validação estrutural [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A validação estrutural do banco confirmou a configuração de funções,
políticas, RLS, privilégios e papéis no PostgreSQL.

**Próxima validação:** executar testes funcionais de autorização.
Permanecem pendentes testes com sessões reais para comprovar isolamento
entre usuários, permissões de `admin`, `support` e `collaborator`,
bloqueio de contas e comportamento de sessão.

## 15. Registro histórico da validação inicial da autenticação e da sessão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

> **Contexto histórico:** os testes deste capítulo foram realizados
> antes da conclusão da persistência relacional do histórico. As
> observações sobre `st.session_state` e as pendências de persistência
> descrevem a etapa inicial e não devem ser interpretadas como o estado
> atual da aplicação. As implementações posteriores estão registradas
> nos capítulos 16 a 18.

A autenticação foi integrada ao `app.py` por meio do módulo
`src/auth.py`. Esta seção registra os testes manuais realizados pela
interface após a integração. Os resultados abaixo se referem à conta
administrativa inicial utilizada na validação e não substituem os testes
de autorização com contas distintas.

### 15.1. Cenários executados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  -----------------------------------------------------------------------
  Cenário                             Resultado observado
  ----------------------------------- -----------------------------------
  Abrir a aplicação sem sessão        A tela de login foi apresentada.
  autenticada                         

  Entrar com credenciais válidas      O acesso foi liberado e a
                                      identificação da conta foi exibida.

  Enviar perguntas ao assistente      As perguntas foram processadas e as
                                      respostas foram apresentadas.

  Criar novas conversas               A criação ocorreu sem interromper o
                                      fluxo.

  Alternar entre conversas da sessão  A navegação entre conversas
                                      funcionou.

  Selecionar uma pergunta recente     A pergunta foi recuperada para nova
                                      consulta.

  Verificar rolagem da conversa       A rolagem automática continuou
                                      funcionando nos cenários
                                      observados.

  Executar o RAG após o login         O fluxo de recuperação, reranking e
                                      geração continuou operacional.

  Encerrar a sessão pelo botão de     O usuário retornou à tela de login.
  logout                              

  Permanecer na aplicação até o       A sessão expirou e a aplicação
  limite de dez minutos               retornou à tela de login.

  Entrar novamente após a expiração   Foi possível autenticar novamente.
  -----------------------------------------------------------------------

### 15.2. Regra de duração da sessão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A sessão possui duração máxima de dez minutos, contados a partir do
login. O limite não é renovado pela atividade do usuário. A interface
realiza verificações periódicas em intervalos de trinta segundos por
meio de `st.fragment(run_every="30s")`.

O controle do tempo utiliza `time.monotonic()` no módulo `src/auth.py`.
A verificação também ocorre nos caminhos de recuperação da sessão e
obtenção do cliente autenticado, para que a expiração não seja tratada
apenas como um elemento visual.

O teste manual confirmou a expiração no fluxo observado. Não foi
realizado, nesta etapa, um teste automatizado que simule diferentes
tempos, falhas de rede durante o logout ou tentativas concorrentes de
utilização de uma sessão expirada.

### 15.3. Preservação das funcionalidades existentes [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Durante os testes de autenticação, também verifiquei o comportamento das
funcionalidades já existentes na interface. Permaneceram operacionais
nos cenários exercitados:

-   criação e alternância de conversas mantidas na sessão;
-   envio e exibição das perguntas;
-   geração e apresentação das respostas;
-   perguntas recentes e sua reutilização;
-   rolagem automática;
-   fontes utilizadas e recursos de download;
-   execução do fluxo RAG integrado ao LangGraph.

O histórico ainda permanece em `st.session_state`. A validação de
criação e alternância de conversas comprova o funcionamento dentro da
sessão ativa, mas não comprova persistência após logout, reinicialização
ou entrada em outro dispositivo.

### 15.4. Limitações e validações de segurança pendentes [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implementação da autenticação e da estrutura de controle de acesso foi
desenvolvida e submetida a testes de integração com o Supabase. Foram
validados os fluxos de login, logout, controle de sessão e expiração,
além de operações de criação e atualização de usuários e consultas às
tabelas de perfis.

A estrutura de autorização também contempla os papéis `admin`, `support`
e `collaborator`, com políticas RLS e funções auxiliares no PostgreSQL.
Entretanto, a configuração dessas regras não representa, por si só, a
comprovação de todos os cenários de segurança multiusuário.

Para concluir a validação funcional e de segurança, permanecem os
seguintes pontos:

-   [ ] Validar as permissões efetivas dos papéis `admin`, `support` e
    `collaborator` utilizando contas independentes.
-   [ ] Comprovar que cada papel acessa somente as funcionalidades e
    informações autorizadas.
-   [ ] Testar tentativas de leitura e alteração de conversas e
    mensagens pertencentes a outros usuários.
-   [ ] Validar as políticas RLS de todas as tabelas envolvidas
    utilizando tokens reais dos respectivos usuários.
-   [ ] Validar o bloqueio e a reativação de contas, verificando seus
    efeitos sobre sessões e acessos existentes.
-   [ ] Implementar e, posteriormente, testar as funcionalidades
    administrativas exclusivas de `admin`, incluindo gerenciamento de
    usuários.
-   [ ] Validar o comportamento da aplicação diante de falhas de rede e
    indisponibilidade do Supabase.
-   [ ] Consolidar os testes de persistência, recuperação e isolamento
    de conversas e mensagens no PostgreSQL.

**Critério de conclusão:** considerar a segurança multiusuário validada
somente após comprovar, por meio de testes com contas e sessões
independentes, que as permissões de cada papel são respeitadas tanto
pela interface quanto pelo backend e pelas políticas RLS do banco de
dados.

### 15.5. Conclusão da validação inicial [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A integração básica de login, logout e expiração de sessão foi
confirmada manualmente com a conta administrativa utilizada. A interface
e o fluxo RAG continuaram funcionando nos cenários exercitados.

Naquele estágio, a próxima etapa consistia em validar a autorização dos
três papéis e integrar o histórico às tabelas `conversations` e
`messages`. Essa integração foi realizada posteriormente; permanecem
como pendências os testes abrangentes de autorização e isolamento entre
contas, descritos nas seções posteriores deste documento.

## 16. Padronização da documentação do código e definição do piloto [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi estabelecido um padrão de comentários didáticos para apoiar a
manutenção e o aprendizado sobre a arquitetura. Comentários
preexistentes devem ser preservados integralmente; as alterações
acrescentam explicações nos blocos funcionais e nas funções, sem
comentários redundantes em cada linha. O arquivo `app.py` recebe atenção
especial por concentrar a navegação, o painel estatístico, a interface
de conversação e a execução do RAG. Os demais módulos mantêm suas
explicações atuais e recebem complementos pontuais.

A nomenclatura foi definida da seguinte forma: "Painel de métricas"
designa exclusivamente o expander associado a uma resposta individual;
"Painel estatístico" designa a página agregada com indicadores, gráficos
e tabelas. O rótulo de navegação da página foi alinhado para "Painel
estatístico".

Para o piloto, os três papéis utilizam o assistente e consultam somente
as próprias conversas e mensagens. `admin` e `support` possuem as mesmas
permissões funcionais: ambos podem visualizar o Painel Estatístico e as
métricas técnicas. `collaborator` não possui acesso às métricas nem ao
painel estatístico. Embora o papel `admin` esteja cadastrado e seja
reconhecido, ainda não possui funcionalidades administrativas exclusivas
nem gerencia usuários. A criação, o bloqueio, a reativação e a
administração de contas pelo assistente permanecem como evolução futura.
Uma eventual auditoria de conversas de terceiros deverá ser uma
funcionalidade separada, com regras próprias de autorização.

A persistência relacional do histórico e a associação das métricas às
mensagens foram integradas ao fluxo e submetidas a testes funcionais
manuais. A coluna `messages.execution_id` permite relacionar respostas
novas às respectivas execuções. Mensagens antigas podem permanecer sem
métricas quando foram gravadas antes dessa associação. A validação
completa do isolamento multiusuário e da autorização de cada papel ainda
precisa ser concluída.

Como o backend utiliza `service_role`, a autorização deve ser aplicada
explicitamente no servidor antes de cada consulta ou operação protegida.
Esta atualização registra o estado observado e as decisões vigentes; não
representa aprovação integral dos testes de segurança multiusuário.

## 17. Diagnóstico e correção da recuperação das métricas no histórico [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 17.1. Problema identificado [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Durante a validação funcional da persistência de métricas, foi
identificada uma inconsistência entre a gravação dos dados no PostgreSQL
e sua apresentação na interface Streamlit. Os registros das execuções e
das etapas do RAG eram persistidos, mas as métricas não apareciam em
algumas respostas. O problema também ocorria ao recuperar conversas
anteriores e ao navegar entre o chat e o painel estatístico.

Os registros de execução indicavam que o processo RAG havia sido
concluído e que a persistência das etapas havia sido acionada com três
registros. A investigação passou então a considerar a associação entre
mensagens, execuções e recuperação dos dados.

### 17.2. Causas identificadas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A análise dos módulos envolvidos apontou três problemas:

1.  **Recuperação incompleta no histórico:** `history.py` recuperava as
    mensagens, mas não consultava `rag_stage_metrics` e `rag_executions`
    para reconstruir as métricas de cada resposta.
2.  **Ausência do identificador na mensagem:** `background_jobs.py`
    persistia a execução e suas métricas, mas a mensagem do assistente
    não recebia o `execution_id`.
3.  **Sobrescrita na interface:** a sincronização do `app.py`, ao
    retornar do painel estatístico, podia substituir as métricas
    recuperadas do banco por valores vazios ou nulos mantidos no estado
    da sessão.

Os três pontos precisavam ser tratados em conjunto. Corrigir somente a
gravação no banco não resolveria a recuperação do histórico nem a
preservação dos dados na interface.

### 17.3. Alteração estrutural no PostgreSQL [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Para permitir a associação direta entre uma mensagem e sua execução RAG,
foi adicionada a coluna `execution_id` à tabela `public.messages` e
criado um índice parcial:

``` sql
ALTER TABLE public.messages
    ADD COLUMN IF NOT EXISTS execution_id uuid;

CREATE INDEX IF NOT EXISTS idx_messages_execution_id
    ON public.messages (execution_id)
    WHERE execution_id IS NOT NULL;
```

A alteração foi executada no Supabase. O índice parcial otimiza a busca
por mensagens que possuem identificador de execução, sem exigir que
todas as mensagens tenham esse campo preenchido.

### 17.4. Correções nos módulos Python [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A correção foi distribuída entre três módulos:

**`background_jobs.py`**

-   O processo responsável por salvar a resposta passou a receber o
    `execution_id`.
-   O identificador passou a ser incluído no registro da mensagem do
    assistente.
-   A execução continua responsável por persistir as métricas técnicas e
    finalizar o registro geral.

**`history.py`**

-   A consulta das mensagens passou a incluir `execution_id`.
-   Foram adicionadas consultas a `rag_stage_metrics` e
    `rag_executions`.
-   As métricas foram organizadas por identificador de execução.
-   Os dados de `details` foram preparados para os campos utilizados na
    apresentação das informações de recuperação e reranking.
-   A recuperação passou a devolver as métricas das etapas, o tempo
    total e os identificadores da mensagem e da execução.
-   O parâmetro `execution_id` foi incluído como opcional na gravação de
    mensagens.

**`app.py`**

-   A sincronização ao retornar do painel estatístico foi ajustada.
-   As métricas recuperadas do banco deixaram de ser substituídas
    automaticamente por valores incompletos da memória.
-   Os dados mantidos em sessão passaram a funcionar como alternativa
    quando o histórico não fornece informações de execução.

### 17.5. Verificação sintática [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após as alterações, os três módulos foram submetidos à compilação
sintática utilizando `py_compile`.

  Arquivo                Resultado
  ---------------------- -------------------------
  `history.py`           Sem erros de compilação
  `background_jobs.py`   Sem erros de compilação
  `app.py`               Sem erros de compilação

A compilação confirmou que os arquivos não apresentavam erros
sintáticos. Ela não comprova, isoladamente, a execução de todas as
consultas ou a integração completa com o banco.

### 17.6. Validação funcional pela interface [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após a substituição dos arquivos corrigidos, foram realizados testes
manuais para verificar o comportamento da aplicação. Os cenários
observados incluíram envio de novas perguntas, geração e persistência
das respostas, apresentação das métricas individuais, navegação para o
painel estatístico durante o processamento, retorno ao chat e
recuperação das informações no histórico.

O comportamento observado passou a corresponder ao esperado nos cenários
exercitados. A validação foi funcional e manual; não representa uma
bateria automatizada de integração ou um teste completo de concorrência.

### 17.7. Mensagens anteriores à implementação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Algumas respostas antigas permaneceram sem métricas. Esse comportamento
é esperado para mensagens gravadas antes da inclusão de `execution_id`
na tabela `messages` e da integração dessa associação ao processo de
persistência.

As métricas de uma execução antiga podem existir nas tabelas técnicas,
mas a ausência de associação direta com a mensagem impede uma
recuperação inequívoca. Não foi realizado preenchimento artificial dos
identificadores antigos. Qualquer associação retroativa deverá
considerar os vínculos existentes em `rag_execution_owners`, a conversa
correspondente e os horários de execução, evitando relacionamentos
incorretos.

### 17.8. Decisões técnicas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram mantidas as seguintes decisões:

1.  A telemetria técnica continua separada do conteúdo das conversas.
2.  O `execution_id` estabelece o relacionamento entre a resposta e sua
    execução.
3.  A recuperação do histórico deve reconstruir as métricas a partir do
    PostgreSQL, e não depender exclusivamente do estado da sessão.
4.  A navegação da interface não deve sobrescrever informações
    recuperadas do banco.
5.  Mensagens antigas sem associação permanecem sem métricas, salvo se
    futuramente houver um procedimento seguro de migração.
6.  A telemetria não deve impedir a geração da resposta caso ocorra uma
    falha isolada de persistência.

### 17.9. Regras de acesso e validações complementares [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A aplicação mantém o histórico de conversas individualizado por usuário,
independentemente do papel atribuído à conta. Os perfis `admin`,
`support` e `collaborator` consultam somente as próprias conversas e
mensagens.

O acesso às funcionalidades administrativas e às métricas técnicas segue
uma separação específica:

-   `admin`: possui acesso ao Painel Estatístico e às métricas técnicas.
    No piloto, ainda não possui funcionalidades administrativas
    exclusivas nem gerencia usuários.
-   `support`: possui as mesmas permissões funcionais de `admin` no
    piloto, incluindo acesso ao Painel Estatístico e às métricas
    técnicas.
-   `collaborator`: utiliza a interface de conversação e consulta
    somente o próprio histórico, sem acesso ao painel estatístico ou às
    métricas técnicas.

A implementação aplica verificações de autorização no backend antes das
operações de histórico. Como o cliente administrativo do Supabase
utiliza `service_role`, que não aplica as políticas RLS da mesma maneira
que um cliente autenticado comum, o código também verifica
explicitamente a identidade, o papel e a propriedade das conversas. O
acesso às métricas é controlado separadamente, de acordo com o papel do
usuário.

#### Associação entre mensagens e métricas de execução

Cada execução do pipeline RAG recebe um identificador único
(`execution_id`), utilizado para correlacionar os registros armazenados
em diferentes tabelas:

-   `messages.execution_id`: identifica a execução responsável pela
    resposta do assistente.
-   `rag_executions.execution_id`: identifica o registro geral da
    execução, incluindo duração, status e horário de processamento.
-   `rag_stage_metrics.execution_id`: associa as métricas individuais de
    cada etapa do pipeline à execução correspondente.
-   `rag_execution_owners.execution_id`: relaciona a execução ao usuário
    e à conversa em que foi iniciada.

O módulo `background_jobs.py` realiza a gravação desses vínculos durante
o processamento. O módulo `history.py` utiliza o identificador
armazenado na mensagem para recuperar as métricas das etapas e a duração
total da execução, permitindo apresentar essas informações junto à
resposta correspondente no histórico.

#### Validações complementares

-   [ ] Executar testes ponta a ponta para comprovar a correspondência
    entre `messages.execution_id`, `rag_executions.execution_id`,
    `rag_stage_metrics.execution_id` e
    `rag_execution_owners.execution_id`.
-   [ ] Testar falhas na gravação das métricas técnicas e verificar se a
    aplicação preserva a resposta quando a telemetria não pode ser
    persistida.
-   [ ] Testar falhas na persistência da resposta e confirmar o
    comportamento apresentado ao usuário.
-   [ ] Validar o processamento de trabalhos enfileirados em conversas
    diferentes, incluindo a navegação entre conversas durante uma
    execução.
-   [ ] Confirmar o isolamento do histórico utilizando contas
    independentes dos três papéis.
-   [ ] Confirmar que `admin` e `support` conseguem consultar as
    métricas técnicas e que `collaborator` permanece sem acesso a essas
    informações.
-   [ ] Validar o comportamento das verificações de propriedade da
    conversa em tentativas de acesso indevido.

**Observação sobre a recuperação de métricas antigas:** mensagens
anteriores à implementação da associação por `execution_id` podem não
possuir vínculo com os registros de execução e métricas. A recuperação
retroativa somente deve ser considerada quando houver uma associação
inequívoca e segura entre os registros, sem inferir vínculos com base
apenas em datas ou proximidade dos horários.

## 18. Consolidação da implantação e operação da V1 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 18.1. Reorganização do Painel Estatístico e apresentação de horários [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi reorganizada a apresentação dos indicadores agregados do RAG para
concentrar a distribuição dos estados em uma tabela e substituir o
gráfico de barras por uma série temporal diária.

Na coluna esquerda, a tabela **Execuções e resultados** consolida total
de execuções consultadas, concluídas (`success`), com erro (`error`),
sem documentos (`no_documents`) e em andamento (`running`). Na coluna
direita, a tabela **Desempenho por etapa** apresenta quantidade de
registros, tempo médio, entradas e saídas de cada etapa do pipeline.

O gráfico de barras foi substituído pelo gráfico de linha **Quantidade
de execuções por dia**, considerando os últimos 30 dias. A série agrega
as execuções pela data local de Brasília e inclui os dias sem registros
com valor zero. A consulta permanece limitada às últimas 500 execuções
na janela de 30 dias; portanto, os indicadores representam os registros
retornados por essa consulta.

Os timestamps continuam armazenados em UTC. A conversão para UTC-3
ocorre exclusivamente na camada de apresentação do `app.py`, sem alterar
os valores persistidos. Timestamps com fuso explícito são convertidos a
partir do offset informado; timestamps sem informação de fuso são
interpretados como UTC, conforme o padrão de gravação. O histórico
apresenta **Início (UTC-3)** no formato `dd/mm/aaaa hh:mm:ss`.

A telemetria agregada permanece separada do conteúdo das conversas. O
painel não apresenta perguntas, respostas, e-mails ou identificadores de
usuários.

#### 18.1.1. Validação e consistência do painel [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O painel administrativo de métricas apresenta indicadores consolidados
das execuções do pipeline RAG e informações sobre o desempenho das
etapas de processamento. Os dados são recuperados das tabelas
`rag_executions` e `rag_stage_metrics`, respeitando as permissões dos
perfis autorizados.

A apresentação dos dados considera a conversão dos timestamps
armazenados em UTC para o fuso horário `America/Sao_Paulo`. Essa
conversão é aplicada na consulta e na apresentação dos resultados,
preservando os valores originais armazenados no PostgreSQL.

O painel contempla uma janela de análise de 30 dias, incluindo os dias
sem execução nas visualizações temporais, permitindo acompanhar a
evolução do volume de processamento sem omitir períodos sem atividade.

#### Verificações de consistência e funcionamento

-   [ ] Comparar os cinco indicadores da tabela **Execuções e
    resultados** com consultas equivalentes diretamente em
    `rag_executions`.
-   [ ] Conferir a consistência dos totais apresentados e dos filtros
    aplicados.
-   [ ] Validar a janela de 30 dias, incluindo corretamente os dias sem
    execução.
-   [ ] Testar o agrupamento de execuções próximas à meia-noite UTC,
    verificando a correspondência com a data local.
-   [ ] Comparar os horários apresentados no painel com os timestamps
    UTC originais.
-   [ ] Confirmar que os valores persistidos no PostgreSQL permanecem em
    UTC, sem alteração durante a conversão de fuso.
-   [ ] Validar o comportamento do painel quando não existem registros
    de execução ou de etapas.
-   [ ] Verificar se os dados apresentados permanecem restritos às
    informações técnicas, sem exposição de conteúdo de conversas ou
    dados pessoais.
-   [ ] Repetir as verificações nos ambientes local e Streamlit
    Community Cloud.

**Critério de validação:** os indicadores, totais e agrupamentos
temporais devem corresponder aos registros armazenados no PostgreSQL,
considerando os filtros e as regras de conversão de horário definidos
para o painel. A apresentação das métricas deve preservar a integridade
dos dados e respeitar as permissões de acesso estabelecidas para os
perfis `admin` e `support`.

### 18.2. Estabilização operacional após reinicialização do Streamlit Cloud [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Durante a operação da V1 no Streamlit Community Cloud, ocorreu uma
ocorrência pontual em que os logs esperados de execução do RAG deixaram
de aparecer. Após a reinicialização da aplicação pelo Streamlit Cloud,
os registros voltaram a ser apresentados e o processamento foi retomado.

O log posterior ao reboot registrou duas execuções completas e
bem-sucedidas:

-   **Execução 1:** aproximadamente 54,65 segundos. O fluxo registrou
    conclusão do grafo, processamento do resultado, persistência das
    métricas, atualização da execução, persistência da resposta no
    Supabase e finalização do worker com status `success`. O histórico
    foi carregado com 31 mensagens.
-   **Execução 2:** aproximadamente 5,41 segundos. O fluxo registrou
    conclusão do grafo, processamento de cinco documentos, persistência
    das métricas, validação da propriedade da conversa, gravação da
    mensagem do assistente, atualização da conversa e finalização do
    worker com status `success`. O histórico foi carregado com 33
    mensagens.

Os registros dessas duas execuções não apresentaram falha explícita nas
etapas de geração pelo Gemini, persistência das métricas ou gravação da
resposta no Supabase. A diferença de duração pode estar relacionada à
inicialização ou ao aquecimento dos componentes, mas os logs não
comprovam essa hipótese.

A causa raiz da ocorrência anterior não foi determinada. O reboot foi
registrado como procedimento que restabeleceu o funcionamento observado,
sem atribuir a falha ao código, ao Supabase, ao Gemini ou à
infraestrutura do provedor. As duas execuções confirmam o funcionamento
do fluxo completo nos casos observados, mas não comprovam estabilidade
permanente.

### 18.3. Instrumentação diagnóstica preparada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi preparada uma versão diagnóstica de `src/background_jobs.py`,
baseada no código vigente obtido diretamente do GitHub no momento da
preparação. A versão acrescenta eventos de rastreamento com timestamp
UTC explícito e `flush=True` em pontos críticos do worker: início,
gravação de execução, associação de propriedade, importação do grafo,
chamada a `rag_graph.invoke()`, persistência de métricas, atualização do
estado da execução, validação da conversa e persistência da resposta.

A instrumentação foi compilada sintaticamente e entregue como arquivo
separado para eventual uso diagnóstico. Não foi realizado commit ou
push, e a preparação do arquivo não significa que ele tenha sido
implantado no Streamlit Cloud. A finalidade é identificar a última etapa
alcançada caso a instabilidade volte a ocorrer.

A versão diagnóstica não adiciona timeout nem altera deliberadamente a
configuração do Retriever, do Reranker ou do Gemini. Antes de qualquer
uso futuro, o arquivo deverá ser comparado com a versão atual do GitHub
para prevenir a substituição de alterações posteriores.

### 18.4. Encerramento da implantação da V1 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implantação inicial da V1 no Streamlit Community Cloud foi concluída,
permitindo a transição para a fase de evolução. A aplicação publicada
integra interface, autenticação, processamento RAG, persistência de
conversas e respostas e gravação das métricas técnicas. As execuções
posteriores ao reboot demonstraram o funcionamento do fluxo completo nos
casos observados.

O encerramento da implantação não representa certificação definitiva de
estabilidade, nem conclusão de todos os testes de autorização e
segurança. O acompanhamento operacional deve continuar, assim como a
validação dos papéis, das permissões e do isolamento dos dados.

### 18.5. Roadmap de evolução [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

No piloto atual, `admin` e `support` possuem as mesmas permissões
funcionais: ambos utilizam o assistente, consultam somente o próprio
histórico e visualizam o Painel Estatístico e as métricas técnicas.
`collaborator` utiliza o assistente e consulta somente o próprio
histórico, sem acesso às métricas. O papel `admin` existe, mas ainda não
possui painel administrativo nem funcionalidades exclusivas de
gerenciamento de usuários.

A próxima fase está organizada na seguinte sequência:

1.  Validar autorização e isolamento entre contas para `admin`,
    `support` e `collaborator`.
2.  Implementar futuramente um painel administrativo exclusivo de
    `admin`, com gerenciamento de usuários e acessos; essa
    funcionalidade ainda não existe no piloto.
3.  Expandir a base de conhecimento para documentos de diferentes
    departamentos e assuntos corporativos.
4.  Definir controle granular por usuário, perfil, departamento,
    categoria documental e confidencialidade, aplicando os filtros antes
    da recuperação e da geração.
5.  Revisar RLS, verificações explícitas nas operações com
    `service_role`, autenticação, autorização e auditoria.
6.  Acompanhar estabilidade, latência e desempenho nos ambientes local e
    Cloud.
7.  Comparar ChromaDB e PostgreSQL com pgvector antes de decidir por
    eventual migração.

A expansão da base deverá ser acompanhada por testes que comprovem que
documentos restritos não são recuperados nem enviados ao modelo para
usuários sem autorização. Dados pessoais, salariais e demais conteúdos
sensíveis deverão possuir regras específicas. A migração para pgvector
permanece uma hipótese técnica, condicionada a evidências de benefício e
a um plano de migração e retorno controlados.

### 18.6. Critério de registro dos resultados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os registros distinguem resultados comprovados por logs ou testes,
hipóteses técnicas e atividades planejadas. Uma execução bem-sucedida
comprova o comportamento observado naquela execução, não a ausência de
falhas futuras. Uma alteração documentada como implementada não deve ser
tratada como integralmente validada enquanto os cenários correspondentes
não forem executados.

## 19. Integração MultiQuery no fluxo completo e observabilidade [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 19.1. Metodologia dos testes integrados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram executados testes integrados do pipeline com MultiQuery no
LangGraph. Cada execução gera até três reformulações pelo Gemini e
realiza quatro buscas independentes no ChromaDB: uma para a pergunta
original e uma para cada reformulação. O `top_k=10` é aplicado
individualmente em cada busca, não sobre a união final. Portanto, cada
busca pode retornar até dez ocorrências e as quatro buscas podem
produzir até 40 ocorrências brutas (4 × 10). Os resultados são
consolidados por identidade do documento (origem e texto normalizado),
removendo duplicatas e mantendo a menor distância cosseno encontrada
para cada documento.

### 19.2. Quantidade de documentos e roteamento [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A união das quatro buscas produziu entre 12 e 14 documentos únicos nos
testes iniciais. Esse total pode ultrapassar dez porque o limite Top 10
é aplicado individualmente a cada consulta, antes da consolidação. O
total de documentos únicos não pode exceder a quantidade de documentos
distintos existente no corpus (15 arquivos na base utilizada nesta
rodada), mesmo que as quatro buscas produzam até 40 ocorrências brutas.
O Reranker recebe todos os documentos únicos consolidados e retorna até
cinco, sempre comparando-os com a pergunta original. Em resumo: Top 10
por consulta → até 40 ocorrências brutas → deduplicação → conjunto de
documentos únicos → Reranker Top 5.

Seis das oito execuções seguiram para a geração. Em duas, o fluxo foi
direcionado para `no_documents`: os melhores scores observados foram
0,0290 e 0,0839, ambos abaixo do threshold `0.10`. O comportamento
confirma que a existência de candidatos no Retriever não garante a
chamada ao Generator; o roteamento continua condicionado ao score do
Reranker. O threshold não foi alterado com base somente nessa amostra.

### 19.3. Latências observadas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  Etapa                                    Intervalo observado
  -------------------------------------- ---------------------
  Geração das reformulações MultiQuery            0,91--8,87 s
  Quatro buscas no ChromaDB                       0,33--1,70 s
  Reranker                                        0,60--2,36 s
  Geração Gemini                                  1,25--9,00 s

A primeira execução incluiu o carregamento inicial dos modelos, por isso
não deve ser comparada diretamente às execuções seguintes como medida de
latência recorrente. Os intervalos são observações desta amostra e não
representam SLA ou garantia de desempenho.

### 19.3.1. Interpretação do Top 10 por consulta [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O valor `top_k=10` não representa um limite global do Retriever quando o
MultiQuery está ativo. Ele limita cada uma das quatro buscas
separadamente. O máximo teórico é de 40 ocorrências brutas, mas muitas
podem apontar para o mesmo arquivo. Após a deduplicação, a quantidade
representa documentos únicos e fica limitada ao tamanho do corpus. Na
base de 15 arquivos utilizada nos testes, o conjunto consolidado pode
variar de acordo com a sobreposição entre as consultas e alcançar, no
máximo, 15 documentos únicos. O Reranker recebe esse conjunto
consolidado e aplica seu próprio limite, `top_n=5`.

### 19.4. Instrumentação da consulta de origem [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os dados de diagnóstico foram ampliados para preservar, em cada
documento, a consulta que o recuperou, seu índice na lista de consultas
e a distância do Retriever. A informação acompanha o documento até o
Reranker. O painel individual passa a exibir a consulta de origem nas
tabelas de recuperação e reranking; na segunda tabela, também apresenta
a distância vetorial herdada e o score do CrossEncoder. Os logs do
Reranker exibem os mesmos elementos para facilitar a conferência fora da
interface.

### 19.5. Correção e validação da persistência da métrica MultiQuery [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Na primeira rodada de integração, o banco rejeitou a gravação da métrica
`multi_query` por violação da constraint
`rag_stage_metrics_stage_name_check`. A falha não impediu a expansão nem
as buscas, mas deixou a etapa sem registro na tabela.

A constraint foi corrigida no Supabase para aceitar o nome da etapa.
Depois do ajuste, foram realizadas quatro execuções locais consecutivas.
Uma consulta direta à tabela `public.rag_stage_metrics` confirmou a
persistência das quatro etapas do pipeline: `multi_query`, `retriever`,
`reranker` e `gemini`. Também foram conferidas as durações registradas.
A persistência ocorreu inclusive em uma execução na qual a chamada ao
Gemini falhou, mostrando que o registro das etapas anteriores não
depende do sucesso da geração.

**Resultado:** a falha específica de constraint foi corrigida e a
persistência das quatro etapas foi confirmada nas quatro execuções
locais observadas. Esse resultado não equivale a uma validação exaustiva
de todos os cenários de falha nem comprova, isoladamente, o mesmo
comportamento em todos os runtimes.

### 19.6. Limitações e interpretação dos resultados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A base de avaliação contém 15 arquivos TXT curtos. Parte das perguntas
exige informações que não estão detalhadas nesse corpus; nesses casos, a
ausência de resposta completa decorre da cobertura documental disponível
e não pode ser atribuída automaticamente ao Retriever, ao Reranker ou ao
Generator.

Os logs das oito execuções iniciais não continham, de forma estruturada,
a pergunta exata, a resposta final e um gabarito de documentos esperados
para cada caso. Portanto, aquela rodada permite avaliar quantidade de
candidatos, roteamento e latência, mas não sustenta uma conclusão
definitiva sobre ganho de qualidade das respostas.

A validação posterior da persistência de métricas foi uma verificação
distinta: quatro execuções locais consecutivas confirmaram os registros
de `multi_query`, `retriever`, `reranker` e `gemini`. Ela comprova a
correção da constraint e a gravação observada, mas não mede qualidade
semântica do MultiQuery. Para isso, ainda é necessário construir um
conjunto de avaliação que associe cada pergunta aos documentos
relevantes e aos critérios esperados para a resposta.

### 19.7. Decisão técnica [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O MultiQuery permanece integrado ao pipeline. A união das consultas
amplia a quantidade de candidatos disponíveis ao Reranker, sem alterar a
pergunta original utilizada na ordenação e na geração. O `top_k=10` é
aplicado individualmente a cada consulta; depois da consolidação, o
Reranker seleciona até cinco documentos.

A persistência da etapa `multi_query` está corrigida e foi confirmada em
quatro execuções locais consecutivas, juntamente com as etapas
`retriever`, `reranker` e `gemini`. O threshold `0.10` foi mantido.

A próxima avaliação de qualidade deverá relacionar cada pergunta a
documentos de referência e verificar cobertura e fidelidade da resposta,
considerando explicitamente as lacunas do corpus. A persistência
confirmada não deve ser usada como evidência de ganho de qualidade do
mecanismo de expansão.

## 20. Teste de contingência do MultiQuery durante indisponibilidade do Gemini [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 20.1. Objetivo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Verificar o comportamento do pipeline quando o serviço Gemini não
consegue gerar as consultas alternativas utilizadas pelo MultiQuery. O
cenário foi observado em execuções reais nas quais a API retornou
`503 UNAVAILABLE`, informando alta demanda temporária.

### 20.2. Comportamento observado [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O log registra o aviso de falha na expansão e informa que a busca poderá
continuar com a pergunta original. Nessa condição, o fluxo executa uma
única consulta, sem reformulações (`consultas=1`, `alternativas=0`),
recupera até dez documentos no ChromaDB e encaminha os candidatos ao
Reranker. A recuperação, portanto, não é interrompida pela falha
específica da etapa MultiQuery.

Em algumas execuções do mesmo período, a chamada posterior ao Gemini,
responsável pela geração da resposta, também falhou com
`StageExecutionError` na etapa `gemini`. Isso demonstra que o fallback
protege a etapa de recuperação, mas não elimina a dependência do serviço
externo para produzir a resposta final. Em outra execução relatada
durante a validação, a pergunta foi respondida sem a expansão
MultiQuery; esse resultado confirma que o caminho convencional pode
concluir quando o serviço volta a responder a tempo da geração.

### 20.3. Interpretação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O comportamento representa uma estratégia de degradação controlada: na
ausência das reformulações, o pipeline preserva a busca semântica pela
pergunta original. A continuidade da recuperação não deve ser
interpretada como equivalência de qualidade. Uma única consulta pode
recuperar menos documentos ou deixar de localizar conteúdos que seriam
encontrados por reformulações.

A geração continua sujeita à disponibilidade do Gemini. Se o serviço
permanecer indisponível, o fluxo pode terminar com erro na etapa de
geração, mesmo que Retriever e Reranker tenham sido executados
corretamente.

### 20.4. Resultado e decisão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O fallback foi considerado funcional para a etapa de recuperação e não
motivou alteração de código. A contingência deve ser mantida. A
avaliação futura deverá distinguir falha na expansão MultiQuery, falha
na geração final e indisponibilidade geral do provedor, registrando
separadamente o resultado de cada etapa.

## 21. Validação da identificação do runtime no Streamlit Community Cloud [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 21.1. Objetivo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Conferir se a configuração de ambiente utilizada pela aplicação
hospedada é interpretada corretamente por `src/runtime_config.py`,
distinguindo o modo Cloud dos modos locais e verificando que a seleção
do runtime não desativa indevidamente a autenticação ou a integração
Supabase.

### 21.2. Regra implementada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A variável `APP_RUNTIME`, quando definida, tem prioridade sobre a
detecção automática. Os valores aceitos são `cloud`, `local_supabase` e
`local_demo`. Na ausência da variável, o módulo identifica
`local_supabase` quando encontra as três configurações Supabase
necessárias; sem essas configurações, identifica `local_demo`. Uma
configuração Supabase parcial provoca erro explícito de configuração.

No Streamlit Community Cloud, os Secrets devem conter
`APP_RUNTIME = "cloud"` e as credenciais utilizadas pela aplicação. Essa
seleção explícita faz com que `RUNTIME_MODE` seja `cloud`, em vez de
depender da identificação automática pelo conjunto de credenciais.

### 21.3. Resultado observado no ambiente hospedado [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após a configuração de `APP_RUNTIME = "cloud"` nos Secrets e a
reinicialização da aplicação, o log apresentou:

``` text
[RUNTIME] Ambiente identificado: cloud
```

O registro confirmou que o valor configurado foi lido e que a aplicação
selecionou o modo `cloud`. O log exibe somente o identificador do
ambiente, sem imprimir valores de Secrets ou credenciais.

### 21.4. Interpretação e impacto funcional [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A seleção `cloud` não desativa autenticação nem Supabase. No código,
essas integrações são desativadas somente quando `IS_LOCAL_DEMO` é
verdadeiro. Consequentemente, `AUTH_ENABLED` e `SUPABASE_ENABLED`
permanecem verdadeiros nos modos `cloud` e `local_supabase`.

A mensagem de runtime é um registro de inicialização do módulo. Ela não
corresponde a uma etapa do pipeline RAG e seu tempo não deve ser somado
automaticamente à duração de uma execução de pergunta. Para analisar
desempenho, devem permanecer separados os registros de identificação do
ambiente, bootstrap da aplicação, autenticação, recuperação do histórico
e execução RAG.

### 21.5. Matriz de configuração a manter [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  -------------------------------------------------------------------------
  Cenário           `APP_RUNTIME`     Configurações     Resultado esperado
                                      Supabase          
  ----------------- ----------------- ----------------- -------------------
  Demonstração      `local_demo`      Podem estar       `local_demo`, sem
  local                               ausentes; a       Auth/Supabase
                                      seleção explícita 
                                      prevalece         

  Desenvolvimento   Ausente           As três           `local_supabase`,
  local integrado                     configurações     com Auth/Supabase
                                      presentes         

  Streamlit         `cloud`           As três           `cloud`, com
  Community Cloud                     configurações nos Auth/Supabase
                                      Secrets           
  -------------------------------------------------------------------------

A validação registrada comprova a identificação `cloud` no log
observado. Ela não substitui testes independentes de autenticação,
autorização, RLS, persistência ou isolamento de dados, que devem ser
avaliados pelos respectivos cenários funcionais.

## 22. Validação final do Reranker com a consulta de origem do MultiQuery [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 22.1. Objetivo

Validar a alteração final do Reranker, que passou a utilizar, em cada
par do Cross-Encoder, a consulta que efetivamente recuperou o documento
(`matched_query`), em vez de comparar todos os documentos exclusivamente
com a pergunta original.

A alteração foi motivada por um caso observado durante os testes de
política de transporte terrestre: uma pergunta sobre utilizar o próprio
carro podia localizar o documento por meio de uma reformulação do
MultiQuery, mas o Reranker atribuía score muito baixo quando comparava o
documento somente com a formulação original. Perguntas com termos como
"veículo corporativo" apresentavam melhor correspondência. O cenário
indicou uma desconexão entre a consulta que recuperava o documento e a
consulta usada para avaliá-lo.

### 22.2. Diferença entre a implementação anterior e a final

**Implementação anterior:**

-   O MultiQuery gerava a pergunta original e até três reformulações.
-   O Retriever realizava uma busca independente para cada consulta.
-   Os resultados eram consolidados e deduplicados.
-   Todos os documentos únicos eram comparados com a mesma pergunta
    original pelo Reranker.

**Implementação final:**

-   O MultiQuery e as quatro buscas potenciais permanecem iguais.
-   Cada documento preserva a consulta que efetivamente o recuperou.
-   O Reranker monta o par pergunta-documento utilizando `matched_query`
    e o texto do documento correspondente.
-   A quantidade de pares permanece igual à quantidade de documentos
    únicos consolidados.

Assim, para um conjunto com 14 documentos únicos, o Cross-Encoder
continua avaliando 14 pares. A mudança está na formulação da pergunta de
cada par, não na quantidade de comparações.

### 22.3. Cenários e resultados observados

A validação local foi executada com quatro perguntas sobre a política
corporativa:

  ------------------------------------------------------------------------
  Cenário                     Documentos únicos após Resultado observado
                                        consolidação 
  --------------------- ---------------------------- ---------------------
  Uso de veículo                                  12 Documento pertinente
  corporativo                                        priorizado; geração
                                                     concluída com fonte

  Uso de acompanhante                             13 O Generator não
  em viagem                                          utilizou fontes na
                                                     resposta; o caso foi
                                                     interpretado
                                                     separadamente da
                                                     qualidade do
                                                     pareamento

  Compra de passagem em                           13 Documento específico
  classe executiva                                   priorizado; geração
                                                     concluída com fonte

  Viagem emergencial                              14 Documento pertinente
  sem antecedência                                   priorizado; geração
                                                     concluída com fonte
  ------------------------------------------------------------------------

Os logs exibiram a consulta de origem associada aos documentos e os
respectivos scores do Cross-Encoder, confirmando que o novo pareamento
estava ativo. Nos casos que seguiram para geração, o Gemini recebeu a
pergunta original do usuário e os documentos selecionados pelo Reranker.
A pergunta original continua sendo a referência para a resposta final; a
alteração se restringe à avaliação de relevância dos documentos.

No cenário do próprio veículo, a reformulação do MultiQuery permitiu que
o documento recuperado fosse avaliado com a formulação que o localizou.
O comportamento esperado passou a ocorrer: o contexto pertinente foi
selecionado, ao contrário do comportamento anterior observado quando
todos os candidatos eram avaliados somente pela pergunta original.

O caso de acompanhante apresentou zero fontes efetivamente utilizadas
pelo Generator. Esse resultado foi registrado sem classificá-lo
automaticamente como falha do Reranker: a seleção de candidatos, a
suficiência do contexto e a utilização das fontes na geração são
aspectos relacionados, mas distintos.

### 22.4. Desempenho e validação no Cloud

A alteração foi testada primeiro localmente e, em seguida, no Streamlit
Community Cloud. Em ambos os ambientes, os tempos permaneceram próximos
aos observados antes da mudança, sem aumento relevante perceptível.

Essa estabilidade é coerente com a implementação: o Cross-Encoder
continua recebendo um par para cada documento consolidado. A quantidade
de documentos avaliados não foi multiplicada pelo número de consultas do
MultiQuery. Apenas o texto da consulta associado a cada documento foi
alterado.

Os tempos observados variaram conforme o aquecimento dos modelos e as
condições de execução. A primeira execução local apresentou custo maior
de inicialização; as execuções seguintes foram mais rápidas. Por esse
motivo, a comparação deve considerar principalmente as execuções
aquecidas e não interpretar uma única medição como SLA.

### 22.5. Conclusão e decisão

A alteração foi considerada validada para a V1 nos ambientes local e
Cloud. O novo pareamento resolveu o cenário que motivou a mudança e
preservou a quantidade de pares avaliados pelo Cross-Encoder. O
desempenho permaneceu próximo ao comportamento anterior.

A configuração final mantém:

-   MultiQuery com pergunta original e até três reformulações;
-   até quatro buscas independentes no ChromaDB, com `top_k=10` por
    consulta;
-   consolidação e deduplicação dos documentos;
-   avaliação de um par por documento único, usando a consulta de origem
    (`matched_query`);
-   seleção de até cinco documentos pelo Reranker;
-   threshold `RERANKER_THRESHOLD=0.10`;
-   envio da pergunta original e dos documentos selecionados ao
    Generator.

**Resultado:** alteração aprovada e incorporada à V1. Não foi
identificada necessidade de ampliar a quantidade de pares, alterar o Top
5 ou modificar o threshold como parte desta correção.
