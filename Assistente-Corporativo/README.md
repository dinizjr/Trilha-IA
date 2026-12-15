# Assistente Corporativo RAG

> **Documentação detalhada:** [DOCUMENTACAO_DETALHADA.md](DOCUMENTACAO_DETALHADA.md) — histórico técnico completo, decisões de arquitetura e evolução da implementação.  
> **Documentação original do desafio:** [README_DESAFIO.md](README_DESAFIO.md) — enunciado, requisitos e exemplos fornecidos para o desafio.  
> **Documentação de testes:** [DOCUMENTACAO_TESTES.md](DOCUMENTACAO_TESTES.md) — metodologia, experimentos, métricas, diagnósticos e resultados de validação.

## Visão geral

O Assistente Corporativo é uma aplicação de inteligência artificial desenvolvida para responder a dúvidas sobre uma política fictícia de viagens corporativas e reembolsos. A solução utiliza **Retrieval-Augmented Generation (RAG)** para consultar uma base documental de 15 arquivos TXT e produzir respostas fundamentadas no conteúdo recuperado, sem recorrer intencionalmente a regras externas à documentação.

O projeto parte dos requisitos de um desafio técnico e evolui para uma aplicação web com autenticação, histórico persistente, execução em segundo plano e observabilidade das etapas do RAG.

## O que o sistema faz

O colaborador pode perguntar, em linguagem natural, sobre limites de despesas, comprovantes, prazos, adiantamentos, devoluções e viagens emergenciais. Para responder, o sistema: 

1. recebe a pergunta pela interface Streamlit;
2. gera até três reformulações com Gemini, quando o serviço está disponível;
3. transforma as consultas em embeddings e pesquisa documentos no ChromaDB;
4. consolida os resultados das buscas, removendo documentos duplicados;
5. reordena os candidatos com um modelo Cross-Encoder;
6. verifica o score de relevância e encaminha o fluxo para geração ou ausência de contexto;
7. utiliza Gemini para produzir a resposta e identificar as fontes;
8. registra mensagens, fontes, status e métricas de execução conforme o ambiente.

Quando a expansão MultiQuery não pode ser executada por indisponibilidade temporária do Gemini, a recuperação continua com a pergunta original. Essa contingência mantém o fluxo de busca disponível, mas pode reduzir a abrangência da recuperação. A geração final continua dependendo da disponibilidade do modelo.

## Arquitetura em resumo

O desenho abaixo apresenta os principais blocos da aplicação e como eles se conectam. A interface recebe a pergunta, o worker executa o fluxo RAG e a camada de persistência registra os dados conforme o ambiente.

```mermaid
flowchart TB
    U[Colaborador] --> UI[Streamlit<br/>Chat, autenticação e histórico]
    UI --> W[Worker em segundo plano]
    W --> LG[LangGraph<br/>Orquestração do RAG]
    LG --> MQ[MultiQuery<br/>Pergunta original + até 3 reformulações]
    MQ --> RET[Retriever<br/>E5 + ChromaDB]
    RET --> DED[Consolidação<br/>e deduplicação]
    DED --> RR[Reranker<br/>Cross-Encoder · Top 5]
    RR --> DEC{Score atende<br/>ao limite?}
    DEC -->|Sim| GEN[Gemini<br/>Resposta fundamentada]
    DEC -->|Não| ND[Sem contexto suficiente<br/>No Documents]
    GEN --> RESP[Resposta + fontes]
    ND --> RESP
    UI <--> DB[(Supabase / PostgreSQL<br/>Usuários, conversas, mensagens e métricas)]
    UI <--> LOCAL[(SQLite<br/>Histórico da demonstração local)]
    W -. métricas e status .-> DB
```

### Fluxo de uma pergunta

```mermaid
flowchart TD
    A([Pergunta recebida]) --> B[Gerar reformulações com Gemini]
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

**Como ler:** MultiQuery amplia as formas de localizar conteúdo; o Retriever encontra candidatos; o Reranker prioriza os trechos mais relevantes. Se a expansão falhar, a busca continua com a pergunta original. Se o conteúdo recuperado não atingir o limite configurado, o sistema não segue para a geração de uma resposta fundamentada.

### Ambientes e persistência

```mermaid
flowchart LR
    subgraph LOCAL[Execução local]
        L1[Modo demonstração] --> L2[(SQLite)]
        L3[Modo integrado] --> L4[(Supabase / PostgreSQL)]
    end
    subgraph CLOUD[Streamlit Community Cloud]
        C1[Aplicação publicada] --> C2[(Supabase / PostgreSQL)]
    end
```


### Componentes principais

| Componente | Responsabilidade |
|---|---|
| **Streamlit** | Interface de chat, autenticação, histórico, navegação e painéis. |
| **LangGraph** | Orquestração das etapas de recuperação, reranking, decisão e geração. |
| **MultiQuery** | Ampliação da consulta por até três reformulações geradas pelo Gemini. |
| **E5-small** | Geração de embeddings para perguntas e documentos. |
| **ChromaDB** | Armazenamento vetorial e busca semântica sobre os 15 documentos. |
| **BGE Reranker v2 M3** | Reordenação dos documentos por relevância em relação à pergunta original. |
| **Gemini** | Reformulação das consultas e geração das respostas fundamentadas. |
| **Supabase Auth / PostgreSQL** | Autenticação, perfis, conversas, mensagens, execuções e métricas. |
| **SQLite** | Persistência local das conversas no modo de demonstração. |
| **Plotly** | Visualização interativa dos indicadores do painel estatístico. |

## Recuperação e controle de relevância

Com MultiQuery ativo, são realizadas até quatro buscas independentes: a pergunta original e até três reformulações. O parâmetro Top 10 é aplicado a cada busca, podendo produzir até 40 ocorrências antes da deduplicação. O conjunto consolidado é encaminhado ao Reranker, que seleciona até cinco documentos. A geração é condicionada ao score mínimo configurado (`RERANKER_THRESHOLD = 0.10`).

A quantidade de documentos disponíveis limita a cobertura possível: a base atual contém 15 arquivos. A existência de candidatos recuperados não garante, por si só, que o conteúdo seja suficiente para responder a todos os aspectos de uma pergunta.

## Aplicação, usuários e ambientes

A interface oferece criação e renomeação de conversas, recuperação do histórico, perguntas recentes, indicador de processamento e apresentação das fontes utilizadas. O processamento do RAG ocorre em worker separado do ciclo de renderização do Streamlit, reduzindo o risco de interrupção ou duplicação durante os reruns da interface. O worker atual utiliza execução em memória e não substitui uma fila externa durável.

A aplicação possui três modos de execução:

- **Demonstração local:** sem autenticação Supabase, com histórico em SQLite.
- **Local integrado ao Supabase:** autenticação individual, histórico e métricas no PostgreSQL.
- **Streamlit Community Cloud:** versão publicada, com autenticação e persistência remota pelo Supabase.

A autorização da aplicação distingue os perfis `admin`, `support` e `collaborator`. O proprietário administrativo da plataforma Supabase é uma responsabilidade separada dos papéis internos do aplicativo.

## Painel estatístico e observabilidade

O painel administrativo apresenta indicadores agregados de execução, status, duração por etapa, consumo de tokens e evolução diária. As métricas técnicas são registradas por etapa (`multi_query`, `retriever`, `reranker` e `gemini`) e associadas às execuções. Os horários são armazenados em UTC e apresentados na interface em UTC-3. O painel individual da resposta exibe detalhes técnicos da execução, enquanto o painel estatístico apresenta indicadores agregados.

## Tecnologias

- Python 3.13
- Streamlit
- LangGraph e LangChain
- Sentence Transformers: `intfloat/multilingual-e5-small`
- Cross-Encoder: `BAAI/bge-reranker-v2-m3`
- ChromaDB
- Google Gemini (`google-genai`)
- Supabase Auth e PostgreSQL
- SQLite
- Plotly

## Execução local

Com Python instalado e o ambiente virtual ativado, instale as dependências e prepare a base vetorial:

```powershell
python -m pip install -r requirements.txt
python -m src.ingest
streamlit run app.py
```

O modo local de demonstração requer `GEMINI_API_KEY`. Para autenticação e persistência remota, também são necessárias as configurações do Supabase. As credenciais devem permanecer em variáveis de ambiente ou Secrets e nunca devem ser versionadas.

## Estado e limites conhecidos

A V1 está publicada no Streamlit Community Cloud. O pipeline com MultiQuery, recuperação, reranking, roteamento condicional, geração e persistência de métricas está integrado. A contingência da expansão MultiQuery foi observada em situação real de indisponibilidade do Gemini: a busca prosseguiu com a pergunta original. Essa alternativa não assegura a mesma cobertura da execução com reformulações.

A qualidade depende da cobertura dos 15 documentos; o threshold de relevância permanece experimental; o worker é mantido em memória; e a consulta agregada do painel possui limite de registros. A migração do ChromaDB para PostgreSQL/pgvector não foi decidida e depende de avaliação comparativa. Os testes de autorização, isolamento multiusuário e segurança continuam sujeitos a validação contínua.

## Próximas evoluções

A evolução prevista prioriza observação das execuções reais, avaliação da qualidade de recuperação e resposta com perguntas e documentos de referência, ampliação dos testes automatizados e revisão incremental de autenticação, segurança e tratamento de erros. Alterações no threshold, no banco vetorial ou nos componentes principais devem ser sustentadas por evidências, evitando mudanças prematuras em funcionalidades já validadas.
