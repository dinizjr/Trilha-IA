# Assistente Corporativo RAG

Este documento apresenta uma visão geral do Assistente Corporativo RAG,
reunindo seus objetivos, arquitetura, tecnologias utilizadas, principais
funcionalidades e instruções de instalação e utilização. Seu propósito é
oferecer uma visão resumida do projeto, permitindo compreender sua
proposta e conhecer a solução sem precisar consultar toda a documentação
técnica.

## Navegação pela documentação

> **Documentação detalhada:**
> [DOCUMENTACAO_DETALHADA.md](DOCUMENTACAO_DETALHADA.md) --- histórico
> técnico completo, decisões de arquitetura e evolução da
> implementação.\
> **Documentação de testes:**
> [DOCUMENTACAO_TESTES.md](DOCUMENTACAO_TESTES.md) --- metodologia,
> experimentos, métricas, diagnósticos e resultados de validação.\
> **Documentação original do desafio:**
> [README_DESAFIO.md](README_DESAFIO.md) --- enunciado, requisitos e
> exemplos fornecidos para o desafio.\
> ---

## 🧭 Visão geral da arquitetura

A imagem abaixo apresenta os principais módulos do projeto e como eles
se relacionam: da interface e autenticação ao pipeline RAG, passando
pela recuperação de documentos, geração de respostas, métricas,
histórico e registros de execução.

## Arquitetura completa do Assistente Corporativo RAG

![alt
text](Arquitetura%20Neon%20do%20Assistente%20RAG%20Corporativo.png) \##
🚀 Acesso à aplicação

O **Assistente Corporativo RAG** também está disponível em uma versão de
demonstração publicada no Streamlit Community Cloud. Você pode acessar a
aplicação e experimentar o funcionamento do assistente diretamente pelo
navegador.

**Acesse a aplicação:** [Abrir Assistente Corporativo
RAG](https://assistente-corporativo-rag-dinizjr.streamlit.app/)

### Credenciais para teste

As contas abaixo são destinadas à avaliação das funcionalidades
disponíveis em cada perfil:

  ------------------------------------------------------------------------
  Perfil            Usuário           Senha              O que é possível
                                                         testar
  ----------------- ----------------- ------------------ -----------------
  **Suporte**       `suporte_teste`   `senha_de_teste`   Utilizar o
                                                         assistente,
                                                         consultar o
                                                         próprio histórico
                                                         e acessar o
                                                         painel de
                                                         métricas e
                                                         indicadores de
                                                         utilização.

  **Colaborador**   `usuario_teste`   `senha_de_teste`   Fazer perguntas
                                                         ao assistente e
                                                         consultar as
                                                         respostas geradas
                                                         com base na
                                                         documentação da
                                                         base de
                                                         conhecimento.
  ------------------------------------------------------------------------

### ⚠️ Sobre o ambiente de demonstração

Este projeto está em fase de desenvolvimento e experimentação. A
aplicação foi publicada para demonstrar a solução, permitir testes
técnicos e apresentar as funcionalidades implementadas. Por isso, vale
considerar alguns pontos:

-   **Base de conhecimento fictícia:** os documentos foram elaborados
    exclusivamente para simular um ambiente corporativo e testar o
    funcionamento do RAG.
-   **Documentação em evolução:** os materiais descrevem a implementação
    atual, mas ainda podem passar por ajustes e complementações.
-   **Uso experimental:** a aplicação não foi projetada nem homologada
    para uso corporativo em produção.
-   **Respostas geradas por IA:** apesar dos mecanismos de recuperação e
    validação de contexto, as respostas podem apresentar limitações e
    devem ser avaliadas considerando o caráter experimental do projeto.
-   **Dados de teste:** utilize somente as contas e informações
    disponibilizadas para demonstração. Não insira dados pessoais,
    confidenciais ou informações reais de uma organização.

## Índice

-   [Visão geral da arquitetura](#-visão-geral-da-arquitetura)
-   [Acesso à aplicação](#-acesso-à-aplicação)

1.  [Projeto](#1-projeto-)
2.  [O que o sistema faz](#2-o-que-o-sistema-faz-)
3.  [Arquitetura](#3-arquitetura-)
    -   [Visual da arquitetura](#31-visual-da-arquitetura-)
    -   [Fluxo de uma pergunta](#32-fluxo-de-uma-pergunta-)
    -   [Indexação](#33-indexação-)
    -   [Recuperação](#34-recuperação-)
    -   [Reranking](#35-reranking-)
    -   [Geração](#36-geração-)
    -   [Execução em segundo plano](#37-execução-em-segundo-plano-)
4.  [Estrutura do projeto](#4-estrutura-do-projeto-)
5.  [Base documental](#5-base-documental-)
6.  [Modelos e tecnologias](#6-modelos-e-tecnologias-)
7.  [Ambientes de execução](#7-ambientes-de-execução-)
    -   [Demonstração local](#71-demonstração-local-local_demo-)
    -   [Execução local integrada ao
        Supabase](#72-execução-local-integrada-ao-supabase-local_supabase-)
    -   [Streamlit Community Cloud](#73-streamlit-community-cloud-)
    -   [Visão dos ambientes e da
        persistência](#74-visão-dos-ambientes-e-da-persistência-)
8.  [Configuração](#8-configuração-)
    -   [Como obter e configurar a chave da API do
        Gemini](#81-como-obter-e-configurar-a-chave-da-api-do-gemini-)
9.  [Segurança e privacidade](#9-segurança-e-privacidade-)
10. [Interface](#10-interface-)
11. [Painel estatístico](#11-painel-estatístico-)
12. [Tratamento de erros](#12-tratamento-de-erros-)
13. [Testes](#13-testes-)
14. [Exemplos cobertos pelo
    desafio](#14-exemplos-cobertos-pelo-desafio-)
15. [Limitações](#15-limitações-)
16. [Evolução planejada](#16-evolução-planejada-)

## 1. Projeto [📖](#índice)

O Assistente Corporativo é uma aplicação de inteligência artificial
voltada ao esclarecimento de dúvidas sobre viagens corporativas e
reembolsos. A empresa utilizada no desafio é fictícia, assim como sua
política interna. O objetivo do projeto foi transformar 15 documentos
textuais em uma base consultável por linguagem natural e produzir
respostas sustentadas exclusivamente pela documentação disponível.

O desenvolvimento começou pela construção de um pipeline RAG, com
indexação dos chunks, implementação da busca semântica, inclusão do
reranking com Cross-Encoder e integração da geração de respostas pelo
Gemini. Em seguida, o fluxo foi organizado com LangGraph, separando
claramente as etapas de recuperação, seleção de documentos e geração.

Depois, a solução foi ampliada para além de um script isolado. Foram
incorporados uma interface em Streamlit, histórico persistente de
conversas, autenticação no Supabase, execução em segundo plano e painel
estatístico. Também foi preparado um modo local sem Supabase, permitindo
demonstrar e avaliar o projeto em um ambiente local simplificado.

## 2. O que o sistema faz [📖](#índice)

O Assistente Corporativo permite que o colaborador faça perguntas sobre
a política interna, por exemplo:

-   qual é o limite diário de alimentação;
-   quais documentos são necessários para comprovar despesas;
-   qual é o prazo para prestar contas;
-   em quais condições uma viagem emergencial pode dispensar a
    antecedência;
-   como funciona o adiantamento e a devolução de valores;
-   quais despesas não são reembolsáveis.

O fluxo do sistema foi estruturado para:

1.  receber uma pergunta;
2.  gerar um embedding da pergunta;
3.  recuperar documentos próximos no ChromaDB;
4.  reordenar os candidatos com um Cross-Encoder;
5.  avaliar o score de relevância;
6.  gerar uma resposta pelo Gemini somente quando houver contexto
    suficiente;
7.  informar a ausência de documentos relevantes quando o contexto não
    atingir o limite configurado;
8.  registrar fontes, mensagens e métricas conforme o ambiente.

O modelo não deve utilizar conhecimento externo à base documental.
Quando a documentação não contém uma regra ou um dado solicitado, a
resposta deve indicar essa ausência.

## 3. Arquitetura [📖](#índice)

``` text
Pergunta do usuário
        |
        v
API/Interface Streamlit
        |
        v
Worker em segundo plano
        |
        v
LangGraph
  1. Retrieve
  2. Rerank
  3. Decisão por relevância
  4. Generate ou No Documents
        |
        v
ChromaDB + Gemini + Persistência
```

### 3.1. Visual da arquitetura [📖](#índice)

``` mermaid
flowchart TB
    U[Colaborador] --> UI[Streamlit<br/>Chat, autenticação e histórico]
    UI --> W[Worker em segundo plano]
    W --> LG[LangGraph<br/>Orquestração do RAG]
    LG --> MQ[MultiQuery<br/>Pergunta original + até 3 reformulações]
    MQ --> RET[Retriever<br/>E5 + ChromaDB]
    RET --> DED[Consolidação e deduplicação]
    DED --> RR[Reranker<br/>Cross-Encoder · Top 5]
    RR --> DEC{Score atende ao limite?}
    DEC -->|Sim| GEN[Gemini<br/>Resposta fundamentada]
    DEC -->|Não| ND[Sem contexto suficiente]
    GEN --> RESP[Resposta + fontes]
    ND --> RESP
    UI <--> DB[(Supabase / PostgreSQL)]
    UI <--> LOCAL[(SQLite<br/>Demonstração local)]
    W -. métricas e status .-> DB
```

### 3.2. Fluxo de uma pergunta [📖](#índice)

``` mermaid
flowchart TD
    A([Pergunta recebida]) --> B[Gerar até 3 reformulações com Gemini]
    B --> C{MultiQuery disponível?}
    C -->|Sim| D[Buscar pergunta original e reformulações]
    C -->|Não| E[Continuar somente com a pergunta original]
    D --> F[Unir resultados e remover duplicados]
    E --> F
    F --> G[Reordenar documentos com Cross-Encoder]
    G --> H{Maior score ≥ 0,10?}
    H -->|Sim| I[Gemini gera resposta com fontes]
    H -->|Não| J[Informar ausência de contexto suficiente]
    I --> K([Registrar execução e apresentar resposta])
    J --> K
```

O MultiQuery amplia as formas de localizar conteúdo; o Retriever
encontra candidatos; a consolidação remove duplicidades; e o Reranker
prioriza os trechos mais relevantes. Se a expansão não estiver
disponível, a recuperação continua com a pergunta original.

### 3.3. Indexação [📖](#índice)

Os arquivos TXT da pasta `chunks/` são utilizados como fonte documental.
O módulo `src/ingest.py`:

-   lê os arquivos em UTF-8;
-   ignora arquivos vazios;
-   usa o nome do arquivo como identificador estável;
-   associa `source` e `title` aos metadados;
-   gera embeddings com prefixo `passage:`;
-   realiza `upsert` na coleção persistente do ChromaDB.

A coleção está configurada com distância cosseno.

### 3.4. Recuperação [📖](#índice)

O módulo `src/retriever.py` transforma a pergunta em embedding com o
prefixo `query:` e consulta os documentos mais próximos no ChromaDB.

No fluxo principal com MultiQuery:

-   o sistema utiliza a pergunta original e pode gerar até três
    reformulações;
-   são realizadas até quatro buscas independentes no ChromaDB;
-   cada busca solicita até 10 candidatos, podendo produzir até 40
    ocorrências antes da deduplicação;
-   os resultados são consolidados e os documentos duplicados são
    removidos;
-   o Reranker avalia cada documento com a consulta do MultiQuery que
    efetivamente o recuperou (`matched_query`) e mantém até 5
    documentos;
-   a geração só ocorre se pelo menos um documento atingir o score
    mínimo configurado.

Se a expansão MultiQuery não puder ser executada por indisponibilidade
temporária do Gemini, a recuperação continua com a pergunta original.
Essa contingência mantém a busca disponível, mas pode reduzir a
abrangência dos resultados.

O score mínimo atual é `0.10`, centralizado em `src/config.py`.

### 3.5. Reranking [📖](#índice)

O Cross-Encoder `BAAI/bge-reranker-v2-m3` recebe, para cada candidato, a
consulta que efetivamente recuperou o documento (`matched_query`) e o
respectivo texto. O modelo atribui um score de relevância e reordena os
documentos. A pergunta original continua sendo enviada ao Generator para
orientar a resposta final.

O Reranker tenta usar CUDA quando disponível e recorre à CPU caso o
carregamento na GPU falhe ou quando o ambiente não oferece GPU.

### 3.6. Geração [📖](#índice)

O contexto é montado em `src/generator.py`, que envia a pergunta e os
documentos selecionados ao modelo `gemini-3.5-flash-lite`.

O prompt de `src/prompts.py` exige que a resposta:

-   use apenas o contexto documental;
-   seja escrita em português brasileiro;
-   não invente valores ou regras;
-   indique as fontes junto às informações;
-   informe quando a documentação não permite responder;
-   retorne um JSON com `answer` e `sources`.

Após a geração, os nomes das fontes são validados em relação aos
documentos efetivamente enviados ao modelo.

### 3.7. Execução em segundo plano [📖](#índice)

O LangGraph foi desacoplado do ciclo de renderização do Streamlit por
meio de `src/background_jobs.py`. A pergunta é encaminhada pela
aplicação a um worker com um único thread executor.

Essa abordagem evita que o rerun da interface interrompa ou duplique o
processamento e permite persistir a resposta mesmo quando o usuário
navega durante a execução.

O worker mantém os trabalhos apenas em memória. Ele não substitui uma
fila externa durável.

## 4. Estrutura do projeto [📖](#índice)

  -----------------------------------------------------------------------
  Caminho                             Responsabilidade
  ----------------------------------- -----------------------------------
  `app.py`                            Interface Streamlit, autenticação,
                                      conversas, painel e acompanhamento
                                      do worker

  `src/config.py`                     Caminhos, modelos, coleção e
                                      parâmetros do RAG

  `src/ingest.py`                     Indexação dos arquivos TXT no
                                      ChromaDB

  `src/embeddings.py`                 Geração de embeddings com o modelo
                                      E5

  `src/retriever.py`                  Busca semântica no ChromaDB

  `src/reranker.py`                   Reordenação por Cross-Encoder

  `src/prompts.py`                    Prompt central da geração

  `src/generator.py`                  Integração com Gemini e geração de
                                      consultas alternativas

  `src/graph.py`                      Workflow LangGraph e roteamento de
                                      ausência de contexto

  `src/background_jobs.py`            Execução em segundo plano,
                                      acompanhamento do worker e
                                      persistência da resposta

  `src/activity_logger.py`            Registro de eventos de atividade e
                                      auditoria

  `src/execution_logging.py`          Captura de logs de execução para
                                      diagnóstico

  `src/auth.py`                       Login, sessão, perfil e auditoria

  `src/history.py`                    Histórico de conversas no Supabase

  `src/local_history.py`              Histórico de conversas no SQLite

  `src/database.py`                   Cliente compartilhado do Supabase

  `src/metrics.py`                    Persistência e consulta das
                                      métricas agregadas

  `src/runtime_config.py`             Identificação dos modos de execução

  `chunks/`                           Base documental da política
                                      fictícia

  `tests/`                            Testes de recuperação, reranking,
                                      embeddings e geração

  `database/chroma_db/`               Banco vetorial persistente do
                                      ChromaDB

  `database/local_demo.sqlite3`       Histórico local do modo
                                      demonstração
  -----------------------------------------------------------------------

## 5. Base documental [📖](#índice)

Foram indexados 15 chunks:

  -----------------------------------------------------------------------------------
  Documento                                       Assunto
  ----------------------------------------------- -----------------------------------
  `001_objetivo_e_abrangencia.txt`                objetivo da política e abrangência

  `002_solicitacao_de_viagens.txt`                solicitação e dados obrigatórios

  `003_aprovacao_de_viagens.txt`                  aprovação antes da contratação

  `004_passagens_aereas.txt`                      classe econômica e exceção
                                                  excepcional

  `005_hospedagem.txt`                            limite diário de hospedagem

  `006_alimentacao.txt`                           limite diário de alimentação

  `007_transporte_terrestre.txt`                  transporte terrestre e veículo
                                                  particular

  `008_despesas_nao_reembolsaveis.txt`            despesas excluídas

  `009_comprovacao_das_despesas.txt`              comprovantes exigidos

  `010_prazo_para_prestacao_de_contas.txt`        prazo após o retorno

  `011_analise_e_pagamento_dos_reembolsos.txt`    prazos do setor financeiro

  `012_adiantamento_de_despesas.txt`              limite do adiantamento

  `013_devolucao_de_valores_nao_utilizados.txt`   devolução de saldo

  `014_viagens_emergenciais.txt`                  dispensa da antecedência

  `015_responsabilidades_do_colaborador.txt`      responsabilidades gerais
  -----------------------------------------------------------------------------------

A política é fictícia e foi criada para fins educacionais.

## 6. Modelos e tecnologias [📖](#índice)

  Componente          Implementação
  ------------------- ----------------------------------
  Linguagem           Python
  Interface           Streamlit
  Fluxo RAG           LangGraph
  Banco vetorial      ChromaDB persistente
  Embeddings          `intfloat/multilingual-e5-small`
  Reranking           `BAAI/bge-reranker-v2-m3`
  Geração             Gemini `gemini-3.5-flash-lite`
  Backend integrado   Supabase Auth e PostgreSQL
  Backend local       SQLite
  Métricas visuais    Plotly

O ChromaDB foi escolhido por oferecer uma instalação simples e
persistente. A comparação com PostgreSQL/pgvector permanece como
avaliação futura; a migração ainda não foi decidida.

## 7. Ambientes de execução [📖](#índice)

A aplicação utiliza três cenários operacionais, mas não exige uma
variável específica para identificar o Streamlit Community Cloud. A
seleção do backend é feita pelas configurações disponíveis:
`APP_RUNTIME`, quando declarada, tem prioridade; na ausência dela, o
código verifica as credenciais Supabase.

### 7.1. Demonstração local (`local_demo`) [📖](#índice)

Para executar uma demonstração independente do Supabase, deve ser
definida a variável `APP_RUNTIME=local_demo` no arquivo `.env`,
localizado na raiz da pasta `Assistente-Corporativo`, junto de `app.py`.
Essa declaração explícita força o modo de demonstração mesmo que existam
credenciais Supabase disponíveis no ambiente.

Neste modo:

-   não existe login individual;
-   o usuário lógico é `local_demo`;
-   conversas e métricas são gravadas localmente em SQLite;
-   o painel agregado do Supabase não é utilizado;
-   o RAG continua utilizando ChromaDB e Gemini.

### 7.2. Execução local integrada ao Supabase (`local_supabase`) [📖](#índice)

Para executar localmente com autenticação e persistência remota, devem
ser disponibilizadas no `.env` a chave Gemini e as três configurações
Supabase. A variável `APP_RUNTIME=local_demo` deve estar ausente ou
comentada. Não é necessário declarar `APP_RUNTIME=local_supabase`: sem
uma seleção explícita, a presença do conjunto completo de credenciais
faz a aplicação identificar `local_supabase` automaticamente.

Neste modo:

-   existe autenticação individual;
-   o histórico fica no PostgreSQL;
-   as métricas ficam nas tabelas de execução e etapas;
-   os perfis `admin` e `support` podem acessar o painel técnico.

### 7.3. Streamlit Community Cloud [📖](#índice)

No Streamlit Community Cloud, os valores necessários devem ser
cadastrados diretamente em **Settings → Secrets**. Para identificar
explicitamente o ambiente hospedado, deve ser definida a variável
`APP_RUNTIME = "cloud"`, além das credenciais do Gemini e do Supabase.
Não é necessário criar ou enviar um arquivo `.env` para o ambiente
hospedado.

A configuração esperada nos Secrets é:

``` toml
APP_RUNTIME = "cloud"
GEMINI_API_KEY = "sua-chave-do-gemini"
SUPABASE_URL = "url-do-projeto"
SUPABASE_PUBLISHABLE_KEY = "chave-publica"
SUPABASE_SERVICE_ROLE_KEY = "chave-de-servidor"
```

Com essa seleção explícita, `src/runtime_config.py` define internamente
`RUNTIME_MODE = "cloud"`. O modo `cloud` identifica a execução
hospedada, mas mantém a autenticação e a integração Supabase ativas,
assim como ocorre no modo `local_supabase`. A aplicação continua
utilizando Supabase Auth para autenticação e Supabase/PostgreSQL para
persistência de conversas, mensagens e métricas.

O código também permite a detecção automática de `local_supabase` quando
`APP_RUNTIME` não está definido e as três configurações Supabase estão
presentes. No ambiente hospedado, entretanto, a declaração explícita
`APP_RUNTIME = "cloud"` evita que o runtime seja registrado com o
identificador `local_supabase`.

### 7.4. Visão dos ambientes e da persistência [📖](#índice)

``` mermaid
flowchart LR
    subgraph LOCAL[Execução local]
        L1[Modo demonstração<br/>APP_RUNTIME=local_demo] --> L2[(SQLite)]
        L3[Modo integrado<br/>credenciais Supabase] --> L4[(Supabase / PostgreSQL)]
    end
    subgraph CLOUD[Streamlit Community Cloud]
        C1[Aplicação publicada<br/>Secrets configurados] --> C2[(Supabase / PostgreSQL)]
    end
```

## 8. Configuração [📖](#índice)

Recomenda-se criar um ambiente virtual Python, instalar as dependências
e configurar as variáveis de ambiente de acordo com o cenário de
execução. O ambiente virtual (`.venv`) guarda as bibliotecas Python; o
arquivo `.env` guarda as configurações e credenciais locais. São
recursos diferentes.

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.ingest
streamlit run app.py
```

O arquivo `.env` deve ficar na raiz de `Assistente-Corporativo`, no
mesmo nível de `app.py`. Para demonstração local sem Supabase, utilizar:

``` dotenv
APP_RUNTIME=local_demo
GEMINI_API_KEY=sua-chave-do-gemini
```

Para execução local integrada ao Supabase, a linha
`APP_RUNTIME=local_demo` deve ser retirada ou comentada, e as
credenciais necessárias devem ser informadas:

``` dotenv
GEMINI_API_KEY=sua-chave-do-gemini
SUPABASE_URL=url-do-projeto
SUPABASE_PUBLISHABLE_KEY=chave-publica
SUPABASE_SERVICE_ROLE_KEY=chave-de-servidor
```

No Streamlit Community Cloud, cadastre as mesmas credenciais em
**Settings → Secrets** e inclua `APP_RUNTIME = "cloud"` para que o log
identifique explicitamente o runtime hospedado. Não crie nem envie um
arquivo `.env` para o Cloud. Chaves reais não devem ser incluídas na
documentação ou no repositório. O arquivo `.env` deve permanecer fora do
controle de versão, protegido pelo `.gitignore`. Cada pessoa que
executar o projeto localmente deve criar seu próprio `.env` e fornecer
suas próprias credenciais.

### 8.1. Como obter e configurar a chave da API do Gemini [📖](#índice)

O Assistente Corporativo utiliza os modelos Gemini, do Google, para
realizar a etapa de geração das respostas. Para executar o projeto, é
necessário possuir uma chave de API (`GEMINI_API_KEY`).

Caso ainda não tenha uma chave, siga o procedimento abaixo.

#### 8.1.1. Acessar o Google AI Studio [📖](#índice)

Acesse o portal oficial do Google AI Studio:

<https://aistudio.google.com/>

Entre com sua conta Google.

#### 8.1.2. Criar uma chave de API [📖](#índice)

Após acessar a plataforma:

1.  Abra a área **API Keys**.
2.  Clique em **Create API key**.
3.  Selecione um projeto Google existente ou crie um novo, caso seja
    solicitado.
4.  Aguarde a geração da chave.
5.  Copie a chave disponibilizada.

A documentação oficial do Google também apresenta esse procedimento:

[Gemini API --- Guia de
início](https://ai.google.dev/gemini-api/docs/get-started?hl=pt-br).

#### 8.1.3. Configurar a chave no projeto [📖](#índice)

Para executar o projeto localmente, abra o arquivo `.env` na raiz do
repositório e informe a chave obtida:

``` dotenv
GEMINI_API_KEY=sua_chave_real_aqui
```

Substitua `sua_chave_real_aqui` pela chave gerada no Google AI Studio.

Caso o arquivo `.env` ainda não exista, crie uma cópia do arquivo
`.env.example` e renomeie a cópia para `.env`.

Após salvar a configuração, reinicie a aplicação para que a variável
seja carregada.

#### 8.1.4. Cuidados com a chave de API [📖](#índice)

-   **Não compartilhe sua chave:** ela permite utilizar a API vinculada
    à sua conta Google.
-   **Não publique a chave no GitHub:** o arquivo `.env` deve permanecer
    protegido pelo `.gitignore`.
-   **Não substitua o `.env.example` pela chave real:** esse arquivo
    serve apenas como modelo de configuração.
-   **Se a chave for exposta:** revogue-a no Google AI Studio e gere uma
    nova.
-   **Verifique os limites de utilização:** as cotas, restrições e
    condições de cobrança dependem do projeto e do nível de utilização
    configurado no Google.

Documentação sobre utilização e faturamento:

[Gemini API --- Preços e
faturamento](https://ai.google.dev/gemini-api/docs/billing?hl=pt-br).

## 9. Segurança e privacidade [📖](#índice)

No escopo da aplicação, foram adotadas as seguintes proteções:

-   credenciais ficam fora do código e dos logs;
-   a chave administrativa não é enviada ao navegador;
-   a autenticação usa um cliente com chave publicável;
-   a sessão tem duração máxima fixa;
-   a autorização do histórico é conferida no backend;
-   `service_role` exige validação explícita de propriedade das
    conversas;
-   o painel não exibe perguntas, respostas, e-mails ou identificadores
    de usuário;
-   os detalhes de falha registram tipos de erro sem mensagens que
    possam conter dados sensíveis;
-   telemetria é separada do conteúdo das perguntas e respostas.

Apenas perfis `admin` e `support` podem visualizar o painel agregado nos
ambientes Supabase. No piloto, esses dois papéis possuem as mesmas
permissões funcionais: utilizam o assistente, consultam somente o
próprio histórico e visualizam o painel e as métricas. O papel `admin`
ainda não possui funcionalidades administrativas exclusivas nem
gerenciamento de usuários; essa diferenciação está planejada para uma
evolução futura. O perfil `collaborator` não acessa o painel agregado.
No modo local de demonstração, as métricas individuais podem ser vistas
junto às respostas.

## 10. Interface [📖](#índice)

A interface disponibiliza:

-   tela de login nos ambientes Supabase;
-   criação e renomeação de conversas;
-   histórico persistente de mensagens;
-   lista de perguntas recentes;
-   entrada de chat;
-   indicação visual de processamento;
-   fontes declaradas pela resposta;
-   métricas técnicas por execução para perfis autorizados;
-   painel estatístico com status, duração por etapa e consumo do
    Gemini;
-   série temporal dos últimos 30 dias;
-   verificação de execução em segundo plano.

## 11. Painel estatístico [📖](#índice)

O painel agregado apresenta:

-   total de execuções;
-   execuções concluídas;
-   execuções com erro;
-   execuções sem documentos;
-   execuções em andamento;
-   duração média por etapa;
-   quantidade de entradas e saídas;
-   consumo de tokens do Gemini;
-   histórico das últimas execuções;
-   quantidade de execuções por dia.

Os timestamps são gravados em UTC. Na interface, os horários são
convertidos para UTC-3, utilizando o dia local de Brasília na série
diária. Dias sem execuções aparecem com zero.

A consulta agregada considera até 500 execuções dentro da janela de 30
dias. Os indicadores representam esse conjunto retornado e não
necessariamente o histórico integral caso o volume exceda o limite.

## 12. Tratamento de erros [📖](#índice)

São consideradas três situações principais:

-   **RAG concluído:** o Gemini respondeu usando contexto;
-   **Sem documentos:** o reranking não encontrou score suficiente;
-   **Erro:** uma etapa retornou uma falha e o status da execução é
    registrado como `error`.

Quando o pipeline encontra uma falha, as métricas das etapas anteriores
são preservadas, juntamente com o nome da etapa e o tipo da exceção.
Esse registro permite identificar onde ocorreu a falha, mas pode não
apresentar a mensagem técnica completa nem indicar sua causa. A resposta
ao usuário permanece no formato seguro definido pela aplicação.

A telemetria não pode impedir a entrega da resposta. Falhas ao gravar
métricas são registradas em aviso no log.

## 13. Testes [📖](#índice)

Os testes estão organizados por área:

-   recuperação no ChromaDB;
-   reranking Top 3 e Top 5;
-   relevância semântica essencial e complementar;
-   comparação de modelos de embedding;
-   experimentos exploratórios de Multi-Query (anteriores à integração);
-   influência de reformulações no Reranker;
-   avaliação do Generator;
-   diagnóstico de documentos compostos;
-   pipeline integrado com MultiQuery no LangGraph;
-   integração do Reranker;
-   autenticação.

Os detalhes, casos de teste e formas de validação estão em
`DOCUMENTACAO_TESTES.md`.

Um item do checklist não deve ser considerado validado apenas porque
existe uma regra correspondente no código; a conferência deve ocorrer
nos ambientes local e Cloud.

## 14. Exemplos cobertos pelo desafio [📖](#️-sobre-o-ambiente-de-demonstração)

Os casos centrais são:

1.  limite diário de alimentação;
2.  prazo de prestação de contas;
3.  limites de hospedagem e alimentação;
4.  uso excepcional de classe executiva;
5.  cálculo do limite de adiantamento;
6.  devolução de saldo não utilizado;
7.  ausência de regra sobre acompanhantes;
8.  viagem emergencial sem antecedência;
9.  prazos de análise e pagamento.

Os resultados esperados devem ser comparados com os 15 chunks originais.
Nenhum exemplo pode introduzir uma regra que não esteja documentada.

## 15. Limitações [📖](#índice)

O projeto possui as seguintes limitações:

-   a qualidade depende dos 15 chunks disponibilizados;
-   o banco vetorial não contém documentos externos;
-   o reranking pode selecionar candidatos insuficientes em perguntas
    compostas, embora a V1 utilize a consulta de origem
    (`matched_query`) para avaliar cada documento;
-   a cobertura das reformulações MultiQuery depende da disponibilidade
    do Gemini e pode variar conforme a pergunta;
-   o modelo de geração pode errar a interpretação mesmo com contexto;
-   a migração para pgvector ainda não foi avaliada com evidências
    comparativas suficientes;
-   o worker em memória pode perder trabalhos em reinicializações;
-   o painel agregado mantém o limite de 500 registros;
-   a autenticação depende da configuração correta do Supabase;
-   o Cloud pode demandar reinicialização para aquecer dependências.

## 16. Evolução planejada [📖](#índice)

A evolução do projeto está planejada de forma incremental:

1.  manter a estabilização operacional e observar novas execuções;
2.  construir um conjunto de avaliação com perguntas, documentos
    esperados e critérios de resposta para medir a qualidade do
    MultiQuery;
3.  validar autorização e isolamento entre contas para `admin`,
    `support` e `collaborator`;
4.  implementar futuramente um painel administrativo exclusivo de
    `admin`, incluindo gerenciamento de usuários e acessos. No piloto
    atual, `admin` e `support` possuem as mesmas permissões funcionais e
    o gerenciamento administrativo ainda não está disponível;
5.  expandir a base de conhecimento para documentos de diferentes
    departamentos e assuntos corporativos;
6.  implementar controle granular de acesso por usuário, perfil,
    departamento, categoria documental e confidencialidade, aplicando
    filtros antes da recuperação e da geração;
7.  revisar RLS, verificações nas operações com `service_role`,
    autenticação, autorização e auditoria;
8.  comparar ChromaDB e PostgreSQL com pgvector antes de decidir por
    eventual migração;
9.  estudar melhorias no threshold e na quantidade de documentos;
10. ampliar os testes automatizados e de falhas operacionais;
11. revisar continuamente o prompt e a documentação;`\n12`{=tex}.
    aprimorar futuramente o diagnóstico centralizado de erros,
    preservando mensagens técnicas originais e apresentando orientações
    legíveis no painel quando houver evidência suficiente, sem expor
    dados sensíveis.

A expansão da base deverá preservar o isolamento das informações:
documentos restritos não poderão ser recuperados nem enviados ao modelo
para usuários sem autorização. Dados pessoais, salariais e demais
conteúdos sensíveis deverão possuir regras específicas.
