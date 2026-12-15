# Assistente Corporativo RAG

## 1. Projeto

Desenvolvi o Assistente Corporativo como uma aplicação de inteligência artificial voltada a dúvidas sobre viagens corporativas e reembolsos. A empresa utilizada no desafio é fictícia, assim como sua política interna. Meu objetivo foi transformar 15 documentos textuais em uma base consultável por linguagem natural e fazer com que as respostas fossem sustentadas exclusivamente pela documentação disponível.

Eu comecei pelo desafio de construir um pipeline RAG: indexei os chunks, implementei busca semântica, adicionei um reranking com Cross-Encoder e integrei uma resposta gerada pelo Gemini. Depois, organizei o fluxo com LangGraph, para que recuperação, seleção de documentos e geração fossem etapas claramente separadas.

Em seguida, eu ampliei a solução além de um script isolado. Passei a oferecer uma interface em Streamlit, histórico persistente de conversas, autenticação no Supabase, execução em segundo plano e painel estatístico. Eu também preparei o modo local sem Supabase, permitindo que o projeto seja demonstrado e avaliado em um ambiente local simples.

## 2. O que o sistema faz

O Assistente Corporativo permite que o colaborador faça perguntas sobre a política interna, por exemplo:

- qual é o limite diário de alimentação;
- quais documentos são necessários para comprovar despesas;
- qual é o prazo para prestar contas;
- em quais condições uma viagem emergencial pode dispensar a antecedência;
- como funciona o adiantamento e a devolução de valores;
- quais despesas não são reembolsáveis.

Eu estruturei o sistema para que ele:

1. receba uma pergunta;
2. gere um embedding da pergunta;
3. procure documentos próximos no ChromaDB;
4. reordene os candidatos com um Cross-Encoder;
5. avalie o score de relevância;
6. gere uma resposta pelo Gemini somente quando houver contexto suficiente;
7. informe que não encontrou documentos relevantes quando o contexto não passar no limite de relevância;
8. registre fontes, mensagens e métricas conforme o ambiente.

O modelo não deve responder com conhecimento externo. Quando a documentação não contém uma regra ou um dado solicitado, a resposta deve indicar essa ausência.

## 3. Arquitetura

```text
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

### 3.1. Indexação

Eu uso os arquivos TXT da pasta `chunks/` como fonte documental. O módulo `src/ingest.py`:

- lê os arquivos em UTF-8;
- ignora arquivos vazios;
- usa o nome do arquivo como identificador estável;
- associa `source` e `title` aos metadados;
- gera embeddings com prefixo `passage:`;
- realiza `upsert` na coleção persistente do ChromaDB.

A coleção está configurada com distância cosseno.

### 3.2. Recuperação

O módulo `src/retriever.py` transforma a pergunta em embedding com o prefixo `query:` e consulta os documentos mais próximos no ChromaDB.

No fluxo principal:

- o Retriever solicita 10 candidatos;
- o Reranker avalia pares pergunta-documento;
- o Reranker mantém os 5 documentos mais relevantes;
- a geração só ocorre se pelo menos um documento atingir o score mínimo configurado.

O score mínimo atual é `0.10`, centralizado em `src/config.py`.

### 3.3. Reranking

Eu utilizo o Cross-Encoder `BAAI/bge-reranker-v2-m3`. Ele recebe a pergunta e o texto de cada candidato, atribui um score de relevância e reordena os documentos.

O Reranker tenta usar CUDA quando disponível e recorre à CPU caso o carregamento na GPU falhe ou quando o ambiente não oferece GPU.

### 3.4. Geração

Eu monto o contexto em `src/generator.py` e envio a pergunta com os documentos selecionados ao modelo `gemini-3.5-flash-lite`.

O prompt de `src/prompts.py` exige que a resposta:

- use apenas o contexto documental;
- seja escrita em português brasileiro;
- não invente valores ou regras;
- indique as fontes junto às informações;
- informe quando a documentação não permite responder;
- retorne um JSON com `answer` e `sources`.

Depois da resposta, eu valido os nomes das fontes contra os documentos efetivamente enviados ao modelo.

### 3.5. Execução em segundo plano

Eu desacoplei o LangGraph do ciclo de renderização do Streamlit por meio de `src/background_jobs.py`. A aplicação envia a pergunta a um worker com um único thread executor.

Essa abordagem evita que o rerun da interface interrompa ou duplique o processamento e permite persistir a resposta mesmo quando o usuário navega durante a execução.

O worker mantém os trabalhos apenas em memória. Ele não substitui uma fila externa durável.

## 4. Estrutura do projeto

| Caminho | Responsabilidade |
|---|---|
| `app.py` | Interface Streamlit, autenticação, conversas, painel e acompanhamento do worker |
| `src/config.py` | Caminhos, modelos, coleção e parâmetros do RAG |
| `src/ingest.py` | Indexação dos arquivos TXT no ChromaDB |
| `src/embeddings.py` | Geração de embeddings com o modelo E5 |
| `src/retriever.py` | Busca semântica no ChromaDB |
| `src/reranker.py` | Reordenação por Cross-Encoder |
| `src/prompts.py` | Prompt central da geração |
| `src/generator.py` | Integração com Gemini e geração de consultas alternativas |
| `src/graph.py` | Workflow LangGraph e roteamento de ausência de contexto |
| `src/background_jobs.py` | Execução assíncrona e persistência da resposta |
| `src/auth.py` | Login, sessão, perfil e auditoria |
| `src/history.py` | Histórico de conversas no Supabase |
| `src/local_history.py` | Histórico de conversas no SQLite |
| `src/database.py` | Cliente compartilhado do Supabase |
| `src/metrics.py` | Persistência e consulta das métricas agregadas |
| `src/runtime_config.py` | Identificação dos modos de execução |
| `chunks/` | Base documental da política fictícia |
| `tests/` | Testes de recuperação, reranking, embeddings e geração |
| `database/chroma_db/` | Banco vetorial persistente do ChromaDB |
| `database/local_demo.sqlite3` | Histórico local do modo demonstração |
| `Queries/Exec_x_Metrics.sql` | Consulta auxiliar de execuções e métricas |

## 5. Base documental

Eu indexei 15 chunks:

| Documento | Assunto |
|---|---|
| `001_objetivo_e_abrangencia.txt` | objetivo da política e abrangência |
| `002_solicitacao_de_viagens.txt` | solicitação e dados obrigatórios |
| `003_aprovacao_de_viagens.txt` | aprovação antes da contratação |
| `004_passagens_aereas.txt` | classe econômica e exceção excepcional |
| `005_hospedagem.txt` | limite diário de hospedagem |
| `006_alimentacao.txt` | limite diário de alimentação |
| `007_transporte_terrestre.txt` | transporte terrestre e veículo particular |
| `008_despesas_nao_reembolsaveis.txt` | despesas excluídas |
| `009_comprovacao_das_despesas.txt` | comprovantes exigidos |
| `010_prazo_para_prestacao_de_contas.txt` | prazo após o retorno |
| `011_analise_e_pagamento_dos_reembolsos.txt` | prazos do setor financeiro |
| `012_adiantamento_de_despesas.txt` | limite do adiantamento |
| `013_devolucao_de_valores_nao_utilizados.txt` | devolução de saldo |
| `014_viagens_emergenciais.txt` | dispensa da antecedência |
| `015_responsabilidades_do_colaborador.txt` | responsabilidades gerais |

A política é fictícia e foi criada para fins educacionais.

## 6. Modelos e tecnologias

| Componente | Implementação |
|---|---|
| Linguagem | Python |
| Interface | Streamlit |
| Fluxo RAG | LangGraph |
| Banco vetorial | ChromaDB persistente |
| Embeddings | `intfloat/multilingual-e5-small` |
| Reranking | `BAAI/bge-reranker-v2-m3` |
| Geração | Gemini `gemini-3.5-flash-lite` |
| Backend integrado | Supabase Auth e PostgreSQL |
| Backend local | SQLite |
| Métricas visuais | Plotly |

Eu escolhi ChromaDB para manter uma instalação simples e persistente. A comparação com PostgreSQL/pgvector continua sendo uma avaliação futura; a migração não foi decidida.

## 7. Ambientes de execução

### 7.1. Demonstração local

Eu identifico o modo `local_demo` quando não há configuração Supabase suficiente. Neste modo:

- não existe login;
- o usuário lógico é `local_demo`;
- conversas e métricas são gravadas em `database/local_demo.sqlite3`;
- o painel agregado do Supabase não é exibido;
- o RAG continua utilizando ChromaDB e Gemini.

### 7.2. Local com Supabase

Eu identifico `local_supabase` quando a URL e as credenciais necessárias estão disponíveis sem uso de `APP_RUNTIME=cloud`. Neste modo:

- existe autenticação individual;
- o histórico fica no PostgreSQL;
- as métricas ficam nas tabelas de execução e etapas;
- os perfis `admin` e `support` podem acessar o painel.

### 7.3. Streamlit Community Cloud

Eu configuro `APP_RUNTIME=cloud` nos Secrets do ambiente hospedado. Neste modo:

- autenticação e histórico usam Supabase;
- o painel técnico é limitado aos perfis autorizados;
- o ChromaDB pode ser inicializado automaticamente caso a coleção esteja vazia;
- os logs podem ser usados para acompanhar a execução do worker.

## 8. Configuração

Eu recomendo criar um ambiente virtual e instalar as dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.ingest
streamlit run app.py
```

O modo local de demonstração exige pelo menos `GEMINI_API_KEY`.

Para autenticação e persistência remota, eu utilizo:

```text
APP_RUNTIME=local_supabase
GEMINI_API_KEY=<chave-da-api>
SUPABASE_URL=<url-do-projeto>
SUPABASE_PUBLISHABLE_KEY=<chave-publica>
SUPABASE_SERVICE_ROLE_KEY=<chave-de-servidor>
```

No Streamlit Cloud, eu configuro `APP_RUNTIME=cloud` nos Secrets.

Eu nunca apresento ou versão chaves de API. O arquivo `.env` deve permanecer fora do controle de versão.

## 9. Segurança e privacidade

Eu adotei as seguintes proteções no escopo da aplicação:

- credenciais ficam fora do código e dos logs;
- a chave administrativa não é enviada ao navegador;
- a autenticação usa um cliente com chave publicável;
- a sessão tem duração máxima fixa;
- a autorização do histórico é conferida no backend;
- `service_role` exige validação explícita de propriedade das conversas;
- o painel não exibe perguntas, respostas, e-mails ou identificadores de usuário;
- os detalhes de falha registram tipos de erro sem mensagens que possam conter dados sensíveis;
- telemetria é separada do conteúdo das perguntas e respostas.

Apenas perfis `admin` e `support` podem visualizar o painel agregado nos ambientes Supabase. No modo local de demonstração, as métricas individuais podem ser vistas junto às respostas.

## 10. Interface

Eu disponibilizei na interface:

- formulário de login nos ambientes Supabase;
- criação e renomeação de conversas;
- histórico persistente de mensagens;
- lista de perguntas recentes;
- entrada de chat;
- indicação visual de processamento;
- fontes declaradas pela resposta;
- métricas técnicas por execução para perfis autorizados;
- painel estatístico com status, duração por etapa e consumo do Gemini;
- série temporal dos últimos 30 dias;
- verificação de execução em segundo plano.

## 11. Painel estatístico

No painel agregado, eu reuni:

- total de execuções;
- execuções concluídas;
- execuções com erro;
- execuções sem documentos;
- execuções em andamento;
- duração média por etapa;
- quantidade de entradas e saídas;
- consumo de tokens do Gemini;
- histórico das últimas execuções;
- quantidade de execuções por dia.

Os timestamps são gravados em UTC. Na interface, eu converto a apresentação para UTC-3 e uso o dia local de Brasília na série diária. Dias sem execuções aparecem com zero.

A consulta agregada considera até 500 execuções dentro da janela de 30 dias. Os indicadores representam esse conjunto retornado e não necessariamente o histórico integral caso o volume exceda o limite.

## 12. Tratamento de erros

Eu separo três situações principais:

- **RAG concluído:** o Gemini respondeu usando contexto;
- **Sem documentos:** o reranking não encontrou score suficiente;
- **Erro:** uma etapa retornou uma falha e o status da execução é registrado como `error`.

Quando o pipeline encontra uma falha, eu preservo as métricas das etapas anteriores e guardo o nome da etapa e o código da exceção. A resposta ao usuário permanece no formato seguro definido pela aplicação.

A telemetria não pode impedir a entrega da resposta. Falhas ao gravar métricas são registradas em aviso no log.

## 13. Testes

Eu mantenho testes separados para:

- recuperação no ChromaDB;
- reranking Top 3 e Top 5;
- relevância semântica essencial e complementar;
- comparação de modelos de embedding;
- Multi-Query manual;
- influência de reformulações no Reranker;
- avaliação do Generator;
- diagnóstico de documentos compostos;
- pipeline integrado;
- integração do Reranker;
- autenticação.

Os detalhes, casos de teste e formas de validação estão em `DOCUMENTACAO_TESTES_ATUALIZADA.md`.

Eu não considero um checklist marcado apenas porque o código contém uma regra; os itens devem ser conferidos no ambiente local e no ambiente Cloud.

## 14. Exemplos cobertos pelo desafio

Os casos centrais são:

1. limite diário de alimentação;
2. prazo de prestação de contas;
3. limites de hospedagem e alimentação;
4. uso excepcional de classe executiva;
5. cálculo do limite de adiantamento;
6. devolução de saldo não utilizado;
7. ausência de regra sobre acompanhantes;
8. viagem emergencial sem antecedência;
9. prazos de análise e pagamento.

Os resultados esperados devem ser comparados com os 15 chunks originais. Nenhum exemplo pode introduzir uma regra que não esteja documentada.

## 15. Limitações

Eu reconheço que o projeto possui limites:

- a qualidade depende dos 15 chunks disponibilizados;
- o banco vetorial não contém documentos externos;
- o reranking pode selecionar candidatos insuficientes em perguntas compostas;
- reformulações ainda são experimentais e não fazem parte do fluxo principal como solução definitiva;
- o modelo de geração pode errar a interpretação mesmo com contexto;
- a migração para pgvector ainda não foi avaliada com evidências comparativas suficientes;
- o worker em memória pode perder trabalhos em reinicializações;
- o painel agregado mantém o limite de 500 registros;
- a autenticação depende da configuração correta do Supabase;
- o Cloud pode demandar reinicialização para aquecer dependências.

## 16. Evolução planejada

Eu pretendo continuar o projeto de forma incremental:

1. manter a estabilização operacional e observar novas execuções;
2. avaliar o uso completo de Multi-Query no fluxo principal;
3. comparar ChromaDB e PostgreSQL com pgvector;
4. estudar melhorias no threshold e na quantidade de documentos;
5. ampliar os testes automatizados;
6. revisar autenticação, tratamento de erros e auditoria;
7. revisar continuamente o prompt e a documentação.

A migração para pgvector não está decidida. Eu só realizarei uma mudança nessa natureza se os testes demonstrarem benefício técnico claro.
