# Assistente Corporativo — RAG


## 1. Sobre o projeto


Este projeto consiste no desenvolvimento de um assistente corporativo baseado em **RAG (Retrieval-Augmented Generation)**, com o objetivo de responder a dúvidas de colaboradores sobre a política de viagens e despesas corporativas de uma empresa fictícia.


A solução utiliza os documentos disponibilizados como fonte de conhecimento. A proposta é recuperar os documentos mais relevantes para cada pergunta e, posteriormente, utilizar essas informações como contexto para gerar respostas fundamentadas na documentação.


O desenvolvimento está sendo realizado em etapas, desde a preparação e indexação dos documentos até a recuperação semântica, o reranking, a geração de respostas e a orquestração do fluxo com LangGraph.


> **Status do projeto:** as etapas 1 a 6 tiveram sua implementação inicial concluída. A etapa 7 iniciou a avaliação do sistema e já conta com testes de recuperação e experimentos semânticos. Os resultados identificaram limitações no reranking, no threshold e na cobertura da base documental; os ajustes ainda serão avaliados.


## 2. Tecnologias utilizadas


| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto |
| Sentence Transformers | Geração de embeddings e reranking |
| `intfloat/multilingual-e5-small` | Modelo de embeddings semânticos |
| ChromaDB | Banco de dados vetorial com armazenamento persistente |
| `BAAI/bge-reranker-v2-m3` | Modelo Cross-Encoder para reranking |
| Google Gemini | Modelo de linguagem para geração das respostas |
| LangGraph | Orquestração do fluxo de recuperação, reranking e geração |
| Git e GitHub | Controle de versão e disponibilização do projeto |


## 3. Desenvolvimento


### Etapa 1 — Entendimento do problema e definição da solução


O primeiro passo foi compreender o objetivo do desafio e definir como a arquitetura RAG poderia ser aplicada ao cenário proposto.


O assistente deverá responder às perguntas dos colaboradores utilizando as informações presentes na política de viagens corporativas.


A arquitetura RAG foi escolhida porque permite consultar uma base documental externa ao modelo de linguagem. Dessa forma, as respostas podem ser construídas a partir de informações recuperadas dos documentos, reduzindo o risco de respostas inventadas ou sem fundamentação.


O fluxo geral planejado contempla:


1\. O usuário envia uma pergunta.

2\. A pergunta é transformada em um embedding.

3\. O banco vetorial recupera documentos semanticamente relacionados.

4\. Os documentos recuperados passam por uma etapa de reranking.

5\. Os documentos mais relevantes são utilizados como contexto para o modelo de linguagem.

6\. O modelo gera uma resposta fundamentada na documentação.


**Decisão importante:** os arquivos de chunks foram fornecidos pelo desafio. Portanto, não foi necessário implementar uma etapa de divisão dos documentos (*chunking*). Os arquivos disponibilizados são utilizados diretamente.


### Etapa 2 — Indexação dos documentos


Nesta etapa foi implementado o processo de ingestão dos documentos, responsável por preparar os textos e armazenar seus embeddings em um banco de dados vetorial.


#### 2.1. Modelo de embeddings


Foi escolhido o modelo `intfloat/multilingual-e5-small`.


A escolha considera a necessidade de trabalhar com perguntas e documentos em português, utilizando representações vetoriais para identificar semelhanças semânticas entre os textos.


Os embeddings são gerados por meio da biblioteca Sentence Transformers. No arquivo `src/embeddings.py`, foi criada a função `generate_embeddings()`, responsável por transformar os textos em vetores numéricos. Também foi utilizada a opção `normalize_embeddings=True`, que normaliza os vetores gerados.


O modelo utiliza prefixos específicos para diferenciar os tipos de texto:


- `passage:` para os documentos que serão indexados.

- `query:` para as perguntas realizadas pelo usuário.


#### 2.2. Banco de dados vetorial


Foi escolhido o **ChromaDB**, utilizando armazenamento persistente em disco. Essa escolha permite manter os documentos e seus embeddings armazenados localmente, sem depender de um serviço externo para consultar a base vetorial.


- Diretório do banco: `database/chroma_db`

- Nome da coleção: `assistente_corporativo`

- Métrica de comparação: distância por cosseno (`cosine`)


#### 2.3. Processo de ingestão


Foi criado o arquivo `src/ingest.py`, responsável por executar a indexação dos documentos.


O processo realiza as seguintes operações:


1\. Localiza os arquivos `.txt` disponíveis na pasta `chunks`.

2\. Lê o conteúdo de cada arquivo.

3\. Ignora arquivos vazios.

4\. Extrai identificadores e metadados a partir dos nomes dos arquivos.

5\. Adiciona o prefixo `passage:` aos textos utilizados na geração dos embeddings.

6\. Gera os embeddings utilizando o modelo escolhido.

7\. Conecta ao ChromaDB.

8\. Cria ou recupera a coleção.

9\. Armazena os documentos, vetores e metadados utilizando `upsert()`.


Os metadados armazenados incluem:


- `source`: nome do arquivo original.

- `title`: identificador e título extraídos do nome do arquivo.


O identificador do documento também é utilizado como ID no ChromaDB. Dessa forma, cada vetor permanece associado ao seu texto original e aos respectivos metadados.


**Comportamento do `upsert()`:** quando a ingestão é executada, novos IDs são inseridos e registros com IDs já existentes são atualizados. A execução não é automática nem monitora a pasta continuamente; é necessário executar novamente o processo de ingestão para incorporar alterações. A exclusão de um arquivo da pasta também não remove automaticamente seu registro do ChromaDB. Uma rotina de sincronização será considerada em uma evolução futura.


#### 2.4. Organização das configurações


A configuração dos diretórios e modelos foi centralizada no arquivo `src/config.py`.


Entre as configurações definidas estão o diretório raiz do projeto, o diretório dos chunks, o diretório do banco vetorial, o nome da coleção do ChromaDB e o modelo de embeddings.


Os caminhos são definidos utilizando `pathlib`, com base na localização do próprio arquivo de configuração. Isso evita depender de caminhos absolutos específicos da máquina utilizada para executar o projeto.


### Etapa 3 — Recuperação semântica (Retriever)


Após a indexação, foi implementado o mecanismo responsável por localizar os documentos mais relevantes para cada pergunta. Essa funcionalidade foi desenvolvida no arquivo `src/retriever.py`.


#### 3.1. Conexão com o banco vetorial


Foi criada a função `get_collection()`, responsável por conectar ao banco persistente do ChromaDB e recuperar a coleção já existente.


#### 3.2. Busca semântica


A função `search_documents()` recebe a pergunta do usuário e executa as seguintes operações:


1\. Conecta à coleção do ChromaDB.

2\. Adiciona o prefixo `query:` à pergunta.

3\. Gera o embedding da pergunta utilizando o mesmo modelo empregado na indexação.

4\. Executa a busca vetorial no ChromaDB.

5\. Retorna os documentos encontrados, seus identificadores, metadados e distâncias.


A quantidade de documentos retornados pode ser configurada pelo parâmetro `top_k`. Na implementação integrada ao fluxo, o Retriever é configurado para buscar inicialmente até 10 documentos.


A distância retornada pelo ChromaDB representa o grau de diferença entre os vetores. Na busca por distância, valores menores indicam maior proximidade semântica.


#### 3.3. Primeiro teste de recuperação


Foi utilizada uma pergunta que exige informações presentes em dois documentos diferentes:


**Pergunta:** “Quais são os limites financeiros para hospedagem e alimentação durante uma viagem corporativa?”


O resultado da busca semântica apresentou:


| Posição | Documento recuperado | Distância |
|---|---|---:|
| 1 | `006_alimentacao.txt` | 0,1019 |
| 2 | `005_hospedagem.txt` | 0,1063 |
| 3 | `002_solicitacao_de_viagens.txt` | 0,1082 |


O teste demonstrou que a busca semântica conseguiu recuperar os dois documentos necessários para responder à pergunta, mesmo estando separados em arquivos diferentes.


### Etapa 4 — Reranking dos documentos


Após implementar a recuperação semântica, foi adicionada uma etapa de **reranking**, com o objetivo de melhorar a ordenação dos documentos recuperados.


A busca vetorial identifica documentos semanticamente próximos da pergunta. Entretanto, proximidade vetorial não significa necessariamente que o documento seja o mais relevante para responder àquela pergunta específica. O reranking permite realizar uma segunda avaliação dos resultados, considerando conjuntamente a pergunta e o conteúdo de cada documento.


#### 4.1. Modelo Cross-Encoder


Foi escolhido o modelo `BAAI/bge-reranker-v2-m3`.


Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares formados por pergunta e documento. Diferentemente do modelo de embeddings, que representa os textos em vetores para permitir a busca semântica, o Cross-Encoder analisa diretamente cada par de textos e produz uma pontuação de relevância.


Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao documento em relação à pergunta. As pontuações do reranker são valores de relevância, não probabilidades.


#### 4.2. Implementação


Foi criado o arquivo `src/reranker.py`, contendo a função `rerank_documents()`.


Essa função recebe a pergunta do usuário, a lista de documentos recuperados pelo Retriever e a quantidade de documentos que deverão permanecer após a reordenação.


O processamento ocorre da seguinte maneira:


1\. Cria pares contendo a pergunta e cada documento recuperado.

2\. Envia os pares ao modelo Cross-Encoder.

3\. Obtém as pontuações de relevância.

4\. Ordena os documentos da maior para a menor pontuação.

5\. Retorna os documentos reordenados, acompanhados de suas pontuações.


#### 4.3. Integração com o Retriever


A função `search_and_rerank()` foi adicionada ao arquivo `src/retriever.py`. Ela integra as duas etapas:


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


Pergunta: “Quais são os limites financeiros para hospedagem e alimentação durante uma viagem corporativa?”


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `005_hospedagem.txt` | 0,7399 |
| 2 | `006_alimentacao.txt` | 0,3647 |
| 3 | `002_solicitacao_de_viagens.txt` | 0,0791 |


Os dois documentos necessários permaneceram nas primeiras posições. O reranking alterou a ordem inicial, colocando hospedagem antes de alimentação.


**Teste 2 — Pergunta específica sobre hospedagem**


Pergunta: “Qual é o limite de reembolso para hospedagem?”


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `005_hospedagem.txt` | 0,9995 |
| 2 | `006_alimentacao.txt` | 0,5152 |
| 3 | `007_transporte_terrestre.txt` | 0,0193 |


O documento específico sobre hospedagem foi corretamente classificado na primeira posição, com pontuação elevada.


**Teste 3 — Pergunta ampla sobre despesas reembolsáveis**


Pergunta: “Quais despesas podem ser reembolsadas durante uma viagem corporativa?”


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `006_alimentacao.txt` | 0,9968 |
| 2 | `007_transporte_terrestre.txt` | 0,9825 |
| 3 | `008_despesas_nao_reembolsaveis.txt` | 0,8881 |


O resultado demonstrou que documentos com restrições e despesas não reembolsáveis também podem ser relevantes para perguntas abrangentes sobre reembolso.


**Teste 4 — Pergunta sobre classe executiva**


Pergunta: “Posso comprar uma passagem aérea em classe executiva se o voo for muito longo?”


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `004_passagens_aereas.txt` | 0,8681 |
| 2 | `003_aprovacao_de_viagens.txt` | 0,0016 |
| 3 | `002_solicitacao_de_viagens.txt` | 0,0009 |


O documento sobre passagens aéreas foi corretamente identificado como o mais relevante para a pergunta.


#### 4.5. Conclusão dos testes


Os testes demonstraram que o reranking conseguiu priorizar documentos diretamente relacionados às perguntas realizadas. Também foi possível observar que o reranking pode alterar a ordem dos documentos inicialmente recuperados, que perguntas específicas tendem a destacar o documento que trata diretamente do assunto, que perguntas abrangentes podem exigir documentos de diferentes categorias e que documentos que apresentam restrições também podem ser relevantes para responder a uma pergunta.


**Limitação:** o reranking somente consegue reordenar os documentos que foram recuperados inicialmente pelo Retriever. Portanto, se um documento importante não estiver entre os resultados da busca vetorial, o Cross-Encoder não conseguirá recuperá-lo por conta própria.


### Etapa 5 — Geração de respostas com LLM


Nesta etapa foi implementada a geração de respostas utilizando um modelo de linguagem, com os documentos recuperados e reordenados pelo RAG como contexto.


Foi criado o arquivo `src/generator.py`, responsável por preparar o contexto documental, enviar a pergunta e o contexto ao modelo de linguagem e retornar a resposta gerada.


A integração utiliza a biblioteca `google-genai` e o modelo Gemini configurado no projeto (`gemini-3.5-flash-lite`). A chave de API é obtida por variável de ambiente, mantendo a credencial fora do código-fonte.


A função `generate_answer()` recebe a pergunta e os documentos selecionados, monta o contexto com o conteúdo documental e solicita ao Gemini uma resposta fundamentada nesse material.


O objetivo é orientar o modelo a responder com base na documentação fornecida e a informar quando não encontrar a informação necessária no contexto.


**Teste realizado — Pergunta sobre classe executiva**


Pergunta: “A aquisição de passagens em classe executiva é permitida?”


Resposta gerada:


> A aquisição de passagens em classe executiva não é permitida, salvo mediante autorização excepcional e formal da diretoria.


Fonte indicada na resposta: `004_passagens_aereas.txt`.


O teste demonstrou a integração entre recuperação, reranking e geração de resposta fundamentada em um documento da base.


### Etapa 6 — Orquestração do fluxo com LangGraph


Após implementar separadamente a recuperação, o reranking e a geração de respostas, foi criado o arquivo `src/graph.py` para orquestrar essas etapas utilizando LangGraph.


#### 10.1. Estado compartilhado (GraphState)


Foi definido um estado compartilhado chamado `GraphState`, utilizando `TypedDict`. Ele organiza as informações que circulam entre os nós do grafo, incluindo:


- `query`: pergunta enviada pelo usuário.

- `retrieved_documents`: documentos recuperados pelo Retriever.

- `documents`: documentos após o reranking.

- `answer`: resposta produzida pelo Generator ou pelo nó de tratamento.


Cada nó recebe o estado atual e retorna um dicionário com os campos que devem ser atualizados. Dessa forma, os resultados de uma etapa ficam disponíveis para as etapas seguintes.


#### 10.2. Nós do grafo


A implementação inicial foi organizada em três nós principais:


| Nó | Responsabilidade |
|---|---|
| `retrieve` | Recupera documentos no ChromaDB por busca semântica. |
| `rerank` | Reordena os documentos recuperados utilizando o Cross-Encoder e seleciona os mais relevantes. |
| `generate` | Envia a pergunta e os documentos selecionados ao Gemini para gerar a resposta. |


A separação em três nós mantém cada responsabilidade independente, facilitando a leitura, os testes e a evolução do fluxo.


#### 10.3. Roteamento condicional baseado no score do Reranker


A implementação inicial verificava apenas se o Retriever havia retornado documentos. Os testes mostraram que o ChromaDB pode retornar os documentos mais próximos mesmo quando eles não possuem relação suficiente com a pergunta. Por isso, a existência de resultados não é um critério adequado, isoladamente, para decidir se o fluxo deve chamar o modelo de linguagem.


O roteamento foi evoluído para acontecer **após o Reranker**, quando os documentos já receberam pontuações de relevância do Cross-Encoder.


A função `route_after_rerank()` consulta os documentos armazenados no estado (`state["documents"]`), identifica o maior valor de `rerank_score` e compara esse valor com o limite configurado em `RERANKER_THRESHOLD`.


O threshold foi centralizado no arquivo `src/config.py`:


```python

RERANKER_THRESHOLD = 0.10

```


A regra implementada é:


- Se pelo menos um dos documentos selecionados tiver score maior ou igual a `0.10`, o fluxo segue para `generate`.

- Se não houver documentos após o reranking ou se o maior score ficar abaixo de `0.10`, o fluxo segue para `no_documents`.


O nó `no_documents_node()` retorna uma mensagem informando que não foram encontrados documentos relevantes para responder à pergunta.


O roteamento condicional é conectado ao workflow por meio de `add_conditional_edges()`, agora associado ao nó `rerank`.


**Observação:** o threshold `0.10` é um valor inicial definido a partir dos testes realizados nesta base. As pontuações do Cross-Encoder não representam probabilidades. O limite deverá ser reavaliado com um conjunto maior e mais variado de perguntas antes de ser considerado definitivo.


#### 6.4. Testes do roteamento condicional


Foram realizados testes para validar os dois caminhos do grafo após a alteração da lógica de roteamento.


**Teste 1 — Pergunta com informação disponível na base**


Pergunta: “A aquisição de passagens em classe executiva é permitida?”


O Retriever recuperou 10 documentos e o Reranker selecionou os três primeiros para a avaliação final:


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `004_passagens_aereas.txt` | 0,9997 |
| 2 | `003_aprovacao_de_viagens.txt` | 0,1356 |
| 3 | `007_transporte_terrestre.txt` | 0,0016 |


Como o maior score (`0,9997`) foi superior ao threshold (`0,10`), o fluxo seguiu para o Generator.


Resposta gerada:


> A aquisição de passagens em classe executiva não é permitida, salvo autorização excepcional e formal da diretoria.


Fonte indicada: `004_passagens_aereas.txt`.


**Resultado:** caminho `Retrieve → Rerank → Generate → END` executado conforme esperado.


**Teste 2 — Pergunta sem informação relacionada à base**


Pergunta: “Qual foi a receita da Apple em 2025?”


O Retriever também retornou 10 documentos, embora não fossem relacionados à pergunta. O Reranker apresentou os seguintes resultados:


| Posição | Documento | Score do reranker |
|---|---|---:|
| 1 | `011_analise_e_pagamento_dos_reembolsos.txt` | 0,0000 |
| 2 | `007_transporte_terrestre.txt` | 0,0000 |
| 3 | `006_alimentacao.txt` | 0,0000 |


Como o maior score (`0,0000`) ficou abaixo do threshold (`0,10`), o fluxo foi direcionado para `no_documents`, sem executar o Gemini.


Mensagem retornada:


> Não encontrei documentos relevantes na base de conhecimento para responder à sua pergunta.


**Resultado:** caminho `Retrieve → Rerank → No Documents → END` executado conforme esperado.


#### 6.5. Conclusão e pontos de atenção


Os testes confirmaram que o roteamento baseado no score do Reranker diferencia os dois cenários avaliados: perguntas com documentos relevantes seguem para a geração de respostas, enquanto perguntas sem contexto relevante são direcionadas ao nó de ausência de documentos.


O uso do maior score permite que a geração prossiga quando pelo menos um dos documentos selecionados atinge o limite definido. Entretanto, isso não garante que todos os aspectos de uma pergunta complexa estejam cobertos pelos documentos recuperados.


O threshold atual é experimental. A Etapa 7 amplia a avaliação com perguntas diretas, semânticas, parcialmente respondidas e sem informação suficiente na documentação. Os resultados dessa avaliação estão registrados na seção 7.


## 7. Etapa 7 — Testes avançados e avaliação do RAG

Nesta etapa, o objetivo foi avaliar o comportamento do sistema de ponta a ponta, observando separadamente a recuperação semântica, o reranking, a decisão baseada no threshold e a geração de respostas.

Os testes foram realizados com a base documental atual, composta por 15 arquivos TXT sobre a política de viagens corporativas. O threshold permaneceu em `0.10` durante os experimentos, sem alterações de configuração, para que os resultados fossem comparáveis.

### 7.1. Avaliação do Retriever

Foi criado um conjunto inicial de 15 perguntas, cada uma associada a um documento esperado. Para cada pergunta, o Retriever consultou os 10 documentos mais próximos (`top_k=10`).

| Indicador | Resultado |
|---|---:|
| Total de perguntas | 15 |
| Documentos esperados encontrados entre os 10 resultados | 15 |
| Documentos esperados não encontrados | 0 |
| Recuperação@10 | 100% |

O resultado indica que, nesse conjunto inicial, o Retriever conseguiu incluir o documento esperado entre os dez documentos recuperados para todas as perguntas.

A posição do documento esperado variou: em alguns casos apareceu nas primeiras posições e, em outros, mais abaixo. Um exemplo foi a pergunta sobre as obrigações do colaborador durante uma viagem, cujo documento específico (`015_responsabilidades_do_colaborador.txt`) apareceu na 4ª posição.

**Limitação da métrica:** a recuperação@10 de 100% vale somente para as 15 perguntas utilizadas nesse teste. Ela não representa uma garantia de desempenho para qualquer pergunta ou domínio.

### 7.2. Avaliação semântica do fluxo completo

Além das perguntas iniciais, foram executados cinco experimentos com formulações mais próximas de dúvidas que um colaborador poderia enviar ao assistente. Os resultados permitem observar o comportamento combinado do Retriever, do Reranker, do threshold e do Generator.

#### Experimento 1 — Obrigações do colaborador

**Pergunta:** “Quais são as obrigações do colaborador durante uma viagem?”

O Retriever encontrou o documento específico `015_responsabilidades_do_colaborador.txt` na 4ª posição. Entretanto, o Reranker selecionou outros documentos para o Top 3:

| Documento selecionado | Score |
|---|---:|
| `010_prazo_para_prestacao_de_contas.txt` | 0,8613 |
| `001_objetivo_e_abrangencia.txt` | 0,7949 |
| `012_adiantamento_de_despesas.txt` | 0,7668 |

O documento específico sobre responsabilidades ficou fora do Top 3. A resposta gerada utilizou informações sobre conduta profissional e prazo de prestação de contas, mas não contemplou todas as responsabilidades descritas no documento específico.

**Resultado:** o Retriever recuperou o documento necessário, mas o Reranker não o manteve entre os três documentos selecionados. O caso evidencia uma limitação na seleção de contexto para perguntas abrangentes.

#### Experimento 2 — Prestação de contas

**Pergunta:** “O que preciso fazer para não ter problemas com a prestação de contas?”

O Retriever encontrou documentos potencialmente relevantes, incluindo `008_despesas_nao_reembolsaveis.txt`, `010_prazo_para_prestacao_de_contas.txt`, `015_responsabilidades_do_colaborador.txt` e `009_comprovacao_das_despesas.txt`.

O Reranker selecionou:

| Documento selecionado | Score |
|---|---:|
| `015_responsabilidades_do_colaborador.txt` | 0,0342 |
| `010_prazo_para_prestacao_de_contas.txt` | 0,0077 |
| `014_viagens_emergenciais.txt` | 0,0022 |

Como o maior score ficou abaixo do threshold de `0.10`, o LangGraph encaminhou a execução para `no_documents`, sem chamar o Gemini.

**Resultado:** havia documentos relevantes entre os resultados do Retriever, mas a seleção do Reranker e o critério de threshold impediram a geração da resposta.

#### Experimento 3 — Antecedência da viagem

**Pergunta:** “Posso marcar minha viagem para daqui a três dias?”

O Retriever recuperou `002_solicitacao_de_viagens.txt` e `014_viagens_emergenciais.txt`, documentos importantes para analisar a regra geral de antecedência e suas exceções.

O Reranker selecionou:

| Documento selecionado | Score |
|---|---:|
| `002_solicitacao_de_viagens.txt` | 0,0390 |
| `014_viagens_emergenciais.txt` | 0,0190 |
| `012_adiantamento_de_despesas.txt` | 0,0057 |

O documento sobre solicitação de viagens estabelece antecedência mínima de sete dias corridos. O documento sobre viagens emergenciais prevê exceção em situações excepcionais, mediante justificativa formal e aprovação do gestor.

Como o maior score foi inferior a `0.10`, o fluxo não chamou o Gemini.

**Resultado:** os documentos necessários foram recuperados e o documento principal foi priorizado pelo Reranker, mas o threshold bloqueou a geração.

#### Experimento 4 — Valor de hospedagem acima do limite

**Pergunta:** “Se meu hotel custar R$ 400 por noite, posso pedir reembolso?”

O Retriever colocou `005_hospedagem.txt` na primeira posição. O Reranker também o classificou em primeiro lugar:

| Documento selecionado | Score |
|---|---:|
| `005_hospedagem.txt` | 0,3502 |
| `006_alimentacao.txt` | 0,0788 |
| `009_comprovacao_das_despesas.txt` | 0,0741 |

O maior score superou o threshold de `0.10`, permitindo que o fluxo chamasse o Gemini.

**Resposta gerada:**

> Sim, você pode pedir o reembolso, mas há uma condição: como o valor de R$ 400,00 por diária excede o limite de R$ 350,00 estabelecido, essa despesa superior precisará ser previamente autorizada pela diretoria responsável.

**Resultado:** recuperação, reranking, roteamento e geração funcionaram conforme esperado. A resposta respeitou o limite de hospedagem e a exigência de autorização prévia.

#### Experimento 5 — Cancelamento de voo e compra de nova passagem

**Pergunta:** “Meu voo foi cancelado e precisei comprar outra passagem. Como devo proceder?”

O Retriever recuperou `004_passagens_aereas.txt` na 3ª posição. O Reranker selecionou:

| Documento selecionado | Score |
|---|---:|
| `004_passagens_aereas.txt` | 0,0212 |
| `013_devolucao_de_valores_nao_utilizados.txt` | 0,0039 |
| `012_adiantamento_de_despesas.txt` | 0,0030 |

O maior score ficou abaixo do threshold de `0.10`, e o fluxo foi encaminhado para `no_documents`.

A análise do conteúdo de `004_passagens_aereas.txt` mostrou que o documento aborda principalmente a aquisição de passagens e as regras sobre classe econômica e executiva. Ele não descreve o procedimento para cancelamento de voo ou compra emergencial de uma nova passagem.

**Resposta retornada:**

> Não encontrei documentos relevantes na base de conhecimento para responder à sua pergunta.

**Resultado:** o sistema não gerou uma orientação sem respaldo documental. O experimento também identificou uma lacuna de conteúdo na base de conhecimento: a política atual não descreve explicitamente como proceder nesse cenário.

### 7.3. Análise dos resultados

Os experimentos evidenciaram comportamentos diferentes em cada componente:

| Experimento | Retriever | Reranker / Threshold | Geração |
|---|---|---|---|
| Obrigações do colaborador | Encontrou o documento específico na 4ª posição | Documento específico ficou fora do Top 3 | Resposta parcial |
| Prestação de contas | Recuperou documentos relevantes | Maior score abaixo de 0,10 | Bloqueada |
| Viagem em três dias | Recuperou os documentos necessários | Documento principal em 1º, mas score abaixo de 0,10 | Bloqueada |
| Hotel de R$ 400 | Documento principal em 1º | Score acima de 0,10 | Resposta coerente |
| Voo cancelado | Recuperou documento relacionado ao tema, mas insuficiente | Score abaixo de 0,10 | Bloqueada |

Os resultados mostram que a recuperação de um documento relacionado ao assunto não garante, por si só, que ele contenha a informação necessária para responder à pergunta. Também mostram que o Reranker pode priorizar o documento correto em relação aos demais, mas ainda apresentar uma pontuação abaixo do threshold configurado.

As pontuações observadas são saídas do modelo Cross-Encoder com função de ativação Sigmoid. Elas não devem ser interpretadas como probabilidades de relevância ou de acerto. O threshold precisa ser avaliado empiricamente com exemplos positivos, negativos e parcialmente respondidos.

### 7.4. Conclusões e pontos de melhoria

A avaliação inicial permitiu identificar quatro pontos principais:

1. **Recuperação:** o Retriever apresentou recuperação@10 de 100% no conjunto inicial de 15 perguntas, mas a posição dos documentos relevantes variou.
2. **Reranking:** em perguntas abrangentes, documentos específicos podem ficar fora do Top 3, mesmo quando foram recuperados pelo Retriever.
3. **Threshold:** o valor de `0.10` permitiu a geração no teste de hospedagem, mas bloqueou perguntas para as quais havia documentos relevantes na base. Portanto, ainda precisa ser calibrado.
4. **Cobertura documental:** algumas perguntas não podem ser respondidas porque a documentação disponível não contém o procedimento solicitado. O sistema deve reconhecer essa ausência em vez de inventar uma resposta.

**Decisão para a próxima fase:** não alterar o threshold apenas para aumentar a quantidade de respostas geradas. Primeiro será necessário avaliar os exemplos em conjunto, verificar a seleção de documentos e definir critérios de relevância adequados para perguntas que dependem de múltiplas fontes.


### 7.5. Terceiro conjunto de testes — avaliação semântica com múltiplos documentos

Foi criado `tests/test_reranker_semantic.py` para avaliar perguntas abrangentes que podem exigir informações distribuídas em vários documentos.

**Diferença em relação aos testes anteriores**

| Teste | Perguntas | Objetivo | Métrica principal |
|---|---:|---|---|
| 1. `test_retrieval.py` | 15 | Verificar se o documento esperado aparece na busca inicial | Recuperação@10 |
| 2. `test_reranker.py` | 15 | Verificar se o documento esperado permanece entre os três primeiros | Hit Rate@3 e MRR@3 |
| 3. `test_reranker_semantic.py` | 5 | Avaliar perguntas amplas que dependem de vários documentos | Recall@10, Recall@3 e Recall@5 |

O primeiro teste avalia a inclusão do documento esperado na busca inicial. O segundo mede se o Reranker prioriza esse documento. O terceiro amplia a avaliação para conjuntos de documentos relevantes por pergunta, medindo a cobertura de informações distribuídas pela base.

#### 7.5.1. Matriz de relevância revisada

Na revisão da matriz, os documentos foram separados em **essenciais** (indispensáveis para responder adequadamente) e **complementares** (acrescentam contexto, mas não foram classificados como indispensáveis).

| Pergunta | Essenciais | Complementares |
|---|---|---|
| Como evitar problemas para receber meu reembolso? | 008, 009, 010, 011 | 015 |
| Quais regras devo observar antes de viajar? | 002, 003 | 001, 012 |
| Como funciona uma viagem de emergência? | 002, 003, 014 | Nenhum |
| Quais cuidados devo ter com as despesas da viagem? | 004, 005, 006, 007, 008, 009 | 015 |
| O que preciso fazer quando sobra dinheiro do adiantamento? | 012, 013 | Nenhum |
| **Total de associações pergunta-documento** | **17** | **4** |

A matriz representa o gabarito definido para este experimento. Antes de tratar os resultados como definitivos, é importante validar se cada classificação corresponde ao conteúdo integral dos documentos e à resposta esperada.

#### 7.5.2. Métricas utilizadas

- **Recall essencial:** proporção dos documentos essenciais recuperados.
- **Recall total:** proporção dos documentos essenciais e complementares recuperados.
- **Recall macro:** média aritmética do Recall individual de cada pergunta; cada pergunta tem o mesmo peso.
- **Recall global:** soma dos documentos encontrados dividida pela soma dos documentos esperados em todas as perguntas.

O Recall macro descreve o desempenho médio por pergunta. O Recall global considera o conjunto de associações pergunta-documento do gabarito.

#### 7.5.3. Resultados do Retriever — Top 10

| Indicador | Encontrados | Esperados | Recall global |
|---|---:|---:|---:|
| Essenciais | 14 | 17 | 82,35% |
| Essenciais + complementares | 18 | 21 | 85,71% |

O Recall macro foi de 90,00% para os documentos essenciais e 91,43% para o conjunto total.

Na pergunta sobre cuidados com despesas da viagem, o Retriever encontrou somente 3 dos 6 documentos essenciais entre os dez primeiros. Passagens aéreas, hospedagem e comprovação das despesas ficaram fora do Top 10 nessa consulta.

#### 7.5.4. Resultados do Reranker — Top 3 e Top 5

O Reranker recebeu os mesmos dez candidatos do Retriever e foi avaliado mantendo três ou cinco documentos.

**Recall global**

| Indicador | Top 3 | Top 5 |
|---|---:|---:|
| Essenciais | 47,06% (8/17) | 58,82% (10/17) |
| Essenciais + complementares | 38,10% (8/21) | 61,90% (13/21) |

**Recall macro**

| Indicador | Top 3 | Top 5 |
|---|---:|---:|
| Essenciais | 63,33% | 73,33% |
| Essenciais + complementares | 51,33% | 74,86% |

Neste conjunto, o Top 5 aumentou o Recall macro em 10,00 pontos percentuais para documentos essenciais e 23,52 pontos percentuais para o conjunto total. Isso indica maior cobertura neste experimento, mas não prova que Top 5 sempre produzirá respostas melhores. A qualidade da resposta e a latência também precisam ser avaliadas.

#### 7.5.5. Comparação com a avaliação semântica inicial

Os resultados totais permaneceram iguais porque a revisão não acrescentou nem removeu documentos do gabarito: apenas classificou os mesmos 21 itens como essenciais ou complementares.

| Indicador global | Avaliação inicial | Matriz revisada — Recall total |
|---|---:|---:|
| Retriever Top 10 | 85,71% | 85,71% |
| Reranker Top 3 | 38,10% | 38,10% |
| Reranker Top 5 | 61,90% | 61,90% |

A novidade é a análise separada dos documentos essenciais. A permanência do Recall total é esperada e não significa que a atualização do script deixou de funcionar.

#### 7.5.6. Principais observações

1. O Retriever não recuperou todos os documentos essenciais em todas as perguntas; a pergunta sobre despesas de viagem apresentou a principal falha.
2. O Reranker somente reordena os candidatos recebidos. Não consegue recuperar documentos que ficaram fora do resultado inicial do Retriever.
3. O Top 5 preservou mais documentos relevantes do que o Top 3 neste conjunto.
4. A separação entre essenciais e complementares permite distinguir a recuperação do conteúdo indispensável da recuperação de informações adicionais.
5. As métricas avaliam recuperação de documentos, não a correção ou a completude da resposta final do Generator.

### 7.6. Revisão de `embeddings.py` e `ingest.py`

Foi feita uma revisão dos arquivos enviados.

**`embeddings.py`**
- Carrega `SentenceTransformer` usando o modelo definido em `EMBEDDING_MODEL`.
- Mantém o modelo carregado no módulo.
- A função `generate_embeddings()` transforma uma lista de textos em vetores.
- Utiliza `normalize_embeddings=True`.
- Não acrescenta prefixos por conta própria: recebe os textos já preparados pelo módulo chamador.

**`ingest.py`**
- Localiza os arquivos TXT em `chunks`, lê e valida o conteúdo.
- Usa o nome do arquivo como ID e grava `source` e `title` nos metadados.
- Acrescenta `passage:` antes de gerar os embeddings dos documentos.
- Armazena textos, vetores e metadados no ChromaDB, configurado com distância cosseno.
- Utiliza `upsert()`, que insere novos IDs ou atualiza IDs existentes.

Na implementação do Retriever documentada neste README, a pergunta recebe o prefixo `query:` antes da geração do embedding. Assim, os prefixos específicos do E5 são aplicados em pontos diferentes: `passage:` na ingestão e `query:` na consulta.

**Pontos de atenção:** `upsert()` não remove automaticamente registros de arquivos que tenham sido excluídos da pasta `chunks`. Se o conteúdo dos arquivos mudar, a ingestão precisa ser executada novamente. A revisão desses dois arquivos, isoladamente, não demonstra que a preparação dos embeddings seja a causa da falha na pergunta abrangente.

### 7.7. Próximo teste — diagnóstico de formulações do Retriever

Foi preparado o teste isolado `tests/test_retrieval_diagnostico.py` para investigar por que a pergunta “Quais cuidados devo ter com as despesas da viagem?” não recuperou `004_passagens_aereas.txt`, `005_hospedagem.txt` e `009_comprovacao_das_despesas.txt` entre os dez primeiros.

O teste compara quatro formulações:

| Identificação | Pergunta |
|---|---|
| A — Original | Quais cuidados devo ter com as despesas da viagem? |
| B — Categorias explícitas | Quais são as regras para passagens aéreas, hospedagem e comprovação de despesas? |
| C — Regras e limites | Quais são os limites e as regras para gastos durante viagens corporativas? |
| D — Ações concretas | Como devo comprar passagens, reservar hotéis e comprovar os gastos da viagem? |

Também executa três consultas específicas de controle: uma sobre passagens aéreas, uma sobre hospedagem e uma sobre comprovantes de despesas.

Para cada consulta, o script exibe os dez documentos recuperados, as distâncias e a posição dos documentos investigados. Na configuração atual do ChromaDB, distâncias cosseno menores indicam maior proximidade vetorial.

Se um documento aparecer nas consultas específicas, mas não nas abrangentes, a amplitude ou a formulação da pergunta pode estar contribuindo para a falha. Se ele também não aparecer na consulta específica, será necessário investigar a indexação e a correspondência entre o conteúdo armazenado e os arquivos atuais.

O diagnóstico é somente de leitura: não altera os modelos, os arquivos principais, o threshold nem os registros do ChromaDB.

### 7.8. Próximas atividades e justificativas

| Atividade | Por que será feita |
|---|---|
| Executar o diagnóstico de formulações | Verificar se a recuperação muda conforme a pergunta é formulada. |
| Inspecionar documentos e metadados da coleção | Confirmar que o ChromaDB contém os textos e as origens esperados. |
| Avaliar estratégias de recuperação | Considerar busca híbrida, expansão de consulta ou múltiplas consultas somente após observar os resultados. |
| Investigar o Reranker | Verificar se documentos relevantes que chegam como candidatos são rebaixados. |
| Calibrar o threshold | Usar perguntas respondíveis, parcialmente respondíveis e fora do escopo. |
| Avaliar o Generator | Medir correção, cobertura e fidelidade das respostas às fontes. |
| Medir latência | Separar os tempos de embedding, Retriever, Reranker, LangGraph e Gemini. |

A sequência evita alterações prematuras: primeiro identificar a origem das falhas de recuperação; depois testar uma mudança de cada vez e comparar os resultados.


## 8. Arquitetura atual do LangGraph**


O fluxo executa a recuperação semântica e o reranking antes de tomar uma decisão condicional. A decisão considera o maior score entre os documentos selecionados pelo Reranker e o threshold configurado em `RERANKER_THRESHOLD`.


```mermaid

flowchart TD

    A([START]) --> B[Retrieve - ChromaDB]

    B --> C[Rerank - Cross Encoder]

    C --> D{Maior score >= 0.10?}

    D -->|Sim| E[Generate - Gemini]

    E --> F([END])

    D -->|Não| G[No Documents]

    G --> F

```


O LangGraph coordena os nós por meio do estado compartilhado (`GraphState`). O Retriever atualiza `retrieved_documents`, o Reranker atualiza `documents` com os scores e metadados, e o nó escolhido pelo roteamento atualiza `answer`.


> **Observação:** o threshold de `0.10` é experimental e foi validado inicialmente com os dois cenários documentados na seção 6.4. Ele deverá ser reavaliado em uma bateria mais ampla de testes.


## 9. Estrutura atual do projeto


A estrutura lógica implementada até o momento é:


```text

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

├── src/

│   ├── config.py

│   ├── embeddings.py

│   ├── ingest.py

│   ├── retriever.py

│   ├── reranker.py

│   ├── generator.py

│   └── graph.py

│

├── .env                  # Credenciais locais; não versionar

├── .gitignore

├── README.md

├── README_DESAFIO.md

└── requirements.txt

```


O diretório `database/chroma_db` é criado durante a execução da ingestão, caso ainda não exista. O arquivo `.env` deve permanecer fora do repositório; as credenciais não devem ser publicadas no GitHub.



### Diretório de testes

```text
tests/
├── test_retrieval.py
├── test_reranker.py
├── test_reranker_semantic.py
└── test_retrieval_diagnostico.py
```

Os três primeiros scripts avaliam recuperação, reranking e cobertura semântica. O último é um diagnóstico exploratório e não altera o fluxo principal.


## 10. Como executar


Os comandos abaixo devem ser executados a partir da raiz do projeto, com o ambiente virtual ativado e as dependências instaladas.


### 10.1. Executar a ingestão dos documentos


```bash

python -m src.ingest

```


A ingestão deve ser executada quando for necessário inserir ou atualizar documentos na base vetorial.


### 10.2. Executar o teste de recuperação e reranking


```bash

python -m src.retriever

```


### 10.3. Executar o fluxo completo com LangGraph


```bash

python -m src.graph

```


A execução do fluxo utiliza a chave de API do Gemini configurada no ambiente. A primeira execução poderá levar mais tempo devido ao carregamento dos modelos.


## 11. Próximas etapas


- [ ] **Diagnóstico do Retriever:** executar `tests/test_retrieval_diagnostico.py` e comparar formulações abrangentes com consultas específicas.
- [ ] **Inspeção da coleção:** confirmar se os documentos e metadados do ChromaDB correspondem aos arquivos atuais em `chunks`.
- [ ] **Avaliação de estratégias de recuperação:** após o diagnóstico, considerar busca híbrida, expansão de consulta ou múltiplas consultas.
- [ ] **Investigação do Reranker:** avaliar se documentos relevantes presentes entre os candidatos são rebaixados.
- [ ] **Calibração do threshold:** usar exemplos respondíveis, parcialmente respondíveis e fora do escopo.
- [ ] **Avaliação do Generator:** medir correção, cobertura e fidelidade das respostas às fontes.
- [ ] **Medição de latência:** separar o tempo de embedding, Retriever, Reranker, LangGraph e Gemini.
- [ ] **Interface web:** criar uma interface com Streamlit para permitir que o usuário envie perguntas pelo navegador e visualize as respostas e respectivas fontes.
- [ ] **Melhoria da ingestão:** avaliar sincronização de documentos novos, alterados e removidos.
- [ ] **Finalização:** revisar o código, documentar a instalação e execução completas e disponibilizar a versão final no GitHub.


## 12. Documentação do desafio


O arquivo [`README_DESAFIO.md`](README_DESAFIO.md) mantém os requisitos originais do desafio, preservados separadamente da documentação de implementação deste projeto.
