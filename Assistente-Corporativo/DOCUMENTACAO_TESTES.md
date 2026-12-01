# Documentação de testes — Assistente Corporativo RAG

> Documento complementar ao [README principal](README.md). Aqui ficam registrados os experimentos, as métricas, os diagnósticos, os problemas técnicos e as decisões tomadas durante a avaliação do RAG.

## 1. Objetivo e escopo

A Etapa 7 avalia o comportamento do sistema de recuperação aumentada por geração (RAG), considerando separadamente:

- recuperação semântica pelo Retriever;
- reordenação dos candidatos pelo Reranker;
- cobertura de perguntas que dependem de vários documentos;
- comportamento do threshold utilizado no roteamento do LangGraph;
- estratégias experimentais para ampliar e melhorar a recuperação;
- comparação futura de modelos de embeddings;
- estabilidade das dependências necessárias aos experimentos.

A base documental utilizada nos testes é composta por 15 arquivos TXT sobre a política de viagens e despesas corporativas. Os resultados são válidos para os conjuntos de perguntas e documentos definidos em cada experimento; não representam garantia de desempenho para qualquer pergunta.

## 2. Ambiente e componentes avaliados

| Componente | Configuração utilizada |
|---|---|
| Embeddings inicial | `intfloat/multilingual-e5-small` — 384 dimensões |
| Banco vetorial | ChromaDB persistente |
| Métrica vetorial | Distância cosseno |
| Reranker | `BAAI/bge-reranker-v2-m3` |
| Arquitetura do Reranker | Cross-Encoder |
| Threshold experimental | `0.10` |
| Orquestração | LangGraph |
| LLM | Google Gemini, conforme configuração do projeto |

O E5 utiliza os prefixos `passage:` para documentos indexados e `query:` para perguntas. Os scores do Cross-Encoder observados nos experimentos são saídas do modelo com função de ativação Sigmoid. Não devem ser interpretados como probabilidades calibradas.

## 3. Organização dos scripts

Os testes foram organizados cronologicamente em `tests/`:

| Script | Finalidade |
|---|---|
| `test_01_retrieval.py` | Avaliação inicial da recuperação semântica |
| `test_02_reranker.py` | Avaliação do Reranker em perguntas diretas |
| `test_03_reranker_semantic.py` | Avaliação semântica com múltiplos documentos relevantes |
| `test_04_diagnostico_retriever.py` | Diagnóstico de formulações abrangentes e específicas |
| `test_05_multi_query_retrieval.py` | Avaliação de recuperação com múltiplas consultas |
| `test_06_multi_query_reranker.py` | Comparação do reranking com pergunta original e subconsultas |
| `test_07_reranker_query_variations.py` | Comparação de formulações alternativas para o Reranker |
| `test_08_reranker_comprovacao.py` | Experimento focado na recuperação e ordenação do documento de comprovação |
| `test_09_embedding_comparison.py` | Comparação planejada entre modelos de embeddings; ainda sem resultados finais |

## 4. Testes iniciais

### 4.1. Teste 01 — Retriever

Foi utilizado um conjunto de 15 perguntas, cada uma associada a um documento esperado. O Retriever consultou os dez documentos mais próximos (`top_k=10`).

| Indicador | Resultado |
|---|---:|
| Total de perguntas | 15 |
| Documentos esperados encontrados entre os 10 resultados | 15 |
| Documentos esperados não encontrados | 0 |
| Recall@10 | **100%** |

O resultado mostra que, nesse conjunto inicial, o Retriever incluiu o documento esperado entre os dez resultados para todas as perguntas. A posição variou; por exemplo, `015_responsabilidades_do_colaborador.txt` apareceu na quarta posição.

**Limitação:** o resultado de 100% vale apenas para as 15 perguntas utilizadas.

### 4.2. Teste 02 — Reranker

O mesmo conjunto de 15 perguntas foi utilizado. Para cada pergunta, o Retriever retornou até dez candidatos e o Reranker selecionou os três primeiros.

| Indicador | Resultado |
|---|---:|
| Total de perguntas | 15 |
| Documento esperado no Top 3 | 14 |
| Documento esperado fora do Top 3 | 1 |
| Hit Rate@3 | **93,33%** |
| MRR@3 | **0,9000** |

Distribuição observada: 13 documentos esperados em primeiro lugar, um em segundo e um fora do Top 3.

A falha ocorreu na pergunta “Quais são as obrigações do colaborador durante uma viagem?”. O documento `015_responsabilidades_do_colaborador.txt` havia aparecido em quarto lugar no Retriever, mas não permaneceu no Top 3 após o reranking. Os três primeiros foram:

| Documento | Score |
|---|---:|
| `010_prazo_para_prestacao_de_contas.txt` | 0,8613 |
| `001_objetivo_e_abrangencia.txt` | 0,7949 |
| `012_adiantamento_de_despesas.txt` | 0,7668 |

O caso demonstrou que o Retriever pode recuperar o documento correto, mas o Reranker pode deixá-lo fora do contexto final quando há limite de seleção.

### 4.3. Teste 03 — Avaliação semântica com múltiplos documentos

Foi criado um conjunto de cinco perguntas amplas. Para cada pergunta, foi definida uma lista de documentos essenciais e complementares.

#### Matriz de relevância

| Pergunta | Documentos essenciais | Documentos complementares |
|---|---|---|
| Como evitar problemas para receber meu reembolso? | 008, 009, 010, 011 | 015 |
| Quais regras devo observar antes de viajar? | 002, 003 | 001, 012 |
| Como funciona uma viagem de emergência? | 002, 003, 014 | Nenhum |
| Quais cuidados devo ter com as despesas da viagem? | 004, 005, 006, 007, 008, 009 | 015 |
| O que preciso fazer quando sobra dinheiro do adiantamento? | 012, 013 | Nenhum |
| **Total de associações** | **17** | **4** |

#### Resultados do Retriever — Top 10

| Categoria | Encontrados | Esperados | Recall global |
|---|---:|---:|---:|
| Essenciais | 14 | 17 | 82,35% |
| Essenciais + complementares | 18 | 21 | 85,71% |

O Recall macro foi de 90,00% para documentos essenciais e 91,43% para o conjunto total.

Na pergunta sobre cuidados com despesas da viagem, o Retriever encontrou somente três dos seis documentos essenciais entre os dez primeiros. `004_passagens_aereas.txt`, `005_hospedagem.txt` e `009_comprovacao_das_despesas.txt` ficaram fora do Top 10.

#### Resultados do Reranker — Top 3 e Top 5

**Recall global**

| Categoria | Top 3 | Top 5 |
|---|---:|---:|
| Essenciais | 47,06% (8/17) | 58,82% (10/17) |
| Essenciais + complementares | 38,10% (8/21) | 61,90% (13/21) |

**Recall macro**

| Categoria | Top 3 | Top 5 |
|---|---:|---:|
| Essenciais | 63,33% | 73,33% |
| Essenciais + complementares | 51,33% | 74,86% |

Neste conjunto, Top 5 aumentou o Recall macro em 10 pontos percentuais para documentos essenciais e 23,52 pontos percentuais para o conjunto total. Isso indica maior cobertura neste experimento, mas não prova que Top 5 sempre produzirá respostas melhores. A qualidade da resposta e a latência também precisam ser avaliadas.

## 5. Diagnóstico do Retriever e dos documentos

### 5.1. Teste 04 — Formulações abrangentes e específicas

O diagnóstico comparou perguntas abrangentes com consultas específicas para investigar a ausência de determinados documentos nos resultados. Os documentos `004_passagens_aereas.txt`, `005_hospedagem.txt` e `009_comprovacao_das_despesas.txt` puderam ser recuperados por consultas específicas.

Isso é evidência de que os documentos estavam disponíveis para recuperação na coleção e de que a formulação da consulta influencia os resultados. Não prova, isoladamente, uma causa interna única para a falha nas perguntas abrangentes.

### 5.2. Revisão de `embeddings.py` e `ingest.py`

A revisão dos arquivos indicou:

**`embeddings.py`**
- carrega `SentenceTransformer` usando o modelo definido em `EMBEDDING_MODEL`;
- mantém o modelo carregado no módulo;
- `generate_embeddings()` transforma uma lista de textos em vetores;
- utiliza `normalize_embeddings=True`;
- não acrescenta prefixos por conta própria.

**`ingest.py`**
- localiza e lê os arquivos TXT em `chunks`;
- utiliza o nome do arquivo como ID e grava `source` e `title` nos metadados;
- acrescenta `passage:` antes de gerar os embeddings;
- armazena textos, vetores e metadados no ChromaDB com distância cosseno;
- utiliza `upsert()` para inserir novos IDs ou atualizar IDs existentes.

O Retriever acrescenta `query:` à pergunta. Assim, os prefixos do E5 são aplicados em pontos diferentes. `upsert()` não remove automaticamente registros de arquivos excluídos da pasta; essa sincronização deverá ser tratada em uma evolução futura.

A revisão isolada desses arquivos não demonstrou que a preparação dos embeddings seja a causa da falha nas perguntas abrangentes.

## 6. Experimentos com Multi-Query e Reranker

### 6.1. Teste 05 — Multi-Query Retrieval

Foi avaliada a utilização de três consultas pré-definidas para decompor uma pergunta composta sobre despesas de viagem. A união dos resultados produziu 13 documentos únicos.

Na primeira execução, o cálculo de recall indicou zero documentos encontrados, mas foi identificado um problema no próprio script de avaliação: havia divergência entre os nomes/IDs esperados e os utilizados na associação do gabarito. Portanto, aquele resultado inicial de 0/6 não deve ser interpretado como desempenho real da estratégia.

### 6.2. Teste 06 — Multi-Query com Reranker

A comparação foi realizada sobre a pergunta composta relacionada a despesas de viagem, cujo gabarito continha seis documentos essenciais.

| Estratégia | Recall dos essenciais no Top 10 | Cobertura dos 6 essenciais |
|---|---:|---:|
| Busca única + Reranker | 3/6 | — |
| Multi-Query + Reranker usando a pergunta original | 4/6 | 6/6 no Top 13 |
| Multi-Query com agregação do maior score das subconsultas | 4/6 | 6/6 no Top 13 |

A agregação do maior score por documento melhorou a cobertura no Top 3 e Top 5 em relação à ordenação pela pergunta original, mas não alterou o resultado no Top 10:

| Método de ordenação | Top 3 | Top 5 | Top 10 | Top 13 |
|---|---:|---:|---:|---:|
| Pergunta original | 0/6 | 1/6 | 4/6 | 6/6 |
| Maior score entre subconsultas | 2/6 | 3/6 | 4/6 | 6/6 |

Uma distinção importante: na estratégia em que o Reranker recebe a pergunta original, ele ordena os candidatos com base nessa pergunta, mesmo que os candidatos tenham sido reunidos por subconsultas. No experimento com agregação, cada subconsulta foi avaliada e os maiores scores por documento foram utilizados na ordenação final.

### 6.3. Observação sobre subconsultas

As subconsultas ajudam a separar intenções distintas. Em um dos experimentos, os resultados mais relevantes por subconsulta foram:

- Subconsulta sobre passagens e hospedagem: `004_passagens_aereas.txt` ficou em primeiro (score 0,6771) e `005_hospedagem.txt` em terceiro (0,1135).
- Subconsulta sobre alimentação, transporte e despesas não reembolsáveis: `006_alimentacao.txt` ficou em primeiro (0,9704) e `008_despesas_nao_reembolsaveis.txt` em segundo (0,7418).
- Subconsulta sobre documentos, comprovantes e prestação de contas: `010_prazo_para_prestacao_de_contas.txt` ficou em primeiro (0,7438) e `009_comprovacao_das_despesas.txt` em quinto (0,0752).

A agregação simples pelo maior score apresentou melhora no Top 3 e Top 5 nesse conjunto, mas ainda não resolveu toda a cobertura.

## 7. Variações de formulação do Reranker

### 7.1. Teste 07 — Variações para comprovação de despesas

Foi investigado o comportamento do documento `009_comprovacao_das_despesas.txt` usando o mesmo conjunto de 13 candidatos e diferentes formulações.

| Formulação | Posição do documento 009 | Score | Recall@5 do gabarito de seis documentos |
|---|---:|---:|---:|
| “Quais documentos e comprovantes são necessários para prestar contas das despesas de uma viagem corporativa?” | 5º | 0,0752 | 1/6 (16,67%) |
| “Quais notas fiscais, recibos e comprovantes devem ser apresentados para solicitar reembolso?” | 1º | 0,9918 | 3/6 (50%) |
| “Como comprovar os gastos realizados durante uma viagem corporativa?” | 8º | 0,0157 | 1/6 |
| “Quais são os procedimentos e documentos exigidos para a prestação de contas de uma viagem?” | 8º | 0,0070 | 0/6 |

A formulação com os termos “notas fiscais”, “recibos”, “comprovantes” e “solicitar reembolso” melhorou significativamente a posição do documento nesse experimento.

### 7.2. Análise do conteúdo documental

A leitura dos documentos relacionados mostrou sobreposição de vocabulário e de assuntos:

- `009_comprovacao_das_despesas.txt`: exige nota fiscal ou recibo válido, identificação do estabelecimento, data e valor; comprovantes ilegíveis ou incompletos podem ser rejeitados.
- `008_despesas_nao_reembolsaveis.txt`: descreve despesas pessoais e outros gastos não reembolsáveis, incluindo despesas sem comprovação documental.
- `007_transporte_terrestre.txt`: trata de modalidades de transporte, autorização e valores por quilômetro.
- `010_prazo_para_prestacao_de_contas.txt`: estabelece o prazo de até cinco dias úteis após o retorno e a organização dos comprovantes e gastos por categoria.

A hipótese levantada é que o vocabulário da pergunta e a sobreposição entre documentos influenciam a pontuação e a ordenação. Os resultados não justificam, por si só, alterar os arquivos-fonte ou os modelos.

### 7.3. Teste 08 — Comprovação

Foi criado um experimento específico para aprofundar a análise da recuperação e do reranking relacionados à comprovação de despesas. Os detalhes executáveis e os resultados adicionais devem ser acrescentados a esta seção conforme a execução e validação do script `test_08_reranker_comprovacao.py` forem concluídas.

## 8. Comparação de modelos de embeddings — Teste 09

### 8.1. Objetivo

Comparar três modelos mantendo os mesmos 15 documentos e o mesmo conjunto inicial de 15 perguntas, utilizando coleções separadas para evitar mistura entre vetores de modelos diferentes.

| Modelo | Dimensão esperada | Prefixos |
|---|---:|---|
| `intfloat/multilingual-e5-small` | 384 | `passage:` e `query:` |
| `intfloat/multilingual-e5-base` | 768 | `passage:` e `query:` |
| `BAAI/bge-m3` | 1024 | Sem os prefixos E5 |

As métricas planejadas são Recall@5, Recall@10, MRR@10 e tempos de carregamento, indexação e consulta. O teste utiliza coleções em memória para manter o experimento isolado da coleção persistente utilizada pelo projeto.

### 8.2. Dependência do BGE-M3 e solução do problema de importação

Para utilizar o BGE-M3 no experimento, foi instalada a biblioteca `FlagEmbedding 1.4.2`. A instalação inicial apresentou o seguinte erro ao importar `BGEM3FlagModel`:

```text
ModuleNotFoundError: No module named 'transformers.modeling_attn_mask_utils'
```

A investigação foi conduzida sem alterar os módulos principais do projeto:

1. `pip show FlagEmbedding` confirmou a versão 1.4.2 e sua instalação dentro do ambiente virtual `.venv` do projeto.
2. A consulta à versão e ao caminho do Transformers confirmou que o Python estava carregando `transformers 5.24.0` da própria `.venv`.
3. A verificação dos módulos mostrou que `transformers.modeling_attn_mask_utils` não estava disponível, enquanto `transformers.masking_utils` estava presente.
4. A busca textual nos arquivos instalados do FlagEmbedding localizou referências a `modeling_attn_mask_utils` em módulos de reranking decoder-only, incluindo arquivos do MiniCPM e Gemma.
5. Mesmo uma tentativa de importação direta de `BGEM3FlagModel` passou primeiro pelo `FlagEmbedding/__init__.py`, que carregou módulos de reranking e reproduziu o erro.

A solução adotada foi atualizar pontualmente o Transformers, sem fazer downgrade para a versão 4 e sem criar outro ambiente virtual:

```powershell
pip install transformers==5.24.1
```

Após a atualização, os testes abaixo foram executados com sucesso:

```powershell
python -c "import transformers; print(transformers.__version__); import transformers.modeling_attn_mask_utils; print('Módulo restaurado OK')"
```

Saída observada: versão `5.24.1` e mensagem `Módulo restaurado OK`.

```powershell
python -c "from FlagEmbedding import BGEM3FlagModel; print('BGE-M3 importado com sucesso!')"
```

Saída observada: `BGE-M3 importado com sucesso!`.

Também foram validadas as dependências e a biblioteca utilizada pelos modelos E5 e pelo Reranker:

```powershell
pip check
```

Saída: `No broken requirements found.`

```powershell
python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; print('SentenceTransformers OK')"
```

Saída: `SentenceTransformers OK`.

**Conclusão técnica:** a atualização para Transformers 5.24.1 resolveu o erro de importação do FlagEmbedding no ambiente testado, e as verificações realizadas não apontaram conflitos de dependências. A comparação de desempenho dos três embeddings ainda precisa ser executada; a importação bem-sucedida não representa resultado de qualidade ou velocidade do BGE-M3.

### 8.3. Status do teste 09

**Status: em preparação.**

O ambiente está validado para iniciar a comparação. Ainda não foram registrados resultados de Recall, MRR ou latência para os três modelos. Os resultados deverão ser acrescentados após a execução do script `tests/test_09_embedding_comparison.py`.

## 9. Conclusões gerais até o momento

Os experimentos realizados até aqui permitem registrar as seguintes observações:

1. O Retriever teve resultado inicial de 100% de Recall@10 em 15 perguntas diretas, mas a avaliação semântica mult documento revelou falhas de cobertura em perguntas abrangentes.
2. O Reranker apresentou Hit Rate@3 de 93,33% no conjunto de perguntas diretas, mas pode deixar documentos essenciais fora do Top 3 em perguntas amplas.
3. Aumentar a seleção de Top 3 para Top 5 elevou a cobertura no conjunto semântico avaliado, embora a qualidade final das respostas e a latência ainda precisem ser medidas.
4. Formulações alternativas e subconsultas podem alterar significativamente a recuperação e a ordenação dos documentos.
5. O threshold `0.10` é experimental. Scores do Reranker não são probabilidades calibradas, e o limite deve ser avaliado com exemplos positivos, negativos e parcialmente respondidos.
6. Algumas perguntas não podem ser respondidas porque a documentação não contém o procedimento solicitado. Nesses casos, o sistema deve reconhecer a ausência de informação em vez de inventar uma orientação.
7. A comparação entre E5-small, E5-base e BGE-M3 ainda está pendente; o ambiente para executar o experimento foi validado.

## 10. Próximas atividades

- [ ] Executar `tests/test_09_embedding_comparison.py` e registrar métricas dos três modelos.
- [ ] Analisar a qualidade de recuperação e o custo computacional de cada embedding.
- [ ] Avaliar a combinação mais adequada entre Retriever, estratégia Multi-Query e Reranker.
- [ ] Calibrar o threshold com um conjunto de perguntas respondíveis, parcialmente respondíveis e fora do escopo.
- [ ] Avaliar correção, cobertura e fidelidade das respostas geradas pelo Gemini.
- [ ] Medir latência por componente: embedding, Retriever, Reranker, LangGraph e LLM.
- [ ] Atualizar este documento a cada novo experimento validado.

---

**Nota de manutenção:** os resultados devem ser registrados somente após a execução e conferência dos respectivos scripts. Experimentos exploratórios, hipóteses e resultados corrigidos devem permanecer identificados como tais para preservar a rastreabilidade da avaliação.
