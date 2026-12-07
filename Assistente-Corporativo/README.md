# Assistente Corporativo --- RAG

## 1. Sobre o projeto

Este projeto consiste no desenvolvimento de um assistente corporativo
baseado em **RAG (Retrieval-Augmented Generation)**, com o objetivo de
responder a dúvidas de colaboradores sobre a política de viagens e
despesas corporativas de uma empresa fictícia.

A solução utiliza os documentos disponibilizados como fonte de
conhecimento. A proposta é recuperar os documentos mais relevantes para
cada pergunta e, posteriormente, utilizar essas informações como
contexto para gerar respostas fundamentadas na documentação.

O desenvolvimento está sendo realizado em etapas, desde a preparação e
indexação dos documentos até a recuperação semântica, o reranking, a
geração de respostas e a orquestração do fluxo com LangGraph.

> **Status do projeto:** as etapas 1 a 6 tiveram sua implementação
> inicial concluída. A etapa 7 de avaliação foi concluída para o escopo
> da V1, com limitações documentadas. A interface Streamlit foi
> implementada e integrada ao LangGraph (Etapa 8), mas ainda possui
> validações funcionais e de desempenho pendentes. A Etapa 9 está na fase
> de definição arquitetural: autenticação obrigatória, usuários
> provisionados exclusivamente pelo administrador e disponibilização de
> uma demonstração pública. Os recursos de autenticação, administração,
> persistência multiusuário e hospedagem ainda não foram implementados.

## 2. Tecnologias utilizadas

  ---------------------------------------------------------------------
  Tecnologia                         Aplicação
  ---------------------------------- ----------------------------------
  Python                             Linguagem principal do projeto

  Sentence Transformers              Geração de embeddings e reranking

  `intfloat/multilingual-e5-small`   Modelo de embeddings semânticos

  ChromaDB                           Banco de dados vetorial com
                                     armazenamento persistente

  `BAAI/bge-reranker-v2-m3`          Modelo Cross-Encoder para
                                     reranking

  Google Gemini                      Modelo de linguagem para geração
                                     das respostas

  LangGraph                          Orquestração do fluxo de
                                     recuperação, reranking e geração

  Streamlit                          Interface web da aplicação

  Git e GitHub                       Controle de versão e
                                     disponibilização do projeto
  ---------------------------------------------------------------------

## 3. Desenvolvimento

### Etapa 1 --- Entendimento do problema e definição da solução

O primeiro passo foi compreender o objetivo do desafio e definir como a
arquitetura RAG poderia ser aplicada ao cenário proposto.

O assistente deverá responder às perguntas dos colaboradores utilizando
as informações presentes na política de viagens corporativas.

A arquitetura RAG foi escolhida porque permite consultar uma base
documental externa ao modelo de linguagem. Dessa forma, as respostas
podem ser construídas a partir de informações recuperadas dos
documentos, reduzindo o risco de respostas inventadas ou sem
fundamentação.

O fluxo geral planejado contempla:

1\. O usuário envia uma pergunta.

2\. A pergunta é transformada em um embedding.

3\. O banco vetorial recupera documentos semanticamente relacionados.

4\. Os documentos recuperados passam por uma etapa de reranking.

5\. Os documentos mais relevantes são utilizados como contexto para o
modelo de linguagem.

6\. O modelo gera uma resposta fundamentada na documentação.

**Decisão importante:** os arquivos de chunks foram fornecidos pelo
desafio. Portanto, não foi necessário implementar uma etapa de divisão
dos documentos (*chunking*). Os arquivos disponibilizados são utilizados
diretamente.

### Etapa 2 --- Indexação dos documentos

Nesta etapa foi implementado o processo de ingestão dos documentos,
responsável por preparar os textos e armazenar seus embeddings em um
banco de dados vetorial.

#### 2.1. Modelo de embeddings

Foi escolhido o modelo `intfloat/multilingual-e5-small`.

A escolha considera a necessidade de trabalhar com perguntas e
documentos em português, utilizando representações vetoriais para
identificar semelhanças semânticas entre os textos.

Os embeddings são gerados por meio da biblioteca Sentence Transformers.
No arquivo `src/embeddings.py`, foi criada a função
`generate_embeddings()`, responsável por transformar os textos em
vetores numéricos. Também foi utilizada a opção
`normalize_embeddings=True`, que normaliza os vetores gerados.

O modelo utiliza prefixos específicos para diferenciar os tipos de
texto:

-   `passage:` para os documentos que serão indexados.

-   `query:` para as perguntas realizadas pelo usuário.

#### 2.2. Banco de dados vetorial

Foi escolhido o **ChromaDB**, utilizando armazenamento persistente em
disco. Essa escolha permite manter os documentos e seus embeddings
armazenados localmente, sem depender de um serviço externo para
consultar a base vetorial.

-   Diretório do banco: `database/chroma_db`

-   Nome da coleção: `assistente_corporativo`

-   Métrica de comparação: distância por cosseno (`cosine`)

#### 2.3. Processo de ingestão

Foi criado o arquivo `src/ingest.py`, responsável por executar a
indexação dos documentos.

O processo realiza as seguintes operações:

1\. Localiza os arquivos `.txt` disponíveis na pasta `chunks`.

2\. Lê o conteúdo de cada arquivo.

3\. Ignora arquivos vazios.

4\. Extrai identificadores e metadados a partir dos nomes dos arquivos.

5\. Adiciona o prefixo `passage:` aos textos utilizados na geração dos
embeddings.

6\. Gera os embeddings utilizando o modelo escolhido.

7\. Conecta ao ChromaDB.

8\. Cria ou recupera a coleção.

9\. Armazena os documentos, vetores e metadados utilizando `upsert()`.

Os metadados armazenados incluem:

-   `source`: nome do arquivo original.

-   `title`: identificador e título extraídos do nome do arquivo.

O identificador do documento também é utilizado como ID no ChromaDB.
Dessa forma, cada vetor permanece associado ao seu texto original e aos
respectivos metadados.

**Comportamento do `upsert()`:** quando a ingestão é executada, novos
IDs são inseridos e registros com IDs já existentes são atualizados. A
execução não é automática nem monitora a pasta continuamente; é
necessário executar novamente o processo de ingestão para incorporar
alterações. A exclusão de um arquivo da pasta também não remove
automaticamente seu registro do ChromaDB. Uma rotina de sincronização
será considerada em uma evolução futura.

#### 2.4. Organização das configurações

A configuração dos diretórios e modelos foi centralizada no arquivo
`src/config.py`.

Entre as configurações definidas estão o diretório raiz do projeto, o
diretório dos chunks, o diretório do banco vetorial, o nome da coleção
do ChromaDB e o modelo de embeddings.

Os caminhos são definidos utilizando `pathlib`, com base na localização
do próprio arquivo de configuração. Isso evita depender de caminhos
absolutos específicos da máquina utilizada para executar o projeto.

### Etapa 3 --- Recuperação semântica (Retriever)

Após a indexação, foi implementado o mecanismo responsável por localizar
os documentos mais relevantes para cada pergunta. Essa funcionalidade
foi desenvolvida no arquivo `src/retriever.py`.

#### 3.1. Conexão com o banco vetorial

Foi criada a função `get_collection()`, responsável por conectar ao
banco persistente do ChromaDB e recuperar a coleção já existente.

#### 3.2. Busca semântica

A função `search_documents()` recebe a pergunta do usuário e executa as
seguintes operações:

1\. Conecta à coleção do ChromaDB.

2\. Adiciona o prefixo `query:` à pergunta.

3\. Gera o embedding da pergunta utilizando o mesmo modelo empregado na
indexação.

4\. Executa a busca vetorial no ChromaDB.

5\. Retorna os documentos encontrados, seus identificadores, metadados e
distâncias.

A quantidade de documentos retornados pode ser configurada pelo
parâmetro `top_k`. Na implementação integrada ao fluxo, o Retriever é
configurado para buscar inicialmente até 10 documentos.

A distância retornada pelo ChromaDB representa o grau de diferença entre
os vetores. Na busca por distância, valores menores indicam maior
proximidade semântica.

#### 3.3. Primeiro teste de recuperação

Foi utilizada uma pergunta que exige informações presentes em dois
documentos diferentes:

**Pergunta:** "Quais são os limites financeiros para hospedagem e
alimentação durante uma viagem corporativa?"

O resultado da busca semântica apresentou:

  Posição   Documento recuperado                 Distância
  --------- ---------------------------------- -----------
  1         `006_alimentacao.txt`                   0,1019
  2         `005_hospedagem.txt`                    0,1063
  3         `002_solicitacao_de_viagens.txt`        0,1082

O teste demonstrou que a busca semântica conseguiu recuperar os dois
documentos necessários para responder à pergunta, mesmo estando
separados em arquivos diferentes.

### Etapa 4 --- Reranking dos documentos

Após implementar a recuperação semântica, foi adicionada uma etapa de
**reranking**, com o objetivo de melhorar a ordenação dos documentos
recuperados.

A busca vetorial identifica documentos semanticamente próximos da
pergunta. Entretanto, proximidade vetorial não significa necessariamente
que o documento seja o mais relevante para responder àquela pergunta
específica. O reranking permite realizar uma segunda avaliação dos
resultados, considerando conjuntamente a pergunta e o conteúdo de cada
documento.

#### 4.1. Modelo Cross-Encoder

Foi escolhido o modelo `BAAI/bge-reranker-v2-m3`.

Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares
formados por pergunta e documento. Diferentemente do modelo de
embeddings, que representa os textos em vetores para permitir a busca
semântica, o Cross-Encoder analisa diretamente cada par de textos e
produz uma pontuação de relevância.

Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao
documento em relação à pergunta. As pontuações do reranker são valores
de relevância, não probabilidades.

#### 4.2. Implementação

Foi criado o arquivo `src/reranker.py`, contendo a função
`rerank_documents()`.

Essa função recebe a pergunta do usuário, a lista de documentos
recuperados pelo Retriever e a quantidade de documentos que deverão
permanecer após a reordenação.

O processamento ocorre da seguinte maneira:

1\. Cria pares contendo a pergunta e cada documento recuperado.

2\. Envia os pares ao modelo Cross-Encoder.

3\. Obtém as pontuações de relevância.

4\. Ordena os documentos da maior para a menor pontuação.

5\. Retorna os documentos reordenados, acompanhados de suas pontuações.

#### 4.3. Integração com o Retriever

A função `search_and_rerank()` foi adicionada ao arquivo
`src/retriever.py`. Ela integra as duas etapas:

-   **Retriever:** realiza a busca semântica no ChromaDB.

-   **Reranker:** reavalia e reordena os documentos encontrados.

Foram definidos dois parâmetros:

  ---------------------------------------------------------------------
  Parâmetro                        Valor utilizado Finalidade
  -------------------- --------------------------- --------------------
  `retriever_top_k`                             10 Quantidade inicial
                                                   de documentos
                                                   recuperados pelo
                                                   ChromaDB

  `reranker_top_k`     3 (configuração inicial dos Quantidade final de
                                           testes) documentos após o
                                                   reranking
  ---------------------------------------------------------------------

Assim, primeiro são recuperados até 10 documentos pela busca vetorial.
Em seguida, o Cross-Encoder reordena os resultados. A avaliação comparou
a seleção final de 3 e 5 documentos; após os testes, foi escolhida a
configuração Retriever Top 10 + Reranker Top 5 como candidata para a
versão V1. A sincronização desse valor no fluxo integrado do LangGraph
ainda deve ser conferida no código.

A função também preserva os metadados e as distâncias originais do
ChromaDB, permitindo comparar os resultados das duas etapas.

#### 4.4. Testes realizados

Foram executados testes com perguntas de diferentes características para
verificar o comportamento do reranking.

**Teste 1 --- Pergunta que exige múltiplos documentos**

Pergunta: "Quais são os limites financeiros para hospedagem e
alimentação durante uma viagem corporativa?"

  Posição   Documento                            Score do reranker
  --------- ---------------------------------- -------------------
  1         `005_hospedagem.txt`                            0,7399
  2         `006_alimentacao.txt`                           0,3647
  3         `002_solicitacao_de_viagens.txt`                0,0791

Os dois documentos necessários permaneceram nas primeiras posições. O
reranking alterou a ordem inicial, colocando hospedagem antes de
alimentação.

**Teste 2 --- Pergunta específica sobre hospedagem**

Pergunta: "Qual é o limite de reembolso para hospedagem?"

  Posição   Documento                          Score do reranker
  --------- -------------------------------- -------------------
  1         `005_hospedagem.txt`                          0,9995
  2         `006_alimentacao.txt`                         0,5152
  3         `007_transporte_terrestre.txt`                0,0193

O documento específico sobre hospedagem foi corretamente classificado na
primeira posição, com pontuação elevada.

**Teste 3 --- Pergunta ampla sobre despesas reembolsáveis**

Pergunta: "Quais despesas podem ser reembolsadas durante uma viagem
corporativa?"

  Posição   Documento                                Score do reranker
  --------- -------------------------------------- -------------------
  1         `006_alimentacao.txt`                               0,9968
  2         `007_transporte_terrestre.txt`                      0,9825
  3         `008_despesas_nao_reembolsaveis.txt`                0,8881

O resultado demonstrou que documentos com restrições e despesas não
reembolsáveis também podem ser relevantes para perguntas abrangentes
sobre reembolso.

**Teste 4 --- Pergunta sobre classe executiva**

Pergunta: "Posso comprar uma passagem aérea em classe executiva se o voo
for muito longo?"

  Posição   Documento                            Score do reranker
  --------- ---------------------------------- -------------------
  1         `004_passagens_aereas.txt`                      0,8681
  2         `003_aprovacao_de_viagens.txt`                  0,0016
  3         `002_solicitacao_de_viagens.txt`                0,0009

O documento sobre passagens aéreas foi corretamente identificado como o
mais relevante para a pergunta.

#### 4.5. Conclusão dos testes

Os testes demonstraram que o reranking conseguiu priorizar documentos
diretamente relacionados às perguntas realizadas. Também foi possível
observar que o reranking pode alterar a ordem dos documentos
inicialmente recuperados, que perguntas específicas tendem a destacar o
documento que trata diretamente do assunto, que perguntas abrangentes
podem exigir documentos de diferentes categorias e que documentos que
apresentam restrições também podem ser relevantes para responder a uma
pergunta.

**Limitação:** o reranking somente consegue reordenar os documentos que
foram recuperados inicialmente pelo Retriever. Portanto, se um documento
importante não estiver entre os resultados da busca vetorial, o
Cross-Encoder não conseguirá recuperá-lo por conta própria.

### Etapa 5 --- Geração de respostas com LLM

Nesta etapa foi implementada a geração de respostas utilizando um modelo
de linguagem, com os documentos recuperados e reordenados pelo RAG como
contexto.

Foi criado o arquivo `src/generator.py`, responsável por preparar o
contexto documental, enviar a pergunta e o contexto ao modelo de
linguagem e retornar a resposta gerada.

A integração utiliza a biblioteca `google-genai` e o modelo Gemini
configurado no projeto (`gemini-3.5-flash-lite`). A chave de API é
obtida por variável de ambiente, mantendo a credencial fora do
código-fonte. As instruções enviadas ao Gemini foram separadas do módulo
de geração e centralizadas em `src/prompts.py`, por meio da função
`build_prompt()`. Assim, regras de comportamento, identificação das
fontes e formatação podem ser mantidas em um único arquivo, sem
concentrar esse conteúdo em `generator.py`.

A função `generate_answer()` recebe a pergunta e os documentos
selecionados, monta o contexto com o conteúdo documental e solicita ao
Gemini uma resposta fundamentada nesse material.

O objetivo é orientar o modelo a responder com base na documentação
fornecida e a informar quando não encontrar a informação necessária no
contexto.

**Teste realizado --- Pergunta sobre classe executiva**

Pergunta: "A aquisição de passagens em classe executiva é permitida?"

Resposta gerada:

> A aquisição de passagens em classe executiva não é permitida, salvo
> mediante autorização excepcional e formal da diretoria.

Fonte indicada na resposta: `004_passagens_aereas.txt`.

O teste demonstrou a integração entre recuperação, reranking e geração
de resposta fundamentada em um documento da base.

### Etapa 6 --- Orquestração do fluxo com LangGraph

Após implementar separadamente a recuperação, o reranking e a geração de
respostas, foi criado o arquivo `src/graph.py` para orquestrar essas
etapas utilizando LangGraph. O grafo integrado é utilizado pela
interface Streamlit por meio da chamada `rag_graph.invoke()`.

#### 6.1. Estado compartilhado (GraphState)

Foi definido um estado compartilhado chamado `GraphState`, utilizando
`TypedDict`. Ele organiza as informações que circulam entre os nós do
grafo, incluindo:

-   `query`: pergunta enviada pelo usuário.

-   `retrieved_documents`: documentos recuperados pelo Retriever.

-   `documents`: documentos após o reranking.

-   `answer`: resposta produzida pelo Generator ou pelo nó de
    tratamento.

Cada nó recebe o estado atual e retorna um dicionário com os campos que
devem ser atualizados. Dessa forma, os resultados de uma etapa ficam
disponíveis para as etapas seguintes.

#### 6.2. Nós do grafo

A implementação inicial foi organizada em três nós principais:

  ---------------------------------------------------------------------
  Nó                                 Responsabilidade
  ---------------------------------- ----------------------------------
  `retrieve`                         Recupera documentos no ChromaDB
                                     por busca semântica.

  `rerank`                           Reordena os documentos recuperados
                                     utilizando o Cross-Encoder e
                                     seleciona os mais relevantes.

  `generate`                         Envia a pergunta e os documentos
                                     selecionados ao Gemini para gerar
                                     a resposta.
  ---------------------------------------------------------------------

A separação em três nós mantém cada responsabilidade independente,
facilitando a leitura, os testes e a evolução do fluxo.

#### 6.3. Roteamento condicional baseado no score do Reranker

A implementação inicial verificava apenas se o Retriever havia retornado
documentos. Os testes mostraram que o ChromaDB pode retornar os
documentos mais próximos mesmo quando eles não possuem relação
suficiente com a pergunta. Por isso, a existência de resultados não é um
critério adequado, isoladamente, para decidir se o fluxo deve chamar o
modelo de linguagem.

O roteamento foi evoluído para acontecer **após o Reranker**, quando os
documentos já receberam pontuações de relevância do Cross-Encoder.

A função `route_after_rerank()` consulta os documentos armazenados no
estado (`state["documents"]`), identifica o maior valor de
`rerank_score` e compara esse valor com o limite configurado em
`RERANKER_THRESHOLD`.

O threshold foi centralizado no arquivo `src/config.py`:

``` python

RERANKER_THRESHOLD = 0.10
```

A regra implementada é:

-   Se pelo menos um dos documentos selecionados tiver score maior ou
    igual a `0.10`, o fluxo segue para `generate`.

-   Se não houver documentos após o reranking ou se o maior score ficar
    abaixo de `0.10`, o fluxo segue para `no_documents`.

O nó `no_documents_node()` retorna uma mensagem informando que não foram
encontrados documentos relevantes para responder à pergunta.

O roteamento condicional é conectado ao workflow por meio de
`add_conditional_edges()`, agora associado ao nó `rerank`.

**Observação:** o threshold `0.10` é um valor inicial definido a partir
dos testes realizados nesta base. As pontuações do Cross-Encoder não
representam probabilidades. O limite deverá ser reavaliado com um
conjunto maior e mais variado de perguntas antes de ser considerado
definitivo.

#### 6.4. Testes do roteamento condicional

Foram realizados testes para validar os dois caminhos do grafo após a
alteração da lógica de roteamento.

**Teste 1 --- Pergunta com informação disponível na base**

Pergunta: "A aquisição de passagens em classe executiva é permitida?"

O Retriever recuperou 10 documentos e o Reranker selecionou os três
primeiros para a avaliação final:

  Posição   Documento                          Score do reranker
  --------- -------------------------------- -------------------
  1         `004_passagens_aereas.txt`                    0,9997
  2         `003_aprovacao_de_viagens.txt`                0,1356
  3         `007_transporte_terrestre.txt`                0,0016

Como o maior score (`0,9997`) foi superior ao threshold (`0,10`), o
fluxo seguiu para o Generator.

Resposta gerada:

> A aquisição de passagens em classe executiva não é permitida, salvo
> autorização excepcional e formal da diretoria.

Fonte indicada: `004_passagens_aereas.txt`.

**Resultado:** caminho `Retrieve → Rerank → Generate → END` executado
conforme esperado.

**Teste 2 --- Pergunta sem informação relacionada à base**

Pergunta: "Qual foi a receita da Apple em 2025?"

O Retriever também retornou 10 documentos, embora não fossem
relacionados à pergunta. O Reranker apresentou os seguintes resultados:

  Posição   Documento                                        Score do reranker
  --------- ---------------------------------------------- -------------------
  1         `011_analise_e_pagamento_dos_reembolsos.txt`                0,0000
  2         `007_transporte_terrestre.txt`                              0,0000
  3         `006_alimentacao.txt`                                       0,0000

Como o maior score (`0,0000`) ficou abaixo do threshold (`0,10`), o
fluxo foi direcionado para `no_documents`, sem executar o Gemini.

Mensagem retornada:

> Não encontrei documentos relevantes na base de conhecimento para
> responder à sua pergunta.

**Resultado:** caminho `Retrieve → Rerank → No Documents → END`
executado conforme esperado.

#### 6.5. Conclusão e pontos de atenção

Os testes confirmaram que o roteamento baseado no score do Reranker
diferencia os dois cenários avaliados: perguntas com documentos
relevantes seguem para a geração de respostas, enquanto perguntas sem
contexto relevante são direcionadas ao nó de ausência de documentos.

O uso do maior score permite que a geração prossiga quando pelo menos um
dos documentos selecionados atinge o limite definido. Entretanto, isso
não garante que todos os aspectos de uma pergunta complexa estejam
cobertos pelos documentos recuperados.

O threshold atual é experimental. A Etapa 7 amplia a avaliação com
perguntas diretas, semânticas, parcialmente respondidas e sem informação
suficiente na documentação. Os resultados dessa avaliação estão
registrados na seção 7.

## 7. Etapa 7 --- Testes avançados e avaliação do RAG

A Etapa 7 concentra a avaliação experimental do sistema. Os testes
analisam a recuperação semântica, a ordenação dos documentos pelo
Reranker, a cobertura de perguntas que dependem de múltiplas fontes,
estratégias de recuperação e o comportamento das dependências
utilizadas.

Os resultados iniciais mostraram que uma boa recuperação@10 em perguntas
diretas não garante cobertura adequada em perguntas abrangentes. Também
foram identificadas limitações na seleção do Top 3 pelo Reranker e na
utilização do threshold experimental de `0.10`. Por isso, os
experimentos estão sendo conduzidos de forma incremental, sem alterar
prematuramente os componentes principais.

### 7.1. Resumo dos testes realizados

  -----------------------------------------------------------------------
  Avaliação               Objetivo                Resultado / situação
  ----------------------- ----------------------- -----------------------
  Retriever --- perguntas Verificar se o          Recall@10 de 100% em 15
  diretas                 documento esperado      perguntas
                          aparece entre os 10     
                          primeiros               

  Reranker --- perguntas  Avaliar a posição do    Hit Rate@3 de 93,33% e
  diretas                 documento esperado após MRR@3 de 0,9000
                          a reordenação           

  Avaliação semântica     Medir a cobertura de    Foram identificadas
  mult documento          documentos essenciais e perdas de cobertura no
                          complementares          Top 3 e melhora com Top
                                                  5

  Diagnóstico de          Comparar perguntas      Documentos ausentes em
  formulações             abrangentes e consultas consultas amplas
                          específicas             puderam ser recuperados
                                                  por consultas
                                                  específicas

  Multi-Query             Avaliar a união de      Aumentou a quantidade
                          resultados de           de candidatos e
                          diferentes consultas    melhorou a recuperação
                                                  em cenários avaliados

  Multi-Query com         Comparar a ordenação    A agregação do maior
  Reranker                pela pergunta original  score por documento
                          e por subconsultas      melhorou os resultados
                                                  de Top 3 e Top 5 em um
                                                  dos experimentos

  Variações de formulação Verificar o efeito do   Formulações com termos
                          vocabulário da pergunta como "notas fiscais",
                          sobre o Reranker        "recibos" e "solicitar
                                                  reembolso" melhoraram a
                                                  posição do documento de
                                                  comprovação

  Comparação de           Comparar E5-small,      Recall@5 e Recall@10 de
  embeddings              E5-base e BGE-M3        100% nos três modelos;
                                                  E5-small teve menor
                                                  latência média (0,0581
                                                  s)

  Avaliação do Generator  Avaliar respostas,      Top 5 consumiu 38,2%
  --- Top 3 x Top 5       cobertura, tokens e     mais tokens na
                          tempos em 15 perguntas  avaliação completa e
                                                  melhorou algumas
                                                  respostas compostas

  Reavaliação seletiva    Reexecutar os casos     Melhorou a resposta do
  com Top 5               compostos 4, 5, 6 e 9   caso 4 e ampliou a
                                                  cobertura dos casos 5 e
                                                  9; o caso 6 continuou
                                                  sem recuperar o
                                                  documento de transporte
  -----------------------------------------------------------------------

No Teste 08, a formulação com termos específicos sobre notas fiscais,
recibos e solicitação de reembolso colocou o documento de comprovação em
primeiro lugar. No Teste 09, os três modelos comparados alcançaram
Recall@5 e Recall@10 de 100% nas 15 perguntas avaliadas; o E5-small foi
mantido provisoriamente pelo menor tempo médio de consulta. Os números e
resultados completos, incluindo perguntas, documentos esperados,
métricas, tabelas, diagnósticos e decisões técnicas, estão registrados
na documentação complementar de testes.

No Teste 10, o Generator foi avaliado com 15 perguntas usando Top 3 e
Top 5. O Top 3 consumiu 9.474 tokens no total, enquanto o Top 5 consumiu
13.094 tokens (+38,2%). O Top 5 melhorou algumas respostas compostas. Em
uma reexecução seletiva dos casos 4, 5, 6 e 9, houve melhora clara no
caso 4 e ampliação da cobertura nos casos 5 e 9; o caso 6 continuou sem
recuperar o documento de transporte. Com base no equilíbrio observado,
foi escolhida a configuração Retriever Top 10 + Reranker Top 5 para a
V1, mantendo registradas as limitações de cobertura. A análise detalhada
está na documentação complementar de testes.

### 7.2. Conclusão da avaliação e configuração escolhida

A avaliação inicial do Retriever, Reranker e Generator foi concluída
para o escopo da versão V1. A configuração escolhida para seguir com o
desenvolvimento é:

-   **Retriever:** até 10 documentos (`retriever_top_k=10`);
-   **Reranker:** selecionar os 5 documentos mais relevantes
    (`reranker_top_k=5`);
-   **Embeddings:** `intfloat/multilingual-e5-small`;
-   **Reranker:** `BAAI/bge-reranker-v2-m3`;
-   **Threshold:** `0.10`, mantido como valor experimental já utilizado
    no roteamento do LangGraph.

A escolha do Top 5 considera a melhora observada em perguntas compostas,
embora aumente o consumo de tokens e não garanta que todos os documentos
necessários sejam recuperados ou utilizados pelo Generator.

Uma limitação permaneceu no caso que pergunta sobre passagens,
hospedagem, alimentação e transporte: o documento
`007_transporte_terrestre.txt` não apareceu entre os cinco documentos
selecionados. Foi realizado um teste adicional usando apenas a palavra
"transporte", sem o termo "terrestre", mas o documento continuou fora do
Top 5. Como o log registra somente os documentos finais após o Reranker,
ainda é necessário conferir os dez candidatos iniciais do Retriever para
identificar em qual etapa ocorre a perda.

Os resultados mostram também que a qualidade da resposta depende de duas
etapas distintas: recuperar os documentos adequados e o Generator
utilizar as informações relevantes presentes no contexto. Por isso, uma
resposta pode omitir um dado mesmo quando o documento correspondente foi
recuperado.

A avaliação foi encerrada para permitir o avanço à interface web. Não
serão acrescentadas novas estratégias de recuperação ou modelos à versão
V1 neste momento. As limitações conhecidas serão registradas e
consideradas em evoluções futuras.

**Documentação detalhada dos testes:**
[DOCUMENTACAO_TESTES.md](DOCUMENTACAO_TESTES.md), com metodologia,
perguntas, resultados, métricas, diagnósticos e decisões experimentais.

## 8. Interface web com Streamlit

A interface web foi implementada no arquivo `app.py` e conectada ao
fluxo compilado do LangGraph. O Streamlit é responsável pela interação
com o colaborador; a recuperação, o reranking e a geração continuam
sendo executados pelos módulos do RAG.

### 8.1. Organização visual

A página utiliza o layout amplo do Streamlit e foi organizada em duas
áreas principais:

-   **Área de conversa:** apresenta o título "Assistente Corporativo", a
    mensagem inicial, o histórico de mensagens da conversa ativa, o
    campo para enviar perguntas e o botão para iniciar uma nova
    conversa.
-   **Painel lateral:** apresenta as perguntas recentes da conversa
    atual e a relação de conversas anteriores, permitindo recuperar uma
    conversa já iniciada.

As mensagens do usuário e do assistente são exibidas com
`st.chat_message()`. O campo de entrada utiliza `st.chat_input()`.

### 8.2. Gerenciamento de conversas na sessão

O estado da interface é mantido em `st.session_state` durante a sessão
do Streamlit. A implementação registra as conversas, identifica a
conversa ativa, controla o próximo identificador e armazena uma pergunta
selecionada no painel lateral.

O botão **Nova conversa** cria uma nova conversa sem apagar as
anteriores. As perguntas recentes são extraídas das mensagens do
usuário, organizadas da mais recente para a mais antiga, removidas as
duplicatas e limitadas às cinco mais recentes. Ao selecionar uma
pergunta, ela é enviada novamente ao fluxo do assistente. A seleção de
uma conversa anterior recupera suas mensagens na área principal.

A função `escapar_markdown()` é aplicada aos textos utilizados nos
botões de perguntas recentes e de conversas anteriores para evitar que
caracteres de formatação sejam interpretados como Markdown nesses
elementos.

### 8.3. Integração com o LangGraph

Quando o colaborador envia uma pergunta ou seleciona uma pergunta
recente, o `app.py` registra a mensagem na conversa ativa e executa o
grafo por meio de:

``` python
resultado = rag_graph.invoke({
    "query": pergunta
})
```

A resposta retornada pelo campo `answer` é adicionada ao histórico da
conversa. Caso ocorra uma exceção durante o processamento, a interface
apresenta uma mensagem genérica ao usuário e registra o erro no terminal
para diagnóstico.

### 8.4. Indicador visual de processamento

Foi criado um indicador personalizado para substituir o indicador nativo
de execução do Streamlit, que é ocultado por CSS. O indicador utiliza
`streamlit.components.v1.html()` para renderizar HTML e CSS em um iframe
isolado.

O elemento visual é um avião que permanece no lado esquerdo e gira sobre
o próprio eixo, acompanhado do texto "Analisando documentos e preparando
resposta...". A animação utiliza rotação contínua (`1.7s`, `linear`),
sem deslocar o avião pela tela. Também respeita a configuração de
acessibilidade `prefers-reduced-motion`, desativando a animação quando o
usuário solicita redução de movimento.

A utilização do componente HTML isolado evita que o código HTML seja
exibido como texto Markdown na página.

### 8.5. Estado atual e próximos ajustes

A estrutura visual e a interação básica foram implementadas. A próxima
validação deverá observar o comportamento em diferentes perguntas, a
recuperação do histórico e o tratamento de caracteres especiais. Também
foi identificada uma demora perceptível na abertura inicial da
aplicação. A investigação de desempenho será realizada separadamente,
medindo o tempo de inicialização dos modelos de embeddings e reranking e
a criação dos recursos utilizados pelo RAG.

A otimização de carregamento ainda não foi implementada e não deve ser
considerada concluída nesta versão.

## 9. Arquitetura atual do LangGraph

O fluxo executa a recuperação semântica e o reranking antes de tomar uma
decisão condicional. A decisão considera o maior score entre os
documentos selecionados pelo Reranker e o threshold configurado em
`RERANKER_THRESHOLD`.

``` mermaid

flowchart TD

    A([START]) --> B[Retrieve - ChromaDB]

    B --> C[Rerank - Cross Encoder]

    C --> D{Maior score >= 0.10?}

    D -->|Sim| E[Generate - Gemini]

    E --> F([END])

    D -->|Não| G[No Documents]

    G --> F
```

O LangGraph coordena os nós por meio do estado compartilhado
(`GraphState`). O Retriever atualiza `retrieved_documents`, o Reranker
atualiza `documents` com os scores e metadados, e o nó escolhido pelo
roteamento atualiza `answer`.

> **Observação:** o threshold de `0.10` é experimental e foi validado
> inicialmente com os dois cenários documentados na seção 6.4. Ele
> deverá ser reavaliado em uma bateria mais ampla de testes.

## 10. Estrutura atual do projeto

A estrutura lógica implementada até o momento é:

``` text

Assistente-Corporativo/

│

├── chunks/

│   ├── 001_objetivo_e_abrangencia.txt

│   ├── 002_solicitacao_de_viagens.txt

│   ├── 003_aprovacao_de_viagens.txt

│   ├── ...

│   └── 015_responsabilidades_do_colaborador.txt

│

├── database/

│   └── chroma_db/

│

├── app.py                  # Interface web Streamlit
│
├── src/

│   ├── config.py

│   ├── embeddings.py

│   ├── ingest.py

│   ├── retriever.py

│   ├── reranker.py

│   ├── generator.py

│   ├── prompts.py

│   └── graph.py

│

├── .env                  # Credenciais locais; não versionar

├── .gitignore

├── README.md

├── README_DESAFIO.md

└── requirements.txt
```

O diretório `database/chroma_db` é criado durante a execução da
ingestão, caso ainda não exista. O arquivo `.env` deve permanecer fora
do repositório; as credenciais não devem ser publicadas no GitHub.

### Diretório de testes

``` text
tests/
├── test_01_retrieval.py
├── test_02_reranker.py
├── test_03_reranker_semantic.py
├── test_04_diagnostico_retriever.py
├── test_05_multi_query_retrieval.py
├── test_06_multi_query_reranker.py
├── test_07_reranker_query_variations.py
├── test_08_reranker_comprovacao.py
├── test_09_embedding_comparison.py
└── test_10_generator_evaluation.py
```

Os scripts são organizados em ordem cronológica de experimentação. A
metodologia, os resultados e o status de cada teste estão descritos na
documentação complementar de testes. Os testes 08, 09 e 10 foram
executados e documentados. O Teste 10 avaliou 15 perguntas com Top 3 e
Top 5, incluindo consumo de tokens e qualidade das respostas.

## 11. Como executar

Os comandos abaixo devem ser executados a partir da raiz do projeto, com
o ambiente virtual ativado e as dependências instaladas.

### 11.1. Executar a ingestão dos documentos

``` bash

python -m src.ingest
```

A ingestão deve ser executada quando for necessário inserir ou atualizar
documentos na base vetorial.

### 11.2. Executar o teste de recuperação e reranking

``` bash

python -m src.retriever
```

### 11.3. Executar o fluxo completo com LangGraph

``` bash

python -m src.graph
```

A execução do fluxo utiliza a chave de API do Gemini configurada no
ambiente. A primeira execução poderá levar mais tempo devido ao
carregamento dos modelos.

### 11.4. Executar a interface web

Com o ambiente virtual ativado e as dependências instaladas, execute na
raiz do projeto:

``` bash
streamlit run app.py
```

A interface será aberta no navegador. A inicialização ainda pode levar
alguns segundos devido ao carregamento dos modelos importados pelos
módulos do RAG; essa etapa está prevista para análise e otimização.

## 12. Próximas etapas

-   [x] **Comparação inicial de embeddings:** executar
    `tests/test_09_embedding_comparison.py` e registrar qualidade,
    dimensões e tempos dos modelos.
-   [x] **Consolidação inicial dos experimentos:** atualizar
    `DOCUMENTACAO_TESTES.md` com os resultados dos testes 08 e 09.
-   [x] **Comparação inicial de embeddings:** comparar E5-small, E5-base
    e BGE-M3 no conjunto de 15 perguntas diretas.
-   [x] **Avaliação do Generator:** comparar Top 3 e Top 5 em 15
    perguntas, registrando qualidade, tokens e tempos.
-   [x] **Reavaliação seletiva:** executar novamente os casos compostos
    4, 5, 6 e 9 com Top 5.
-   [x] **Definição da configuração para V1:** Retriever Top 10 +
    Reranker Top 5, mantendo documentadas as limitações identificadas.
-   [x] **Teste adicional de vocabulário:** repetir a pergunta sobre
    despesas de viagem usando "transporte" em vez de "transporte
    terrestre"; o documento 007 continuou fora do Top 5.
-   [ ] **Diagnóstico do caso 6:** inspecionar os dez candidatos do
    Retriever e a ordenação completa do Reranker para localizar em qual
    etapa o documento 007 deixa de aparecer.
-   [ ] **Conferência da configuração no código:** garantir que o valor
    Top 5 esteja aplicado na chamada utilizada pelo LangGraph.
-   [x] **Interface web:** implementar a interface Streamlit com área de
    conversa, perguntas recentes, conversas anteriores e criação de
    novas conversas.
-   [x] **Integração com LangGraph:** conectar o envio de perguntas da
    interface ao fluxo RAG e apresentar a resposta na conversa.
-   [x] **Indicador de processamento:** substituir o indicador nativo
    por um avião que gira sobre o próprio eixo, renderizado em
    componente HTML/CSS isolado.
-   [x] **Centralização dos prompts:** separar as instruções do Gemini
    em `src/prompts.py`, mantendo `generator.py` responsável pela
    montagem do contexto e chamada ao modelo.
-   [ ] **Validação funcional da interface:** testar perguntas com
    caracteres especiais, recuperação de conversas anteriores e
    diferentes cenários de resposta.
-   [ ] **Diagnóstico de desempenho:** medir o tempo de inicialização e
    identificar o impacto do carregamento dos modelos de embeddings e
    reranking.
-   [ ] **Otimização de inicialização:** avaliar cache de recursos e
    inicialização sob demanda, sem alterar o comportamento do RAG antes
    de medir os gargalos.
-   [x] **Conferência inicial das dependências:** o arquivo
    `requirements.txt` recebido já declara `streamlit`. Ainda será
    necessário validar a instalação completa e a compatibilidade das
    versões no ambiente de implantação.
-   [ ] **Finalização:** revisar o código, documentar a instalação e
    execução completas, treinar a apresentação do projeto e
    disponibilizar a versão final no GitHub.

## 13. Documentação do desafio

O arquivo [`README_DESAFIO.md`](README_DESAFIO.md) mantém os requisitos
originais do desafio, preservados separadamente da documentação de
implementação deste projeto.


## 14. Etapa 9 --- Cadastro de usuários, administração e hospedagem

### 14.1. Decisões de escopo

Em 04/12/2026 foram definidos os requisitos funcionais desta etapa:

- **Cadastro de usuários:** somente o administrador poderá criar e
  gerenciar contas. Não haverá formulário de cadastro público.
- **Acesso à demonstração:** a aplicação terá um endereço público na
  internet, mas o uso do assistente exigirá autenticação.
- **Separação de dados:** cada usuário deverá acessar somente suas
  próprias conversas e mensagens. O histórico não poderá ser compartilhado
  entre contas por simples manipulação da interface.
- **Administração:** o administrador deverá poder provisionar contas,
  consultar usuários e alterar seu estado de acesso (por exemplo,
  bloquear ou reativar uma conta).

Esses itens representam requisitos definidos, não funcionalidades já
entregues.

### 14.2. Arquitetura-alvo em avaliação

A arquitetura inicial proposta separa a interface, a identidade dos
usuários, os dados transacionais e a recuperação vetorial:

| Camada | Tecnologia/serviço proposto | Responsabilidade |
|---|---|---|
| Interface | Streamlit | Apresentar o chat e o painel administrativo |
| Hospedagem da aplicação | Streamlit Community Cloud | Publicar a demonstração web |
| Identidade e autenticação | Supabase Auth (opção preferencial a validar) | Login, sessão e credenciais |
| Banco relacional | PostgreSQL gerenciado pelo Supabase | Perfis, papéis, conversas, mensagens e auditoria |
| RAG | LangGraph existente | Orquestrar Retriever, Reranker e Generator |
| Banco vetorial | ChromaDB existente | Armazenar e recuperar os vetores documentais |
| Modelos | E5-small, BGE Reranker e Gemini | Embeddings, reranking e geração |

A adoção de Supabase Auth é uma recomendação arquitetural para evitar
implementar armazenamento e verificação de senhas manualmente. A
integração ainda precisa ser validada. A chave administrativa do serviço
deverá existir somente no backend/Secrets e nunca no navegador ou no
repositório.

O PostgreSQL não substituirá o ChromaDB: o banco relacional ficará
responsável pelos dados de usuários e conversas; o ChromaDB continuará
responsável pela busca vetorial.

### 14.3. Fluxo de acesso previsto

1. O visitante abre o endereço público da demonstração.
2. A aplicação apresenta a tela de login.
3. O serviço de autenticação valida as credenciais e estabelece a sessão.
4. A aplicação consulta o perfil e o papel do usuário.
5. Usuários comuns acessam o chat e seus próprios históricos.
6. O administrador também recebe acesso às funções de gerenciamento
   de usuários.
7. Toda operação de leitura ou gravação de histórico deve ser filtrada e
   autorizada no backend pelo identificador do usuário autenticado.

Não haverá criação de conta pelo visitante. O primeiro administrador
deverá ser provisionado por procedimento controlado, fora de um fluxo
público de cadastro. Depois, esse administrador poderá criar ou convidar
os demais usuários.

### 14.4. Modelo de dados inicial

O esquema relacional será detalhado antes da implementação. A proposta
inicial contempla:

| Entidade/tabela | Dados e finalidade |
|---|---|
| `profiles` | Identificador do usuário, nome, papel e estado da conta |
| `conversations` | Conversas pertencentes a um usuário |
| `messages` | Perguntas e respostas associadas a uma conversa |
| `activity_logs` | Eventos administrativos e de segurança relevantes |

A identidade e as credenciais poderão ficar sob responsabilidade do
Supabase Auth; nesse caso, `profiles` manterá os dados complementares e
a associação com o identificador de autenticação. A política de acesso
deverá impedir que um usuário consulte conversas ou mensagens de outra
conta. As regras deverão ser aplicadas no backend e, quando utilizado,
também por Row Level Security (RLS) no PostgreSQL.

### 14.5. Segurança e configuração

- Segredos e chaves de API serão configurados nos Secrets da hospedagem
  ou em variáveis de ambiente locais.
- Arquivos `.env` e `.streamlit/secrets.toml` com credenciais não poderão
  ser versionados.
- A chave `service_role` do Supabase, se utilizada, será exclusivamente
  de servidor e nunca será exposta ao cliente.
- As permissões administrativas serão verificadas no backend; ocultar
  botões na interface não será considerado controle de acesso suficiente.
- O histórico será sempre associado à identidade autenticada.
- A aplicação deverá tratar sessão expirada, usuário bloqueado e falhas
  de autenticação sem revelar informações sensíveis.

### 14.6. Persistência e hospedagem do ChromaDB

A persistência local do ChromaDB funciona no ambiente de desenvolvimento
atual, mas não deve ser considerada automaticamente durável em uma
hospedagem gerenciada. O diretório local da aplicação poderá ser
reinicializado ou não oferecer persistência garantida entre implantações.

Antes da publicação, será necessário decidir e testar como os documentos
e vetores serão mantidos disponíveis. As alternativas incluem hospedar o
ChromaDB em ambiente com volume persistente ou migrar a camada vetorial
para um serviço gerenciado compatível. Nenhuma migração foi decidida ou
implementada nesta etapa.

### 14.7. Estrutura de código planejada

A organização abaixo é uma proposta para orientar a implementação. Os
arquivos ainda não devem ser considerados existentes:

```text
Assistente-Corporativo/
├── app.py
├── pages/
│   └── admin.py
├── src/
│   ├── config.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── retriever.py
│   ├── reranker.py
│   ├── generator.py
│   ├── prompts.py
│   ├── graph.py
│   ├── auth.py
│   ├── database.py
│   ├── users.py
│   └── history.py
├── chunks/
├── database/
│   └── chroma_db/
├── .streamlit/
│   └── secrets.toml       # configuração local; não versionar
├── .env                   # configuração local; não versionar
├── .gitignore
├── requirements.txt
└── README.md
```

Os módulos de autenticação, banco relacional, usuários e histórico serão
introduzidos gradualmente. A interface RAG existente deverá ser preservada
durante essa evolução.

### 14.8. Plano de implementação

- [ ] Validar a arquitetura de autenticação e a criação controlada do
  primeiro administrador.
- [ ] Criar o projeto PostgreSQL/Supabase e configurar os Secrets.
- [ ] Definir e criar as tabelas de perfis, conversas, mensagens e logs.
- [ ] Implementar autenticação e autorização no backend.
- [ ] Implementar cadastro, bloqueio e reativação de usuários pelo
  administrador.
- [ ] Integrar o histórico persistente, isolado por usuário.
- [ ] Adaptar o `app.py` para exigir login sem remover os recursos atuais
  da interface.
- [ ] Definir e validar a persistência do ChromaDB/documentos no ambiente
  de hospedagem.
- [ ] Preparar a implantação pública e configurar as variáveis secretas.
- [ ] Executar testes de acesso anônimo, usuário comum, administrador,
  isolamento de histórico, sessão expirada e usuário bloqueado.
- [ ] Validar a demonstração publicada e atualizar as instruções de
  instalação e operação.

**Status da Etapa 9 em 04/12/2026:** requisitos de cadastro e hospedagem
definidos; arquitetura inicial documentada; implementação ainda não
iniciada. As escolhas de serviço e persistência deverão ser confirmadas
por testes antes da publicação.


