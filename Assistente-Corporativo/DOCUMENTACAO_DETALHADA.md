# Documentação Detalhada - Assistente Corporativo RAG
Este documento reúne a documentação técnica completa do Assistente Corporativo RAG, apresentando em detalhes sua arquitetura, implementação, componentes, decisões técnicas, configurações, integrações e evolução do desenvolvimento. Seu objetivo é registrar o funcionamento da solução e fornecer uma referência técnica para compreender, manter e dar continuidade ao projeto.

## Navegação pela documentação

> **Visão geral:** [README.md](README.md) — resumo do projeto para leitura rápida.  
> **Documentação de testes:** [DOCUMENTACAO_TESTES.md](DOCUMENTACAO_TESTES.md) — metodologia, experimentos, métricas, diagnósticos e resultados de validação.  
> **Documentação original do desafio:** [README_DESAFIO.md](README_DESAFIO.md) — enunciado, requisitos e exemplos fornecidos para o desafio.    

---
## Índice hierárquico dos capítulos e subseções, com acesso direto aos títulos correspondentes.

- [1. Sobre o projeto](#1-sobre-o-projeto-)
- [2. Tecnologias utilizadas](#2-tecnologias-utilizadas-)
- [3. Desenvolvimento](#3-desenvolvimento-)
  - [3.1. Etapa 1 - Entendimento do problema e definição da solução](#31-etapa-1---entendimento-do-problema-e-definição-da-solução-)
  - [3.2. Etapa 2 - Indexação dos documentos (`embeddings.py`)](#32-etapa-2---indexação-dos-documentos-)
    - [3.2.1. Modelo de embeddings](#321-modelo-de-embeddings-)
    - [3.2.2. Banco de dados vetorial](#322-banco-de-dados-vetorial-)
    - [3.2.3. Processo de ingestão (`ingest.py`)](#323-processo-de-ingestão-)
    - [3.2.4. Organização das configurações](#324-organização-das-configurações-)
  - [3.3. Etapa 3 - Recuperação semântica (`retriever.py`)](#33-etapa-3---recuperação-semântica-retriever-)
    - [3.3.1. Conexão com o banco vetorial](#331-conexão-com-o-banco-vetorial-)
    - [3.3.2. Busca semântica](#332-busca-semântica-)
    - [3.3.3. Primeiro teste de recuperação](#333-primeiro-teste-de-recuperação-)
  - [3.4. Etapa 4 - Reranking dos documentos (`reranker.py`)](#34-etapa-4---reranking-dos-documentos-)
    - [3.4.1. Modelo Cross-Encoder](#341-modelo-cross-encoder-)
    - [3.4.2. Implementação](#342-implementação-)
    - [3.4.3. Integração com o Retriever](#343-integração-com-o-retriever-)
    - [3.4.4. Testes realizados](#344-testes-realizados-)
    - [3.4.5. Conclusão dos testes](#345-conclusão-dos-testes-)
  - [3.5. Etapa 5 - Geração de respostas com LLM (`generator.py`)](#35-etapa-5---geração-de-respostas-com-llm-)
  - [3.6. Etapa 6 - Orquestração do fluxo com LangGraph (`graph.py`)](#36-etapa-6---orquestração-do-fluxo-com-langgraph-)
    - [3.6.1. Estado compartilhado (GraphState)](#361-estado-compartilhado-graphstate-)
    - [3.6.2. Nós do grafo](#362-nós-do-grafo-)
    - [3.6.3. Roteamento condicional baseado no score do Reranker](#363-roteamento-condicional-baseado-no-score-do-reranker-)
    - [3.6.4. Testes do roteamento condicional](#364-testes-do-roteamento-condicional-)
    - [3.6.5. Conclusão e pontos de atenção](#365-conclusão-e-pontos-de-atenção-)
- [4. Etapa 7 - Testes avançados e avaliação do RAG](#4-etapa-7---testes-avançados-e-avaliação-do-rag-)
  - [4.1. Resumo dos testes realizados](#41-resumo-dos-testes-realizados-)
  - [4.2. Conclusão da avaliação e configuração escolhida](#42-conclusão-da-avaliação-e-configuração-escolhida-)
- [5. Interface web com Streamlit (`app.py`)](#5-interface-web-com-streamlit-)
  - [5.1. Organização visual](#51-organização-visual-)
  - [5.2. Gerenciamento de conversas na sessão](#52-gerenciamento-de-conversas-na-sessão-)
  - [5.3. Integração com o LangGraph](#53-integração-com-o-langgraph-)
  - [5.4. Indicador visual de processamento](#54-indicador-visual-de-processamento-)
  - [5.5. Estado atual e próximos ajustes](#55-estado-atual-e-próximos-ajustes-)
- [6. Arquitetura atual do LangGraph](#6-arquitetura-atual-do-langgraph-)
- [7. Estrutura atual do projeto](#7-estrutura-atual-do-projeto-)
  - [7.1. Diretório de testes](#71-diretório-de-testes-)
- [8. Como executar](#8-como-executar-)
  - [8.1. Executar a ingestão dos documentos](#81-executar-a-ingestão-dos-documentos-)
  - [8.2. Executar o teste de recuperação e reranking](#82-executar-o-teste-de-recuperação-e-reranking-)
  - [8.3. Executar o fluxo completo com LangGraph](#83-executar-o-fluxo-completo-com-langgraph-)
  - [8.4. Executar a interface web](#84-executar-a-interface-web-)
- [9. Etapa 9 - Cadastro de usuários, administração e hospedagem](#9-etapa-9---cadastro-de-usuários-administração-e-hospedagem-)
  - [9.1. Decisões de escopo](#91-decisões-de-escopo-)
  - [9.2. Arquitetura-alvo em avaliação](#92-arquitetura-alvo-em-avaliação-)
  - [9.3. Fluxo de acesso previsto](#93-fluxo-de-acesso-previsto-)
  - [9.4. Modelo de dados inicial](#94-modelo-de-dados-inicial-)
  - [9.5. Segurança e configuração](#95-segurança-e-configuração-)
  - [9.6. Persistência e hospedagem do ChromaDB](#96-persistência-e-hospedagem-do-chromadb-)
  - [9.7. Estrutura de código planejada](#97-estrutura-de-código-planejada-)
  - [9.8. Plano de implementação](#98-plano-de-implementação-)
  - [9.9. Decisões sobre propriedade da plataforma e papéis da aplicação](#99-decisões-sobre-propriedade-da-plataforma-e-papéis-da-aplicação-)
  - [9.10. Estrutura relacional criada no Supabase](#910-estrutura-relacional-criada-no-supabase-)
  - [9.11. Row Level Security (RLS) e privilégios SQL](#911-row-level-security-rls-e-privilégios-sql-)
  - [9.12. Modelagem das métricas técnicas do RAG](#912-modelagem-das-métricas-técnicas-do-rag-)
  - [9.13. Políticas e privilégios das tabelas de métricas](#913-políticas-e-privilégios-das-tabelas-de-métricas-)
  - [9.14. Decisões de arquitetura e pontos ainda pendentes](#914-decisões-de-arquitetura-e-pontos-ainda-pendentes-)
  - [9.15. Implementação dos módulos de banco e métricas (`database.py`)](#915-implementação-dos-módulos-de-banco-e-métricas-)
    - [9.15.1 Persistência de métricas (`metrics.py`)](#9151-persistência-de-métricas-srcmetricspy-)
  - [9.16. Estado da Etapa 9](#916-estado-da-etapa-9-)
  - [9.17. Integração da autenticação e controle de sessão (`auth.py`)](#917-integração-da-autenticação-e-controle-de-sessão)
    - [9.17.1. Separação entre cliente de autenticação e cliente administrativo](#9171-separação-entre-cliente-de-autenticação-e-cliente-administrativo-)
    - [9.17.2. Duração máxima da sessão](#9172-duração-máxima-da-sessão-)
    - [9.17.3. Integração com app.py](#9173-integração-com-apppy-)
    - [9.17.4. Validação funcional realizada](#9174-validação-funcional-realizada-)
    - [9.17.5. Estado atual e próximas atividades](#9175-estado-atual-e-próximas-atividades-)
- [10. Padronização do código, interface e operação da aplicação](#10-padronização-do-código-interface-e-operação-da-aplicação-)
  - [10.1. Nomenclatura dos painéis](#101-nomenclatura-dos-painéis-)
  - [10.2. Escopo de acesso definido para o piloto](#102-escopo-de-acesso-definido-para-o-piloto-)
  - [10.3. Persistência e isolamento do histórico](#103-persistência-e-isolamento-do-histórico-)
  - [10.4. Associação das métricas às mensagens e recuperação no histórico (`history.py`)](#104-associação-das-métricas-às-mensagens-e-recuperação-no-histórico-)
    - [10.4.1. Associação entre mensagens e execuções](#1041-associação-entre-mensagens-e-execuções-)
    - [10.4.2. Persistência e recuperação (`background_jobs.py`)](#1042-persistência-e-recuperação-)
    - [10.4.3. Sincronização da interface](#1043-sincronização-da-interface-)
    - [10.4.4. Validação e resultado](#1044-validação-e-resultado-)
    - [10.4.5. Regras de acesso](#1045-regras-de-acesso-)
    - [10.4.6. Estado atual](#1046-estado-atual-)
- [11. Consolidação da V1 e evolução do produto](#11-consolidação-da-v1-e-evolução-do-produto-)
  - [11.1. Encerramento da implantação](#111-encerramento-da-implantação-)
  - [11.2. Ocorrência operacional no Streamlit Community Cloud](#112-ocorrência-operacional-no-streamlit-community-cloud-)
  - [11.3. Instrumentação diagnóstica preparada](#113-instrumentação-diagnóstica-preparada-)
  - [11.4. Reorganização do Painel Estatístico](#114-reorganização-do-painel-estatístico-)
  - [11.5. Distinção entre os painéis](#115-distinção-entre-os-painéis-)
  - [11.6. Próxima fase de evolução](#116-próxima-fase-de-evolução-)
  - [11.7. Princípio de manutenção](#117-princípio-de-manutenção-)
  - [11.8. Configuração e identificação dos ambientes de execução](#118-configuração-e-identificação-dos-ambientes-de-execução-)
  - [11.8.1. Configuração em cada ambiente](#1181-configuração-em-cada-ambiente-)
  - [11.8.2. Diagnóstico](#1182-diagnóstico-)
- [12. Registro da integração MultiQuery e observabilidade da recuperação](#12-registro-da-integração-multiquery-e-observabilidade-da-recuperação-)
  - [12.1. Comportamento de contingência quando o serviço Gemini está indisponível](#121-comportamento-de-contingência-quando-o-serviço-gemini-está-indisponível-)
  - [12.2. Ajuste final do indicador e da rolagem da conversa](#122-ajuste-final-do-indicador-e-da-rolagem-da-conversa-)


## 1. Sobre o projeto [📖](#navegação-pela-documentação)

Este projeto consiste no desenvolvimento de um assistente corporativo
baseado em **RAG (Retrieval-Augmented Generation)**, com o objetivo de
responder a dúvidas de colaboradores sobre a política de viagens e
despesas corporativas de uma empresa fictícia.

A solução utiliza os documentos disponibilizados como fonte de
conhecimento. A proposta é recuperar os documentos mais relevantes para
cada pergunta e, posteriormente, utilizar essas informações como
contexto para gerar respostas fundamentadas na documentação.

O desenvolvimento foi conduzido em etapas, abrangendo a preparação e
indexação dos documentos, a recuperação semântica, o reranking, a geração
de respostas e a orquestração do fluxo com LangGraph.

> **Status do projeto:** a V1 contempla o pipeline RAG integrado à interface
> Streamlit, a autenticação com Supabase Auth, a persistência de conversas e
> mensagens, a associação das respostas às métricas de execução e a publicação
> no Streamlit Community Cloud. A implantação inicial foi concluída como
> marco de entrega, e a fase atual está direcionada à evolução incremental
> da aplicação. Permanecem como pontos de validação contínua os testes de
> autorização dos três papéis, o isolamento multiusuário e a revisão das
> políticas de segurança.

## 2. Tecnologias utilizadas [📖](#navegação-pela-documentação)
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
## 3. Desenvolvimento [📖](#navegação-pela-documentação) 

<a id="etapa-1-definicao-da-solucao"></a> 
### 3.1. Etapa 1 - Entendimento do problema e definição da solução [📖](#navegação-pela-documentação)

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
### 3.2. Etapa 2 - Indexação dos documentos [📖](#navegação-pela-documentação)

Nesta etapa foi implementado o processo de ingestão dos documentos,
responsável por preparar os textos e armazenar seus embeddings em um
banco de dados vetorial.

#### 3.2.1. Modelo de embeddings [📖](#navegação-pela-documentação)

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

- `passage:` para os documentos que serão indexados.

- `query:` para as perguntas realizadas pelo usuário.

#### 3.2.2. Banco de dados vetorial [📖](#navegação-pela-documentação)

Foi escolhido o **ChromaDB**, utilizando armazenamento persistente em
disco. Essa escolha permite manter os documentos e seus embeddings
armazenados localmente, sem depender de um serviço externo para
consultar a base vetorial.

- Diretório do banco: `database/chroma_db`

- Nome da coleção: `assistente_corporativo`

- Métrica de comparação: distância por cosseno (`cosine`)

#### 3.2.3. Processo de ingestão [📖](#navegação-pela-documentação)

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

- `source`: nome do arquivo original.

- `title`: identificador e título extraídos do nome do arquivo.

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

#### 3.2.4. Organização das configurações [📖](#navegação-pela-documentação)

A configuração dos diretórios e modelos foi centralizada no arquivo
`src/config.py`.

Entre as configurações definidas estão o diretório raiz do projeto, o
diretório dos chunks, o diretório do banco vetorial, o nome da coleção
do ChromaDB e o modelo de embeddings.

Os caminhos são definidos utilizando `pathlib`, com base na localização
do próprio arquivo de configuração. Isso evita depender de caminhos
absolutos específicos da máquina utilizada para executar o projeto.

<a id="etapa-3-recuperacao-semantica-retriever"></a>
### 3.3. Etapa 3 - Recuperação semântica (Retriever) [📖](#navegação-pela-documentação)

Após a indexação, foi implementado o mecanismo responsável por localizar
os documentos mais relevantes para cada pergunta. Essa funcionalidade
foi desenvolvida no arquivo `src/retriever.py`.

#### 3.3.1. Conexão com o banco vetorial [📖](#navegação-pela-documentação)

Foi criada a função `get_collection()`, responsável por conectar ao
banco persistente do ChromaDB e recuperar a coleção já existente.

#### 3.3.2. Busca semântica [📖](#navegação-pela-documentação)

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

#### 3.3.3. Primeiro teste de recuperação [📖](#navegação-pela-documentação)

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
### 3.4. Etapa 4 - Reranking dos documentos [📖](#navegação-pela-documentação)

Após implementar a recuperação semântica, foi adicionada uma etapa de
**reranking**, com o objetivo de melhorar a ordenação dos documentos
recuperados.

A busca vetorial identifica documentos semanticamente próximos da
pergunta. Entretanto, proximidade vetorial não significa necessariamente
que o documento seja o mais relevante para responder àquela pergunta
específica. O reranking permite realizar uma segunda avaliação dos
resultados, considerando conjuntamente a pergunta e o conteúdo de cada
documento.

#### 3.4.1. Modelo Cross-Encoder [📖](#navegação-pela-documentação)

Foi escolhido o modelo `BAAI/bge-reranker-v2-m3`.

Esse modelo utiliza a arquitetura Cross-Encoder para avaliar pares
formados por pergunta e documento. Diferentemente do modelo de
embeddings, que representa os textos em vetores para permitir a busca
semântica, o Cross-Encoder analisa diretamente cada par de textos e
produz uma pontuação de relevância.

Quanto maior a pontuação, maior a relevância atribuída pelo modelo ao
documento em relação à pergunta. As pontuações do reranker são valores
de relevância, não probabilidades.

#### 3.4.2. Implementação [📖](#navegação-pela-documentação)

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

#### 3.4.3. Integração com o Retriever [📖](#navegação-pela-documentação)

A função `search_and_rerank()` foi adicionada ao arquivo
`src/retriever.py`. Ela integra as duas etapas:

- **Retriever:** realiza a busca semântica no ChromaDB.

- **Reranker:** reavalia e reordena os documentos encontrados.

Foram definidos dois parâmetros:
  Parâmetro                        Valor utilizado Finalidade
  -------------------- --------------------------- --------------------
  `retriever_top_k`                             10 Quantidade inicial
                                                   de documentos
                                                   recuperados pelo
                                                   ChromaDB

  `reranker_top_k`     3 (configuração inicial dos Quantidade final de
                                           testes) documentos após o
                                                   reranking
Assim, primeiro são recuperados até 10 documentos pela busca vetorial.
Em seguida, o Cross-Encoder reordena os resultados. A avaliação comparou
a seleção final de 3 e 5 documentos; após os testes, foi escolhida a
configuração Retriever Top 10 + Reranker Top 5 como candidata para a
versão V1. A sincronização desse valor no fluxo integrado do LangGraph
ainda deve ser conferida no código.

A função também preserva os metadados e as distâncias originais do
ChromaDB, permitindo comparar os resultados das duas etapas.

#### 3.4.4. Testes realizados [📖](#navegação-pela-documentação)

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

#### 3.4.5. Conclusão dos testes [📖](#navegação-pela-documentação)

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
### 3.5. Etapa 5 - Geração de respostas com LLM [📖](#navegação-pela-documentação)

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

<a id="etapa-6-orquestracao-do-fluxo-com-langgraph"></a>
### 3.6. Etapa 6 - Orquestração do fluxo com LangGraph [📖](#navegação-pela-documentação)

Após implementar separadamente a recuperação, o reranking e a geração de
respostas, foi criado o arquivo `src/graph.py` para orquestrar essas
etapas utilizando LangGraph. O grafo integrado é utilizado pela
interface Streamlit por meio da chamada `rag_graph.invoke()`.

#### 3.6.1. Estado compartilhado (GraphState) [📖](#navegação-pela-documentação)

Foi definido um estado compartilhado chamado `GraphState`, utilizando
`TypedDict`. Ele organiza as informações que circulam entre os nós do
grafo, incluindo:

- `query`: pergunta enviada pelo usuário.

- `retrieved_documents`: documentos recuperados pelo Retriever.

- `documents`: documentos após o reranking.

- `answer`: resposta produzida pelo Generator ou pelo nó de
    tratamento.

Cada nó recebe o estado atual e retorna um dicionário com os campos que
devem ser atualizados. Dessa forma, os resultados de uma etapa ficam
disponíveis para as etapas seguintes.

#### 3.6.2. Nós do grafo [📖](#navegação-pela-documentação)

A implementação inicial foi organizada em três nós principais:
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
A separação em três nós mantém cada responsabilidade independente,
facilitando a leitura, os testes e a evolução do fluxo.

#### 3.6.3. Roteamento condicional baseado no score do Reranker [📖](#navegação-pela-documentação)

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

- Se pelo menos um dos documentos selecionados tiver score maior ou
    igual a `0.10`, o fluxo segue para `generate`.

- Se não houver documentos após o reranking ou se o maior score ficar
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

#### 3.6.4. Testes do roteamento condicional [📖](#navegação-pela-documentação)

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

#### 3.6.5. Conclusão e pontos de atenção [📖](#navegação-pela-documentação)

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

## 4. Etapa 7 - Testes avançados e avaliação do RAG [📖](#navegação-pela-documentação)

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

### 4.1. Resumo dos testes realizados [📖](#navegação-pela-documentação)
| Avaliação | Objetivo | Resultado / situação |
|---|---|---|
| Retriever - perguntas diretas | Verificar se o documento esperado aparece entre os 10 primeiros | Recall@10 de 100% em 15 perguntas |
| Reranker - perguntas diretas | Avaliar a posição do documento esperado após a reordenação | Hit Rate@3 de 93,33% e MRR@3 de 0,9000 |
| Avaliação semântica multidocumento | Medir a cobertura de documentos essenciais e complementares | Foram identificadas perdas de cobertura no Top 3 e melhora com Top 5 |
| Diagnóstico de formulações | Comparar perguntas abrangentes e consultas específicas | Documentos ausentes em consultas amplas puderam ser recuperados por consultas específicas |
| Multi-Query | Avaliar a união de resultados de diferentes consultas | Aumentou a quantidade de candidatos e melhorou a recuperação em cenários avaliados |
| Multi-Query com Reranker | Comparar a ordenação pela pergunta original e por subconsultas | A agregação do maior score por documento melhorou os resultados de Top 3 e Top 5 em um dos experimentos |
| Variações de formulação | Verificar o efeito do vocabulário da pergunta sobre o Reranker | Termos como "notas fiscais", "recibos" e "solicitar reembolso" melhoraram a posição do documento de comprovação |
| Comparação de embeddings | Comparar E5-small, E5-base e BGE-M3 | Recall@5 e Recall@10 de 100% nos três modelos; E5-small apresentou menor latência média (0,0581 s) |
| Avaliação do Generator - Top 3 x Top 5 | Avaliar respostas, cobertura, tokens e tempos em 15 perguntas | Top 5 consumiu 38,2% mais tokens na avaliação completa e melhorou algumas respostas compostas |
| Reavaliação seletiva com Top 5 | Reexecutar os casos compostos 4, 5, 6 e 9 | O caso 4 apresentou melhora; os casos 5 e 9 tiveram ampliação de cobertura; o caso 6 continuou sem recuperar o documento de transporte |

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

### 4.2. Conclusão da avaliação e configuração escolhida [📖](#navegação-pela-documentação)

A avaliação inicial do Retriever, Reranker e Generator foi concluída
para o escopo da versão V1. A configuração escolhida para seguir com o
desenvolvimento é:

- **Retriever:** até 10 documentos (`retriever_top_k=10`);
- **Reranker:** selecionar os 5 documentos mais relevantes
    (`reranker_top_k=5`);
- **Embeddings:** `intfloat/multilingual-e5-small`;
- **Reranker:** `BAAI/bge-reranker-v2-m3`;
- **Threshold:** `0.10`, mantido como valor experimental já utilizado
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

## 5. Interface web com Streamlit [📖](#navegação-pela-documentação)

A interface web foi implementada no arquivo `app.py` e conectada ao
fluxo compilado do LangGraph. O Streamlit é responsável pela interação
com o colaborador; a recuperação, o reranking e a geração continuam
sendo executados pelos módulos do RAG.

### 5.1. Organização visual [📖](#navegação-pela-documentação)

A página utiliza o layout amplo do Streamlit e foi organizada em duas
áreas principais:

- **Área de conversa:** apresenta o título "Assistente Corporativo", a
    mensagem inicial, o histórico de mensagens da conversa ativa, o
    campo para enviar perguntas e o botão para iniciar uma nova
    conversa.
- **Painel lateral:** apresenta as perguntas recentes da conversa
    atual e a relação de conversas anteriores, permitindo recuperar uma
    conversa já iniciada.

As mensagens do usuário e do assistente são exibidas com
`st.chat_message()`. O campo de entrada utiliza `st.chat_input()`.

### 5.2. Gerenciamento de conversas na sessão [📖](#navegação-pela-documentação)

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

Os rótulos dos botões laterais utilizam os textos das perguntas e conversas sem a função auxiliar `escapar_markdown()`, que não faz parte da implementação atual.

### 5.3. Integração com o LangGraph [📖](#navegação-pela-documentação)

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

### 5.4. Indicador visual de processamento [📖](#navegação-pela-documentação)

A função `mostrar_processamento()` apresenta um indicador personalizado
por meio de `st.iframe()`. O iframe contém HTML, CSS e JavaScript isolados,
responsáveis pela animação do avião e pela solicitação de rolagem automática
da página durante o processamento. A implementação atual utiliza `st.iframe()`;
a chamada antiga `streamlit.components.v1.html()` foi substituída.

O avião permanece posicionado à esquerda e gira sobre o próprio eixo,
acompanhado do texto "Analisando documentos e preparando resposta...".
A animação respeita a preferência de acessibilidade
`prefers-reduced-motion`.

### 5.5. Estado atual e próximos ajustes [📖](#navegação-pela-documentação)

A estrutura visual, a interação com o assistente e a recuperação do
histórico entre sessões estão integradas à aplicação. O comportamento da
interface continua sujeito a validações funcionais em diferentes perguntas,
na navegação entre conversas e no tratamento de caracteres especiais.

A abertura inicial pode apresentar maior latência devido à inicialização
dos componentes e ao carregamento dos modelos de embeddings e reranking.
Esse comportamento deve ser acompanhado separadamente das medições de
latência das consultas realizadas após a inicialização.

## 6. Arquitetura atual do LangGraph [📖](#navegação-pela-documentação)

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
> dos testes de roteamento e a justificativa para manter esse valor estão
> registrados na seção 3.6.4 e na documentação complementar de testes.
> A distância do Retriever permanece disponível para análise, mas não é
> utilizada atualmente como critério adicional de roteamento.

## 7. Estrutura atual do projeto [📖](#navegação-pela-documentação)

A estrutura abaixo resume os principais diretórios e módulos da aplicação.
Os arquivos de configuração local e os diretórios gerados em execução podem
variar conforme o ambiente:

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

### 7.1. Diretório de testes [📖](#navegação-pela-documentação)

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

Além dos testes numerados, a pasta contém um benchmark específico para
o Reranker, testes de integração do pipeline e do Reranker e um teste
relacionado à autenticação. Os diretórios `__pycache__/` e `resultados/`
também fazem parte da estrutura apresentada; o primeiro é utilizado pelo
Python para arquivos compilados e o segundo reúne resultados dos testes.

## 8. Como executar [📖](#navegação-pela-documentação)

Os comandos abaixo devem ser executados a partir da raiz do projeto, com
o ambiente virtual ativado e as dependências instaladas.

### 8.1. Executar a ingestão dos documentos [📖](#navegação-pela-documentação)

``` bash

python -m src.ingest
```

A ingestão deve ser executada quando for necessário inserir ou atualizar
documentos na base vetorial.

### 8.2. Executar o teste de recuperação e reranking [📖](#navegação-pela-documentação)

``` bash

python -m src.retriever
```

### 8.3. Executar o fluxo completo com LangGraph [📖](#navegação-pela-documentação)

``` bash

python -m src.graph
```

A execução do fluxo utiliza a chave de API do Gemini configurada no
ambiente. A primeira execução poderá levar mais tempo devido ao
carregamento dos modelos.

### 8.4. Executar a interface web [📖](#navegação-pela-documentação)

Com o ambiente virtual ativado e as dependências instaladas, execute na
raiz do projeto:

``` bash
streamlit run app.py
```

A interface será aberta no navegador. No código atual, a importação do
grafo e o carregamento dos modelos E5/CrossEncoder ocorrem sob demanda,
quando a primeira pergunta é enviada. Nas execuções seguintes, os
módulos permanecem no cache de importação do Python.


## 9. Etapa 9 - Cadastro de usuários, administração e hospedagem [📖](#navegação-pela-documentação)

As subseções 9.1 a 9.16 preservam o registro cronológico das decisões,
da modelagem e das etapas de implementação realizadas durante a evolução
da aplicação. Os planos e estados descritos nessas subseções representam
os respectivos momentos do desenvolvimento e não devem ser interpretados
como retrato do estado atual. A situação consolidada após a implantação
está registrada nas seções 9.17, 10 e 11.

### 9.1. Decisões de escopo [📖](#navegação-pela-documentação)

Foram definidos os seguintes requisitos funcionais para esta etapa:

- **Cadastro de usuários:** somente o administrador poderá criar e
    gerenciar contas. Não haverá formulário de cadastro público.
- **Acesso à demonstração:** a aplicação terá um endereço público na
    internet, mas o uso do assistente exigirá autenticação.
- **Separação de dados:** cada usuário deverá acessar somente suas
    próprias conversas e mensagens. O histórico não poderá ser
    compartilhado entre contas por simples manipulação da interface.
- **Administração:** o administrador deverá poder provisionar contas,
    consultar usuários e alterar seu estado de acesso (por exemplo,
    bloquear ou reativar uma conta).

Esses itens representam requisitos definidos, não funcionalidades já
entregues.

### 9.2. Arquitetura-alvo em avaliação [📖](#navegação-pela-documentação)

A arquitetura inicial proposta separa a interface, a identidade dos
usuários, os dados transacionais e a recuperação vetorial:
| Camada | Tecnologia/serviço proposto | Responsabilidade |
|---|---|---|
| Interface | Streamlit | Apresentar o chat e o painel administrativo |
| Hospedagem da aplicação | Streamlit Community Cloud | Publicar a demonstração web |
| Identidade e autenticação | Supabase Auth | Login, sessão e validação do perfil |
| Banco relacional | PostgreSQL gerenciado pelo Supabase | Perfis, papéis, conversas, mensagens, auditoria e métricas técnicas |
| RAG | LangGraph existente | Orquestrar Retriever, Reranker e Generator |
| Banco vetorial | ChromaDB existente | Armazenar e recuperar os vetores documentais |
| Modelos | E5-small, BGE Reranker e Gemini | Embeddings, reranking e geração |
O Supabase Auth foi escolhido para evitar implementar armazenamento e
verificação de senhas manualmente. O projeto Supabase foi criado na
região de São Paulo. A integração da autenticação com a aplicação ainda
precisa ser implementada. A chave administrativa do serviço deverá
existir somente no backend/Secrets e nunca no navegador ou no
repositório.

O PostgreSQL não substituirá o ChromaDB: o banco relacional ficará
responsável pelos dados de usuários e conversas; o ChromaDB continuará
responsável pela busca vetorial.

### 9.3. Fluxo de acesso previsto [📖](#navegação-pela-documentação)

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

### 9.4. Modelo de dados inicial [📖](#navegação-pela-documentação)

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

### 9.5. Segurança e configuração [📖](#navegação-pela-documentação)

- Segredos e chaves de API serão configurados nos Secrets da
    hospedagem ou em variáveis de ambiente locais.
- Arquivos `.env` e `.streamlit/secrets.toml` com credenciais não
    poderão ser versionados.
- A chave `service_role` do Supabase, se utilizada, será
    exclusivamente de servidor e nunca será exposta ao cliente.
- As permissões administrativas serão verificadas no backend; ocultar
    botões na interface não será considerado controle de acesso
    suficiente.
- O histórico será sempre associado à identidade autenticada.
- A aplicação deverá tratar sessão expirada, usuário bloqueado e
    falhas de autenticação sem revelar informações sensíveis.

### 9.6. Persistência e hospedagem do ChromaDB [📖](#navegação-pela-documentação)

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

### 9.7. Estrutura de código planejada [📖](#navegação-pela-documentação)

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

### 9.8. Plano de implementação [📖](#navegação-pela-documentação)

O plano de implementação foi organizado para acompanhar a evolução da infraestrutura de autenticação, persistência, segurança e observabilidade do Assistente Corporativo. Os itens abaixo registram o estado das atividades após a evolução da aplicação e sua publicação no Streamlit Community Cloud.

- [x] Criar o projeto PostgreSQL/Supabase na região de São Paulo.
- [x] Criar as tabelas iniciais de perfis, conversas, mensagens e logs.
- [x] Definir os papéis `admin`, `support` e `collaborator` no banco.
- [x] Criar políticas RLS e ajustar os privilégios SQL das tabelas.
- [x] Criar as tabelas de métricas técnicas do RAG e suas políticas RLS.
- [x] Criar e configurar as funções auxiliares de autorização e identificação de papéis.
- [x] Configurar o Supabase Auth e integrar os mecanismos de autenticação à aplicação Streamlit.
- [x] Implementar a validação do perfil do usuário e o controle de sessão.
- [x] Adaptar o `app.py` para exigir autenticação nos ambientes integrados ao Supabase.
- [x] Implementar a associação das execuções do RAG aos usuários autenticados.
- [x] Implementar a gravação de métricas técnicas das etapas de execução do RAG.
- [x] Implementar o painel administrativo de métricas e acompanhamento das execuções.
- [x] Preparar a aplicação para execução em diferentes ambientes, com os modos `cloud`, `local_supabase` e `local_demo`.
- [x] Configurar as variáveis secretas necessárias à execução no Streamlit Community Cloud.
- [x] Publicar a V1 no Streamlit Community Cloud e integrar o repositório GitHub.
- [x] Validar a identificação explícita do ambiente `cloud` por meio da variável `APP_RUNTIME`.
- [ ] Concluir e validar os testes funcionais de autorização dos papéis `admin`, `support` e `collaborator` com sessões reais.
- [ ] Finalizar e validar os fluxos administrativos de cadastro, bloqueio e reativação de usuários.
- [ ] Concluir a validação ponta a ponta da persistência e do isolamento do histórico de conversas por usuário.
- [ ] Ampliar os testes de segurança, incluindo acesso anônimo, usuário bloqueado, sessão expirada e tentativas de acesso a dados de outros usuários.
- [ ] Validar a persistência e a disponibilidade dos documentos e da base vetorial no ambiente hospedado.
- [ ] Consolidar os testes de funcionamento e desempenho entre os ambientes local e Cloud.

**Status da Etapa 9:** a infraestrutura inicial do Supabase foi criada na região de São Paulo, incluindo as tabelas relacionais, os papéis de acesso, as políticas RLS, os privilégios SQL e as funções auxiliares de autorização. A autenticação foi integrada à aplicação Streamlit, com validação de perfil e controle de sessão. Também foram desenvolvidas a associação das execuções do RAG aos usuários autenticados, a gravação de métricas técnicas e a estrutura do painel administrativo.

Posteriormente, a aplicação evoluiu para suportar diferentes ambientes de execução, com os modos `cloud`, `local_supabase` e `local_demo`. A V1 foi publicada no Streamlit Community Cloud, com configuração das variáveis secretas e identificação explícita do ambiente por meio de `APP_RUNTIME`.

A implementação estrutural da autenticação, das políticas de segurança e da observabilidade representa uma etapa importante da evolução do projeto. Entretanto, a existência das políticas RLS e das funções auxiliares não substitui a validação funcional de todos os cenários de autorização. Permanecem como atividades de consolidação os testes dos três papéis com sessões reais, a validação completa do isolamento do histórico, os fluxos administrativos de gerenciamento de usuários e os testes de segurança e persistência no ambiente hospedado.

### 9.9. Decisões sobre propriedade da plataforma e papéis da aplicação [📖](#navegação-pela-documentação)

Foi definida uma separação explícita entre a administração da plataforma
Supabase e a administração funcional do Assistente Corporativo:

- **Proprietário da plataforma Supabase:** somente o responsável pelo
    projeto terá acesso ao painel Supabase, às configurações do projeto,
    ao banco, à autenticação e às credenciais administrativas. Essa
    conta não é um papel da aplicação.
- **`admin` (papel da aplicação):** administrador funcional do
    Assistente. Poderá consultar as informações administrativas e as
    métricas, além de futuramente gerenciar usuários e configurações da
    aplicação. Não recebe, por isso, acesso ao painel Supabase.
- **`support`:** poderá consultar exclusivamente métricas técnicas e
    indicadores agregados do RAG. Não deverá consultar o conteúdo das
    perguntas, respostas, conversas ou a associação entre uma execução e
    a identidade do colaborador.
- **`collaborator`:** poderá utilizar o chat e, quando o histórico for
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

### 9.10. Estrutura relacional criada no Supabase [📖](#navegação-pela-documentação)

O banco PostgreSQL gerenciado pelo Supabase foi criado no projeto
`assistente_corporativo_rag`, na região de São Paulo. O PostgreSQL foi
escolhido para os dados transacionais e de controle de acesso. Ele não
substitui o ChromaDB, que continua sendo a base vetorial do RAG.

As tabelas iniciais criadas no schema `public` são:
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
Foram criados índices para localizar conversas por usuário, mensagens
por conversa e eventos de auditoria por data. A exclusão de um perfil
está relacionada às regras de integridade referencial definidas nas
chaves estrangeiras.

### 9.11. Row Level Security (RLS) e privilégios SQL [📖](#navegação-pela-documentação)

A RLS foi habilitada nas quatro tabelas iniciais. As políticas foram
criadas para que o banco aplique as regras de acesso por registro, além
dos controles que futuramente serão feitos no backend.

Resumo das políticas criadas:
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

### 9.12. Modelagem das métricas técnicas do RAG [📖](#navegação-pela-documentação)

Foi decidido que as métricas devem ser associadas a cada execução de uma
pergunta, e não somente ao usuário. Cada envio ao RAG terá um
identificador único `execution_id` (UUID). Assim, perguntas repetidas
pelo mesmo colaborador geram execuções independentes e medições
próprias.

Para separar desempenho técnico de identidade e conteúdo das conversas,
foram criadas três tabelas:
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

### 9.13. Políticas e privilégios das tabelas de métricas [📖](#navegação-pela-documentação)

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

- `anon`: nenhum privilégio nas três tabelas.
- `authenticated`: `SELECT` nas três tabelas; a RLS limita as linhas
    visíveis conforme o papel.
- `service_role`: privilégios completos nas três tabelas para permitir
    que o backend registre as execuções e etapas.

A chave `service_role` ignora a RLS e, por isso, deverá ser utilizada
exclusivamente no servidor, por meio de Secrets/variáveis de ambiente.
Ela nunca poderá ser incluída no código enviado ao navegador, em
arquivos versionados ou em logs. O módulo `src.database` já lê essa
chave do ambiente/Secrets e inicializa um cliente Supabase
compartilhado; o módulo `src.metrics` utiliza esse cliente para gravar
métricas no servidor.

### 9.14. Decisões de arquitetura e pontos ainda pendentes [📖](#navegação-pela-documentação)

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

### 9.15. Implementação dos módulos de banco e métricas [📖](#navegação-pela-documentação)

**Cliente Supabase (`src/database.py`):**

- Carrega `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` do ambiente ou
    dos Secrets do Streamlit.
- Mantém um cliente Supabase compartilhado em cache e permite sua
    renovação com `refresh=True`.
- Oferece modo opcional (`required=False`) para recursos que podem
    operar sem o banco e modo obrigatório (`required=True`) para
    operações que dependem do Supabase.
- Evita imprimir credenciais nos logs.
- Utiliza `service_role`, portanto permanece restrito ao backend. Esse
    cliente é destinado às operações internas e não representa a sessão
    autenticada de um colaborador.

#### 9.15.1 Persistência de métricas (`src/metrics.py`): [📖](#navegação-pela-documentação)

- `start_execution()` cria o registro da execução em `rag_executions`,
    com UUID, horário UTC e estado inicial `running`.
- `save_stage_metric()` registra as etapas `retriever`, `reranker` e
    `gemini` em `rag_stage_metrics`.
- As métricas incluem duração, quantidades de entrada/saída, melhor
    score, tokens, modelo, estado e código de erro opcional.
- `finish_execution()` registra horário final, duração total e estado
    (`success`, `error` ou `no_documents`).
- `save_execution_owner()` disponibiliza a gravação separada do
    vínculo entre execução, usuário e conversa; sua integração ao fluxo
    de autenticação permanece pendente.
- A persistência é opcional: falhas na telemetria não devem
    interromper a execução do RAG.
- As tabelas técnicas não recebem o texto das perguntas, respostas ou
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

- A gravação das métricas técnicas está conectada ao fluxo
    Streamlit/LangGraph.
- A função `save_execution_owner()` ainda não está integrada ao fluxo.
- A autenticação de usuários e a consulta ao perfil em `profiles`
    ainda não estão integradas ao aplicativo.
- O histórico de conversas e mensagens permanece em
    `st.session_state`.
- `is_metrics_enabled()` verifica a presença das credenciais, não a
    disponibilidade efetiva do serviço.
- Os cenários de falha de conexão e falha de gravação ainda precisam
    de testes funcionais específicos.

**Funcionalidades da interface mantidas:**

- Criação e alternância de conversas durante a sessão.
- Exibição de até cinco perguntas recentes únicas e seleção para
    reutilização.
- Escape de Markdown nos rótulos laterais.
- Exibição imediata da pergunta enviada.
- Respostas formatadas em Markdown.
- Expander com documentos utilizados e downloads dos documentos-fonte
    disponíveis.
- Indicador personalizado de processamento com animação.
- Tentativa de rolagem automática.
- Execução da recuperação e geração pelo LangGraph.

### 9.16. Estado da Etapa 9 [📖](#navegação-pela-documentação)

A camada de conexão com o Supabase e a persistência técnica das métricas
estão implementadas e integradas ao fluxo Streamlit/LangGraph.
Permanecem pendentes a associação das execuções aos usuários e
conversas, a autenticação, a persistência relacional do histórico e a
administração de contas.

Os próximos componentes da aplicação são a autenticação e gestão de
sessões, o provisionamento administrativo de usuários e a persistência
relacional do histórico de conversas e mensagens.


### 9.17. Integração da autenticação e controle de sessão [📖](#navegação-pela-documentação)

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

1. O e-mail e a senha informados na interface são recebidos.
2. As credenciais são enviadas ao Supabase Auth por meio de
   `sign_in_with_password()`.
3. A identidade e a sessão retornadas pelo serviço são recuperadas.
4. O registro correspondente é consultado em `public.profiles`.
5. É verificado se a conta está ativa e se o papel pertence ao conjunto
   permitido pela aplicação: `admin`, `support` ou `collaborator`.
6. O cliente autenticado, os dados básicos do usuário, o perfil
   validado e os tokens necessários à sessão no estado do Streamlit.

A aplicação não considera o usuário autorizado apenas porque o
Supabase Auth aceitou a senha. A validação do perfil também precisa ser
concluída. Contas inativas, bloqueadas, sem perfil ou com papel não
reconhecido não devem prosseguir para o assistente.

#### 9.17.1. Separação entre cliente de autenticação e cliente administrativo [📖](#navegação-pela-documentação)

Foram mantidos dois usos distintos do SDK:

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

#### 9.17.2. Duração máxima da sessão [📖](#navegação-pela-documentação)

Foi definida uma duração máxima de dez minutos a partir do login. O controle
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

#### 9.17.3. Integração com app.py [📖](#navegação-pela-documentação)

O `app.py` foi adaptado para apresentar a tela de login antes de inicializar
e disponibilizar a interface de conversação. Depois da autenticação e
da validação do perfil, a aplicação libera o fluxo que já existia.

Também foram incluídas a identificação da conta autenticada e a ação de logout.
Ao sair, a sessão do Supabase é encerrada quando possível e os dados
locais de autenticação e de conversação mantidos na sessão do Streamlit
são limpos, evitando que o próximo usuário da mesma sessão do navegador
herde o estado visual anterior.

A integração preservou os recursos existentes: criação e alternância
de conversas em sessão, perguntas recentes, apresentação imediata da
pergunta enviada, respostas em Markdown, fontes em expander, downloads
dos documentos disponíveis, indicador de processamento, rolagem
automática e execução do LangGraph com registro das métricas técnicas.

#### 9.17.4. Validação funcional realizada [📖](#navegação-pela-documentação)

O fluxo foi validado manualmente pela interface, utilizando a conta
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

Durante a validação, também foram enviadas perguntas e realizadas
navegações pela interface para verificar se a integração de autenticação
havia afetado o comportamento anterior. Os recursos observados
permaneceram funcionais.

Esses resultados correspondem a testes manuais com a conta utilizada.
Ainda não representam a validação completa dos três papéis, nem
comprovam isolamento entre usuários ou autorização de todas as operações
diretamente no banco.

#### 9.17.5. Estado atual e próximas atividades [📖](#navegação-pela-documentação)

A autenticação básica e o controle de duração da sessão estão integrados,
e o fluxo principal foi validado manualmente. A aplicação também conta com
persistência relacional de conversas e mensagens no Supabase, permitindo a
recuperação do histórico entre sessões.

A autorização específica de `admin`, `support` e `collaborator` ainda
requer validação funcional abrangente com contas e sessões distintas. Também
permanecem como atividades de validação a conferência do isolamento entre
usuários e a revisão das políticas de segurança, especialmente nas operações
realizadas pelo backend com a credencial `service_role`.

O provisionamento e o gerenciamento administrativo de contas integram a
evolução funcional da aplicação. Os ajustes visuais adicionais permanecem
como refinamentos posteriores, sem substituir a prioridade das validações
de autorização, isolamento e segurança.



## 10. Padronização do código, interface e operação da aplicação [📖](#navegação-pela-documentação)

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

### 10.1. Nomenclatura dos painéis [📖](#navegação-pela-documentação)

- **Painel de métricas:** expander exibido junto à resposta do assistente,
  contendo os detalhes da execução específica (Retriever, Reranker, Gemini,
  tokens e tempos).
- **Painel estatístico:** página independente para indicadores agregados,
  gráficos e tabelas sobre a operação da plataforma.

A nomenclatura visual do menu do Streamlit foi alinhada para “Painel
estatístico”.

### 10.2. Escopo de acesso definido para o piloto [📖](#navegação-pela-documentação)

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

### 10.3. Persistência e isolamento do histórico [📖](#navegação-pela-documentação)

As tabelas `conversations` e `messages` são utilizadas para persistir o
histórico relacional. As operações de listagem, leitura, renomeação e gravação
devem restringir os registros ao `user_id` autenticado, independentemente do
papel. A utilização de `service_role` no backend exige filtros e verificações
explícitas, pois essa credencial ignora RLS.

A associação entre uma mensagem e sua execução RAG é realizada por
`execution_id` quando disponível. A implementação deve preservar as
funcionalidades existentes da interface, incluindo fontes e recursos de
apresentação das métricas conforme o papel autorizado.

A persistência relacional do histórico e a associação das mensagens às
execuções RAG já estão implementadas. Permanecem como atividades de validação
os testes de isolamento e permissões dos três perfis e a revisão das políticas
de segurança. A avaliação de ChromaDB versus PostgreSQL com pgvector continua
como possibilidade futura, sem decisão de migração. A implantação da V1 e a
publicação no Streamlit Community Cloud foram concluídas.

### 10.4. Associação das métricas às mensagens e recuperação no histórico [📖](#navegação-pela-documentação)

Após a integração da persistência das métricas do RAG, foi iniciada a validação da
apresentação dessas informações junto às respostas do assistente. Durante os
testes, foi identificado que as métricas eram gravadas no banco de dados, mas nem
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

#### 10.4.1. Associação entre mensagens e execuções [📖](#navegação-pela-documentação)

A coluna `execution_id` foi adicionada à tabela `public.messages`, e um índice
parcial foi criado para facilitar a consulta das mensagens associadas a execuções:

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

#### 10.4.2. Persistência e recuperação [📖](#navegação-pela-documentação)

No `background_jobs.py`, o processo de persistência foi ajustado para encaminhar
o `execution_id` ao salvamento da resposta do assistente. Assim, novas
mensagens podem manter a referência direta à execução correspondente.

No `history.py`, a recuperação foi ampliada para consultar o identificador da
execução, buscar as métricas das etapas e recuperar a duração total e o estado
em `rag_executions`. Os dados são organizados para utilização pelo componente
de apresentação de métricas. O parâmetro `execution_id` foi mantido opcional
na gravação de mensagens, preservando a compatibilidade com registros sem
execução associada.

#### 10.4.3. Sincronização da interface [📖](#navegação-pela-documentação)

No `app.py`, a sincronização executada ao retornar do painel estatístico foi
corrigida. As métricas recuperadas do histórico passaram a ser preservadas,
e os dados mantidos em memória são utilizados como alternativa quando o
histórico não fornece informações de execução.

#### 10.4.4. Validação e resultado [📖](#navegação-pela-documentação)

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

#### 10.4.5. Regras de acesso [📖](#navegação-pela-documentação)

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

#### 10.4.6. Estado atual [📖](#navegação-pela-documentação)

A persistência e a recuperação das métricas foram ajustadas para manter a
associação entre a mensagem de resposta e sua execução RAG. Os testes
funcionais realizados indicaram comportamento adequado nas situações
verificadas.

Permanecem como atividades de validação a conferência sistemática dos
identificadores nas três tabelas, os testes de falha de persistência e a
validação de autorização com contas distintas para os três papéis.
## 11. Consolidação da V1 e evolução do produto [📖](#navegação-pela-documentação)

### 11.1. Encerramento da implantação [📖](#navegação-pela-documentação)

A implantação inicial da V1 no Streamlit Community Cloud foi concluída. A
aplicação está publicada e reúne a interface Streamlit, o pipeline RAG
orquestrado pelo LangGraph, a autenticação pelo Supabase Auth, a persistência
relacional de conversas e mensagens e a telemetria técnica das execuções.

A publicação permitiu utilizar a aplicação fora do ambiente local, observar
o comportamento real do processamento e persistir dados de execução no
Supabase. A etapa de implantação foi encerrada, dando início à
evolução funcional, sem interpretar esse marco como certificação definitiva
de estabilidade ou encerramento de todas as validações de segurança.

### 11.2. Ocorrência operacional no Streamlit Community Cloud [📖](#navegação-pela-documentação)

Durante a operação, houve uma ocorrência pontual em que os logs
esperados do processamento RAG deixaram de aparecer. A aplicação continuava
publicada, mas não apresentava os registros de execução esperados. Após a reinicialização da aplicação pelo Streamlit Community Cloud, os logs
voltaram a aparecer e o processamento foi retomado.

O arquivo de logs posterior à reinicialização registrou duas execuções
completas. A primeira levou aproximadamente 54,65 segundos e a segunda
aproximadamente 5,41 segundos. Nas duas execuções foram registrados o
encerramento do grafo, a persistência das métricas, a gravação da resposta no
Supabase e a finalização do worker com status `success`. Na segunda execução,
o resultado registrou cinco documentos processados.

A diferença de duração pode estar relacionada à inicialização ou ao
aquecimento dos componentes, mas essa hipótese não foi comprovada. A causa
raiz da ausência anterior de logs também não foi identificada. Portanto,
o reboot foi registrado como procedimento que restabeleceu o funcionamento
observado, e não como correção definitiva. Como a reinicialização pode reprocessar dependências e inicializar novamente
os modelos, é esperado que a recuperação possa levar mais tempo.

### 11.3. Instrumentação diagnóstica preparada [📖](#navegação-pela-documentação)

Para permitir uma investigação mais precisa caso a ocorrência se repita,
foi preparada uma versão diagnóstica de `src/background_jobs.py`, baseada no
arquivo vigente obtido do repositório GitHub no momento da preparação. A
instrumentação acrescenta eventos com timestamp UTC e `flush=True` em etapas
como início do worker, gravação inicial em `rag_executions`, associação de
propriedade, importação do grafo, chamada a `rag_graph.invoke()`, persistência
das métricas, atualização da execução e gravação da resposta.

A versão diagnóstica foi compilada sintaticamente. Ela foi entregue como
arquivo separado para eventual substituição controlada, mas sua preparação
não significa que tenha sido implantada no Streamlit Cloud ou incorporada ao
repositório. Não houve commit nem push dessa instrumentação. A versão publicada permaneceu
sem alterações preventivas enquanto não havia evidência que justificasse uma correção.

### 11.4. Reorganização do Painel Estatístico [📖](#navegação-pela-documentação)

A apresentação dos indicadores operacionais foi reorganizada. A distribuição
dos estados passou a ser apresentada na tabela **Execuções e resultados**,
na coluna esquerda, contemplando total de execuções consultadas,
concluídas (`success`), com erro (`error`), sem documentos
(`no_documents`) e em andamento (`running`). Na coluna direita permanece a
tabela **Desempenho por etapa**, com quantidade de registros, tempo médio,
entradas e saídas de cada etapa do pipeline.

O gráfico de barras de distribuição de status foi substituído por um gráfico de
linha **Quantidade de execuções por dia**, com janela de 30 dias. A série
agrega pela data local de Brasília e inclui dias sem registros com valor
zero. A consulta permanece limitada às últimas 500 execuções dentro da
janela; os totais e a série representam os registros retornados por esse
limite, não necessariamente todo o histórico em cenários de volume superior.

Os timestamps permanecem armazenados em UTC. A conversão para UTC-3 ocorre exclusivamente na camada de apresentação do `app.py`. Valores com
fuso explícito são convertidos a partir do offset informado; valores sem
fuso são interpretados como UTC, conforme o padrão de gravação adotado. O
histórico apresenta o campo **Início (UTC-3)** no formato
`dd/mm/aaaa hh:mm:ss`. A conversão não altera os valores persistidos.

A telemetria agregada permanece separada do conteúdo das conversas. O
Painel Estatístico não apresenta perguntas, respostas, e-mails ou
identificadores de usuários.

### 11.5. Distinção entre os painéis [📖](#navegação-pela-documentação)

A aplicação utiliza nomenclatura distinta para duas áreas:

- **Painel Estatístico:** página de indicadores agregados, gráficos e
  tabelas sobre a operação da plataforma.
- **Painel de métricas:** expander associado a uma resposta específica, com
  detalhes técnicos daquela execução, incluindo etapas do Retriever,
  Reranker e Gemini, documentos, scores, tempos e tokens quando disponíveis.

Essa separação evita confundir indicadores operacionais globais com os
detalhes de uma execução individual.

### 11.6. Próxima fase de evolução [📖](#navegação-pela-documentação)

A evolução do produto está organizada em entregas incrementais,
preservando o comportamento validado e medindo os efeitos de cada mudança.
A fase atual concentra-se em:

1. **Validação de autorização e isolamento:** exercitar os papéis `admin`,
   `support` e `collaborator` com contas distintas e conferir as permissões
   no backend e nas operações protegidas.
2. **Revisão de segurança:** revisar as políticas RLS, os filtros aplicados
   às operações com `service_role` e o tratamento de falhas de autenticação
   e persistência.
3. **Observabilidade e desempenho:** acompanhar os modos `local_demo`,
   `local_supabase` e `cloud`, observando inicialização, carregamento dos
   modelos, latência e comportamento após reinicializações.
4. **Avaliação futura do ChromaDB versus PostgreSQL com pgvector:** comparar
   desempenho, qualidade da busca, persistência, manutenção, custos e
   integração com Supabase antes de decidir por uma eventual migração.

A migração para pgvector permanece como hipótese técnica, não como decisão
assumida. O ChromaDB atual será utilizado como referência, e os resultados dos
experimentos de MultiQuery serão considerados antes de qualquer proposta de mudança.
A migração somente será realizada se houver benefício técnico demonstrável
e um plano de migração e retorno controlados.

Também permanecem pendentes a revisão da auditoria de autenticação, o
tratamento de erros, a validação das políticas de segurança e os testes de
isolamento multiusuário.

### 11.7. Princípio de manutenção [📖](#navegação-pela-documentação)

A manutenção segue uma abordagem incremental: preservar o comportamento
validado, obter evidências antes de alterar o código, testar cada mudança
e atualizar a documentação conforme o comportamento efetivamente observado.
O registro distingue funcionalidades implementadas, testes executados,
hipóteses e atividades planejadas.

## 11.8. Configuração e identificação dos ambientes de execução

A identificação do ambiente foi centralizada em `src/runtime_config.py`. O módulo
consulta as configurações disponíveis e define o modo de execução antes da
inicialização dos componentes da aplicação. São aceitos três valores para
`APP_RUNTIME`:

| Valor | Finalidade |
|---|---|
| `local_demo` | Demonstração local sem autenticação nem persistência Supabase. |
| `local_supabase` | Execução local integrada à autenticação e à persistência Supabase. |
| `cloud` | Execução hospedada no Streamlit Community Cloud, integrada ao Supabase. |

A função `read_setting()` procura cada configuração nesta ordem: variáveis de
ambiente do sistema operacional, arquivo `.env` carregado pelo `python-dotenv`
e Secrets do Streamlit. Quando `APP_RUNTIME` está definido, seu valor tem
prioridade sobre a detecção automática. Um valor fora da lista permitida
interrompe a inicialização com `ValueError`.

Quando `APP_RUNTIME` não está definido, o módulo verifica as três configurações
necessárias ao Supabase (`SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` e
`SUPABASE_SERVICE_ROLE_KEY`). Se todas estiverem presentes, o modo retornado é
`local_supabase`. Se nenhuma estiver presente, o modo retornado é `local_demo`.
Uma configuração Supabase parcial é tratada como erro de configuração, em vez
de ser silenciosamente interpretada como demonstração.

### 11.8.1. Configuração em cada ambiente [📖](#navegação-pela-documentação)

**Demonstração local (`local_demo`).** O arquivo `.env` deve conter
`APP_RUNTIME=local_demo` e `GEMINI_API_KEY`. Nesse modo, a aplicação não exige
login e utiliza o armazenamento local previsto para a demonstração. Mesmo que
existam credenciais Supabase no ambiente, a seleção explícita de
`local_demo` tem prioridade.

**Desenvolvimento local integrado (`local_supabase`).** O arquivo `.env` deve
conter `GEMINI_API_KEY` e as três configurações Supabase. A linha
`APP_RUNTIME=local_demo` deve ser removida ou comentada. Não é obrigatório
declarar `APP_RUNTIME=local_supabase`, pois a presença do conjunto completo
de credenciais identifica esse modo automaticamente quando não há seleção
explícita.

**Streamlit Community Cloud (`cloud`).** As configurações devem ser cadastradas
em **Settings → Secrets**. Para que o log e a variável interna indiquem
explicitamente o ambiente hospedado, deve ser definido `APP_RUNTIME = "cloud"`
junto das credenciais Gemini e Supabase. Não é necessário criar ou enviar um
arquivo `.env` para o Cloud. A seleção explícita `cloud` prevalece sobre a
detecção automática das credenciais.

O nome `cloud` identifica o contexto de execução configurado pela aplicação;
não altera o provedor de autenticação nem substitui o Supabase. Como
`AUTH_ENABLED` e `SUPABASE_ENABLED` são definidos como `not IS_LOCAL_DEMO`,
ambos permanecem ativos nos modos `local_supabase` e `cloud`. Somente
`local_demo` desativa autenticação e integração Supabase.

### 11.8.2. Diagnóstico [📖](#navegação-pela-documentação)

Ao carregar o módulo, a aplicação registra somente o modo identificado, por
meio da mensagem `[RUNTIME] Ambiente identificado: <modo>`. Esse registro
permite conferir se a configuração foi interpretada como esperado sem expor
chaves ou credenciais. A mensagem é emitida na inicialização do módulo e
pode reaparecer após reinicialização ou novo processo; não representa, por si
só, uma execução do pipeline RAG.

A identificação do runtime deve ser analisada separadamente das métricas de
inicialização da interface, autenticação, carregamento do histórico e execução
RAG. O valor do runtime descreve a configuração selecionada, não o tempo de
processamento nem o estado de uma pergunta específica.

## 12. Registro da integração MultiQuery e observabilidade da recuperação [📖](#navegação-pela-documentação)

A expansão MultiQuery foi integrada ao fluxo principal do LangGraph. Para cada pergunta, o Gemini produz até três reformulações. O Retriever executa uma busca independente para cada consulta: a pergunta original e cada uma das três reformulações. O parâmetro `top_k=10` é aplicado separadamente em cada busca, e não ao conjunto consolidado. Assim, quatro consultas podem gerar até 40 ocorrências brutas (4 × 10), antes da consolidação. Em seguida, os resultados são reunidos, as duplicatas são removidas e, para cada documento repetido, é preservada a menor distância cosseno encontrada. Portanto, o número de documentos únicos pode ser superior a dez. O limite efetivo dessa união é a quantidade de documentos distintos disponíveis no corpus; com os 15 arquivos atuais, o conjunto consolidado pode conter até 15 documentos únicos. O total consolidado é encaminhado ao Reranker, que seleciona até cinco documentos.

O Reranker recebe os candidatos consolidados, mas continua comparando cada documento com a pergunta original. São selecionados os cinco primeiros documentos e permanece o threshold `RERANKER_THRESHOLD = 0.10` no roteamento condicional. Não foi introduzido um corte adicional pela distância do Retriever: primeiro a observabilidade é ampliada e são acumuladas evidências reais para avaliar se essa regra é necessária.

Para permitir esse diagnóstico, cada candidato passou a preservar a consulta que efetivamente o recuperou, seu índice na lista de consultas e a distância vetorial. Esses dados acompanham o documento até o Reranker e são apresentados no painel individual da resposta. Assim, a tabela do Retriever mostra a consulta responsável pela recuperação e a distância; a tabela do Reranker mostra a mesma origem, a distância herdada e o score produzido pelo CrossEncoder. Os logs do nó Rerank também exibem essas informações.

Nos oito testes completos realizados após a integração, cada execução utilizou a pergunta original e três reformulações. A consolidação retornou entre 12 e 14 documentos únicos. Seis execuções seguiram para geração e duas foram encerradas pelo roteamento `no_documents`, pois o melhor score do Reranker ficou abaixo do threshold. Foram observados, nesses dois casos, scores máximos de 0,0290 e 0,0839. Esses resultados não justificam, isoladamente, alterar o threshold.

A expansão MultiQuery apresentou latência entre 0,91 e 8,87 segundos; as quatro buscas vetoriais, entre 0,33 e 1,70 segundo; o Reranker, entre 0,60 e 2,36 segundos; e a geração Gemini, entre 1,25 e 9,00 segundos. A primeira execução também sofreu o custo de carregamento inicial dos modelos, portanto, ela não é utilizada como referência direta de desempenho em regime estável.

Durante a integração, a persistência da métrica `multi_query` foi inicialmente rejeitada pela constraint `rag_stage_metrics_stage_name_check`. A constraint foi corrigida no banco para aceitar essa etapa. A validação local posterior confirmou a gravação das quatro métricas (`multi_query`, `retriever`, `reranker` e `gemini`) em quatro execuções consecutivas, inclusive em uma execução cuja chamada ao Gemini falhou. A consulta direta à tabela `public.rag_stage_metrics` confirmou os registros e suas durações.

A avaliação deve considerar o tamanho e a cobertura da base: o corpus atual contém apenas 15 arquivos TXT relativamente curtos. Quando uma política ou procedimento não contém os detalhes necessários, o sistema não tem como produzir uma resposta completa com fundamentação. Essa limitação é documental, não necessariamente uma falha do algoritmo de recuperação. Por isso, o MultiQuery permanece integrado, sem novas otimizações prematuras; a próxima avaliação deve usar perguntas, documentos esperados e respostas verificáveis.

### 12.1. Comportamento de contingência quando o serviço Gemini está indisponível [📖](#navegação-pela-documentação)

A integração também contempla uma contingência para falhas temporárias na geração das consultas alternativas. Quando a chamada do Gemini utilizada pelo MultiQuery retorna indisponibilidade, o fluxo registra um aviso e prossegue com a pergunta original, sem reformulações. O Retriever executa então uma busca convencional, mantendo o restante do pipeline de recuperação e reranking. Essa alternativa preserva a possibilidade de continuidade da consulta, mas não equivale ao cenário com quatro buscas e não garante a mesma cobertura de documentos.

Os registros de execução analisados demonstraram respostas de contingência com `consultas=1`, `alternativas=0` e até dez documentos recuperados. Também foram observadas chamadas posteriores ao Gemini para geração que falharam enquanto o serviço permanecia indisponível. Portanto, a contingência do MultiQuery evita que a falha na expansão interrompa automaticamente a recuperação, mas a geração final continua dependendo da disponibilidade do modelo.

### 12.2. Ajuste final do indicador e da rolagem da conversa [📖](#navegação-pela-documentação)

A posição do fragmento responsável pelo acompanhamento do processamento foi ajustada para permanecer dentro da coluna principal da conversa, imediatamente antes do campo de entrada. O indicador visual foi mantido em iframe isolado, sem comandos de rolagem global da página. Para a navegação até a mensagem mais recente, foi mantido um direcionamento específico ao último elemento de mensagem, com tentativas adicionais após a atualização do layout. A validação manual confirmou que a navegação alcança a pergunta mais recente; a rolagem até o limite absoluto inferior da página ainda pode apresentar pequena diferença visual. Como o comportamento principal está funcional, não foi introduzida nova alteração.
