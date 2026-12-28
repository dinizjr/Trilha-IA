# Documentação Detalhada - Assistente Corporativo RAG

Este documento reúne a documentação técnica completa do Assistente
Corporativo RAG, apresentando em detalhes sua arquitetura,
implementação, componentes, decisões técnicas, configurações,
integrações e evolução do desenvolvimento. Seu objetivo é registrar o
funcionamento da solução e fornecer uma referência técnica para
compreender, manter e dar continuidade ao projeto.

## Navegação pela documentação

> **Visão geral:** [README.md](README.md) --- resumo do projeto para
> leitura rápida.\
> **Documentação de testes:**
> [DOCUMENTACAO_TESTES.md](DOCUMENTACAO_TESTES.md) --- metodologia,
> experimentos, métricas, diagnósticos e resultados de validação.\
> **Documentação original do desafio:**
> [README_DESAFIO.md](README_DESAFIO.md) --- enunciado, requisitos e
> exemplos fornecidos para o desafio.

  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Índice hierárquico dos capítulos e                                                                  subseções, com acesso direto aos títulos correspondentes.
  --------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------
  Python                                                                                              Linguagem principal do projeto

  Sentence Transformers                                                                               Geração de embeddings e reranking

  `intfloat/multilingual-e5-small`                                                                    Modelo de embeddings semânticos

  ChromaDB                                                                                            Banco de dados vetorial com armazenamento persistente

  `BAAI/bge-reranker-v2-m3`                                                                           Modelo Cross-Encoder para reranking

  Google Gemini                                                                                       Modelo de linguagem para geração das respostas

  LangGraph                                                                                           Orquestração do fluxo de recuperação, reranking e geração

  Streamlit                                                                                           Interface web da aplicação

  Git e GitHub                                                                                        Controle de versão e disponibilização do projeto
                                                                                                      erárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  id="etapa-1-definicao-da-solucao"\> \# 3.1. Etapa 1 - Entendimento do pr                            `</a>`{=html} oblema e definição da solução
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  primeiro passo foi compreender o ob quitetura RAG poderia ser aplicada                              jetivo do desafio e definir como a ao cenário proposto.

  assistente deverá responder às perg informações presentes na política                               untas dos colaboradores utilizando de viagens corporativas.

  arquitetura RAG foi escolhida porqu cumental externa ao modelo de lingu dem ser construídas a       e permite consultar uma base agem. Dessa forma, as respostas ormações recuperadas dos ostas
  partir de inf cumentos, reduzindo o risco de resp ndamentação.                                      inventadas ou sem

  fluxo geral planejado contempla:                                                                    

  . O usuário envia uma pergunta.                                                                     

  . A pergunta é transformada em um e                                                                 mbedding.

  . O banco vetorial recupera documen                                                                 tos semanticamente relacionados.

  . Os documentos recuperados passam                                                                  por uma etapa de reranking.

  . Os documentos mais relevantes são delo de linguagem.                                              utilizados como contexto para o

  . O modelo gera uma resposta fundam                                                                 entada na documentação.

  Decisão importante:\*\* os arquivos d safio. Portanto, não foi necessário s documentos              e chunks foram fornecidos pelo implementar uma etapa de divisão vos disponibilizados são utilizados
  (*chunking*). Os arqui retamente.                                                                   

  id="etapa-2-indexacao-dos-document \# 3.2. Etapa 2 - Indexação dos docu                             os"\>`</a>`{=html} mentos
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  sta etapa foi implementado o proces sponsável por preparar os textos e nco de dados vetorial.       so de ingestão dos documentos, armazenar seus embeddings em um

  \## 3.2.1. Modelo de embeddings \[📖\]                                                              (#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  i escolhido o modelo \`intfloat/mult                                                                ilingual-e5-small\`.

  escolha considera a necessidade de cumentos em português, utilizando r entificar semelhanças        trabalhar com perguntas e epresentações vetoriais para tre os textos.
  semânticas en                                                                                       

  embeddings são gerados por meio da arquivo `src/embeddings.py`, foi c                               biblioteca Sentence Transformers. riada a função por transformar os textos em da a opção aliza os
  enerate_embeddings()`, responsável tores numéricos. Também foi utiliza ormalize_embeddings=True`,   vetores gerados.
  que norm                                                                                            

  modelo utiliza prefixos específicos xto:                                                            para diferenciar os tipos de

  `passage:` para os documentos que s                                                                 erão indexados.

  `query:` para as perguntas realizad                                                                 as pelo usuário.

  \## 3.2.2. Banco de dados vetorial \[                                                               📖\](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  i escolhido o **ChromaDB**, utiliza sco. Essa escolha permite manter os mazenados localmente, sem   ndo armazenamento persistente em documentos e seus embeddings de um serviço externo para
  depender nsultar a base vetorial.                                                                   

  Diretório do banco: \`database/chrom                                                                a_db\`

  Nome da coleção: \`assistente_corpor                                                                ativo\`

  Métrica de comparação: distância po                                                                 r cosseno (`cosine`)

  \## 3.2.3. Processo de ingestão \[📖\]                                                              (#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  i criado o arquivo `src/ingest.py`, dexação dos documentos.                                         responsável por executar a

  processo realiza as seguintes opera                                                                 ções:

  . Localiza os arquivos `.txt` dispo                                                                 níveis na pasta `chunks`.

  . Lê o conteúdo de cada arquivo.                                                                    

  . Ignora arquivos vazios.                                                                           

  . Extrai identificadores e metadado                                                                 s a partir dos nomes dos arquivos.

  . Adiciona o prefixo `passage:` aos beddings.                                                       textos utilizados na geração dos

  . Gera os embeddings utilizando o m                                                                 odelo escolhido.

  . Conecta ao ChromaDB.                                                                              

  . Cria ou recupera a coleção.                                                                       

  . Armazena os documentos, vetores e                                                                 metadados utilizando `upsert()`.

  metadados armazenados incluem:                                                                      

  `source`: nome do arquivo original.                                                                 

  `title`: identificador e título ext                                                                 raídos do nome do arquivo.

  identificador do documento também é ssa forma, cada vetor permanece ass spectivos metadados.        utilizado como ID no ChromaDB. ociado ao seu texto original e aos

  Comportamento do `upsert()`:\*\* quan s são inseridos e registros com IDs ecução não é automática   do a ingestão é executada, novos já existentes são atualizados. A a a pasta continuamente; é sso de
  nem monitor cessário executar novamente o proce terações. A exclusão de um arquivo tomaticamente    ingestão para incorporar da pasta também não remove aDB. Uma rotina de sincronização ra.
  seu registro do Chrom rá considerada em uma evolução futu                                           

  \## 3.2.4. Organização das configura                                                                ções
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  configuração dos diretórios e model rc/config.py\`.                                                 os foi centralizada no arquivo

  tre as configurações definidas estã retório dos chunks, o diretório do ChromaDB e o modelo de       o o diretório raiz do projeto, o banco vetorial, o nome da coleção
  embeddings.                                                                                         

  caminhos são definidos utilizando próprio arquivo de configuração. I solutos específicos da máquina `pathlib`, com base na localização sso evita depender de caminhos izada para executar o projeto.
  util                                                                                                

  id="etapa-3-recuperacao-semantica- \# 3.3. Etapa 3 - Recuperação semânt                             retriever"\>`</a>`{=html} ica (Retriever)
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  ós a indexação, foi implementado o documentos mais relevantes para ca i desenvolvida no arquivo     mecanismo responsável por localizar da pergunta. Essa funcionalidade iever.py\`.
  \`src/retr                                                                                          

  \## 3.3.1. Conexão com o banco vetor                                                                ial
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  i criada a função \`get_collection() nco persistente do ChromaDB e recup                            \`, responsável por conectar ao erar a coleção já existente.

  \## 3.3.2. Busca semântica \[📖\](#índ                                                              ice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  função `search_documents()` recebe guintes operações:                                               a pergunta do usuário e executa as

  . Conecta à coleção do ChromaDB.                                                                    

  . Adiciona o prefixo `query:` à per                                                                 gunta.

  . Gera o embedding da pergunta util dexação.                                                        izando o mesmo modelo empregado na

  . Executa a busca vetorial no Chrom                                                                 aDB.

  . Retorna os documentos encontrados stâncias.                                                       , seus identificadores, metadados e

  quantidade de documentos retornados râmetro `top_k`. Na implementação i nfigurado para buscar       pode ser configurada pelo ntegrada ao fluxo, o Retriever é até 10 documentos.
  inicialmente                                                                                        

  distância retornada pelo ChromaDB r vetores. Na busca por distância, v oximidade semântica.         epresenta o grau de diferença entre alores menores indicam maior

  \## 3.3.3. Primeiro teste de recuper                                                                ação
                                                                                                      [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  i utilizada uma pergunta que exige cumentos diferentes:                                             informações presentes em dois

  Pergunta:\*\* "Quais são os limites f imentação durante uma viagem corpor                           inanceiros para hospedagem e ativa?"

  resultado da busca semântica aprese                                                                 ntou:

  Posição Documento recuperado                                                                        Distância
  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

1 `006_alimentacao.txt` 0,1019 2 `005_hospedagem.txt` 0,1063 3
`002_solicitacao_de_viagens.txt` 0,1082

O teste demonstrou que a busca semântica conseguiu recuperar os dois
documentos necessários para responder à pergunta, mesmo estando
separados em arquivos diferentes.

`<a id="etapa-4-reranking-dos-documentos">`{=html}`</a>`{=html} \###
3.4. Etapa 4 - Reranking dos documentos
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após implementar a recuperação semântica, foi adicionada uma etapa de
**reranking**, com o objetivo de melhorar a ordenação dos documentos
recuperados.

A busca vetorial identifica documentos semanticamente próximos da
pergunta. Entretanto, proximidade vetorial não significa necessariamente
que o documento seja o mais relevante para responder àquela pergunta
específica. O reranking permite realizar uma segunda avaliação dos
resultados, considerando conjuntamente a pergunta e o conteúdo de cada
documento.

#### 3.4.1. Modelo Cross-Encoder [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi escolhido o modelo `BAAI/bge-reranker-v2-m3`.

Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares
formados por pergunta e documento. Diferentemente do modelo de
embeddings, que representa os textos em vetores para permitir a busca
semântica, o Cross-Encoder analisa diretamente cada par de textos e
produz uma pontuação de relevância.

Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao
documento em relação à pergunta. As pontuações do reranker são valores
de relevância, não probabilidades.

#### 3.4.2. Implementação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

#### 3.4.3. Integração com o Retriever [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A função `search_and_rerank()` foi adicionada ao arquivo
`src/retriever.py`. Ela integra as duas etapas:

-   **Retriever:** realiza a busca semântica no ChromaDB.

-   **Reranker:** reavalia e reordena os documentos encontrados.

Foram definidos dois parâmetros: Parâmetro Valor utilizado Finalidade
-------------------- --------------------------- --------------------
`retriever_top_k` 10 Quantidade inicial de documentos recuperados pelo
ChromaDB

`reranker_top_k` 3 (configuração inicial dos Quantidade final de testes)
documentos após o reranking Assim, primeiro são recuperados até 10
documentos pela busca vetorial. Em seguida, o Cross-Encoder reordena os
resultados. A avaliação comparou a seleção final de 3 e 5 documentos;
após os testes, foi escolhida a configuração Retriever Top 10 + Reranker
Top 5 como candidata para a versão V1. A sincronização desse valor no
fluxo integrado do LangGraph ainda deve ser conferida no código.

A função também preserva os metadados e as distâncias originais do
ChromaDB, permitindo comparar os resultados das duas etapas.

#### 3.4.4. Testes realizados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram executados testes com perguntas de diferentes características para
verificar o comportamento do reranking.

**Teste 1 - Pergunta que exige múltiplos documentos**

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

**Teste 2 - Pergunta específica sobre hospedagem**

Pergunta: "Qual é o limite de reembolso para hospedagem?"

  Posição   Documento                          Score do reranker
  --------- -------------------------------- -------------------
  1         `005_hospedagem.txt`                          0,9995
  2         `006_alimentacao.txt`                         0,5152
  3         `007_transporte_terrestre.txt`                0,0193

O documento específico sobre hospedagem foi corretamente classificado na
primeira posição, com pontuação elevada.

**Teste 3 - Pergunta ampla sobre despesas reembolsáveis**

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

**Teste 4 - Pergunta sobre classe executiva**

Pergunta: "Posso comprar uma passagem aérea em classe executiva se o voo
for muito longo?"

  Posição   Documento                            Score do reranker
  --------- ---------------------------------- -------------------
  1         `004_passagens_aereas.txt`                      0,8681
  2         `003_aprovacao_de_viagens.txt`                  0,0016
  3         `002_solicitacao_de_viagens.txt`                0,0009

O documento sobre passagens aéreas foi corretamente identificado como o
mais relevante para a pergunta.

#### 3.4.5. Conclusão dos testes [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

`<a id="etapa-5-geracao-de-respostas-com-llm">`{=html}`</a>`{=html} \###
3.5. Etapa 5 - Geração de respostas com LLM
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

**Teste realizado - Pergunta sobre classe executiva**

Pergunta: "A aquisição de passagens em classe executiva é permitida?"

Resposta gerada:

> A aquisição de passagens em classe executiva não é permitida, salvo
> mediante autorização excepcional e formal da diretoria.

Fonte indicada na resposta: `004_passagens_aereas.txt`.

O teste demonstrou a integração entre recuperação, reranking e geração
de resposta fundamentada em um documento da base.

`<a id="etapa-6-orquestracao-do-fluxo-com-langgraph">`{=html}`</a>`{=html}
\### 3.6. Etapa 6 - Orquestração do fluxo com LangGraph
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após implementar separadamente a recuperação, o reranking e a geração de
respostas, foi criado o arquivo `src/graph.py` para orquestrar essas
etapas utilizando LangGraph. O grafo integrado é utilizado pela
interface Streamlit por meio da chamada `rag_graph.invoke()`.

#### 3.6.1. Estado compartilhado (GraphState) [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

#### 3.6.2. Nós do grafo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implementação inicial foi organizada em três nós principais: Nó
Responsabilidade ----------------------------------
---------------------------------- `retrieve` Recupera documentos no
ChromaDB por busca semântica.

`rerank` Reordena os documentos recuperados utilizando o Cross-Encoder e
seleciona os mais relevantes.

`generate` Envia a pergunta e os documentos selecionados ao Gemini para
gerar a resposta. A separação em três nós mantém cada responsabilidade
independente, facilitando a leitura, os testes e a evolução do fluxo.

#### 3.6.3. Roteamento condicional baseado no score do Reranker [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

#### 3.6.4. Testes do roteamento condicional [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram realizados testes para validar os dois caminhos do grafo após a
alteração da lógica de roteamento.

**Teste 1 - Pergunta com informação disponível na base**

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

**Teste 2 - Pergunta sem informação relacionada à base**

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

#### 3.6.5. Conclusão e pontos de atenção [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

## 4. Etapa 7 - Testes avançados e avaliação do RAG [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

### 4.1. Resumo dos testes realizados [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

  -----------------------------------------------------------------------
  Avaliação               Objetivo                Resultado / situação
  ----------------------- ----------------------- -----------------------
  Retriever - perguntas   Verificar se o          Recall@10 de 100% em 15
  diretas                 documento esperado      perguntas
                          aparece entre os 10     
                          primeiros               

  Reranker - perguntas    Avaliar a posição do    Hit Rate@3 de 93,33% e
  diretas                 documento esperado após MRR@3 de 0,9000
                          a reordenação           

  Avaliação semântica     Medir a cobertura de    Foram identificadas
  multidocumento          documentos essenciais e perdas de cobertura no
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

  Variações de formulação Verificar o efeito do   Termos como "notas
                          vocabulário da pergunta fiscais", "recibos" e
                          sobre o Reranker        "solicitar reembolso"
                                                  melhoraram a posição do
                                                  documento de
                                                  comprovação

  Comparação de           Comparar E5-small,      Recall@5 e Recall@10 de
  embeddings              E5-base e BGE-M3        100% nos três modelos;
                                                  E5-small apresentou
                                                  menor latência média
                                                  (0,0581 s)

  Avaliação do            Avaliar respostas,      Top 5 consumiu 38,2%
  Generator - Top 3 x Top cobertura, tokens e     mais tokens na
  5                       tempos em 15 perguntas  avaliação completa e
                                                  melhorou algumas
                                                  respostas compostas

  Reavaliação seletiva    Reexecutar os casos     O caso 4 apresentou
  com Top 5               compostos 4, 5, 6 e 9   melhora; os casos 5 e 9
                                                  tiveram ampliação de
                                                  cobertura; o caso 6
                                                  continuou sem recuperar
                                                  o documento de
                                                  transporte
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

### 4.2. Conclusão da avaliação e configuração escolhida [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

## 5. Interface web com Streamlit [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A interface web foi implementada no arquivo `app.py` e conectada ao
fluxo compilado do LangGraph. O Streamlit é responsável pela interação
com o colaborador; a recuperação, o reranking e a geração continuam
sendo executados pelos módulos do RAG.

### 5.1. Organização visual [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

### 5.2. Gerenciamento de conversas na sessão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

Os rótulos dos botões laterais utilizam os textos das perguntas e
conversas sem a função auxiliar `escapar_markdown()`, que não faz parte
da implementação atual.

### 5.3. Integração com o LangGraph [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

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

### 5.4. Indicador visual de processamento [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A função `mostrar_processamento()` apresenta um indicador personalizado
por meio de `st.iframe()`. O iframe contém HTML, CSS e JavaScript
isolados, responsáveis pela animação do avião e pela solicitação de
rolagem automática da página durante o processamento. A implementação
atual utiliza `st.iframe()`; a chamada antiga
`streamlit.components.v1.html()` foi substituída.

O avião permanece posicionado à esquerda e gira sobre o próprio eixo,
acompanhado do texto "Analisando documentos e preparando resposta...". A
animação respeita a preferência de acessibilidade
`prefers-reduced-motion`.

### 5.5. Estado atual e próximos ajustes [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A estrutura visual, a interação com o assistente e a recuperação do
histórico entre sessões estão integradas à aplicação. O comportamento da
interface continua sujeito a validações funcionais em diferentes
perguntas, na navegação entre conversas e no tratamento de caracteres
especiais.

A abertura inicial pode apresentar maior latência devido à inicialização
dos componentes e ao carregamento dos modelos de embeddings e reranking.
Esse comportamento deve ser acompanhado separadamente das medições de
latência das consultas realizadas após a inicialização.

## 6. Arquitetura atual do LangGraph [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O fluxo executa a recuperação semântica e o reranking antes de tomar uma
decisão condicional. A decisão considera o maior score entre os
documentos selecionados pelo Reranker e o threshold configurado em
`RERANKER_THRESHOLD`.

``` mermaid
flowchart TD
    A([START]) --> B[MultiQuery - Gemini]
    B --> C[Retrieve - ChromaDB]
    C --> D[Consolidação e remoção de duplicatas]
    D --> E[Rerank - Cross Encoder]
    E --> F{Maior score >= 0.10?}
    F -->|Sim| G[Generate - Gemini]
    G --> H([END])
    F -->|Não| I[No Documents]
    I --> H
```

O LangGraph coordena os nós por meio do estado compartilhado
(`GraphState`). O Retriever atualiza `retrieved_documents`, o Reranker
atualiza `documents` com os scores e metadados, e o nó escolhido pelo
roteamento atualiza `answer`.

> **Observação:** o threshold de `0.10` é experimental. Os resultados
> dos testes de roteamento e a justificativa para manter esse valor
> estão registrados na seção 3.6.4 e na documentação complementar de
> testes. A distância do Retriever permanece disponível para análise,
> mas não é utilizada atualmente como critério adicional de roteamento.

## 7. Estrutura atual do projeto [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A estrutura abaixo resume os principais diretórios e módulos da
aplicação. Os arquivos de configuração local e os diretórios gerados em
execução podem variar conforme o ambiente:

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
│   ├── config.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── retriever.py
│   ├── reranker.py
│   ├── generator.py
│   ├── prompts.py
│   ├── graph.py
│   ├── database.py          # Cliente Supabase compartilhado
│   ├── metrics.py           # Persistência das métricas do RAG
│   ├── auth.py              # Autenticação e sessão
│   ├── history.py           # Persistência e recuperação do histórico
│   ├── background_jobs.py   # Execução em segundo plano
│   ├── activity_logger.py   # Registro de atividades
│   ├── execution_logging.py # Logs de execução
│   └── runtime_config.py    # Configuração do ambiente de execução

│

├── .env                  # Credenciais locais; não versionar

├── .gitignore

├── README.md

├── README_DETALHADO.md        # Documentação técnica detalhada do projeto

├── README_DESAFIO.md

└── requirements.txt
```

O diretório `database/chroma_db` é criado durante a execução da
ingestão, caso ainda não exista. O arquivo `.env` deve permanecer fora
do repositório; as credenciais não devem ser publicadas no GitHub.

### 7.1. Diretório de testes [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A pasta `tests/` reúne os testes de recuperação, reranking, MultiQuery,
geração, diagnóstico, integração e autenticação. A estrutura atual é:

``` text
tests/
├── __pycache__/
├── resultados/
├── __init__.py
├── benchmark_reranker.py
├── test_01_retrieval.py
├── test_02_reranker.py
├── test_03_reranker_semantic.py
├── test_04_diagnostico_retriever.py
├── test_05_multi_query_retrieval.py
├── test_06_multi_query_reranker.py
├── test_07_reranker_query_variations.py
├── test_08_reranker_comprovacao.py
├── test_09_embedding_comparison.py
├── test_10_generator_evaluation.py
├── test_11_retrieval_diagnostic.py
├── test_12_diagnostic_document_011.py
├── test_13_diagnostic_documents_004_007.py
├── test_14_diagnostic_test6.py
├── test_15_multi_query_generator.py
├── test_16_multi_query_retrieval.py
├── test_pipeline_completo.py
├── test_reranker_integracao.py
└── teste_auth.py
```

Além dos testes numerados, a pasta contém um benchmark específico para o
Reranker, testes de integração do pipeline e do Reranker e um teste
relacionado à autenticação. Os diretórios `__pycache__/` e `resultados/`
também fazem parte da estrutura apresentada; o primeiro é utilizado pelo
Python para arquivos compilados e o segundo reúne resultados dos testes.

## 8. Como executar [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Os comandos abaixo devem ser executados a partir da raiz do projeto, com
o ambiente virtual ativado e as dependências instaladas.

### 8.1. Executar a ingestão dos documentos [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

``` bash

python -m src.ingest
```

A ingestão deve ser executada quando for necessário inserir ou atualizar
documentos na base vetorial.

### 8.2. Executar o teste de recuperação e reranking [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

``` bash

python -m src.retriever
```

### 8.3. Executar o fluxo completo com LangGraph [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

``` bash

python -m src.graph
```

A execução do fluxo utiliza a chave de API do Gemini configurada no
ambiente. A primeira execução poderá levar mais tempo devido ao
carregamento dos modelos.

### 8.4. Executar a interface web [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Com o ambiente virtual ativado e as dependências instaladas, execute na
raiz do projeto:

``` bash
streamlit run app.py
```

A interface será aberta no navegador. No código atual, a importação do
grafo e o carregamento dos modelos E5/CrossEncoder ocorrem sob demanda,
quando a primeira pergunta é enviada. Nas execuções seguintes, os
módulos permanecem no cache de importação do Python.

## 9. Etapa 9 - Cadastro de usuários, administração e hospedagem [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As subseções deste capítulo preservam o registro cronológico das
decisões, da modelagem e das etapas de implementação. Algumas descrições
iniciais foram mantidas como memória técnica do estágio em que foram
escritas; quando mencionam autenticação, persistência ou métricas como
pendentes, devem ser lidas como registros históricos, não como o estado
atual.

**Estado consolidado:** a aplicação possui autenticação Supabase
integrada, persistência de conversas e mensagens no PostgreSQL,
associação das execuções às mensagens por `execution_id`, vínculo de
propriedade em `rag_execution_owners`, métricas por etapa e três
runtimes (`cloud`, `local_supabase` e `local_demo`). O pipeline atual
inclui MultiQuery, Retriever, deduplicação, Reranker e Gemini. A
descrição consolidada está nas subseções 9.17, 10 e 11, complementadas
pelo registro de MultiQuery no capítulo 12.

A implementação desses recursos não significa que todos os cenários de
segurança e operação estejam integralmente validados. As pendências de
teste permanecem explicitadas na documentação de testes.

### 9.1. Decisões de escopo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram definidos os seguintes requisitos funcionais para esta etapa:

-   **Cadastro de usuários:** somente o administrador poderá criar e
    gerenciar contas. Não haverá formulário de cadastro público.
-   **Acesso à demonstração:** a aplicação terá um endereço público na
    internet, mas o uso do assistente exigirá autenticação.
-   **Separação de dados:** cada usuário deverá acessar somente suas
    próprias conversas e mensagens. O histórico não poderá ser
    compartilhado entre contas por simples manipulação da interface.
-   **Administração:** o administrador deverá poder provisionar contas,
    consultar usuários e alterar seu estado de acesso (por exemplo,
    bloquear ou reativar uma conta).

Esses itens representam requisitos definidos, não funcionalidades já
entregues.

### 9.2. Arquitetura inicial considerada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Registro histórico --- proposta inicial.** Esta subseção documenta o
desenho considerado antes da conclusão da integração. Os itens abaixo
não representam a configuração vigente; consulte as subseções 9.17, 10,
11 e 12 para o estado implementado.

A proposta inicial separava a interface Streamlit, a identidade no
Supabase Auth, os dados transacionais no PostgreSQL e a recuperação
vetorial no ChromaDB. O Supabase foi escolhido para autenticação e
persistência relacional; o ChromaDB permaneceu como mecanismo vetorial.
A integração efetiva e as decisões posteriores estão documentadas nas
subseções seguintes.

### 9.3. Fluxo de acesso previsto [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Registro histórico --- fluxo pretendido antes da integração.** O fluxo
previa login, consulta ao perfil, validação do papel e autorização no
backend. A implementação posterior está descrita em 9.17 e 10.2. A
existência deste plano não deve ser confundida com a validação de todos
os cenários de autorização, que continuam registrados como pendências na
documentação de testes.

### 9.4. Modelo de dados inicial [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Registro histórico --- modelagem inicial.** O primeiro desenho
relacional incluiu `profiles`, `conversations`, `messages` e
`activity_logs`. A estrutura evoluiu com as tabelas de execução e
métricas (`rag_executions`, `rag_stage_metrics` e
`rag_execution_owners`). A associação entre mensagens e execuções é
feita por `execution_id`. A estrutura vigente e suas regras são
descritas nas subseções 9.10 a 9.13 e 10.4.

### 9.5. Segurança e configuração [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As regras definidas no início do projeto continuam válidas como
princípios: segredos fora do repositório, chave `service_role` restrita
ao backend, autorização no servidor e associação do histórico à
identidade autenticada. A implementação posterior utiliza cliente de
autenticação individual e operações administrativas no backend. Como
`service_role` ignora RLS, operações administrativas sobre conversas
exigem verificações explícitas de identidade, papel e propriedade. A
confirmação de todos os cenários de segurança depende dos testes
descritos em `DOCUMENTACAO_TESTES.md`.

### 9.6. Persistência e hospedagem do ChromaDB [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Registro histórico --- preocupação anterior à publicação.** Na fase
inicial, a durabilidade do diretório local do ChromaDB em hospedagem
gerenciada ainda precisava ser decidida. A V1 publicada mantém a base
vetorial do projeto separada da persistência transacional dos usuários:
ChromaDB atende à recuperação documental; Supabase/PostgreSQL atende a
perfis, conversas, mensagens e métricas. A migração para pgvector
permanece uma avaliação futura, não uma decisão implementada. A
documentação atual não afirma que a persistência local do ChromaDB seja
um serviço gerenciado durável.

### 9.7. Estrutura de código planejada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Registro histórico --- estrutura proposta.** O desenho abaixo foi
utilizado como referência antes da consolidação dos módulos. A estrutura
efetivamente adotada está listada no README e na seção 7 desta
documentação. Esta representação é mantida apenas para registrar a
intenção original.

### 9.8. Plano de implementação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O plano de implementação foi organizado para acompanhar a evolução da
infraestrutura de autenticação, persistência, segurança e
observabilidade do Assistente Corporativo. Os itens abaixo registram o
estado das atividades após a evolução da aplicação e sua publicação no
Streamlit Community Cloud.

-   [x] Criar o projeto PostgreSQL/Supabase na região de São Paulo.
-   [x] Criar as tabelas iniciais de perfis, conversas, mensagens e
    logs.
-   [x] Definir os papéis `admin`, `support` e `collaborator` no banco.
-   [x] Criar políticas RLS e ajustar os privilégios SQL das tabelas.
-   [x] Criar as tabelas de métricas técnicas do RAG e suas políticas
    RLS.
-   [x] Criar e configurar as funções auxiliares de autorização e
    identificação de papéis.
-   [x] Configurar o Supabase Auth e integrar os mecanismos de
    autenticação à aplicação Streamlit.
-   [x] Implementar a validação do perfil do usuário e o controle de
    sessão.
-   [x] Adaptar o `app.py` para exigir autenticação nos ambientes
    integrados ao Supabase.
-   [x] Implementar a associação das execuções do RAG aos usuários
    autenticados.
-   [x] Implementar a gravação de métricas técnicas das etapas de
    execução do RAG.
-   [x] Implementar o painel administrativo de métricas e acompanhamento
    das execuções.
-   [x] Preparar a aplicação para execução em diferentes ambientes, com
    os modos `cloud`, `local_supabase` e `local_demo`.
-   [x] Configurar as variáveis secretas necessárias à execução no
    Streamlit Community Cloud.
-   [x] Publicar a V1 no Streamlit Community Cloud e integrar o
    repositório GitHub.
-   [x] Validar a identificação explícita do ambiente `cloud` por meio
    da variável `APP_RUNTIME`.
-   [ ] Concluir e validar os testes funcionais de autorização dos
    papéis `admin`, `support` e `collaborator` com sessões reais.
-   [ ] Implementar o painel administrativo exclusivo do papel `admin`,
    incluindo gerenciamento de usuários e acessos.
-   [ ] Completar os testes dos fluxos de criação, bloqueio e reativação
    com contas e sessões independentes.
-   [x] Implementar a persistência relacional de conversas e mensagens
    nos runtimes `cloud` e `local_supabase`, com histórico
    individualizado por usuário.
-   [ ] Concluir a validação ponta a ponta do isolamento do histórico
    entre contas independentes.
-   [ ] Ampliar os testes de segurança, incluindo acesso anônimo,
    usuário bloqueado, sessão expirada e tentativas de acesso a dados de
    outros usuários.
-   [ ] Validar a persistência e a disponibilidade dos documentos e da
    base vetorial no ambiente hospedado.
-   [ ] Consolidar os testes de funcionamento e desempenho entre os
    ambientes local e Cloud.

**Status da Etapa 9:** a infraestrutura inicial do Supabase foi criada
na região de São Paulo, incluindo as tabelas relacionais, os papéis de
acesso, as políticas RLS, os privilégios SQL e as funções auxiliares de
autorização. A autenticação foi integrada à aplicação Streamlit, com
validação de perfil e controle de sessão. Também foram desenvolvidas a
associação das execuções do RAG aos usuários autenticados, a gravação de
métricas técnicas e a estrutura do painel administrativo.

Posteriormente, a aplicação evoluiu para suportar diferentes ambientes
de execução, com os modos `cloud`, `local_supabase` e `local_demo`. A V1
foi publicada no Streamlit Community Cloud, com configuração das
variáveis secretas e identificação explícita do ambiente por meio de
`APP_RUNTIME`.

A implementação estrutural da autenticação, das políticas de segurança e
da observabilidade representa uma etapa importante da evolução do
projeto. Entretanto, a existência das políticas RLS e das funções
auxiliares não substitui a validação funcional de todos os cenários de
autorização. Permanecem como atividades de consolidação os testes dos
três papéis com sessões reais, a validação completa do isolamento do
histórico, a implementação futura das funcionalidades administrativas
exclusivas do papel `admin` e os testes de segurança e persistência no
ambiente hospedado.

### 9.9. Decisões sobre propriedade da plataforma e papéis da aplicação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi definida uma separação explícita entre a administração da plataforma
Supabase e a administração funcional do Assistente Corporativo:

-   **Proprietário da plataforma Supabase:** somente o responsável pelo
    projeto terá acesso ao painel Supabase, às configurações do projeto,
    ao banco, à autenticação e às credenciais administrativas. Essa
    conta não é um papel da aplicação.
-   **`admin` (papel da aplicação):** papel reservado ao administrador
    funcional do Assistente. No piloto atual, possui as mesmas
    permissões funcionais de `support`: utiliza o assistente, consulta
    somente as próprias conversas e mensagens e visualiza o Painel
    Estatístico e as métricas técnicas. As permissões administrativas
    exclusivas, como gerenciamento de usuários e configurações da
    aplicação, ainda não foram implementadas e fazem parte da evolução
    futura. O papel não concede acesso ao painel Supabase.
-   **`support`:** no piloto, possui as mesmas permissões funcionais de
    `admin`: utiliza o assistente, consulta somente o próprio histórico
    e visualiza o Painel Estatístico e as métricas técnicas. Não
    administra usuários nem acessa o conteúdo de conversas de terceiros.
-   **`collaborator`:** utiliza o chat e consulta somente suas próprias
    conversas e mensagens. Não tem acesso ao Painel Estatístico nem às
    métricas técnicas ou às funções administrativas.

Não haverá cadastro público. As contas serão provisionadas de forma
controlada pelo responsável/administração da aplicação. O fluxo de
criação de usuários pelo painel administrativo ainda será implementado.

A estrutura de perfis reconhece os papéis `admin`, `support` e
`collaborator`, e a coluna `profiles.status` aceita `active` e
`blocked`. O provisionamento das contas permanece controlado, sem
cadastro público. O painel administrativo para gerenciamento de usuários
ainda não foi implementado.

### 9.10. Estrutura relacional criada no Supabase [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O banco PostgreSQL gerenciado pelo Supabase foi criado no projeto
`assistente_corporativo_rag`, na região de São Paulo. O PostgreSQL foi
escolhido para os dados transacionais e de controle de acesso. Ele não
substitui o ChromaDB, que continua sendo a base vetorial do RAG.

As tabelas iniciais criadas no schema `public` são: Tabela Finalidade
---------------------------------- ----------------------------------
`profiles` Perfil complementar do usuário, papel (`role`), estado
(`status`) e vínculo com `auth.users`

`conversations` Conversas pertencentes a um usuário (`user_id`)

`messages` Mensagens de usuário/assistente vinculadas a uma conversa,
com fontes em JSONB

`activity_logs` Registro de eventos administrativos e de auditoria, com
ator, alvo, ação, detalhes e data Foram criados índices para localizar
conversas por usuário, mensagens por conversa e eventos de auditoria por
data. A exclusão de um perfil está relacionada às regras de integridade
referencial definidas nas chaves estrangeiras.

### 9.11. Row Level Security (RLS) e privilégios SQL [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A RLS foi habilitada nas quatro tabelas iniciais. As políticas foram
criadas para que o banco aplique as regras de acesso por registro, além
dos controles que futuramente serão feitos no backend.

Resumo das políticas criadas: Tabela Regra de acesso configurada
---------------------------------- ----------------------------------
`profiles` Usuário consulta o próprio perfil; administrador pode
consultar perfis e atualizar perfis

`conversations` Administrador consulta/gerencia todas; colaborador
consulta e gerencia somente as próprias; suporte não recebe acesso

`messages` Administrador consulta mensagens; colaborador consulta e
insere mensagens apenas em suas próprias conversas; suporte não recebe
acesso

`activity_logs` Consulta permitida somente ao administrador As funções
auxiliares `is_active_user()`, `is_admin()`, `is_support()` e
`is_collaborator()` foram criadas para centralizar as verificações de
papel e estado. Elas utilizam `SECURITY DEFINER` e `search_path` fixado,
com referências explícitas aos objetos do schema.

Os privilégios SQL das tabelas. Os privilégios anteriores de `anon` e
`authenticated` foram revogados e concedidos novamente de forma
explícita:

  Tabela            `authenticated`
  ----------------- ----------------------------------------
  `profiles`        `SELECT`, `UPDATE`
  `conversations`   `SELECT`, `INSERT`, `UPDATE`, `DELETE`
  `messages`        `SELECT`, `INSERT`
  `activity_logs`   `SELECT`

O papel `anon` não recebeu privilégios nessas tabelas. A RLS continua
sendo responsável por filtrar os registros que cada usuário autenticado
pode acessar. Portanto, `GRANT SELECT` não significa que todos os
usuários possam consultar todas as linhas.

As quatro funções auxiliares utilizam as permissões configuradas. A
permissão `EXECUTE` herdada de `PUBLIC` foi revogada e concedida
explicitamente a `authenticated`; o proprietário `postgres` manteve seus
privilégios. Isso evita que usuários anônimos executem diretamente essas
funções.

As consultas ao catálogo do PostgreSQL confirmaram a existência e a
configuração das políticas e privilégios no catálogo do PostgreSQL.
**Ainda não foram executados testes de ponta a ponta com sessões
autenticadas reais** para comprovar cada cenário de acesso, bloqueio e
isolamento.

### 9.12. Modelagem das métricas técnicas do RAG [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi decidido que as métricas devem ser associadas a cada execução de uma
pergunta, e não somente ao usuário. Cada envio ao RAG terá um
identificador único `execution_id` (UUID). Assim, perguntas repetidas
pelo mesmo colaborador geram execuções independentes e medições
próprias.

Para separar desempenho técnico de identidade e conteúdo das conversas,
foram criadas três tabelas: Tabela Finalidade e decisão
---------------------------------- ----------------------------------
`rag_executions` Uma linha por execução: identificador, início/fim,
tempo total, estado e etapa de erro

`rag_stage_metrics` Uma linha por etapa da execução: Retriever, Reranker
ou Gemini, duração, quantidades de entrada/saída, melhor score, tokens,
modelo e estado

`rag_execution_owners` Associação separada entre execução, `user_id` e
`conversation_id`; acesso reservado ao administrador A tabela de etapas
possui restrição para os nomes `retriever`, `reranker` e `gemini`, além
de estados `success`, `error` e `skipped`. A execução possui estados
`running`, `success`, `error` e `no_documents`. Os campos de duração são
armazenados em milissegundos. Os campos de tokens poderão ser
preenchidos quando os metadados de uso forem disponibilizados pela
resposta da API do Gemini.

**Decisão de privacidade:** as tabelas técnicas não armazenam o texto da
pergunta, a resposta gerada nem o conteúdo dos documentos. O vínculo com
o usuário e a conversa fica em `rag_execution_owners`, separada das
métricas técnicas. Dessa forma, o perfil `support` pode analisar o
comportamento do RAG sem consultar diretamente a identidade do
colaborador ou o conteúdo da conversa.

### 9.13. Políticas e privilégios das tabelas de métricas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A RLS foi habilitada nas três tabelas de métricas. As políticas criadas
são:

  Tabela                   Consulta permitida
  ------------------------ ---------------------
  `rag_executions`         `admin` e `support`
  `rag_stage_metrics`      `admin` e `support`
  `rag_execution_owners`   Somente `admin`

O `collaborator` não possui política de consulta nessas tabelas. O
`support` não possui política de consulta à tabela de associação entre
execução e usuário.

Os privilégios SQL foram definidos separadamente das políticas RLS:

-   `anon`: nenhum privilégio nas três tabelas.
-   `authenticated`: `SELECT` nas três tabelas; a RLS limita as linhas
    visíveis conforme o papel.
-   `service_role`: privilégios completos nas três tabelas para permitir
    que o backend registre as execuções e etapas.

A chave `service_role` ignora a RLS e, por isso, deverá ser utilizada
exclusivamente no servidor, por meio de Secrets/variáveis de ambiente.
Ela nunca poderá ser incluída no código enviado ao navegador, em
arquivos versionados ou em logs. O módulo `src.database` já lê essa
chave do ambiente/Secrets e inicializa um cliente Supabase
compartilhado; o módulo `src.metrics` utiliza esse cliente para gravar
métricas no servidor.

### 9.14. Decisões de arquitetura e pontos de validação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As decisões de arquitetura consolidadas são:

1.  Manter Supabase/PostgreSQL para identidade, perfis, conversas,
    mensagens, auditoria e métricas operacionais.
2.  Manter ChromaDB como banco vetorial nesta versão; a migração para
    pgvector não foi decidida.
3.  Utilizar `execution_id` para identificar cada execução técnica e
    relacionar a resposta do assistente à execução correspondente.
4.  Manter `rag_execution_owners` para associar execução, usuário e,
    quando aplicável, conversa.
5.  Separar os papéis `admin`, `support` e `collaborator` do acesso de
    proprietário ao projeto Supabase.
6.  Aplicar defesa em profundidade. Como `service_role` ignora RLS, o
    backend deve validar identidade, papel e propriedade antes de
    operações sobre dados de usuário.
7.  Manter o conteúdo de perguntas, respostas e chunks fora das tabelas
    de telemetria técnica.
8.  Manter a chave `service_role` exclusivamente no backend.

As principais atividades restantes são de validação: ampliar os testes
com contas independentes para os três papéis, verificar tentativas de
acesso cruzado, cobrir bloqueio e reativação, testar falhas de rede e
persistência, e comparar os resultados entre os runtimes. A lista
detalhada está em `DOCUMENTACAO_TESTES.md`. Esses itens não devem ser
marcados como concluídos sem evidência de execução.

### 9.15. Implementação dos módulos de banco e métricas [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O módulo `src/database.py` centraliza o cliente administrativo Supabase,
carregado a partir de `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY`. A
credencial permanece no backend. O cliente é compartilhado e pode ser
renovado quando necessário. Esse cliente não representa a sessão
individual do colaborador; a autenticação utiliza o cliente próprio
associado à identidade do usuário.

O módulo `src/metrics.py` concentra as operações de observabilidade:

-   `start_execution()` cria o registro em `rag_executions`;
-   `record_stage()` registra as métricas de uma etapa em
    `rag_stage_metrics`;
-   `finish_execution()` finaliza a execução com estado e duração;
-   `save_execution_owner()` associa a execução ao usuário e à conversa;
-   `get_dashboard_data()` consulta os dados agregados para o painel.

As etapas registradas no pipeline integrado são `multi_query`,
`retriever`, `reranker` e `gemini`. A constraint do banco foi ajustada
para aceitar `multi_query`; em quatro execuções locais consecutivas,
foram confirmados os registros das quatro etapas. Esse resultado
comprova a persistência nesse conjunto de execuções, mas não substitui
testes abrangentes de falha de conexão, falha de gravação ou comparação
entre ambientes.

A associação entre execução e usuário/conversa é mantida em
`rag_execution_owners`. O identificador `execution_id` também é
associado à mensagem do assistente, permitindo recuperar no histórico as
métricas correspondentes à resposta. A persistência de conversas e
mensagens é realizada no Supabase nos runtimes `cloud` e
`local_supabase`; no modo `local_demo`, o histórico utiliza SQLite.

As tabelas de métricas armazenam dados técnicos da execução, como
duração, contagens, score, tokens, modelo, estado e código de erro. Não
são destinadas a armazenar o texto integral das perguntas, respostas ou
conteúdo dos chunks.

### 9.16. Estado consolidado da Etapa 9 [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A Etapa 9 evoluiu da modelagem inicial para uma integração funcional com
Supabase Auth e PostgreSQL. A aplicação possui autenticação, validação
de perfil, controle de sessão, histórico persistente nos ambientes
integrados ao Supabase e associação das métricas às execuções e
mensagens. Também possui três runtimes: `cloud`, `local_supabase` e
`local_demo`.

O painel técnico está disponível para `admin` e `support`, que possuem
as mesmas permissões funcionais no piloto. Ambos utilizam o assistente,
consultam somente o próprio histórico e visualizam o Painel Estatístico
e as métricas técnicas. O papel `collaborator` utiliza o assistente e
consulta somente o próprio histórico, sem acesso ao painel ou às
métricas. Embora `admin` já exista como papel e seja reconhecido pela
aplicação, ainda não possui funcionalidades administrativas exclusivas:
não há painel para gerenciar usuários, bloquear ou reativar contas.
Essas funcionalidades permanecem planejadas para uma etapa futura. O
histórico de conversas é individualizado por usuário.

O estado implementado não significa que todos os cenários de
autorização, isolamento e falha estejam integralmente validados. As
validações complementares permanecem abertas e estão discriminadas na
documentação de testes.

### 9.17. Integração da autenticação e controle de sessão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A autenticação da aplicação foi implementada utilizando o Supabase Auth,
mantendo separadas as responsabilidades do serviço de identidade, do
banco relacional e do fluxo RAG.

No módulo `src/auth.py`, concentrei as operações de autenticação e
gerenciamento da sessão. O módulo utiliza a chave pública do Supabase
para criar um cliente individual de autenticação, sem reutilizar o
cliente administrativo baseado em `service_role`. Essa separação permite
que as consultas realizadas com a identidade do usuário sejam submetidas
às políticas de Row Level Security (RLS).

O processo de entrada ficou organizado nas seguintes operações:

1.  O e-mail e a senha informados na interface são recebidos.
2.  As credenciais são enviadas ao Supabase Auth por meio de
    `sign_in_with_password()`.
3.  A identidade e a sessão retornadas pelo serviço são recuperadas.
4.  O registro correspondente é consultado em `public.profiles`.
5.  É verificado se a conta está ativa e se o papel pertence ao conjunto
    permitido pela aplicação: `admin`, `support` ou `collaborator`.
6.  O cliente autenticado, os dados básicos do usuário, o perfil
    validado e os tokens necessários à sessão no estado do Streamlit.

A aplicação não considera o usuário autorizado apenas porque o Supabase
Auth aceitou a senha. A validação do perfil também precisa ser
concluída. Contas inativas, bloqueadas, sem perfil ou com papel não
reconhecido não devem prosseguir para o assistente.

#### 9.17.1. Separação entre cliente de autenticação e cliente administrativo [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foram mantidos dois usos distintos do SDK:

-   O cliente de autenticação utiliza a chave pública e a sessão
    individual do usuário. É a identidade utilizada nas operações que
    devem respeitar as políticas RLS.
-   O cliente administrativo de `src/database.py` utiliza a chave
    `service_role` e permanece restrito às operações internas do
    backend, como a persistência da telemetria técnica.

O cliente administrativo não representa a identidade do colaborador e
não deve ser utilizado para consultar ou alterar conversas em nome de um
usuário. A chave `service_role` não deve ser enviada ao navegador,
incluída em componentes visuais ou versionada no repositório.

#### 9.17.2. Duração máxima da sessão [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Foi definida uma duração máxima de dez minutos a partir do login. O
controle utiliza `time.monotonic()` e não é renovado por atividade do
usuário nem pela renovação dos tokens do Supabase.

O módulo mantém o instante inicial do login e verifica o tempo decorrido
antes de liberar o cliente autenticado. Ao atingir o limite, a aplicação
encerra a sessão, limpa os dados locais de autenticação e exige novo
login.

Na interface Streamlit, a verificação periódica foi integrada por meio
de `st.fragment(run_every="30s")`, compatível com a versão utilizada no
ambiente de desenvolvimento. O limite é de duração total da sessão, e
não um temporizador de inatividade.

#### 9.17.3. Integração com app.py [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O `app.py` foi adaptado para apresentar a tela de login antes de
inicializar e disponibilizar a interface de conversação. Depois da
autenticação e da validação do perfil, a aplicação libera o fluxo que já
existia.

Também foram incluídas a identificação da conta autenticada e a ação de
logout. Ao sair, a sessão do Supabase é encerrada quando possível e os
dados locais de autenticação e de conversação mantidos na sessão do
Streamlit são limpos, evitando que o próximo usuário da mesma sessão do
navegador herde o estado visual anterior.

A integração preservou os recursos existentes: criação e alternância de
conversas em sessão, perguntas recentes, apresentação imediata da
pergunta enviada, respostas em Markdown, fontes em expander, downloads
dos documentos disponíveis, indicador de processamento, rolagem
automática e execução do LangGraph com registro das métricas técnicas.

#### 9.17.4. Validação funcional realizada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O fluxo foi validado manualmente pela interface, utilizando a conta
administrativa inicial. Os testes realizados confirmaram:

-   apresentação da tela de login para uma sessão sem autenticação;
-   entrada com credenciais válidas e exibição do perfil;
-   envio de perguntas e apresentação das respostas do RAG;
-   criação e alternância de conversas mantidas na sessão;
-   seleção de perguntas recentes;
-   funcionamento da rolagem automática;
-   logout manual e retorno à tela de login;
-   expiração automática após o limite de dez minutos;
-   retorno à tela de login após a expiração e possibilidade de
    autenticar novamente.

Durante a validação, também foram enviadas perguntas e realizadas
navegações pela interface para verificar se a integração de autenticação
havia afetado o comportamento anterior. Os recursos observados
permaneceram funcionais.

Esses resultados correspondem a testes manuais com a conta utilizada.
Ainda não representam a validação completa dos três papéis, nem
comprovam isolamento entre usuários ou autorização de todas as operações
diretamente no banco.

#### 9.17.5. Estado atual e próximas atividades [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A autenticação básica e o controle de duração da sessão estão
integrados, e o fluxo principal foi validado manualmente. A aplicação
também conta com persistência relacional de conversas e mensagens no
Supabase, permitindo a recuperação do histórico entre sessões. As
execuções são associadas às mensagens por `execution_id`, e o vínculo de
propriedade é mantido em `rag_execution_owners`.

No piloto atual, `admin` e `support` possuem as mesmas permissões
funcionais: podem utilizar o assistente, consultar somente o próprio
histórico e acessar o Painel Estatístico e as métricas técnicas. O papel
`collaborator` utiliza o chat e consulta somente o próprio histórico,
sem acesso ao painel ou às métricas. O papel `admin` é reconhecido, mas
ainda não dispõe de painel administrativo nem de operações exclusivas
para criar, bloquear, reativar ou gerenciar usuários. Essas capacidades
são uma evolução planejada, não uma funcionalidade implementada. A
validação funcional abrangente com contas independentes, incluindo
tentativas de acesso cruzado, continua necessária. Também permanece a
revisão dos controles do backend que utiliza `service_role`, pois essa
credencial ignora RLS.

O provisionamento e o gerenciamento administrativo de contas integram a
evolução funcional da aplicação. Os ajustes visuais adicionais
permanecem como refinamentos posteriores, sem substituir a prioridade
das validações de autorização, isolamento e segurança.

## 10. Padronização do código, interface e operação da aplicação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

O código-fonte mantém os comentários explicativos já existentes. As
novas implementações devem complementar essas explicações, sem apagar ou
resumir comentários anteriores. A documentação deve priorizar blocos
funcionais, funções, decisões técnicas, entradas e saídas e pontos
seguros de manutenção, sem inserir comentários redundantes em todas as
linhas.

No `app.py`, os blocos de navegação, painel estatístico, estado das
conversas, renderização das mensagens e execução do RAG devem possuir
comentários que permitam localizar rapidamente cada responsabilidade
pelo recurso de busca do VS Code (`Ctrl+Shift+F`). Nos módulos menores,
os comentários existentes permanecem e são complementados quando
necessário. Todo novo arquivo também deve nascer com documentação
didática em português.

### 10.1. Nomenclatura dos painéis [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

-   **Painel de métricas:** expander exibido junto à resposta do
    assistente, contendo os detalhes da execução específica (Retriever,
    Reranker, Gemini, tokens e tempos).
-   **Painel estatístico:** página independente para indicadores
    agregados, gráficos e tabelas sobre a operação da plataforma.

A nomenclatura visual do menu do Streamlit foi alinhada para "Painel
estatístico".

### 10.2. Escopo de acesso definido para o piloto [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

-   `admin`: utiliza o assistente, consulta exclusivamente as próprias
    conversas e visualiza o Painel Estatístico e as métricas técnicas.
    No piloto, não possui funcionalidades administrativas exclusivas nem
    gerencia usuários.
-   `support`: possui as mesmas permissões funcionais de `admin` no
    piloto: utiliza o assistente, consulta exclusivamente as próprias
    conversas e visualiza o Painel Estatístico e as métricas técnicas.
-   `collaborator`: utiliza o assistente e consulta exclusivamente as
    próprias conversas e mensagens; não acessa métricas nem o painel
    estatístico.

O histórico normal da aplicação não concede acesso global às conversas
de terceiros a nenhum dos três papéis. Uma eventual funcionalidade
futura de auditoria ou consulta de conversas de terceiros deverá ser
separada e possuir regras próprias de autorização.

O acesso ao painel Supabase é independente da conta do Assistente
Corporativo. Uma conta de suporte ou colaborador no aplicativo não
recebe, por isso, permissão de acesso ao projeto Supabase. Como o
backend utiliza `service_role`, a autorização precisa ser aplicada
explicitamente no servidor antes de cada consulta ou operação protegida.

### 10.3. Persistência e isolamento do histórico [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

As tabelas `conversations` e `messages` são utilizadas para persistir o
histórico relacional. As operações de listagem, leitura, renomeação e
gravação devem restringir os registros ao `user_id` autenticado,
independentemente do papel. A utilização de `service_role` no backend
exige filtros e verificações explícitas, pois essa credencial ignora
RLS.

A associação entre uma mensagem e sua execução RAG é realizada por
`execution_id` quando disponível. A implementação deve preservar as
funcionalidades existentes da interface, incluindo fontes e recursos de
apresentação das métricas conforme o papel autorizado.

A persistência relacional do histórico e a associação das mensagens às
execuções RAG já estão implementadas. Permanecem como atividades de
validação os testes de isolamento e permissões dos três perfis e a
revisão das políticas de segurança. A avaliação de ChromaDB versus
PostgreSQL com pgvector continua como possibilidade futura, sem decisão
de migração. A implantação da V1 e a publicação no Streamlit Community
Cloud foram concluídas.

### 10.4. Associação das métricas às mensagens e recuperação no histórico [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após a integração da persistência das métricas do RAG, foi iniciada a
validação da apresentação dessas informações junto às respostas do
assistente. Durante os testes, foi identificado que as métricas eram
gravadas no banco de dados, mas nem sempre eram exibidas corretamente na
interface, principalmente ao navegar entre o chat e o painel estatístico
ou ao recuperar conversas anteriores.

A investigação identificou três pontos principais:

-   O módulo `history.py` recuperava as mensagens sem consultar as
    tabelas `rag_stage_metrics` e `rag_executions` para reconstruir as
    métricas.
-   A mensagem do assistente não recebia diretamente o `execution_id` da
    execução que produziu a resposta.
-   A sincronização do `app.py`, ao retornar do painel estatístico,
    podia substituir métricas recuperadas do banco por valores vazios ou
    nulos mantidos no estado da sessão.

#### 10.4.1. Associação entre mensagens e execuções [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A coluna `execution_id` foi adicionada à tabela `public.messages`, e um
índice parcial foi criado para facilitar a consulta das mensagens
associadas a execuções:

``` sql
ALTER TABLE public.messages
    ADD COLUMN IF NOT EXISTS execution_id uuid;

CREATE INDEX IF NOT EXISTS idx_messages_execution_id
    ON public.messages (execution_id)
    WHERE execution_id IS NOT NULL;
```

A alteração permite relacionar diretamente uma mensagem de resposta à
execução registrada em `rag_executions`, que possui as métricas
individuais armazenadas em `rag_stage_metrics`.

#### 10.4.2. Persistência e recuperação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

No `background_jobs.py`, o processo de persistência foi ajustado para
encaminhar o `execution_id` ao salvamento da resposta do assistente.
Assim, novas mensagens podem manter a referência direta à execução
correspondente.

No `history.py`, a recuperação foi ampliada para consultar o
identificador da execução, buscar as métricas das etapas e recuperar a
duração total e o estado em `rag_executions`. Os dados são organizados
para utilização pelo componente de apresentação de métricas. O parâmetro
`execution_id` foi mantido opcional na gravação de mensagens,
preservando a compatibilidade com registros sem execução associada.

#### 10.4.3. Sincronização da interface [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

No `app.py`, a sincronização executada ao retornar do painel estatístico
foi corrigida. As métricas recuperadas do histórico passaram a ser
preservadas, e os dados mantidos em memória são utilizados como
alternativa quando o histórico não fornece informações de execução.

#### 10.4.4. Validação e resultado [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Após a substituição dos módulos corrigidos, foram realizados testes
manuais pela interface, incluindo envio de novas perguntas, apresentação
das métricas, navegação para o painel estatístico durante o
processamento, retorno ao chat e recuperação das informações no
histórico.

A compilação sintática dos três módulos alterados (`history.py`,
`background_jobs.py` e `app.py`) foi validada sem erros. Essa
verificação não substitui uma bateria automatizada de integração com o
Supabase.

O comportamento observado passou a corresponder ao esperado nos cenários
exercitados. Algumas mensagens antigas continuam sem métricas porque
foram gravadas antes da implementação da associação direta por
`execution_id`. Não foi realizado preenchimento artificial desses
identificadores, pois isso poderia associar uma resposta a uma execução
incorreta.

#### 10.4.5. Regras de acesso [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A apresentação das métricas individuais permanece subordinada aos papéis
definidos para a aplicação:

-   `admin`: pode utilizar o assistente, consultar suas próprias
    conversas e visualizar o Painel Estatístico e as métricas técnicas.
    No piloto, ainda não possui funcionalidades administrativas
    exclusivas nem administra usuários.
-   `support`: possui as mesmas permissões funcionais de `admin` no
    piloto: utiliza o assistente, consulta suas próprias conversas e
    visualiza o Painel Estatístico e as métricas técnicas.
-   `collaborator`: pode utilizar o assistente e consultar
    exclusivamente suas próprias conversas, sem acesso às métricas.

O painel estatístico apresenta indicadores agregados da operação; o
painel de métricas apresenta detalhes técnicos de uma execução
específica. O histórico normal não concede acesso global às conversas de
terceiros.

#### 10.4.6. Estado atual [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A persistência e a recuperação das métricas foram ajustadas para manter
a associação entre a mensagem de resposta e sua execução RAG. Os testes
funcionais realizados indicaram comportamento adequado nas situações
verificadas.

Permanecem como atividades de validação a conferência sistemática dos
identificadores nas três tabelas, os testes de falha de persistência e a
validação de autorização com contas distintas para os três papéis. \##
11. Consolidação da V1 e evolução do produto
[📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

### 11.1. Encerramento da implantação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A implantação inicial da V1 no Streamlit Community Cloud foi concluída.
A aplicação está publicada e reúne a interface Streamlit, o pipeline RAG
orquestrado pelo LangGraph, a autenticação pelo Supabase Auth, a
persistência relacional de conversas e mensagens e a telemetria técnica
das execuções.

A publicação permitiu utilizar a aplicação fora do ambiente local,
observar o comportamento real do processamento e persistir dados de
execução no Supabase. A etapa de implantação foi encerrada, dando início
à evolução funcional, sem interpretar esse marco como certificação
definitiva de estabilidade ou encerramento de todas as validações de
segurança.

### 11.2. Ocorrência operacional no Streamlit Community Cloud [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Durante a operação, houve uma ocorrência pontual em que os logs
esperados do processamento RAG deixaram de aparecer. A aplicação
continuava publicada, mas não apresentava os registros de execução
esperados. Após a reinicialização da aplicação pelo Streamlit Community
Cloud, os logs voltaram a aparecer e o processamento foi retomado.

O arquivo de logs posterior à reinicialização registrou duas execuções
completas. A primeira levou aproximadamente 54,65 segundos e a segunda
aproximadamente 5,41 segundos. Nas duas execuções foram registrados o
encerramento do grafo, a persistência das métricas, a gravação da
resposta no Supabase e a finalização do worker com status `success`. Na
segunda execução, o resultado registrou cinco documentos processados.

A diferença de duração pode estar relacionada à inicialização ou ao
aquecimento dos componentes, mas essa hipótese não foi comprovada. A
causa raiz da ausência anterior de logs também não foi identificada.
Portanto, o reboot foi registrado como procedimento que restabeleceu o
funcionamento observado, e não como correção definitiva. Como a
reinicialização pode reprocessar dependências e inicializar novamente os
modelos, é esperado que a recuperação possa levar mais tempo.

### 11.3. Instrumentação diagnóstica preparada [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Para permitir uma investigação mais precisa caso a ocorrência se repita,
foi preparada uma versão diagnóstica de `src/background_jobs.py`,
baseada no arquivo vigente obtido do repositório GitHub no momento da
preparação. A instrumentação acrescenta eventos com timestamp UTC e
`flush=True` em etapas como início do worker, gravação inicial em
`rag_executions`, associação de propriedade, importação do grafo,
chamada a `rag_graph.invoke()`, persistência das métricas, atualização
da execução e gravação da resposta.

A versão diagnóstica foi compilada sintaticamente. Ela foi entregue como
arquivo separado para eventual substituição controlada, mas sua
preparação não significa que tenha sido implantada no Streamlit Cloud ou
incorporada ao repositório. Não houve commit nem push dessa
instrumentação. A versão publicada permaneceu sem alterações preventivas
enquanto não havia evidência que justificasse uma correção.

### 11.4. Reorganização do Painel Estatístico [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A apresentação dos indicadores operacionais foi reorganizada. A
distribuição dos estados passou a ser apresentada na tabela **Execuções
e resultados**, na coluna esquerda, contemplando total de execuções
consultadas, concluídas (`success`), com erro (`error`), sem documentos
(`no_documents`) e em andamento (`running`). Na coluna direita permanece
a tabela **Desempenho por etapa**, com quantidade de registros, tempo
médio, entradas e saídas de cada etapa do pipeline.

O gráfico de barras de distribuição de status foi substituído por um
gráfico de linha **Quantidade de execuções por dia**, com janela de 30
dias. A série agrega pela data local de Brasília e inclui dias sem
registros com valor zero. A consulta permanece limitada às últimas 500
execuções dentro da janela; os totais e a série representam os registros
retornados por esse limite, não necessariamente todo o histórico em
cenários de volume superior.

Os timestamps permanecem armazenados em UTC. A conversão para UTC-3
ocorre exclusivamente na camada de apresentação do `app.py`. Valores com
fuso explícito são convertidos a partir do offset informado; valores sem
fuso são interpretados como UTC, conforme o padrão de gravação adotado.
O histórico apresenta o campo **Início (UTC-3)** no formato
`dd/mm/aaaa hh:mm:ss`. A conversão não altera os valores persistidos.

A telemetria agregada permanece separada do conteúdo das conversas. O
Painel Estatístico não apresenta perguntas, respostas, e-mails ou
identificadores de usuários.

### 11.5. Distinção entre os painéis [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A aplicação utiliza nomenclatura distinta para duas áreas:

-   **Painel Estatístico:** página de indicadores agregados, gráficos e
    tabelas sobre a operação da plataforma.
-   **Painel de métricas:** expander associado a uma resposta
    específica, com detalhes técnicos daquela execução, incluindo etapas
    do Retriever, Reranker e Gemini, documentos, scores, tempos e tokens
    quando disponíveis.

Essa separação evita confundir indicadores operacionais globais com os
detalhes de uma execução individual.

### 11.6. Próxima fase de evolução [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A evolução do produto está organizada em entregas incrementais. No
piloto, `admin` e `support` possuem as mesmas permissões funcionais;
`collaborator` utiliza o assistente e consulta somente o próprio
histórico, sem acesso às métricas.

A sequência planejada é:

1.  **Validação de autorização e isolamento:** exercitar os três papéis
    com contas distintas, confirmar o acesso ao próprio histórico e
    verificar que `collaborator` não acessa métricas nem painéis
    técnicos.
2.  **Painel administrativo exclusivo de `admin`:** implementar
    futuramente as funcionalidades que diferenciarão o administrador de
    `support`, incluindo gerenciamento de usuários e acessos. Esse
    painel ainda não existe; no piloto, `admin` e `support` permanecem
    equivalentes nas permissões funcionais disponíveis.
3.  **Expansão da base de conhecimento:** evoluir além do cenário
    inicial de viagens e despesas, incorporando documentos de diferentes
    áreas, departamentos e assuntos da empresa.
4.  **Controle granular de acesso ao conhecimento:** definir permissões
    por usuário, perfil, departamento, categoria documental e nível de
    confidencialidade. Os filtros deverão ser aplicados antes da
    recuperação e da geração, impedindo que documentos não autorizados
    entrem no contexto do modelo. Conteúdos sensíveis, como dados
    pessoais e salariais, exigirão regras específicas e testes de acesso
    direto e indireto.
5.  **Revisão de segurança:** revisar políticas RLS, filtros nas
    operações com `service_role`, autenticação, autorização,
    persistência e auditoria.
6.  **Observabilidade e desempenho:** acompanhar os modos `local_demo`,
    `local_supabase` e `cloud`, observando inicialização, carregamento
    dos modelos, latência e comportamento após reinicializações.
7.  **Avaliação futura do ChromaDB versus PostgreSQL com pgvector:**
    comparar desempenho, qualidade da busca, persistência, manutenção,
    custos e integração com Supabase antes de decidir por eventual
    migração.

A migração para pgvector permanece como hipótese técnica, não como
decisão assumida. O ChromaDB atual será utilizado como referência, e os
resultados dos experimentos de MultiQuery serão considerados antes de
qualquer proposta de mudança. A migração somente será realizada se
houver benefício técnico demonstrável e um plano de migração e retorno
controlados.

Também permanecem pendentes a revisão da auditoria de autenticação, o
tratamento de erros, a validação das políticas de segurança e os testes
de isolamento multiusuário.

### 11.7. Princípio de manutenção [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A manutenção segue uma abordagem incremental: preservar o comportamento
validado, obter evidências antes de alterar o código, testar cada
mudança e atualizar a documentação conforme o comportamento efetivamente
observado. O registro distingue funcionalidades implementadas, testes
executados, hipóteses e atividades planejadas.

## 11.8. Configuração e identificação dos ambientes de execução [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A identificação do ambiente foi centralizada em `src/runtime_config.py`.
O módulo consulta as configurações disponíveis e define o modo de
execução antes da inicialização dos componentes da aplicação. São
aceitos três valores para `APP_RUNTIME`:

  -----------------------------------------------------------------------
  Valor                               Finalidade
  ----------------------------------- -----------------------------------
  `local_demo`                        Demonstração local sem autenticação
                                      nem persistência Supabase.

  `local_supabase`                    Execução local integrada à
                                      autenticação e à persistência
                                      Supabase.

  `cloud`                             Execução hospedada no Streamlit
                                      Community Cloud, integrada ao
                                      Supabase.
  -----------------------------------------------------------------------

A função `read_setting()` procura cada configuração nesta ordem:
variáveis de ambiente do sistema operacional, arquivo `.env` carregado
pelo `python-dotenv` e Secrets do Streamlit. Quando `APP_RUNTIME` está
definido, seu valor tem prioridade sobre a detecção automática. Um valor
fora da lista permitida interrompe a inicialização com `ValueError`.

Quando `APP_RUNTIME` não está definido, o módulo verifica as três
configurações necessárias ao Supabase (`SUPABASE_URL`,
`SUPABASE_PUBLISHABLE_KEY` e `SUPABASE_SERVICE_ROLE_KEY`). Se todas
estiverem presentes, o modo retornado é `local_supabase`. Se nenhuma
estiver presente, o modo retornado é `local_demo`. Uma configuração
Supabase parcial é tratada como erro de configuração, em vez de ser
silenciosamente interpretada como demonstração.

### 11.8.1. Configuração em cada ambiente [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

**Demonstração local (`local_demo`).** O arquivo `.env` deve conter
`APP_RUNTIME=local_demo` e `GEMINI_API_KEY`. Nesse modo, a aplicação não
exige login e utiliza o armazenamento local previsto para a
demonstração. Mesmo que existam credenciais Supabase no ambiente, a
seleção explícita de `local_demo` tem prioridade.

**Desenvolvimento local integrado (`local_supabase`).** O arquivo `.env`
deve conter `GEMINI_API_KEY` e as três configurações Supabase. A linha
`APP_RUNTIME=local_demo` deve ser removida ou comentada. Não é
obrigatório declarar `APP_RUNTIME=local_supabase`, pois a presença do
conjunto completo de credenciais identifica esse modo automaticamente
quando não há seleção explícita.

**Streamlit Community Cloud (`cloud`).** As configurações devem ser
cadastradas em **Settings → Secrets**. Para que o log e a variável
interna indiquem explicitamente o ambiente hospedado, deve ser definido
`APP_RUNTIME = "cloud"` junto das credenciais Gemini e Supabase. Não é
necessário criar ou enviar um arquivo `.env` para o Cloud. A seleção
explícita `cloud` prevalece sobre a detecção automática das credenciais.

O nome `cloud` identifica o contexto de execução configurado pela
aplicação; não altera o provedor de autenticação nem substitui o
Supabase. Como `AUTH_ENABLED` e `SUPABASE_ENABLED` são definidos como
`not IS_LOCAL_DEMO`, ambos permanecem ativos nos modos `local_supabase`
e `cloud`. Somente `local_demo` desativa autenticação e integração
Supabase.

### 11.8.2. Diagnóstico [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Ao carregar o módulo, a aplicação registra somente o modo identificado,
por meio da mensagem `[RUNTIME] Ambiente identificado: <modo>`. Esse
registro permite conferir se a configuração foi interpretada como
esperado sem expor chaves ou credenciais. A mensagem é emitida na
inicialização do módulo e pode reaparecer após reinicialização ou novo
processo; não representa, por si só, uma execução do pipeline RAG.

A identificação do runtime deve ser analisada separadamente das métricas
de inicialização da interface, autenticação, carregamento do histórico e
execução RAG. O valor do runtime descreve a configuração selecionada,
não o tempo de processamento nem o estado de uma pergunta específica.

## 12. Registro da integração MultiQuery e observabilidade da recuperação [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A expansão MultiQuery foi integrada ao fluxo principal do LangGraph.
Para cada pergunta, o Gemini produz até três reformulações. O Retriever
executa uma busca independente para cada consulta: a pergunta original e
cada uma das três reformulações. O parâmetro `top_k=10` é aplicado
separadamente em cada busca, e não ao conjunto consolidado. Assim,
quatro consultas podem gerar até 40 ocorrências brutas (4 × 10), antes
da consolidação. Em seguida, os resultados são reunidos, as duplicatas
são removidas e, para cada documento repetido, é preservada a menor
distância cosseno encontrada. Portanto, o número de documentos únicos
pode ser superior a dez. O limite efetivo dessa união é a quantidade de
documentos distintos disponíveis no corpus; com os 15 arquivos atuais, o
conjunto consolidado pode conter até 15 documentos únicos. O total
consolidado é encaminhado ao Reranker, que seleciona até cinco
documentos.

Na implementação inicial da integração, o Reranker comparava todos os
documentos consolidados exclusivamente com a pergunta original. Essa
estratégia foi posteriormente revista após a validação descrita na seção
12.3. Na versão final da V1, cada documento é comparado com a consulta
que efetivamente o recuperou (`matched_query`). O limite permanece em
até cinco documentos (`top_n=5`) e o threshold
`RERANKER_THRESHOLD = 0.10` continua sendo aplicado no roteamento
condicional. Não foi introduzido um corte adicional pela distância do
Retriever.

Para permitir esse diagnóstico, cada candidato passou a preservar a
consulta que efetivamente o recuperou, seu índice na lista de consultas
e a distância vetorial. Esses dados acompanham o documento até o
Reranker e são apresentados no painel individual da resposta. Assim, a
tabela do Retriever mostra a consulta responsável pela recuperação e a
distância; a tabela do Reranker mostra a mesma origem, a distância
herdada e o score produzido pelo CrossEncoder. Os logs do nó Rerank
também exibem essas informações.

Nos oito testes completos realizados após a integração, cada execução
utilizou a pergunta original e três reformulações. A consolidação
retornou entre 12 e 14 documentos únicos. Seis execuções seguiram para
geração e duas foram encerradas pelo roteamento `no_documents`, pois o
melhor score do Reranker ficou abaixo do threshold. Foram observados,
nesses dois casos, scores máximos de 0,0290 e 0,0839. Esses resultados
não justificam, isoladamente, alterar o threshold.

A expansão MultiQuery apresentou latência entre 0,91 e 8,87 segundos; as
quatro buscas vetoriais, entre 0,33 e 1,70 segundo; o Reranker, entre
0,60 e 2,36 segundos; e a geração Gemini, entre 1,25 e 9,00 segundos. A
primeira execução também sofreu o custo de carregamento inicial dos
modelos, portanto, ela não é utilizada como referência direta de
desempenho em regime estável.

Durante a integração, a persistência da métrica `multi_query` foi
inicialmente rejeitada pela constraint
`rag_stage_metrics_stage_name_check`. A constraint foi corrigida no
banco para aceitar essa etapa. A validação local posterior confirmou a
gravação das quatro métricas (`multi_query`, `retriever`, `reranker` e
`gemini`) em quatro execuções consecutivas, inclusive em uma execução
cuja chamada ao Gemini falhou. A consulta direta à tabela
`public.rag_stage_metrics` confirmou os registros e suas durações.

A avaliação deve considerar o tamanho e a cobertura da base: o corpus
atual contém apenas 15 arquivos TXT relativamente curtos. Quando uma
política ou procedimento não contém os detalhes necessários, o sistema
não tem como produzir uma resposta completa com fundamentação. Essa
limitação é documental, não necessariamente uma falha do algoritmo de
recuperação. Por isso, o MultiQuery permanece integrado, sem novas
otimizações prematuras; a próxima avaliação deve usar perguntas,
documentos esperados e respostas verificáveis.

### 12.1. Comportamento de contingência quando o serviço Gemini está indisponível [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A integração também contempla uma contingência para falhas temporárias
na geração das consultas alternativas. Quando a chamada do Gemini
utilizada pelo MultiQuery retorna indisponibilidade, o fluxo registra um
aviso e prossegue com a pergunta original, sem reformulações. O
Retriever executa então uma busca convencional, mantendo o restante do
pipeline de recuperação e reranking. Essa alternativa preserva a
possibilidade de continuidade da consulta, mas não equivale ao cenário
com quatro buscas e não garante a mesma cobertura de documentos.

Os registros de execução analisados demonstraram respostas de
contingência com `consultas=1`, `alternativas=0` e até dez documentos
recuperados. Também foram observadas chamadas posteriores ao Gemini para
geração que falharam enquanto o serviço permanecia indisponível.
Portanto, a contingência do MultiQuery evita que a falha na expansão
interrompa automaticamente a recuperação, mas a geração final continua
dependendo da disponibilidade do modelo.

### 12.2. Ajuste final do indicador e da rolagem da conversa [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

A posição do fragmento responsável pelo acompanhamento do processamento
foi ajustada para permanecer dentro da coluna principal da conversa,
imediatamente antes do campo de entrada. O indicador visual foi mantido
em iframe isolado, sem comandos de rolagem global da página. Para a
navegação até a mensagem mais recente, foi mantido um direcionamento
específico ao último elemento de mensagem, com tentativas adicionais
após a atualização do layout. A validação manual confirmou que a
navegação alcança a pergunta mais recente; a rolagem até o limite
absoluto inferior da página ainda pode apresentar pequena diferença
visual. Como o comportamento principal está funcional, não foi
introduzida nova alteração.

### 12.3. Pareamento do Reranker com a consulta de origem do documento [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Durante a validação integrada do MultiQuery, foi identificado um limite
na estratégia inicial de reranking. Embora cada documento pudesse ser
recuperado por uma das quatro consultas --- pergunta original e até três
reformulações ---, todos os candidatos eram posteriormente comparados
somente com a pergunta original.

O comportamento se mostrou problemático em perguntas cuja formulação
utilizava termos diferentes daqueles presentes na política. Um exemplo
foi a consulta sobre utilizar o próprio carro em uma viagem corporativa.
A recuperação por uma reformulação do MultiQuery localizava o documento
pertinente, mas o Reranker, ao comparar esse documento exclusivamente
com a pergunta original, atribuía uma pontuação muito baixa e podia
descartá-lo. Em uma formulação como "veículo corporativo", o documento
era reconhecido com maior facilidade. O problema não estava
necessariamente na ausência do documento no Retriever, mas na
incompatibilidade entre a formulação original e o texto recuperado na
etapa seguinte.

A alteração final preservou, em cada documento, o campo `matched_query`,
que identifica a consulta responsável por sua recuperação. O `graph.py`
encaminha essa consulta junto ao respectivo documento, e o `reranker.py`
monta cada par do Cross-Encoder utilizando a consulta de origem e o
conteúdo documental correspondente.

O fluxo final passou a ser:

1.  O MultiQuery gera a pergunta original e até três reformulações.
2.  O Retriever executa uma busca para cada consulta e associa cada
    resultado à consulta que o recuperou.
3.  Os resultados são consolidados e duplicatas são removidas,
    preservando a consulta de origem associada ao documento.
4.  O Reranker avalia cada par formado pela consulta de origem
    (`matched_query`) e pelo documento correspondente.
5.  Os documentos são ordenados pelo score do Cross-Encoder e são
    mantidos até cinco candidatos.
6.  O threshold `0.10` continua sendo utilizado pelo roteamento
    condicional para decidir se há contexto suficiente para chamar o
    Generator.

A mudança não aumentou a quantidade de pares avaliados pelo
Cross-Encoder. Se a consolidação entregar 14 documentos únicos, o
Reranker continua avaliando 14 pares --- um por documento. O que mudou
foi a pergunta usada em cada par: antes, todos utilizavam a pergunta
original; agora, cada documento utiliza a consulta que o recuperou.
Portanto, não foram adicionadas novas rodadas de reranking nem
multiplicado o número de comparações.

A validação foi realizada em ambiente local e repetida no Streamlit
Community Cloud. O cenário do próprio veículo, que anteriormente podia
receber score insuficiente apesar de o documento ter sido localizado por
uma reformulação, passou a recuperar o contexto pertinente com o novo
pareamento. Os demais casos avaliados também apresentaram ordenações
coerentes com as consultas de origem. Os tempos permaneceram próximos
aos observados anteriormente, sem aumento relevante perceptível nas
execuções aquecidas.

Os logs locais registraram conjuntos consolidados entre 12 e 14
documentos únicos nas quatro execuções analisadas. O tempo do Reranker
variou conforme a execução e o aquecimento do modelo, sem evidência de
aumento estrutural causado pela alteração. A validação correspondente no
Cloud apresentou comportamento e tempos próximos aos já observados
naquele ambiente.

**Decisão técnica:** manter o pareamento por `matched_query` na V1. A
alteração melhora a coerência entre a etapa de recuperação e a avaliação
do Cross-Encoder, sem aumentar o número de pares processados. Os scores
do Cross-Encoder continuam sendo valores de relevância, não
probabilidades; sua interpretação deve considerar a consulta
efetivamente utilizada em cada par.

### 12.4. Encerramento da V1 e evolução do diagnóstico de erros [📖](#índice-hierárquico-dos-capítulos-e-subseções-com-acesso-direto-aos-títulos-correspondentes)

Com a validação do pareamento por `matched_query` em ambiente local e no
Streamlit Community Cloud, a V1 foi considerada encerrada. A
implementação atual mantém o fluxo MultiQuery, a consolidação dos
documentos, o reranking por consulta de origem, o threshold configurado
e a geração fundamentada no contexto selecionado.

A melhoria de diagnóstico dos erros foi registrada como evolução futura,
não como pendência para a entrega da V1. Atualmente, o registro de
falhas identifica a etapa, o status e o tipo da exceção, preservando as
métricas das etapas anteriores. Entretanto, em alguns cenários, essa
informação não é suficiente para explicar a causa operacional nem
indicar com clareza o que deve ser investigado. Um registro como
`TypeError`, por exemplo, identifica a categoria da falha, mas não
revela sozinho a operação ou o argumento que a provocou.

Em uma próxima evolução, será avaliada uma melhoria centralizada da
observabilidade de exceções, contemplando as diferentes etapas do
pipeline --- MultiQuery, Retriever, Reranker, Generator e persistência.
O objetivo será preservar a mensagem técnica original da exceção,
identificar a etapa e o contexto operacional relevante e, quando houver
informação suficiente, apresentar uma explicação mais legível no painel
de métricas.

Essa evolução deverá manter a separação entre diagnóstico técnico e
mensagem apresentada ao usuário final. Também deverá evitar a exposição
de credenciais, dados pessoais, perguntas, respostas ou outros conteúdos
sensíveis nos logs. A implementação deverá ser acompanhada de testes
controlados de falhas por etapa, sem comprometer a entrega de respostas
nem a persistência das métricas.
