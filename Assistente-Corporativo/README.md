# Assistente Corporativo --- RAG

## Navegação pela documentação

Índice hierárquico dos capítulos e subseções. Os links levam diretamente aos títulos correspondentes.

- [1. Sobre o projeto](#1-sobre-o-projeto)
- [2. Tecnologias utilizadas](#2-tecnologias-utilizadas)
- [3. Desenvolvimento](#3-desenvolvimento)
  - [3.1. Etapa 1 --- Entendimento do problema e definição da solução](#31-etapa-1-entendimento-do-problema-e-definição-da-solução)
  - [3.2. Etapa 2 --- Indexação dos documentos](#32-etapa-2-indexação-dos-documentos)
    - [3.2.1. Modelo de embeddings](#321-modelo-de-embeddings)
    - [3.2.2. Banco de dados vetorial](#322-banco-de-dados-vetorial)
    - [3.2.3. Processo de ingestão](#323-processo-de-ingestão)
    - [3.2.4. Organização das configurações](#324-organização-das-configurações)
  - [3.3. Etapa 3 --- Recuperação semântica (Retriever)](#33-etapa-3-recuperação-semântica-retriever)
    - [3.3.1. Conexão com o banco vetorial](#331-conexão-com-o-banco-vetorial)
    - [3.3.2. Busca semântica](#332-busca-semântica)
    - [3.3.3. Primeiro teste de recuperação](#333-primeiro-teste-de-recuperação)
  - [3.4. Etapa 4 --- Reranking dos documentos](#34-etapa-4-reranking-dos-documentos)
    - [3.4.1. Modelo Cross-Encoder](#341-modelo-cross-encoder)
    - [3.4.2. Implementação](#342-implementação)
    - [3.4.3. Integração com o Retriever](#343-integração-com-o-retriever)
    - [3.4.4. Testes realizados](#344-testes-realizados)
    - [3.4.5. Conclusão dos testes](#345-conclusão-dos-testes)
  - [3.5. Etapa 5 --- Geração de respostas com LLM](#35-etapa-5-geração-de-respostas-com-llm)
  - [3.6. Etapa 6 --- Orquestração do fluxo com LangGraph](#36-etapa-6-orquestração-do-fluxo-com-langgraph)
    - [3.6.1. Estado compartilhado (GraphState)](#361-estado-compartilhado-graphstate)
    - [3.6.2. Nós do grafo](#362-nós-do-grafo)
    - [3.6.3. Roteamento condicional baseado no score do Reranker](#363-roteamento-condicional-baseado-no-score-do-reranker)
    - [3.6.4. Testes do roteamento condicional](#364-testes-do-roteamento-condicional)
    - [3.6.5. Conclusão e pontos de atenção](#365-conclusão-e-pontos-de-atenção)
- [4. Etapa 7 --- Testes avançados e avaliação do RAG](#4-etapa-7-testes-avançados-e-avaliação-do-rag)
  - [4.1. Resumo dos testes realizados](#41-resumo-dos-testes-realizados)
  - [4.2. Conclusão da avaliação e configuração escolhida](#42-conclusão-da-avaliação-e-configuração-escolhida)
- [5. Interface web com Streamlit](#5-interface-web-com-streamlit)
  - [5.1. Organização visual](#51-organização-visual)
  - [5.2. Gerenciamento de conversas na sessão](#52-gerenciamento-de-conversas-na-sessão)
  - [5.3. Integração com o LangGraph](#53-integração-com-o-langgraph)
  - [5.4. Indicador visual de processamento](#54-indicador-visual-de-processamento)
  - [5.5. Estado atual e próximos ajustes](#55-estado-atual-e-próximos-ajustes)
- [6. Arquitetura atual do LangGraph](#6-arquitetura-atual-do-langgraph)
- [7. Estrutura atual do projeto](#7-estrutura-atual-do-projeto)
  - [7.1. Diretório de testes](#71-diretório-de-testes)
- [8. Como executar](#8-como-executar)
  - [8.1. Executar a ingestão dos documentos](#81-executar-a-ingestão-dos-documentos)
  - [8.2. Executar o teste de recuperação e reranking](#82-executar-o-teste-de-recuperação-e-reranking)
  - [8.3. Executar o fluxo completo com LangGraph](#83-executar-o-fluxo-completo-com-langgraph)
  - [8.4. Executar a interface web](#84-executar-a-interface-web)
- [9. Documentação do desafio](#9-documentação-do-desafio)
- [10. Etapa 9 --- Cadastro de usuários, administração e hospedagem](#10-etapa-9-cadastro-de-usuários-administração-e-hospedagem)
  - [10.1. Decisões de escopo](#101-decisões-de-escopo)
  - [10.2. Arquitetura-alvo em avaliação](#102-arquitetura-alvo-em-avaliação)
  - [10.3. Fluxo de acesso previsto](#103-fluxo-de-acesso-previsto)
  - [10.4. Modelo de dados inicial](#104-modelo-de-dados-inicial)
  - [10.5. Segurança e configuração](#105-segurança-e-configuração)
  - [10.6. Persistência e hospedagem do ChromaDB](#106-persistência-e-hospedagem-do-chromadb)
  - [10.7. Estrutura de código planejada](#107-estrutura-de-código-planejada)
  - [10.8. Plano de implementação](#108-plano-de-implementação)
  - [10.9. Decisões sobre propriedade da plataforma e papéis da aplicação](#109-decisões-sobre-propriedade-da-plataforma-e-papéis-da-aplicação)
  - [10.10. Estrutura relacional criada no Supabase](#1010-estrutura-relacional-criada-no-supabase)
  - [10.11. Row Level Security (RLS) e privilégios SQL](#1011-row-level-security-rls-e-privilégios-sql)
  - [10.12. Modelagem das métricas técnicas do RAG](#1012-modelagem-das-métricas-técnicas-do-rag)
  - [10.13. Políticas e privilégios das tabelas de métricas](#1013-políticas-e-privilégios-das-tabelas-de-métricas)
  - [10.14. Decisões de arquitetura e pontos ainda pendentes](#1014-decisões-de-arquitetura-e-pontos-ainda-pendentes)
  - [10.15. Implementação dos módulos de banco e métricas](#1015-implementação-dos-módulos-de-banco-e-métricas)
  - [10.16. Estado da Etapa 9](#1016-estado-da-etapa-9)
  - [10.17. Integração da autenticação e controle de sessão](#1017-integração-da-autenticação-e-controle-de-sessão)
    - [10.17.1. Separação entre cliente de autenticação e cliente administrativo](#10171-separação-entre-cliente-de-autenticação-e-cliente-administrativo)
    - [10.17.2. Duração máxima da sessão](#10172-duração-máxima-da-sessão)
    - [10.17.3. Integração com `app.py`](#10173-integração-com-apppy)
    - [10.17.4. Validação funcional realizada](#10174-validação-funcional-realizada)
    - [10.17.5. Estado atual e próximas atividades](#10175-estado-atual-e-próximas-atividades)
- [11. Padrão de comentários e manutenção do código](#11-padrão-de-comentários-e-manutenção-do-código)
  - [11.1. Nomenclatura dos painéis](#111-nomenclatura-dos-painéis)
  - [11.2. Escopo de acesso definido para o piloto](#112-escopo-de-acesso-definido-para-o-piloto)
  - [11.3. Persistência e isolamento do histórico](#113-persistência-e-isolamento-do-histórico)
  - [11.4. Associação das métricas às mensagens e recuperação no histórico](#114-associação-das-métricas-às-mensagens-e-recuperação-no-histórico)
    - [11.4.1. Associação entre mensagens e execuções](#1141-associação-entre-mensagens-e-execuções)
    - [11.4.2. Persistência e recuperação](#1142-persistência-e-recuperação)
    - [11.4.3. Sincronização da interface](#1143-sincronização-da-interface)
    - [11.4.4. Validação e resultado](#1144-validação-e-resultado)
    - [11.4.5. Regras de acesso](#1145-regras-de-acesso)
    - [11.4.6. Estado atual](#1146-estado-atual)
- [12. Consolidação da V1 e evolução do produto](#12-consolidação-da-v1-e-evolução-do-produto)
  - [12.1. Encerramento da implantação](#121-encerramento-da-implantação)
  - [12.2. Ocorrência operacional no Streamlit Community Cloud](#122-ocorrência-operacional-no-streamlit-community-cloud)
  - [12.3. Instrumentação diagnóstica de `background_jobs.py`](#123-instrumentação-diagnóstica-de-backgroundjobspy)
  - [12.4. Reorganização do Painel Estatístico](#124-reorganização-do-painel-estatístico)
  - [12.5. Distinção entre os painéis](#125-distinção-entre-os-painéis)
  - [12.6. Próxima fase de evolução](#126-próxima-fase-de-evolução)
  - [12.7. Princípio de manutenção](#127-princípio-de-manutenção)
- [13. Registro da integração MultiQuery e observabilidade da recuperação](#13-registro-da-integração-multiquery-e-observabilidade-da-recuperação)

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

> **Status do projeto:** concluímos a construção do pipeline RAG, sua
> integração à interface Streamlit, a autenticação com Supabase Auth, a
> persistência de conversas e mensagens, a associação das respostas às
> métricas de execução e a publicação da V1 no Streamlit Community Cloud.
> O ambiente publicado apresentou execuções completas após uma
> reinicialização da aplicação. A causa da instabilidade pontual observada
> anteriormente ainda não foi determinada; por isso, mantemos o
> acompanhamento operacional. A implantação da V1 está encerrada como
> marco de entrega, e iniciamos uma nova fase de evolução incremental.
> Permanecem como pontos de validação contínua os testes de autorização
> dos três papéis, o isolamento multiusuário e a revisão das políticas de
> segurança.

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

<a id="etapa-1-definicao-da-solucao"></a>
### 3.1. Etapa 1 --- Entendimento do problema e definição da solução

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

<a id="etapa-2-indexacao-dos-documentos"></a>
### 3.2. Etapa 2 --- Indexação dos documentos

Nesta etapa foi implementado o processo de ingestão dos documentos,
responsável por preparar os textos e armazenar seus embeddings em um
banco de dados vetorial.

#### 3.2.1. Modelo de embeddings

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

#### 3.2.2. Banco de dados vetorial

Foi escolhido o **ChromaDB**, utilizando armazenamento persistente em
disco. Essa escolha permite manter os documentos e seus embeddings
armazenados localmente, sem depender de um serviço externo para
consultar a base vetorial.

-   Diretório do banco: `database/chroma_db`

-   Nome da coleção: `assistente_corporativo`

-   Métrica de comparação: distância por cosseno (`cosine`)

#### 3.2.3. Processo de ingestão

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

#### 3.2.4. Organização das configurações

A configuração dos diretórios e modelos foi centralizada no arquivo
`src/config.py`.

Entre as configurações definidas estão o diretório raiz do projeto, o
diretório dos chunks, o diretório do banco vetorial, o nome da coleção
do ChromaDB e o modelo de embeddings.

Os caminhos são definidos utilizando `pathlib`, com base na localização
do próprio arquivo de configuração. Isso evita depender de caminhos
absolutos específicos da máquina utilizada para executar o projeto.

<a id="etapa-3-recuperacao-semantica-retriever"></a>
### 3.3. Etapa 3 --- Recuperação semântica (Retriever)

Após a indexação, foi implementado o mecanismo responsável por localizar
os documentos mais relevantes para cada pergunta. Essa funcionalidade
foi desenvolvida no arquivo `src/retriever.py`.

#### 3.3.1. Conexão com o banco vetorial

Foi criada a função `get_collection()`, responsável por conectar ao
banco persistente do ChromaDB e recuperar a coleção já existente.

#### 3.3.2. Busca semântica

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

#### 3.3.3. Primeiro teste de recuperação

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

<a id="etapa-4-reranking-dos-documentos"></a>
### 3.4. Etapa 4 --- Reranking dos documentos

Após implementar a recuperação semântica, foi adicionada uma etapa de
**reranking**, com o objetivo de melhorar a ordenação dos documentos
recuperados.

A busca vetorial identifica documentos semanticamente próximos da
pergunta. Entretanto, proximidade vetorial não significa necessariamente
que o documento seja o mais relevante para responder àquela pergunta
específica. O reranking permite realizar uma segunda avaliação dos
resultados, considerando conjuntamente a pergunta e o conteúdo de cada
documento.

#### 3.4.1. Modelo Cross-Encoder

Foi escolhido o modelo `BAAI/bge-reranker-v2-m3`.

Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares
formados por pergunta e documento. Diferentemente do modelo de
embeddings, que representa os textos em vetores para permitir a busca
semântica, o Cross-Encoder analisa diretamente cada par de textos e
produz uma pontuação de relevância.

Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao
documento em relação à pergunta. As pontuações do reranker são valores
de relevância, não probabilidades.

#### 3.4.2. Implementação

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

#### 3.4.3. Integração com o Retriever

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

#### 3.4.4. Testes realizados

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

#### 3.4.5. Conclusão dos testes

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

<a id="etapa-5-geracao-de-respostas-com-llm"></a>
### 3.5. Etapa 5 --- Geração de respostas com LLM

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

<a id="etapa-6-orquestracao-do-fluxo-com-langgraph"></a>
### 3.6. Etapa 6 --- Orquestração do fluxo com LangGraph

Após implementar separadamente a recuperação, o reranking e a geração de
respostas, foi criado o arquivo `src/graph.py` para orquestrar essas
etapas utilizando LangGraph. O grafo integrado é utilizado pela
interface Streamlit por meio da chamada `rag_graph.invoke()`.

#### 3.6.1. Estado compartilhado (GraphState)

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

#### 3.6.2. Nós do grafo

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

#### 3.6.3. Roteamento condicional baseado no score do Reranker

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

#### 3.6.4. Testes do roteamento condicional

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

#### 3.6.5. Conclusão e pontos de atenção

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

## 4. Etapa 7 --- Testes avançados e avaliação do RAG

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

### 4.1. Resumo dos testes realizados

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

### 4.2. Conclusão da avaliação e configuração escolhida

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

## 5. Interface web com Streamlit

A interface web foi implementada no arquivo `app.py` e conectada ao
fluxo compilado do LangGraph. O Streamlit é responsável pela interação
com o colaborador; a recuperação, o reranking e a geração continuam
sendo executados pelos módulos do RAG.

### 5.1. Organização visual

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

### 5.2. Gerenciamento de conversas na sessão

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

### 5.3. Integração com o LangGraph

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

### 5.4. Indicador visual de processamento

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

### 5.5. Estado atual e próximos ajustes

A estrutura visual e a interação básica foram implementadas. A próxima
validação deverá observar o comportamento em diferentes perguntas, a
recuperação do histórico e o tratamento de caracteres especiais. Também
foi identificada uma demora perceptível na abertura inicial da
aplicação. A investigação de desempenho será realizada separadamente,
medindo o tempo de inicialização dos modelos de embeddings e reranking e
a criação dos recursos utilizados pelo RAG.

A otimização de carregamento ainda não foi implementada e não deve ser
considerada concluída nesta versão.

## 6. Arquitetura atual do LangGraph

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

## 7. Estrutura atual do projeto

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

│   ├── graph.py

│   ├── database.py             # Cliente Supabase compartilhado

│   └── metrics.py              # Persistência opcional das métricas do RAG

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

### 7.1. Diretório de testes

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

## 8. Como executar

Os comandos abaixo devem ser executados a partir da raiz do projeto, com
o ambiente virtual ativado e as dependências instaladas.

### 8.1. Executar a ingestão dos documentos

``` bash

python -m src.ingest
```

A ingestão deve ser executada quando for necessário inserir ou atualizar
documentos na base vetorial.

### 8.2. Executar o teste de recuperação e reranking

``` bash

python -m src.retriever
```

### 8.3. Executar o fluxo completo com LangGraph

``` bash

python -m src.graph
```

A execução do fluxo utiliza a chave de API do Gemini configurada no
ambiente. A primeira execução poderá levar mais tempo devido ao
carregamento dos modelos.

### 8.4. Executar a interface web

Com o ambiente virtual ativado e as dependências instaladas, execute na
raiz do projeto:

``` bash
streamlit run app.py
```

A interface será aberta no navegador. No código atual, a importação do
grafo e o carregamento dos modelos E5/CrossEncoder ocorrem sob demanda,
quando a primeira pergunta é enviada. Nas execuções seguintes, os
módulos permanecem no cache de importação do Python.

## 9. Documentação do desafio

O arquivo [`README_DESAFIO.md`](README_DESAFIO.md) mantém os requisitos
originais do desafio, preservados separadamente da documentação de
implementação deste projeto.

## 10. Etapa 9 --- Cadastro de usuários, administração e hospedagem

### 10.1. Decisões de escopo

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

### 10.2. Arquitetura-alvo em avaliação

A arquitetura inicial proposta separa a interface, a identidade dos
usuários, os dados transacionais e a recuperação vetorial:

  -----------------------------------------------------------------------
  Camada                  Tecnologia/serviço      Responsabilidade
                          proposto                
  ----------------------- ----------------------- -----------------------
  Interface               Streamlit               Apresentar o chat e o
                                                  painel administrativo

  Hospedagem da aplicação Streamlit Community     Publicar a demonstração
                          Cloud                   web

  Identidade e            Supabase Auth           Login, sessão e
  autenticação                                    validação do perfil já
                                                  integrados à aplicação

  Banco relacional        PostgreSQL gerenciado   Perfis, papéis,
                          pelo Supabase           conversas, mensagens,
                                                  auditoria e métricas
                                                  técnicas

  RAG                     LangGraph existente     Orquestrar Retriever,
                                                  Reranker e Generator

  Banco vetorial          ChromaDB existente      Armazenar e recuperar
                                                  os vetores documentais

  Modelos                 E5-small, BGE Reranker  Embeddings, reranking e
                          e Gemini                geração
  -----------------------------------------------------------------------

O Supabase Auth foi escolhido para evitar implementar armazenamento e
verificação de senhas manualmente. O projeto Supabase foi criado na
região de São Paulo. A integração da autenticação com a aplicação ainda
precisa ser implementada. A chave administrativa do serviço deverá
existir somente no backend/Secrets e nunca no navegador ou no
repositório.

O PostgreSQL não substituirá o ChromaDB: o banco relacional ficará
responsável pelos dados de usuários e conversas; o ChromaDB continuará
responsável pela busca vetorial.

### 10.3. Fluxo de acesso previsto

1.  O visitante abre o endereço público da demonstração.
2.  A aplicação apresenta a tela de login.
3.  O serviço de autenticação valida as credenciais e estabelece a
    sessão.
4.  A aplicação consulta o perfil e o papel do usuário.
5.  Usuários comuns acessam o chat e seus próprios históricos.
6.  O administrador também recebe acesso às funções de gerenciamento de
    usuários.
7.  Toda operação de leitura ou gravação de histórico deve ser filtrada
    e autorizada no backend pelo identificador do usuário autenticado.

Não haverá criação de conta pelo visitante. O primeiro administrador
deverá ser provisionado por procedimento controlado, fora de um fluxo
público de cadastro. Depois, esse administrador poderá criar ou convidar
os demais usuários.

### 10.4. Modelo de dados inicial

O esquema relacional inicial foi criado no projeto Supabase e contempla:

  Entidade/tabela   Dados e finalidade
  ----------------- ---------------------------------------------------------
  `profiles`        Identificador do usuário, nome, papel e estado da conta
  `conversations`   Conversas pertencentes a um usuário
  `messages`        Perguntas e respostas associadas a uma conversa
  `activity_logs`   Eventos administrativos e de segurança relevantes

A identidade e as credenciais ficam sob responsabilidade do Supabase
Auth; `profiles` mantém os dados complementares e utiliza o mesmo UUID
da conta em `auth.users`. As políticas de acesso foram criadas com Row
Level Security (RLS) no PostgreSQL. A integração da aplicação com essas
tabelas e a validação por sessões reais ainda estão pendentes.

### 10.5. Segurança e configuração

-   Segredos e chaves de API serão configurados nos Secrets da
    hospedagem ou em variáveis de ambiente locais.
-   Arquivos `.env` e `.streamlit/secrets.toml` com credenciais não
    poderão ser versionados.
-   A chave `service_role` do Supabase, se utilizada, será
    exclusivamente de servidor e nunca será exposta ao cliente.
-   As permissões administrativas serão verificadas no backend; ocultar
    botões na interface não será considerado controle de acesso
    suficiente.
-   O histórico será sempre associado à identidade autenticada.
-   A aplicação deverá tratar sessão expirada, usuário bloqueado e
    falhas de autenticação sem revelar informações sensíveis.

### 10.6. Persistência e hospedagem do ChromaDB

A persistência local do ChromaDB funciona no ambiente de desenvolvimento
atual, mas não deve ser considerada automaticamente durável em uma
hospedagem gerenciada. O diretório local da aplicação poderá ser
reinicializado ou não oferecer persistência garantida entre
implantações.

Antes da publicação, será necessário decidir e testar como os documentos
e vetores serão mantidos disponíveis. As alternativas incluem hospedar o
ChromaDB em ambiente com volume persistente ou migrar a camada vetorial
para um serviço gerenciado compatível. Nenhuma migração foi decidida ou
implementada nesta etapa.

### 10.7. Estrutura de código planejada

A organização abaixo é uma proposta para orientar a implementação. Os
arquivos ainda não devem ser considerados existentes:

``` text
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
introduzidos gradualmente. A interface RAG existente deverá ser
preservada durante essa evolução.

### 10.8. Plano de implementação

-   [ ] Validar a arquitetura de autenticação e a criação controlada do
    primeiro administrador.
-   [x] Criar o projeto PostgreSQL/Supabase na região de São Paulo.
-   [x] Criar as tabelas iniciais de perfis, conversas, mensagens e
    logs.
-   [x] Definir os papéis `admin`, `support` e `collaborator` no banco.
-   [x] Criar políticas RLS e ajustar privilégios SQL das tabelas
    iniciais.
-   [x] Criar as tabelas de métricas técnicas do RAG e suas políticas
    RLS.
-   [x] Configurar as opções do Supabase Auth e integrar login, logout,
    validação do perfil e controle de duração da sessão ao Streamlit.
-   [ ] Concluir a autorização funcional dos papéis e validar as
    permissões no backend com sessões reais.
-   [ ] Implementar cadastro, bloqueio e reativação de usuários pelo
    administrador.
-   [ ] Integrar o histórico persistente, isolado por usuário.
-   [x] Adaptar o `app.py` para exigir login, preservando os recursos
    existentes da interface e do fluxo RAG.
-   [ ] Definir e validar a persistência do ChromaDB/documentos no
    ambiente de hospedagem.
-   [ ] Preparar a implantação pública e configurar as variáveis
    secretas.
-   [ ] Executar testes de acesso anônimo, usuário comum, administrador,
    isolamento de histórico, sessão expirada e usuário bloqueado.
-   [ ] Validar a demonstração publicada e atualizar as instruções de
    instalação e operação.

**Status da Etapa 9:** o projeto Supabase foi criado na região de São
Paulo. As tabelas relacionais iniciais e as tabelas de métricas foram
criadas. As políticas RLS, os privilégios SQL e as permissões de
execução das funções auxiliares foram conferidos por consultas ao
catálogo do PostgreSQL. Essas verificações confirmam a configuração
estrutural, mas ainda não substituem testes de autorização com sessões
reais dos três papéis. A autenticação na aplicação, a persistência do
histórico, a associação entre execução e usuário, a gestão de usuários e
a hospedagem continuam pendentes. A gravação das métricas técnicas já
possui integração inicial no código, ainda sujeita a testes de ponta a
ponta.

### 10.9. Decisões sobre propriedade da plataforma e papéis da aplicação

Foi definida uma separação explícita entre a administração da plataforma
Supabase e a administração funcional do Assistente Corporativo:

-   **Proprietário da plataforma Supabase:** somente o responsável pelo
    projeto terá acesso ao painel Supabase, às configurações do projeto,
    ao banco, à autenticação e às credenciais administrativas. Essa
    conta não é um papel da aplicação.
-   **`admin` (papel da aplicação):** administrador funcional do
    Assistente. Poderá consultar as informações administrativas e as
    métricas, além de futuramente gerenciar usuários e configurações da
    aplicação. Não recebe, por isso, acesso ao painel Supabase.
-   **`support`:** poderá consultar exclusivamente métricas técnicas e
    indicadores agregados do RAG. Não deverá consultar o conteúdo das
    perguntas, respostas, conversas ou a associação entre uma execução e
    a identidade do colaborador.
-   **`collaborator`:** poderá utilizar o chat e, quando o histórico for
    integrado, consultar somente suas próprias conversas e mensagens.
    Não terá acesso às métricas nem às funções administrativas.

Não haverá cadastro público. As contas serão provisionadas de forma
controlada pelo responsável/administração da aplicação. O fluxo de
criação de usuários pelo painel administrativo ainda será implementado.

O primeiro usuário foi criado no Supabase Auth. O trigger criou
automaticamente seu registro em `public.profiles` com o papel padrão
`collaborator`. Em seguida, o papel foi promovido manualmente para
`admin` por SQL, mantendo o status `active`. O UUID e o e-mail da conta
não são reproduzidos nesta documentação. A coluna `profiles.role` aceita
`admin`, `support` e `collaborator`, e a coluna `profiles.status` aceita
`active` e `blocked`.

### 10.10. Estrutura relacional criada no Supabase

O banco PostgreSQL gerenciado pelo Supabase foi criado no projeto
`assistente_corporativo_rag`, na região de São Paulo. O PostgreSQL foi
escolhido para os dados transacionais e de controle de acesso. Ele não
substitui o ChromaDB, que continua sendo a base vetorial do RAG.

As tabelas iniciais criadas no schema `public` são:

  ---------------------------------------------------------------------
  Tabela                             Finalidade
  ---------------------------------- ----------------------------------
  `profiles`                         Perfil complementar do usuário,
                                     papel (`role`), estado (`status`)
                                     e vínculo com `auth.users`

  `conversations`                    Conversas pertencentes a um
                                     usuário (`user_id`)

  `messages`                         Mensagens de usuário/assistente
                                     vinculadas a uma conversa, com
                                     fontes em JSONB

  `activity_logs`                    Registro de eventos
                                     administrativos e de auditoria,
                                     com ator, alvo, ação, detalhes e
                                     data
  ---------------------------------------------------------------------

Foram criados índices para localizar conversas por usuário, mensagens
por conversa e eventos de auditoria por data. A exclusão de um perfil
está relacionada às regras de integridade referencial definidas nas
chaves estrangeiras.

### 10.11. Row Level Security (RLS) e privilégios SQL

A RLS foi habilitada nas quatro tabelas iniciais. As políticas foram
criadas para que o banco aplique as regras de acesso por registro, além
dos controles que futuramente serão feitos no backend.

Resumo das políticas criadas:

  ---------------------------------------------------------------------
  Tabela                             Regra de acesso configurada
  ---------------------------------- ----------------------------------
  `profiles`                         Usuário consulta o próprio perfil;
                                     administrador pode consultar
                                     perfis e atualizar perfis

  `conversations`                    Administrador consulta/gerencia
                                     todas; colaborador consulta e
                                     gerencia somente as próprias;
                                     suporte não recebe acesso

  `messages`                         Administrador consulta mensagens;
                                     colaborador consulta e insere
                                     mensagens apenas em suas próprias
                                     conversas; suporte não recebe
                                     acesso

  `activity_logs`                    Consulta permitida somente ao
                                     administrador
  ---------------------------------------------------------------------

As funções auxiliares `is_active_user()`, `is_admin()`, `is_support()` e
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

### 10.12. Modelagem das métricas técnicas do RAG

Foi decidido que as métricas devem ser associadas a cada execução de uma
pergunta, e não somente ao usuário. Cada envio ao RAG terá um
identificador único `execution_id` (UUID). Assim, perguntas repetidas
pelo mesmo colaborador geram execuções independentes e medições
próprias.

Para separar desempenho técnico de identidade e conteúdo das conversas,
foram criadas três tabelas:

  ---------------------------------------------------------------------
  Tabela                             Finalidade e decisão
  ---------------------------------- ----------------------------------
  `rag_executions`                   Uma linha por execução:
                                     identificador, início/fim, tempo
                                     total, estado e etapa de erro

  `rag_stage_metrics`                Uma linha por etapa da execução:
                                     Retriever, Reranker ou Gemini,
                                     duração, quantidades de
                                     entrada/saída, melhor score,
                                     tokens, modelo e estado

  `rag_execution_owners`             Associação separada entre
                                     execução, `user_id` e
                                     `conversation_id`; acesso
                                     reservado ao administrador
  ---------------------------------------------------------------------

A tabela de etapas possui restrição para os nomes `retriever`,
`reranker` e `gemini`, além de estados `success`, `error` e `skipped`. A
execução possui estados `running`, `success`, `error` e `no_documents`.
Os campos de duração são armazenados em milissegundos. Os campos de
tokens poderão ser preenchidos quando os metadados de uso forem
disponibilizados pela resposta da API do Gemini.

**Decisão de privacidade:** as tabelas técnicas não armazenam o texto da
pergunta, a resposta gerada nem o conteúdo dos documentos. O vínculo com
o usuário e a conversa fica em `rag_execution_owners`, separada das
métricas técnicas. Dessa forma, o perfil `support` pode analisar o
comportamento do RAG sem consultar diretamente a identidade do
colaborador ou o conteúdo da conversa.

### 10.13. Políticas e privilégios das tabelas de métricas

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

### 10.14. Decisões de arquitetura e pontos ainda pendentes

As decisões tomadas nesta etapa foram:

1.  Manter PostgreSQL/Supabase para identidade, perfis, conversas,
    mensagens, auditoria e métricas operacionais.
2.  Manter ChromaDB como banco vetorial nesta versão; não migrar agora
    para pgvector ou outro banco vetorial.
3.  Usar `execution_id` como identificador principal de cada execução
    técnica do RAG e manter a identidade do usuário em tabela separada.
4.  Separar os papéis `admin`, `support` e `collaborator` do acesso de
    proprietário ao painel Supabase.
5.  Aplicar defesa em profundidade: privilégios SQL, RLS e validações no
    backend, sem confiar apenas na interface Streamlit.
6.  Não armazenar texto de perguntas/respostas nas tabelas de métricas.
7.  Manter a chave `service_role` exclusivamente no backend.

Ainda estão pendentes: configurar e testar as opções do Supabase Auth;
implementar login e sessão no Streamlit; implementar provisionamento,
bloqueio e reativação de usuários; integrar a persistência de conversas
e mensagens; associar as execuções métricas ao usuário/conversa; validar
a gravação das métricas em cenários reais; testar o acesso com sessões
reais de `admin`, `support` e `collaborator`; e decidir/testar a
persistência do ChromaDB na hospedagem.

A criação das tabelas e a inspeção das políticas/privilégios foram
concluídas no Supabase, mas isso não deve ser descrito como autenticação
ou autorização da aplicação já finalizadas. A persistência técnica
inicial das métricas foi integrada ao fluxo Streamlit/LangGraph. A
próxima atividade é implementar e testar o Supabase Auth, sem remover
funcionalidades existentes da interface e do fluxo RAG.

### 10.15. Implementação dos módulos de banco e métricas

**Cliente Supabase (`src/database.py`):**

-   Carrega `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` do ambiente ou
    dos Secrets do Streamlit.
-   Mantém um cliente Supabase compartilhado em cache e permite sua
    renovação com `refresh=True`.
-   Oferece modo opcional (`required=False`) para recursos que podem
    operar sem o banco e modo obrigatório (`required=True`) para
    operações que dependem do Supabase.
-   Evita imprimir credenciais nos logs.
-   Utiliza `service_role`, portanto permanece restrito ao backend. Esse
    cliente é destinado às operações internas e não representa a sessão
    autenticada de um colaborador.

**Persistência de métricas (`src/metrics.py`):**

-   `start_execution()` cria o registro da execução em `rag_executions`,
    com UUID, horário UTC e estado inicial `running`.
-   `save_stage_metric()` registra as etapas `retriever`, `reranker` e
    `gemini` em `rag_stage_metrics`.
-   As métricas incluem duração, quantidades de entrada/saída, melhor
    score, tokens, modelo, estado e código de erro opcional.
-   `finish_execution()` registra horário final, duração total e estado
    (`success`, `error` ou `no_documents`).
-   `save_execution_owner()` disponibiliza a gravação separada do
    vínculo entre execução, usuário e conversa; sua integração ao fluxo
    de autenticação permanece pendente.
-   A persistência é opcional: falhas na telemetria não devem
    interromper a execução do RAG.
-   As tabelas técnicas não recebem o texto das perguntas, respostas ou
    conteúdo dos chunks.

**Integração com Streamlit e LangGraph (`app.py` e `src/graph.py`):**

1.  O `app.py` inicia o registro da execução e obtém um `execution_id`.
2.  O grafo e os modelos são importados sob demanda, no primeiro envio
    de pergunta.
3.  O `execution_id` é incluído no estado inicial do LangGraph.
4.  Os nós Retrieve, Rerank e Generate coletam métricas e as retornam em
    `stage_metrics`.
5.  O `app.py` persiste as métricas de cada etapa e finaliza o registro
    da execução.
6.  As falhas de persistência são tratadas sem interromper a resposta do
    RAG.

O tempo total registrado inclui a importação inicial do grafo e o
carregamento dos modelos quando ocorrem na primeira pergunta. A duração
da etapa Gemini mede especificamente o intervalo da chamada à API.

**Estado da integração:**

-   A gravação das métricas técnicas está conectada ao fluxo
    Streamlit/LangGraph.
-   A função `save_execution_owner()` ainda não está integrada ao fluxo.
-   A autenticação de usuários e a consulta ao perfil em `profiles`
    ainda não estão integradas ao aplicativo.
-   O histórico de conversas e mensagens permanece em
    `st.session_state`.
-   `is_metrics_enabled()` verifica a presença das credenciais, não a
    disponibilidade efetiva do serviço.
-   Os cenários de falha de conexão e falha de gravação ainda precisam
    de testes funcionais específicos.

**Funcionalidades da interface mantidas:**

-   Criação e alternância de conversas durante a sessão.
-   Exibição de até cinco perguntas recentes únicas e seleção para
    reutilização.
-   Escape de Markdown nos rótulos laterais.
-   Exibição imediata da pergunta enviada.
-   Respostas formatadas em Markdown.
-   Expander com documentos utilizados e downloads dos documentos-fonte
    disponíveis.
-   Indicador personalizado de processamento com animação.
-   Tentativa de rolagem automática.
-   Execução da recuperação e geração pelo LangGraph.

### 10.16. Estado da Etapa 9

A camada de conexão com o Supabase e a persistência técnica das métricas
estão implementadas e integradas ao fluxo Streamlit/LangGraph.
Permanecem pendentes a associação das execuções aos usuários e
conversas, a autenticação, a persistência relacional do histórico e a
administração de contas.

Os próximos componentes da aplicação são a autenticação e gestão de
sessões, o provisionamento administrativo de usuários e a persistência
relacional do histórico de conversas e mensagens.


### 10.17. Integração da autenticação e controle de sessão

Implementei a autenticação da aplicação utilizando o Supabase Auth,
mantendo separadas as responsabilidades do serviço de identidade, do
banco relacional e do fluxo RAG.

No módulo `src/auth.py`, concentrei as operações de autenticação e
gerenciamento da sessão. O módulo utiliza a chave pública do Supabase
para criar um cliente individual de autenticação, sem reutilizar o
cliente administrativo baseado em `service_role`. Essa separação permite
que as consultas realizadas com a identidade do usuário sejam submetidas
às políticas de Row Level Security (RLS).

O processo de entrada ficou organizado nas seguintes operações:

1. Recebo o e-mail e a senha informados na interface.
2. Envio as credenciais ao Supabase Auth por meio de
   `sign_in_with_password()`.
3. Recupero a identidade e a sessão retornadas pelo serviço.
4. Consulto o registro correspondente em `public.profiles`.
5. Verifico se a conta está ativa e se o papel pertence ao conjunto
   permitido pela aplicação: `admin`, `support` ou `collaborator`.
6. Armazeno o cliente autenticado, os dados básicos do usuário, o perfil
   validado e os tokens necessários à sessão no estado do Streamlit.

A aplicação não considera o usuário autorizado apenas porque o
Supabase Auth aceitou a senha. A validação do perfil também precisa ser
concluída. Contas inativas, bloqueadas, sem perfil ou com papel não
reconhecido não devem prosseguir para o assistente.

#### 10.17.1. Separação entre cliente de autenticação e cliente administrativo

Mantive dois usos distintos do SDK:

- O cliente de autenticação utiliza a chave pública e a sessão individual
  do usuário. É a identidade utilizada nas operações que devem respeitar
  as políticas RLS.
- O cliente administrativo de `src/database.py` utiliza a chave
  `service_role` e permanece restrito às operações internas do backend,
  como a persistência da telemetria técnica.

O cliente administrativo não representa a identidade do colaborador e
não deve ser utilizado para consultar ou alterar conversas em nome de
um usuário. A chave `service_role` não deve ser enviada ao navegador,
incluída em componentes visuais ou versionada no repositório.

#### 10.17.2. Duração máxima da sessão

Defini uma duração máxima de dez minutos a partir do login. O controle
utiliza `time.monotonic()` e não é renovado por atividade do usuário nem
pela renovação dos tokens do Supabase.

O módulo mantém o instante inicial do login e verifica o tempo decorrido
antes de liberar o cliente autenticado. Ao atingir o limite, a aplicação
encerra a sessão, limpa os dados locais de autenticação e exige novo
login.

Na interface Streamlit, a verificação periódica foi integrada por meio
de `st.fragment(run_every="30s")`, compatível com a versão utilizada no
ambiente de desenvolvimento. O limite é de duração total da sessão, e
não um temporizador de inatividade.

#### 10.17.3. Integração com `app.py`

Adaptei o `app.py` para apresentar a tela de login antes de inicializar
e disponibilizar a interface de conversação. Depois da autenticação e
da validação do perfil, a aplicação libera o fluxo que já existia.

Também incluí a identificação da conta autenticada e a ação de logout.
Ao sair, a sessão do Supabase é encerrada quando possível e os dados
locais de autenticação e de conversação mantidos na sessão do Streamlit
são limpos, evitando que o próximo usuário da mesma sessão do navegador
herde o estado visual anterior.

A integração preservou os recursos existentes: criação e alternância
de conversas em sessão, perguntas recentes, apresentação imediata da
pergunta enviada, respostas em Markdown, fontes em expander, downloads
dos documentos disponíveis, indicador de processamento, rolagem
automática e execução do LangGraph com registro das métricas técnicas.

#### 10.17.4. Validação funcional realizada

Validei manualmente o fluxo pela interface, utilizando a conta
administrativa inicial. Os testes realizados confirmaram:

- apresentação da tela de login para uma sessão sem autenticação;
- entrada com credenciais válidas e exibição do perfil;
- envio de perguntas e apresentação das respostas do RAG;
- criação e alternância de conversas mantidas na sessão;
- seleção de perguntas recentes;
- funcionamento da rolagem automática;
- logout manual e retorno à tela de login;
- expiração automática após o limite de dez minutos;
- retorno à tela de login após a expiração e possibilidade de autenticar
  novamente.

Durante a validação, também executei perguntas e naveguei pela interface
para verificar se a integração de autenticação havia afetado o
comportamento anterior. Os recursos observados permaneceram funcionais.

Esses resultados correspondem a testes manuais com a conta utilizada.
Ainda não representam a validação completa dos três papéis, nem
comprovam isolamento entre usuários ou autorização de todas as operações
diretamente no banco.

#### 10.17.5. Estado atual e próximas atividades

A autenticação básica e o controle de duração da sessão estão
integrados e tiveram seu fluxo principal validado manualmente. A
autorização específica de `admin`, `support` e `collaborator` ainda
precisa ser exercitada com contas e sessões distintas.

As próximas atividades são concluir os testes de autorização, implementar
o provisionamento e gerenciamento administrativo de contas e integrar
a persistência de conversas e mensagens ao PostgreSQL. A interface
continua mantendo o histórico em `st.session_state`; portanto, a
recuperação de conversas entre sessões ainda não está implementada.

Os ajustes visuais adicionais da tela de login e da área principal
permanecem como refinamento posterior. A prioridade é concluir as
funcionalidades, a segurança e os testes antes de realizar o acabamento
visual.



## 11. Padrão de comentários e manutenção do código

O código-fonte mantém os comentários explicativos já existentes. As novas
implementações devem complementar essas explicações, sem apagar ou resumir
comentários anteriores. A documentação deve priorizar blocos funcionais,
funções, decisões técnicas, entradas e saídas e pontos seguros de manutenção,
sem inserir comentários redundantes em todas as linhas.

No `app.py`, os blocos de navegação, painel estatístico, estado das conversas,
renderização das mensagens e execução do RAG devem possuir comentários que
permitam localizar rapidamente cada responsabilidade pelo recurso de busca
do VS Code (`Ctrl+Shift+F`). Nos módulos menores, os comentários existentes
permanecem e são complementados quando necessário. Todo novo arquivo também
deve nascer com documentação didática em português.

### 11.1. Nomenclatura dos painéis

- **Painel de métricas:** expander exibido junto à resposta do assistente,
  contendo os detalhes da execução específica (Retriever, Reranker, Gemini,
  tokens e tempos).
- **Painel estatístico:** página independente para indicadores agregados,
  gráficos e tabelas sobre a operação da plataforma.

A nomenclatura visual do menu do Streamlit foi alinhada para “Painel
estatístico”.

### 11.2. Escopo de acesso definido para o piloto

- `admin`: utiliza o assistente, consulta exclusivamente as próprias conversas,
  visualiza o painel estatístico e administra usuários e acessos conforme as
  permissões administrativas implementadas.
- `support`: utiliza o assistente, consulta exclusivamente as próprias
  conversas e visualiza métricas técnicas, sem administrar usuários.
- `collaborator`: utiliza o assistente e consulta exclusivamente as próprias
  conversas e mensagens; não acessa métricas nem o painel estatístico.

O histórico normal da aplicação não concede acesso global às conversas de
terceiros a nenhum dos três papéis. Uma eventual funcionalidade futura de
auditoria ou consulta de conversas de terceiros deverá ser separada e possuir
regras próprias de autorização.

O acesso ao painel Supabase é independente da conta do Assistente Corporativo.
Uma conta de suporte ou colaborador no aplicativo não recebe, por isso,
permissão de acesso ao projeto Supabase. Como o backend utiliza `service_role`,
a autorização precisa ser aplicada explicitamente no servidor antes de cada
consulta ou operação protegida.

### 11.3. Persistência e isolamento do histórico

As tabelas `conversations` e `messages` são utilizadas para persistir o
histórico relacional. As operações de listagem, leitura, renomeação e gravação
devem restringir os registros ao `user_id` autenticado, independentemente do
papel. A utilização de `service_role` no backend exige filtros e verificações
explícitas, pois essa credencial ignora RLS.

A associação entre uma mensagem e sua execução RAG é realizada por
`execution_id` quando disponível. A implementação deve preservar as
funcionalidades existentes da interface, incluindo fontes e recursos de
apresentação das métricas conforme o papel autorizado.

O planejamento permanece: concluir os testes de isolamento e permissões dos
três perfis; validar o painel estatístico e a administração de usuários;
retomar os experimentos de MultiQuery; avaliar ChromaDB versus PostgreSQL
pgvector; preparar hospedagem; e consolidar a documentação final.

### 11.4. Associação das métricas às mensagens e recuperação no histórico

Após integrar a persistência das métricas do RAG, iniciei a validação da
apresentação dessas informações junto às respostas do assistente. Durante os
testes, identifiquei que as métricas eram gravadas no banco de dados, mas nem
sempre eram exibidas corretamente na interface, principalmente ao navegar
entre o chat e o painel estatístico ou ao recuperar conversas anteriores.

A investigação identificou três pontos principais:

- O módulo `history.py` recuperava as mensagens sem consultar as tabelas
  `rag_stage_metrics` e `rag_executions` para reconstruir as métricas.
- A mensagem do assistente não recebia diretamente o `execution_id` da
  execução que produziu a resposta.
- A sincronização do `app.py`, ao retornar do painel estatístico, podia
  substituir métricas recuperadas do banco por valores vazios ou nulos
  mantidos no estado da sessão.

#### 11.4.1. Associação entre mensagens e execuções

Adicionei a coluna `execution_id` à tabela `public.messages` e criei um índice
parcial para facilitar a consulta das mensagens associadas a execuções:

```sql
ALTER TABLE public.messages
    ADD COLUMN IF NOT EXISTS execution_id uuid;

CREATE INDEX IF NOT EXISTS idx_messages_execution_id
    ON public.messages (execution_id)
    WHERE execution_id IS NOT NULL;
```

A alteração permite relacionar diretamente uma mensagem de resposta à
execução registrada em `rag_executions`, que possui as métricas individuais
armazenadas em `rag_stage_metrics`.

#### 11.4.2. Persistência e recuperação

No `background_jobs.py`, ajustei o processo de persistência para encaminhar
o `execution_id` ao salvamento da resposta do assistente. Assim, novas
mensagens podem manter a referência direta à execução correspondente.

No `history.py`, ampliei a recuperação para consultar o identificador da
execução, buscar as métricas das etapas e recuperar a duração total e o estado
em `rag_executions`. Os dados são organizados para utilização pelo componente
de apresentação de métricas. O parâmetro `execution_id` foi mantido opcional
na gravação de mensagens, preservando a compatibilidade com registros sem
execução associada.

#### 11.4.3. Sincronização da interface

No `app.py`, corrigi a sincronização executada ao retornar do painel
estatístico. As métricas recuperadas do histórico passaram a ser preservadas,
e os dados mantidos em memória são utilizados como alternativa quando o
histórico não fornece informações de execução.

#### 11.4.4. Validação e resultado

Após a substituição dos módulos corrigidos, foram realizados testes manuais
pela interface, incluindo envio de novas perguntas, apresentação das métricas,
navegação para o painel estatístico durante o processamento, retorno ao chat
e recuperação das informações no histórico.

A compilação sintática dos três módulos alterados (`history.py`,
`background_jobs.py` e `app.py`) foi validada sem erros. Essa verificação não
substitui uma bateria automatizada de integração com o Supabase.

O comportamento observado passou a corresponder ao esperado nos cenários
exercitados. Algumas mensagens antigas continuam sem métricas porque foram
gravadas antes da implementação da associação direta por `execution_id`.
Não foi realizado preenchimento artificial desses identificadores, pois isso
poderia associar uma resposta a uma execução incorreta.

#### 11.4.5. Regras de acesso

A apresentação das métricas individuais permanece subordinada aos papéis
definidos para a aplicação:

- `admin`: pode utilizar o assistente, consultar suas próprias conversas,
  visualizar métricas e administrar usuários e acessos conforme as
  funcionalidades administrativas.
- `support`: pode utilizar o assistente, consultar suas próprias conversas
  e visualizar métricas técnicas, sem administrar usuários.
- `collaborator`: pode utilizar o assistente e consultar exclusivamente
  suas próprias conversas, sem acesso às métricas.

O painel estatístico apresenta indicadores agregados da operação; o painel
de métricas apresenta detalhes técnicos de uma execução específica. O
histórico normal não concede acesso global às conversas de terceiros.

#### 11.4.6. Estado atual

A persistência e a recuperação das métricas foram ajustadas para manter a
associação entre a mensagem de resposta e sua execução RAG. Os testes
funcionais realizados indicaram comportamento adequado nas situações
verificadas.

Permanecem como atividades de validação a conferência sistemática dos
identificadores nas três tabelas, os testes de falha de persistência e a
validação de autorização com contas distintas para os três papéis.


---

## 12. Consolidação da V1 e evolução do produto

### 12.1. Encerramento da implantação

Concluímos a implantação inicial da V1 no Streamlit Community Cloud. A
aplicação está publicada e reúne a interface Streamlit, o pipeline RAG
orquestrado pelo LangGraph, a autenticação pelo Supabase Auth, a persistência
relacional de conversas e mensagens e a telemetria técnica das execuções.

A publicação permitiu utilizar a aplicação fora do ambiente local, observar
o comportamento real do processamento e persistir dados de execução no
Supabase. Consideramos encerrada a etapa de implantação para avançar à
evolução funcional, sem interpretar esse marco como certificação definitiva
de estabilidade ou encerramento de todas as validações de segurança.

### 12.2. Ocorrência operacional no Streamlit Community Cloud

Durante a operação, observamos uma ocorrência pontual em que os logs
esperados do processamento RAG deixaram de aparecer. A aplicação continuava
publicada, mas não apresentava os registros de execução esperados. Após
realizarmos um reboot pelo Streamlit Community Cloud, os logs voltaram a
aparecer e o processamento foi retomado.

No arquivo de logs posterior à reinicialização identificamos duas execuções
completas. A primeira levou aproximadamente 54,65 segundos e a segunda
aproximadamente 5,41 segundos. Nas duas execuções foram registrados o
encerramento do grafo, a persistência das métricas, a gravação da resposta no
Supabase e a finalização do worker com status `success`. Na segunda execução,
o resultado registrou cinco documentos processados.

A diferença de duração pode estar relacionada à inicialização ou ao
aquecimento dos componentes, mas não comprovamos essa hipótese. Também não
identificamos a causa raiz da ausência anterior de logs. Portanto,
registramos o reboot como procedimento que restabeleceu o funcionamento
observado, e não como correção definitiva. Como a reinicialização pode
reprocessar dependências e inicializar novamente os modelos, consideramos
normal que a recuperação possa levar mais tempo.

### 12.3. Instrumentação diagnóstica de `background_jobs.py`

Para permitir uma investigação mais precisa caso a ocorrência se repita,
preparamos uma versão diagnóstica de `src/background_jobs.py`, baseada no
arquivo vigente obtido do repositório GitHub no momento da preparação. A
instrumentação acrescenta eventos com timestamp UTC e `flush=True` em etapas
como início do worker, gravação inicial em `rag_executions`, associação de
propriedade, importação do grafo, chamada a `rag_graph.invoke()`, persistência
das métricas, atualização da execução e gravação da resposta.

A versão diagnóstica foi compilada sintaticamente. Ela foi entregue como
arquivo separado para eventual substituição controlada, mas sua preparação
não significa que tenha sido implantada no Streamlit Cloud ou incorporada ao
repositório. Não realizamos commit nem push dessa instrumentação. Mantemos a
versão publicada sem alterações preventivas enquanto não houver evidência
que justifique uma correção.

### 12.4. Reorganização do Painel Estatístico

Consolidamos a apresentação dos indicadores operacionais. A distribuição
dos estados passou a ser apresentada na tabela **Execuções e resultados**,
na coluna esquerda, contemplando total de execuções consultadas,
concluídas (`success`), com erro (`error`), sem documentos
(`no_documents`) e em andamento (`running`). Na coluna direita permanece a
tabela **Desempenho por etapa**, com quantidade de registros, tempo médio,
entradas e saídas de cada etapa do pipeline.

Substituímos o gráfico de barras de distribuição de status por um gráfico de
linha **Quantidade de execuções por dia**, com janela de 30 dias. A série
agrega pela data local de Brasília e inclui dias sem registros com valor
zero. A consulta permanece limitada às últimas 500 execuções dentro da
janela; os totais e a série representam os registros retornados por esse
limite, não necessariamente todo o histórico em cenários de volume superior.

Os timestamps permanecem armazenados em UTC. Realizamos a conversão para
UTC-3 exclusivamente na camada de apresentação do `app.py`. Valores com
fuso explícito são convertidos a partir do offset informado; valores sem
fuso são interpretados como UTC, conforme o padrão de gravação adotado. O
histórico apresenta o campo **Início (UTC-3)** no formato
`dd/mm/aaaa hh:mm:ss`. A conversão não altera os valores persistidos.

Mantemos a separação entre telemetria agregada e conteúdo das conversas. O
Painel Estatístico não apresenta perguntas, respostas, e-mails ou
identificadores de usuários.

### 12.5. Distinção entre os painéis

Adotamos nomenclatura distinta para duas áreas da aplicação:

- **Painel Estatístico:** página de indicadores agregados, gráficos e
  tabelas sobre a operação da plataforma.
- **Painel de métricas:** expander associado a uma resposta específica, com
  detalhes técnicos daquela execução, incluindo etapas do Retriever,
  Reranker e Gemini, documentos, scores, tempos e tokens quando disponíveis.

Essa separação evita confundir indicadores operacionais globais com os
detalhes de uma execução individual.

### 12.6. Próxima fase de evolução

Passamos a organizar a evolução do produto em entregas incrementais,
preservando o comportamento validado e medindo os efeitos de cada mudança.
A sequência definida é:

1. **Melhorias pontuais no Painel Estatístico:** implementar a primeira
   melhoria priorizada e validar seus efeitos sem reformular toda a página.
2. **MultiQuery:** testar reformulações da pergunta antes da recuperação e
   comparar quantidade e relevância dos documentos, qualidade das respostas,
   latência adicional e consumo/custo de tokens.
3. **Avaliação do ChromaDB versus PostgreSQL com pgvector:** comparar
   desempenho, qualidade da busca, persistência, manutenção, custos e
   integração com Supabase antes de decidir por uma migração.
4. **Estabilidade e desempenho:** acompanhar os modos `local_demo`,
   `local_supabase` e `cloud`, observando inicialização, carregamento de
   modelos, latência e comportamento após reinicializações.

A migração para pgvector permanece como hipótese técnica, não como decisão
assumida. Utilizaremos o ChromaDB atual como referência e consideraremos os
resultados dos experimentos de MultiQuery antes de propor qualquer mudança.
A migração somente será realizada se houver benefício técnico demonstrável
e um plano de migração e retorno controlados.

Também mantemos no radar a revisão da auditoria de autenticação, o
tratamento de erros, a validação das políticas de segurança e os testes de
isolamento multiusuário.

### 12.7. Princípio de manutenção

Seguimos uma abordagem incremental: preservar o que funciona, obter
evidências antes de alterar o código, testar cada mudança e atualizar a
documentação com o comportamento efetivamente observado. Diferenciamos
sempre funcionalidades implementadas, testes executados, hipóteses e
atividades planejadas.


## 13. Registro da integração MultiQuery e observabilidade da recuperação

Integrei a expansão MultiQuery ao fluxo principal do LangGraph. Para cada pergunta, o Gemini produz até três reformulações; o Retriever executa uma busca para a pergunta original e para cada alternativa, com Top 10 por consulta. Em seguida, consolido os resultados, removo duplicatas e mantenho, para cada documento, a menor distância cosseno encontrada. O conjunto consolidado não é limitado artificialmente a dez documentos: pode conter mais de dez candidatos únicos, pois resulta da união das quatro buscas.

O Reranker recebe os candidatos consolidados, mas continua comparando cada documento com a pergunta original. Seleciono os cinco primeiros documentos e mantenho o threshold `RERANKER_THRESHOLD = 0.10` no roteamento condicional. Não introduzi um corte adicional pela distância do Retriever: primeiro amplio a observabilidade e acumulo evidências reais para avaliar se essa regra é necessária.

Para permitir esse diagnóstico, passei a preservar em cada candidato a consulta que efetivamente o recuperou, seu índice na lista de consultas e a distância vetorial. Esses dados acompanham o documento até o Reranker e são apresentados no painel individual da resposta. Assim, a tabela do Retriever mostra a consulta responsável pela recuperação e a distância; a tabela do Reranker mostra a mesma origem, a distância herdada e o score produzido pelo CrossEncoder. Os logs do nó Rerank também exibem essas informações.

Nos oito testes completos realizados após a integração, cada execução utilizou a pergunta original e três reformulações. A consolidação retornou entre 12 e 14 documentos únicos. Seis execuções seguiram para geração e duas foram encerradas pelo roteamento `no_documents`, pois o melhor score do Reranker ficou abaixo do threshold. Foram observados, nesses dois casos, scores máximos de 0,0290 e 0,0839. Esses resultados não justificam, isoladamente, alterar o threshold.

A expansão MultiQuery apresentou latência entre 0,91 e 8,87 segundos; as quatro buscas vetoriais, entre 0,33 e 1,70 segundo; o Reranker, entre 0,60 e 2,36 segundos; e a geração Gemini, entre 1,25 e 9,00 segundos. A primeira execução também sofreu o custo de carregamento inicial dos modelos, portanto não a utilizo como referência direta de desempenho em regime estável.

Identifiquei ainda que a persistência da métrica da etapa `multi_query` era rejeitada pela constraint `rag_stage_metrics_stage_name_check`. A expansão e a recuperação continuaram funcionando, mas essa métrica não foi gravada no banco durante os testes. O status da etapa foi mantido nos valores já aceitos (`success` ou `skipped`), e o fallback para a pergunta original passou a ser indicado nos detalhes. A constraint do banco precisa ser alinhada ao catálogo de etapas quando a persistência específica de `multi_query` for habilitada.

A avaliação deve considerar o tamanho e a cobertura da base: o corpus atual contém apenas 15 arquivos TXT relativamente curtos. Quando uma política ou procedimento não contém os detalhes necessários, o sistema não tem como produzir uma resposta completa com fundamentação. Essa limitação é documental, não necessariamente uma falha do algoritmo de recuperação. Por isso, mantenho o MultiQuery integrado e evito novas otimizações prematuras; a próxima avaliação deve usar perguntas, documentos esperados e respostas verificáveis.
