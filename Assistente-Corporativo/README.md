## 16.1. Evolução do Painel Estatístico — consolidação de status e série temporal

O Painel Estatístico foi reorganizado para facilitar a leitura dos indicadores operacionais e reduzir o espaço ocupado por visualizações pouco informativas.

A distribuição dos estados, anteriormente apresentada em um gráfico de barras, passou a ser exibida na tabela **Execuções e resultados**, posicionada na coluna esquerda. A tabela consolida:

- Total de execuções consultadas;
- Execuções concluídas (`success`);
- Execuções com erro (`error`);
- Execuções sem documentos (`no_documents`);
- Execuções em andamento (`running`).

Na coluna direita permanece a tabela **Desempenho por etapa**, com quantidade de registros, tempo médio, entradas e saídas de cada etapa do pipeline.

O gráfico de barras foi substituído por um gráfico de linha denominado **Quantidade de execuções por dia**. A série considera os últimos 30 dias e agrega as execuções pela data local de Brasília. Os dias sem registros são apresentados com valor zero, permitindo visualizar a continuidade temporal da operação.

### Apresentação dos horários

Os timestamps continuam sendo gravados e consultados no banco de dados em UTC. A conversão para UTC-3 é realizada exclusivamente na camada de apresentação do `app.py`, sem modificar os valores persistidos.

A conversão considera timestamps com fuso explícito e interpreta timestamps sem informação de fuso como UTC, conforme o padrão de gravação adotado pelo projeto. No histórico das execuções, o campo de início é apresentado como **Início (UTC-3)**, no formato `dd/mm/aaaa hh:mm:ss`.

### Limites da consulta

O painel mantém a consulta limitada às últimas 500 execuções dentro da janela de 30 dias. Consequentemente, os indicadores e a série diária representam os registros retornados por essa consulta, e não necessariamente a totalidade histórica caso o volume ultrapasse o limite.

A telemetria continua separada do conteúdo das conversas. Nenhuma pergunta, resposta, e-mail ou identificador de usuário é apresentado no painel agregado.

## 16.2. Estabilização da V1 no Streamlit Community Cloud

Durante a operação da V1 no Streamlit Community Cloud, foi observada uma ocorrência pontual em que os logs esperados de execução do RAG deixaram de aparecer. Após a reinicialização da aplicação pelo Streamlit Cloud, os registros voltaram a ser apresentados e o processamento foi retomado.

A análise do log posterior à reinicialização identificou duas execuções completas e bem-sucedidas. Na primeira, o processamento do RAG levou aproximadamente 54,65 segundos; na segunda, aproximadamente 5,41 segundos. Ambas registraram conclusão do grafo, persistência das métricas, gravação da resposta no Supabase e finalização do worker com status `success`. Na segunda execução, foram processados cinco documentos.

A diferença de duração pode estar relacionada à inicialização ou ao aquecimento dos componentes, mas essa hipótese não foi comprovada pelos registros. A causa raiz da ocorrência anterior também não foi identificada. O reboot é documentado como procedimento que restabeleceu o funcionamento observado, e não como correção definitiva de uma causa conhecida.

A implantação inicial da V1 é considerada concluída para transição à etapa de evolução, mantendo-se o acompanhamento operacional. A instrumentação diagnóstica adicional preparada para `src/background_jobs.py` poderá ser utilizada caso a ocorrência se repita; sua preparação não significa que tenha sido implantada no ambiente Cloud.

## 16.3. Próximas etapas de evolução

A evolução do Assistente Corporativo RAG será conduzida incrementalmente, preservando o comportamento funcional já validado e medindo os impactos de cada mudança. A sequência planejada é:

1. **Melhorias no Painel Estatístico:** implementar e validar ajustes pontuais de apresentação e análise dos indicadores.
2. **MultiQuery:** avaliar a geração de reformulações da pergunta antes da recuperação, comparando quantidade e relevância dos documentos, qualidade das respostas, latência e consumo de tokens.
3. **Avaliação do ChromaDB versus PostgreSQL com pgvector:** comparar desempenho, qualidade de busca, persistência, manutenção e integração com o Supabase antes de decidir por uma eventual migração.
4. **Estabilidade e desempenho:** continuar observando os modos `local_demo`, `local_supabase` e `cloud`, incluindo inicialização, carregamento dos modelos e latência.

A migração para pgvector não está decidida. A avaliação deverá utilizar como referência o comportamento do ChromaDB atual e considerar os resultados dos testes de MultiQuery. A mudança será realizada somente se houver benefício técnico demonstrável.

Também permanecem no radar, conforme prioridade e necessidade, a revisão da auditoria de autenticação, o tratamento de erros, a revisão das políticas de segurança e a atualização contínua da documentação técnica.

