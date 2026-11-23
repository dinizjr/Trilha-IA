# Assistente Corporativo — RAG

## 1. Sobre o projeto

Este projeto consiste no desenvolvimento de um assistente corporativo baseado em **RAG (Retrieval-Augmented Generation)**, com o objetivo de responder a dúvidas de colaboradores sobre a política de viagens e despesas corporativas de uma empresa fictícia.

A solução utiliza os documentos disponibilizados como fonte de conhecimento. A proposta é recuperar os trechos mais relevantes para cada pergunta e, posteriormente, utilizar essas informações para gerar respostas fundamentadas na documentação.

O desenvolvimento está sendo realizado em etapas, desde a preparação e indexação dos documentos até a recuperação semântica e o reranking dos resultados.

> **Importante:** o projeto está em desenvolvimento. Nesta versão, foram implementadas as etapas de entendimento do problema, indexação, recuperação semântica e reranking. A geração das respostas com LLM e a orquestração com LangGraph ainda serão desenvolvidas.

## 2. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto |
| Sentence Transformers | Geração de embeddings e reranking |
| multilingual-e5-small | Modelo de embeddings semânticos |
| ChromaDB | Banco de dados vetorial |
| BAAI/bge-reranker-v2-m3 | Modelo Cross-Encoder para reranking |
| Git e GitHub | Controle de versão e disponibilização do projeto |

## 3. Desenvolvimento

### Etapa 1 — Entendimento do problema e definição da solução

O primeiro passo foi compreender o objetivo do desafio e definir como a arquitetura RAG poderia ser aplicada ao cenário proposto.

O assistente deverá responder às perguntas dos colaboradores utilizando exclusivamente as informações presentes na política de viagens corporativas.

A arquitetura RAG foi escolhida porque permite consultar uma base documental externa ao modelo de linguagem. Dessa forma, as respostas poderão ser construídas a partir de informações recuperadas dos documentos, reduzindo o risco de respostas inventadas ou sem fundamentação.

O fluxo geral planejado é:

1. O usuário envia uma pergunta.
2. A pergunta é transformada em um embedding.
3. O banco vetorial recupera os documentos semanticamente relacionados.
4. Os documentos recuperados passam por uma etapa de reranking.
5. Os trechos relevantes são utilizados como contexto para o modelo de linguagem.
6. O modelo gera uma resposta fundamentada na documentação.

**Decisão importante:** os arquivos de chunks foram fornecidos pelo desafio. Portanto, não foi necessário implementar uma etapa de divisão dos documentos (*chunking*). Os arquivos disponibilizados são utilizados diretamente.

### Etapa 2 — Indexação dos documentos

Nesta etapa foi implementado o processo de ingestão dos documentos, responsável por preparar os textos e armazenar seus embeddings em um banco de dados vetorial.

#### 2.1. Modelo de embeddings

Foi escolhido o modelo:

`intfloat/multilingual-e5-small`

A escolha considera a necessidade de trabalhar com perguntas e documentos em português, utilizando representações vetoriais para identificar semelhanças semânticas entre os textos.

Os embeddings são gerados por meio da biblioteca `Sentence Transformers`.

No arquivo `src/embeddings.py`, foi criada a função `generate_embeddings()`, responsável por transformar os textos em vetores numéricos.

Também foi utilizada a opção `normalize_embeddings=True`, que normaliza os vetores gerados.

O modelo utiliza prefixos específicos para diferenciar os tipos de texto:

- `passage:` para os documentos que serão indexados.
- `query:` para as perguntas realizadas pelo usuário.

#### 2.2. Banco de dados vetorial

Foi escolhido o **ChromaDB**, utilizando armazenamento persistente em disco.

Essa escolha permite manter os documentos e seus embeddings armazenados localmente, sem depender de um serviço externo para consultar a base vetorial.

O banco é armazenado no diretório:

`database/chroma_db`

A coleção utilizada no projeto é:

`assistente_corporativo`

A coleção foi configurada para utilizar distância por cosseno (`cosine`) na comparação dos vetores.

#### 2.3. Processo de ingestão

Foi criado o arquivo `src/ingest.py`, responsável por executar a indexação dos documentos.

O processo realiza as seguintes operações:

1. Localiza os arquivos `.txt` disponíveis na pasta `chunks`.
2. Lê o conteúdo de cada arquivo.
3. Ignora arquivos vazios.
4. Extrai identificadores e metadados a partir dos nomes dos arquivos.
5. Adiciona o prefixo `passage:` aos textos utilizados na geração dos embeddings.
6. Gera os embeddings utilizando o modelo escolhido.
7. Conecta ao ChromaDB.
8. Cria ou recupera a coleção.
9. Armazena os documentos, vetores e metadados utilizando `upsert()`.

Os metadados armazenados incluem:

- `source`: nome do arquivo original.
- `title`: identificador e título extraídos do nome do arquivo.

O identificador do documento também é utilizado como ID no ChromaDB.

Dessa forma, cada vetor permanece associado ao seu texto original e aos respectivos metadados.

#### 2.4. Organização dos arquivos

A configuração dos diretórios e modelos foi centralizada no arquivo `src/config.py`.

Entre as configurações definidas estão:

- Diretório raiz do projeto.
- Diretório dos chunks.
- Diretório do banco vetorial.
- Nome da coleção do ChromaDB.
- Modelo de embeddings.

Os caminhos são definidos utilizando `pathlib`, com base na localização do próprio arquivo de configuração. Isso evita depender de caminhos absolutos específicos da máquina utilizada para executar o projeto.

### Etapa 3 — Recuperação semântica (Retriever)

Após a indexação, foi implementado o mecanismo responsável por localizar os documentos mais relevantes para cada pergunta.

Essa funcionalidade foi desenvolvida no arquivo `src/retriever.py`.

#### 3.1. Conexão com o banco vetorial

Foi criada a função `get_collection()`, responsável por conectar ao banco persistente do ChromaDB e recuperar a coleção já existente.

#### 3.2. Busca semântica

A função `search_documents()` recebe a pergunta do usuário e executa as seguintes operações:

1. Conecta à coleção do ChromaDB.
2. Adiciona o prefixo `query:` à pergunta.
3. Gera o embedding da pergunta utilizando o mesmo modelo empregado na indexação.
4. Executa a busca vetorial no ChromaDB.
5. Retorna os documentos encontrados, seus identificadores, metadados e distâncias.

A quantidade de documentos retornados pode ser configurada pelo parâmetro `top_k`.

Por padrão, a função utiliza `top_k=3`.

A distância retornada pelo ChromaDB representa o grau de diferença entre os vetores. Na busca por distância, valores menores indicam maior proximidade semântica.

#### 3.3. Primeiro teste de recuperação

Foi utilizada uma pergunta que exige informações presentes em dois documentos diferentes:

**Pergunta:**

"Quais são os limites financeiros para hospedagem e alimentação durante uma viagem corporativa?"

O resultado da busca semântica apresentou:

| Posição | Documento recuperado | Distância |
|---|---|---:|
| 1 | 006_alimentacao.txt | 0,1019 |
| 2 | 005_hospedagem.txt | 0,1063 |
| 3 | 002_solicitacao_de_viagens.txt | 0,1082 |

O teste demonstrou que a busca semântica conseguiu recuperar os dois documentos necessários para responder à pergunta, mesmo estando separados em arquivos diferentes.

### Etapa 4 — Reranking dos documentos

Após implementar a recuperação semântica, foi adicionada uma etapa de **reranking**, com o objetivo de melhorar a ordenação dos documentos recuperados.

A busca vetorial identifica documentos semanticamente próximos da pergunta. Entretanto, proximidade vetorial não significa necessariamente que o documento seja o mais relevante para responder àquela pergunta específica.

O reranking permite realizar uma segunda avaliação dos resultados, considerando conjuntamente a pergunta e o conteúdo de cada documento.

#### 4.1. Modelo Cross-Encoder

Foi escolhido o modelo:

`BAAI/bge-reranker-v2-m3`

Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares formados por pergunta e documento.

Diferentemente do modelo de embeddings, que representa os textos em vetores para permitir a busca semântica, o Cross-Encoder analisa diretamente cada par de textos e produz uma pontuação de relevância.

Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao documento em relação à pergunta.

As pontuações do reranker são valores de relevância, não probabilidades.

#### 4.2. Implementação

Foi criado o arquivo `src/reranker.py`, contendo a função `rerank_documents()`.

Essa função recebe:

- A pergunta do usuário.
- A lista de documentos recuperados pelo Retriever.
- A quantidade de documentos que deverão permanecer após a reordenação.

O processamento ocorre da seguinte maneira:

1. Cria pares contendo a pergunta e cada documento recuperado.
2. Envia os pares ao modelo Cross-Encoder.
3. Obtém as pontuações de relevância.
4. Ordena os documentos da maior para a menor pontuação.
5. Retorna os documentos reordenados, acompanhados de suas pontuações.

#### 4.3. Integração com o Retriever

A função `search_and_rerank()` foi adicionada ao arquivo `src/retriever.py`.

Ela integra as duas etapas:

- **Retriever:** realiza a busca semântica no ChromaDB.
- **Reranker:** reavalia e reordena os documentos encontrados.

Foram definidos dois parâmetros:

| Parâmetro | Valor utilizado | Finalidade |
|---|---:|---|
| `retriever_top_k` | 10 | Quantidade inicial de documentos recuperados pelo ChromaDB |
| `reranker_top_k` | 3 | Quantidade final de documentos após o reranking |

Assim, primeiro são recuperados até 10 documentos pela busca vetorial. Em seguida, o Cross-Encoder reordena os resultados e mantém os 3 mais relevantes.

A função também preserva os metadados e as distâncias originais do ChromaDB, permitindo comparar os resultados das duas etapas.

#### 4.4. Testes realizados

Foram executados testes com perguntas de diferentes características para verificar o comportamento do reranking.

**Teste 1 — Pergunta que exige múltiplos documentos**

Pergunta:

"Quais são os limites financeiros para hospedagem e alimentação durante uma viagem corporativa?"

| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | 005_hospedagem.txt | 0,7399 |
| 2 | 006_alimentacao.txt | 0,3647 |
| 3 | 002_solicitacao_de_viagens.txt | 0,0791 |

Os dois documentos necessários permaneceram nas primeiras posições. O reranking alterou a ordem inicial, colocando hospedagem antes de alimentação.

**Teste 2 — Pergunta específica sobre hospedagem**

Pergunta:

"Qual é o limite de reembolso para hospedagem?"

| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | 005_hospedagem.txt | 0,9995 |
| 2 | 006_alimentacao.txt | 0,5152 |
| 3 | 007_transporte_terrestre.txt | 0,0193 |

O documento específico sobre hospedagem foi corretamente classificado na primeira posição, com pontuação elevada.

**Teste 3 — Pergunta ampla sobre despesas reembolsáveis**

Pergunta:

"Quais despesas podem ser reembolsadas durante uma viagem corporativa?"

| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | 006_alimentacao.txt | 0,9968 |
| 2 | 007_transporte_terrestre.txt | 0,9825 |
| 3 | 008_despesas_nao_reembolsaveis.txt | 0,8881 |

O resultado demonstrou que documentos com restrições e despesas não reembolsáveis também podem ser relevantes para perguntas abrangentes sobre reembolso.

**Teste 4 — Pergunta sobre classe executiva**

Pergunta:

"Posso comprar uma passagem aérea em classe executiva se o voo for muito longo?"

| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | 004_passagens_aereas.txt | 0,8681 |
| 2 | 003_aprovacao_de_viagens.txt | 0,0016 |
| 3 | 002_solicitacao_de_viagens.txt | 0,0009 |

O documento sobre passagens aéreas foi corretamente identificado como o mais relevante para a pergunta.

#### 4.5. Conclusão dos testes

Os testes demonstraram que o reranking conseguiu priorizar documentos diretamente relacionados às perguntas realizadas.

Também foi possível observar que:

- O reranking pode alterar a ordem dos documentos inicialmente recuperados.
- Perguntas específicas tendem a destacar o documento que trata diretamente do assunto.
- Perguntas abrangentes podem exigir documentos de diferentes categorias.
- Documentos que apresentam restrições também podem ser relevantes para responder a uma pergunta.

**Limitação:** o reranking somente consegue reordenar os documentos que foram recuperados inicialmente pelo Retriever. Portanto, se um documento importante não estiver entre os resultados da busca vetorial, o Cross-Encoder não conseguirá recuperá-lo por conta própria.

## 4. Estrutura atual do projeto

A estrutura lógica implementada até o momento é:

```text
Assistente-Corporativo/
│
├── chunks/
│   ├── 001_objetivo_e_abrangencia.txt
│   ├── 002_solicitacao_de_viagens.txt
│   ├── 003_aprovacao_de_viagens.txt
│   ├── ...
│   └── 015_responsabilidades_do_colaborador.txt
│
├── database/
│   └── chroma_db/
│
├── src/
│   ├── config.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── retriever.py
│   └── reranker.py
│
├── README.md
├── README_DESAFIO.md
└── requirements.txt
```

O diretório `database/chroma_db` é criado durante a execução da ingestão, caso ainda não exista.

## 5. Como executar as etapas implementadas

Com o ambiente virtual ativado e as dependências instaladas, a ingestão dos documentos pode ser executada a partir da raiz do projeto:

```bash
python -m src.ingest
```

Para executar o teste de recuperação e reranking:

```bash
python -m src.retriever
```

A primeira execução poderá levar mais tempo devido ao carregamento dos modelos.

## 6. Próximas etapas

As próximas etapas previstas para o desenvolvimento são:

- [ ] **Etapa 5 — Geração de respostas:** integrar um modelo de linguagem (LLM), construir o contexto com os documentos recuperados e gerar respostas fundamentadas na política corporativa.
- [ ] **Etapa 6 — LangGraph:** organizar o fluxo utilizando nós para recuperação, reranking e geração.
- [ ] **Etapa 7 — Testes e avaliação:** testar perguntas diretas, perguntas que exigem múltiplos documentos e perguntas sem resposta disponível na documentação.
- [ ] **Etapa 8 — Finalização:** revisar o código, documentar a instalação e execução completas e disponibilizar a versão final no GitHub.

## 7. Documentação do desafio

O arquivo [`README_DESAFIO.md`](README_DESAFIO.md) mantém os requisitos originais do desafio, preservados separadamente da documentação de implementação deste projeto.