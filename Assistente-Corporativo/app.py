# Captura stdout/stderr em arquivo local sem retirar a saída do terminal.
# Deve ser configurado antes das demais importações para registrar também
# os logs de inicialização e os prints emitidos por módulos importados depois.
from src.execution_logging import configure_execution_logging

configure_execution_logging()

# Streamlit: biblioteca utilizada para construir a interface web do Assistente Corporativo.
import streamlit as st

# Re: biblioteca para trabalhar com expressões regulares,
# utilizada para localizar, validar ou manipular padrões em textos.
import re

# Time: fornece funções relacionadas à medição de tempo e pausas,
# utilizada para calcular a duração das etapas de processamento.
import time

# CHUNKS_DIR: diretório dos arquivos TXT que servem como fontes documentais do RAG.
from src.config import CHUNKS_DIR

# ============================================================
# CONFIGURAÇÃO DO AMBIENTE DE EXECUÇÃO
# ============================================================
# Identifica se a aplicação está sendo executada:
# - local_demo: demonstração local sem Supabase.
# - local_supabase: ambiente local integrado ao Supabase.
# - cloud: Streamlit Community Cloud.
#
# Essa configuração precisa ser carregada antes de importar auth.py,
# pois o modo local_demo não deve depender do SDK do Supabase.

from src.runtime_config import (
    RUNTIME_MODE,
    IS_CLOUD,
    IS_LOCAL_SUPABASE,
    IS_LOCAL_DEMO,
    AUTH_ENABLED,
    SUPABASE_ENABLED,
)


# ============================================================
# IMPORTAÇÃO CONDICIONAL DA AUTENTICAÇÃO
# ============================================================
# O módulo auth.py só é carregado nos ambientes integrados ao Supabase.
# Dessa forma, local_demo funciona sem instalar ou importar o SDK Supabase.

if AUTH_ENABLED:
    from src.auth import (
        sign_in,
        sign_out,
        restore_session,
        enforce_session_timeout,
        AuthenticationError,
        SESSION_USER,
        SESSION_CLIENT,
        SESSION_REFRESH_TOKEN,
    )
else:
    # Valores locais para manter a interface compatível.
    sign_in = None
    sign_out = None
    restore_session = None
    enforce_session_timeout = None
    AuthenticationError = Exception
    SESSION_USER = "auth_user"

# ============================================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ============================================================

st.set_page_config(
    page_title="Assistente Corporativo",
    page_icon="🤖",
    layout="wide"
)

# ============================================================
# 1.0. AJUSTES GERAIS DE LAYOUT
# ============================================================
# A barra lateral nativa deixa de ser utilizada nesta versão.
# Isso devolve sua largura à área principal da conversa.
# As informações da conta e o botão de logout serão apresentados
# em uma faixa horizontal no topo da aplicação.
st.markdown(
    """
    <style>
        /* Oculta a barra lateral nativa do Streamlit. */
        [data-testid="stSidebar"] {
            display: none;
        }

        /* Aproveita melhor a largura disponível na janela. */
        [data-testid="stMainBlockContainer"] {
            max-width: 1600px;
            width: 100%;
            padding-left: 3rem;
            padding-right: 3rem;
        }

        /* Mantém o formulário de login compacto e centralizado. */
        .stForm {
            max-width: 480px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Em telas menores, reduz os espaçamentos laterais. */
        @media (max-width: 900px) {
            [data-testid="stMainBlockContainer"] {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 1.1. AUTENTICAÇÃO E PROTEÇÃO DE ACESSO
# ============================================================
# A autenticação é verificada antes de inicializar conversas ou exibir
# qualquer conteúdo da aplicação.
#
# O módulo auth.py valida a sessão Supabase, o perfil, o status da conta
# e o limite absoluto de 30 minutos contado desde o login.
#
# O cliente administrativo/service_role não é utilizado neste fluxo.

def limpar_estado_aplicacao():
    """
    Remove dados de interface associados ao usuário anterior.

    O estado de conversas é mantido somente durante a sessão atual do navegador.
    Ao sair, removemos essas informações para evitar que outro usuário que
    utilize a mesma sessão do Streamlit visualize conversas anteriores.
    """
    chaves_aplicacao = (
        "conversations",
        "active_conversation",
        "next_conversation_id",
        "pending_question",
        "history_loaded_for_user",
        "conversation_title_draft",
        # O acompanhamento pertence à sessão/usuário que iniciou o job.
        # O worker continua no backend, mas outra conta não deve herdá-lo.
        "active_rag_job_id",
        "active_rag_job_conversation_id",
    )

    for chave in chaves_aplicacao:
        st.session_state.pop(chave, None)

    # Remove também o estado visual dinâmico de jobs anteriores.
    for chave in list(st.session_state.keys()):
        if str(chave).startswith("rag_job_last_state_"):
            st.session_state.pop(chave, None)


def exibir_tela_login():
    """
    Apresenta um formulário compacto e centralizado quando não existe
    uma sessão válida.

    O formulário chama sign_in(), que autentica no Supabase Auth e valida
    o perfil correspondente na tabela public.profiles.
    """
    # As colunas laterais funcionam como margens flexíveis para manter
    # o formulário centralizado sem ocupar toda a largura da página.
    coluna_esquerda, coluna_login, coluna_direita = st.columns(
        [1, 1.25, 1],
        gap="small",
    )

    with coluna_login:
        st.markdown(
            "<h1 style='text-align:center;'>🔐 Assistente Corporativo</h1>",
            unsafe_allow_html=True,
        )
        st.caption("Entre com sua conta corporativa autorizada.")

        with st.form("form_login_assistente"):
            email_login = st.text_input(
                "E-mail",
                autocomplete="username",
            )
            senha_login = st.text_input(
                "Senha",
                type="password",
                autocomplete="current-password",
            )
            enviar_login = st.form_submit_button(
                "Entrar",
                width="stretch",
            )

        if enviar_login:
            if not email_login.strip() or not senha_login:
                st.warning("Informe o e-mail e a senha.")
            else:
                try:
                    with st.spinner("Validando suas credenciais..."):
                        sign_in(email_login.strip(), senha_login)

                    # Uma nova autenticação inicia um contexto limpo de interface.
                    limpar_estado_aplicacao()
                    st.rerun()

                except AuthenticationError as erro:
                    st.error(str(erro))

                except Exception:
                    # Não exibe dados internos, tokens ou credenciais na interface.
                    st.error(
                        "Não foi possível concluir a autenticação. "
                        "Tente novamente ou contate o administrador."
                    )


# ============================================================
# 1.1. AUTENTICAÇÃO E SELEÇÃO DO HISTÓRICO
# ============================================================

bootstrap_started = time.perf_counter()

if AUTH_ENABLED:

    # --------------------------------------------------------
    # AMBIENTES INTEGRADOS AO SUPABASE
    # --------------------------------------------------------
    # Cloud e local_supabase continuam utilizando autenticação
    # individual e histórico persistente no PostgreSQL.

    auth_restore_started = time.perf_counter()
    sessao_autenticada = restore_session()
    print(
        f"[INIT][APP] initial_restore_session | {(time.perf_counter() - auth_restore_started) * 1000:.2f} ms | "
        f"{'success' if sessao_autenticada else 'invalid_or_absent'}",
        flush=True,
    )

    if not sessao_autenticada:
        exibir_tela_login()
        st.stop()

    from src import history as history_api

    usuario_autenticado = st.session_state.get(SESSION_USER, {})
    perfil_autenticado = st.session_state.get("auth_profile", {})

else:

    # --------------------------------------------------------
    # AMBIENTE LOCAL DE DEMONSTRAÇÃO
    # --------------------------------------------------------
    # Não existe login, usuário remoto ou conexão Supabase.
    # O histórico é armazenado exclusivamente no SQLite local.

    from src import local_history as history_api

    usuario_autenticado = {
        "id": "local_demo",
        "email": "Demonstração local",
    }

    perfil_autenticado = {
        "role": "admin",
    }

    print("[AUTH] Autenticação desabilitada no modo local_demo.")


# Nos ambientes autenticados, restore_session() já validou e armazenou
# usuário e perfil no session_state. No local_demo, preservamos os objetos
# locais definidos acima: não existe sessão Supabase a recuperar.
if AUTH_ENABLED:
    usuario_autenticado = st.session_state.get(SESSION_USER, {})
    perfil_autenticado = st.session_state.get("auth_profile", {})


# ============================================================
# MONITORAMENTO DA SESSÃO
# ============================================================
# O monitoramento só existe nos ambientes autenticados.
# No local_demo não há sessão Supabase para renovar ou expirar.

if AUTH_ENABLED:

    @st.fragment(run_every="30s")
    def monitorar_expiracao_sessao():
        # O monitor verifica somente o timeout local. A validação remota
        # de usuário e perfil ocorre no fluxo principal, com intervalo
        # controlado por restore_session() no módulo auth.py.
        if not enforce_session_timeout():
            st.rerun(scope="app")

    monitorar_expiracao_sessao()


# ============================================================
# 1.2. FAIXA SUPERIOR DA CONTA
# ============================================================
# Os dados de identificação e o logout ficam no topo da página,
# sem reservar uma coluna lateral permanente para esses controles.
col_identificacao, col_saida = st.columns([8, 1.5], vertical_alignment="center")

with col_identificacao:
    if IS_LOCAL_DEMO:
        st.caption("Ambiente: demonstração local · Histórico armazenado neste computador")
    else:
        st.caption(
            f"Conectado: {usuario_autenticado.get('email', 'Usuário')} "
            f"  ·  Perfil: {perfil_autenticado.get('role', 'Não identificado')}"
        )

with col_saida:
    # O modo local_demo não possui autenticação. Não renderizamos um botão
    # de logout que tentaria chamar sign_out=None.
    if AUTH_ENABLED:
        if st.button("Sair da conta", width="stretch"):
            sign_out()
            limpar_estado_aplicacao()
            st.rerun()
    else:
        st.caption("Modo demonstração")

st.divider()



# ============================================================
# 1.3. NAVEGAÇÃO E PAINEL ESTATÍSTICO
# ============================================================
# Somente os perfis admin e support podem abrir o painel técnico.
# O perfil collaborator permanece restrito à interface de conversa.
#
# IMPORTANTE: o módulo src.metrics utiliza o cliente service_role.
# Por isso, a autorização é conferida explicitamente nesta camada antes
# de executar qualquer consulta administrativa ao Supabase.

papel_usuario = str(perfil_autenticado.get("role", "")).strip().lower()

# ------------------------------------------------------------
# PERMISSÕES DE VISUALIZAÇÃO DAS MÉTRICAS
# ------------------------------------------------------------

# O Painel Estatístico agregado consulta as tabelas de telemetria
# do Supabase. Portanto, seu acesso continua restrito aos perfis
# admin e support nos ambientes autenticados.
pode_acessar_painel = (
    AUTH_ENABLED
    and papel_usuario in {"admin", "support"}
)

# As métricas individuais de cada resposta são armazenadas junto
# às mensagens, independentemente do backend utilizado.
#
# No local_demo, o usuário é o próprio avaliador da aplicação,
# sem autenticação ou compartilhamento de dados entre contas.
# Por isso, permitimos visualizar os detalhes técnicos das respostas.
#
# Nos ambientes Supabase, mantemos a restrição de acesso:
# somente admin e support podem visualizar essas métricas.
pode_visualizar_metricas_resposta = (
    IS_LOCAL_DEMO
    or (
        AUTH_ENABLED
        and papel_usuario in {"admin", "support"}
    )
)

if pode_acessar_painel:
    area_selecionada = st.radio(
        "Área da aplicação",
        options=["Assistente", "Painel Estatístico"],
        horizontal=True,
        label_visibility="collapsed",
        key="navegacao_area_aplicacao",
    )
else:
    area_selecionada = "Assistente"



def exibir_painel_metricas():
    """Apresenta indicadores operacionais sem expor dados de usuários."""
    from datetime import datetime, timedelta, timezone
    from statistics import mean
    import pandas as pd

    # O painel administrativo não deve consultar métricas remotas no modo demo.
    if not SUPABASE_ENABLED:
        st.info(
            "O Painel Estatístico está disponível somente nos ambientes "
            "integrados ao Supabase. No modo demonstração, as métricas "
            "individuais permanecem salvas junto às respostas no SQLite."
        )
        return

    st.title("📊 Painel Estatístico do Assistente Corporativo")
    st.caption(
        "Indicadores técnicos de execução, desempenho e falhas. "
        "Este painel não exibe perguntas, respostas, e-mails ou identificadores de usuários."
    )

    # Os filtros continuam sendo calculados em UTC, pois o banco armazena
    # timestamps nesse padrão. A conversão para UTC-3 ocorre somente na exibição.
    agora_utc = datetime.now(timezone.utc)
    inicio_periodo = agora_utc - timedelta(days=30)

    try:
        from src.metrics import get_dashboard_data

        with st.spinner("Carregando métricas..."):
            dados_painel = get_dashboard_data(
                start_at=inicio_periodo.isoformat(),
                end_at=agora_utc.isoformat(),
                limit=500,
            )
    except Exception as erro:
        print(
            "[METRICS][PAINEL] Falha ao carregar dados "
            f"({type(erro).__name__})."
        )
        st.error(
            "Não foi possível carregar as métricas. "
            "Verifique a configuração do Supabase e a versão instalada de src.metrics."
        )
        return

    execucoes = dados_painel.get("executions", [])
    etapas = dados_painel.get("stage_metrics", [])

    # Fuso horário de Brasília (UTC-3).
    # Esta função é usada apenas para apresentação; não modifica os dados do banco.
    fuso_brasilia = timezone(timedelta(hours=-3))

    def converter_timestamp_local(valor):
        """
        Converte um timestamp UTC para UTC-3.

        Timestamps sem informação explícita de fuso são considerados UTC,
        seguindo o padrão utilizado na gravação dos registros do projeto.
        """
        if not valor:
            return None

        try:
            if isinstance(valor, datetime):
                data_hora = valor
            else:
                data_hora = datetime.fromisoformat(
                    str(valor).replace("Z", "+00:00")
                )

            if data_hora.tzinfo is None:
                data_hora = data_hora.replace(tzinfo=timezone.utc)

            return data_hora.astimezone(fuso_brasilia)

        except (TypeError, ValueError):
            return None

    # Normaliza os status para evitar diferenças de maiúsculas/minúsculas.
    status_execucoes = [
        str(item.get("status") or "").strip().lower()
        for item in execucoes
    ]

    total_execucoes = len(execucoes)
    quantidade_sucesso = status_execucoes.count("success")
    quantidade_erro = status_execucoes.count("error")
    quantidade_sem_documentos = status_execucoes.count("no_documents")
    quantidade_em_andamento = status_execucoes.count("running")

    taxa_sucesso = (
        quantidade_sucesso / total_execucoes * 100
        if total_execucoes else 0
    )

    tempos_totais = [
        float(item["total_time_ms"])
        for item in execucoes
        if item.get("total_time_ms") is not None
    ]
    tempo_medio_total = mean(tempos_totais) if tempos_totais else None

    # Indicadores gerais.
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Execuções", total_execucoes)
    col2.metric("Concluídas", quantidade_sucesso)
    col3.metric("Com erro", quantidade_erro)
    col4.metric("Taxa de sucesso", f"{taxa_sucesso:.1f}%")
    col5.metric(
        "Tempo médio",
        f"{tempo_medio_total / 1000:.2f} s"
        if tempo_medio_total is not None else "—",
    )

    st.divider()

    # --------------------------------------------------------
    # GRÁFICO DE EXECUÇÕES DIÁRIAS — PLOTLY
    # --------------------------------------------------------
    import plotly.express as px
    import plotly.graph_objects as go

    # --------------------------------------------------------
    # EXECUÇÕES DIÁRIAS — SÉRIE TEMPORAL
    # --------------------------------------------------------
    st.subheader("Quantidade de execuções por dia")

    # Data atual no horário de Brasília.
    hoje_local = datetime.now(fuso_brasilia).date()

    # Primeiro dia do período de 30 dias.
    primeiro_dia = hoje_local - timedelta(days=29)

    # Dicionário para acumular as execuções por dia.
    execucoes_por_dia = {}

    for item in execucoes:
        data_local = converter_timestamp_local(item.get("started_at"))

        if data_local is None:
            continue

        dia = data_local.date()

        if primeiro_dia <= dia <= hoje_local:
            execucoes_por_dia[dia] = execucoes_por_dia.get(dia, 0) + 1

    # Garante os 30 dias, inclusive aqueles sem execuções.
    dados_diarios = [
        {
            "Data": primeiro_dia + timedelta(days=indice),
            "Execuções": execucoes_por_dia.get(
                primeiro_dia + timedelta(days=indice), 0
            ),
        }
        for indice in range(30)
    ]

    # DataFrame utilizado pelo Plotly.
    dataframe_diario = pd.DataFrame(dados_diarios)

    # Nomes dos meses em português.
    meses_pt = [
        "Janeiro", "Fevereiro", "Março", "Abril",
        "Maio", "Junho", "Julho", "Agosto",
        "Setembro", "Outubro", "Novembro", "Dezembro",
    ]

    # Data completa em português para o tooltip.
    dataframe_diario["Data_pt"] = dataframe_diario["Data"].apply(
        lambda data: (
            f"{data.day:02d} de "
            f"{meses_pt[data.month - 1]} de {data.year}"
        )
    )

    # Cria o gráfico de linhas interativo.
    grafico_diario = px.line(
        dataframe_diario,
        x="Data",
        y="Execuções",
        markers=True,
        custom_data=["Data_pt"],
    )

    # Personaliza as informações exibidas ao passar o mouse.
    grafico_diario.update_traces(
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Execuções: %{y}"
            "<extra></extra>"
        ),
        connectgaps=True,
        line=dict(width=2),
        marker=dict(size=6),
    )

    # Rótulos dos meses explicitamente em português.
    primeiro_mes = dataframe_diario["Data"].min().replace(day=1)
    ultimo_dia = dataframe_diario["Data"].max()

    meses_ticks = pd.date_range(
        start=primeiro_mes,
        end=ultimo_dia,
        freq="MS",
    )

    # Configuração do eixo X: exibe os dias no inetrvalo de 2 dias para não encavalar e exibe os meses.
    grafico_diario.update_xaxes(
        type="date",
        tickmode="linear",
        dtick=2 * 24 * 60 * 60 * 1000,  # Intervalo de 2 dias.
        tickformat="%d/%m",
        tickangle=0,
        title=None,
    )

    # Configuração geral.
    grafico_diario.update_layout(
        title=None,
        xaxis_title=None,
        yaxis_title="Quantidade de execuções",
        hovermode="closest",
        height=350,
        margin=dict(l=10, r=10, t=20, b=10),
        showlegend=False,
    )

    # Renderiza no Streamlit.
    st.plotly_chart(
        grafico_diario,
        width="stretch",
        config={
            "displayModeBar": True,
            "scrollZoom": True,
        },
    )

    # --------------------------------------------------------
    # TABELAS OPERACIONAIS
    # --------------------------------------------------------
    col_esquerda, col_direita = st.columns(2)

    with col_esquerda:
        st.subheader("Execuções e resultados")

        # Consolida os principais estados em uma única tabela.
        resumo_status = [
            {"Resultado": "Total de execuções", "Quantidade": total_execucoes},
            {"Resultado": "Concluídas", "Quantidade": quantidade_sucesso},
            {"Resultado": "Com erro", "Quantidade": quantidade_erro},
            {"Resultado": "Sem documentos", "Quantidade": quantidade_sem_documentos},
            {"Resultado": "Em andamento", "Quantidade": quantidade_em_andamento},
        ]

        st.dataframe(
            resumo_status,
            width="stretch",
            hide_index=True,
        )

    with col_direita:
        st.subheader("Desempenho por etapa")

        etapas_por_nome = {}

        for etapa in etapas:
            nome = str(etapa.get("stage_name") or "não identificada")
            etapas_por_nome.setdefault(nome, []).append(etapa)

        resumo_etapas = []

        for nome, registros in etapas_por_nome.items():
            duracoes = [
                float(registro["duration_ms"])
                for registro in registros
                if registro.get("duration_ms") is not None
            ]

            resumo_etapas.append({
                "Etapa": nome,
                "Execuções": len(registros),
                "Tempo médio (ms)": (
                    round(mean(duracoes), 2) if duracoes else None
                ),
                "Entradas": sum(
                    int(registro.get("input_items") or 0)
                    for registro in registros
                ),
                "Saídas": sum(
                    int(registro.get("output_items") or 0)
                    for registro in registros
                ),
                "Tokens entrada": sum(
                    int(registro.get("input_tokens") or 0)
                    for registro in registros
                ),
                "Tokens saída": sum(
                    int(registro.get("output_tokens") or 0)
                    for registro in registros
                ),
            })

        if resumo_etapas:
            st.dataframe(
                resumo_etapas,
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("Ainda não existem métricas de etapas registradas.")

    # --------------------------------------------------------
    # CONSUMO DO GEMINI
    # --------------------------------------------------------
    # MultiQuery e Generator realizam chamadas ao Gemini. O consumo consolidado
    # considera ambas as etapas, mantendo a discriminação por finalidade.
    etapas_gemini = [
        item for item in etapas
        if str(item.get("stage_name", "")).lower() in {"multi_query", "gemini"}
    ]

    if etapas_gemini:
        total_tokens_entrada = sum(
            int(item.get("input_tokens") or 0)
            for item in etapas_gemini
        )
        total_tokens_saida = sum(
            int(item.get("output_tokens") or 0)
            for item in etapas_gemini
        )
        total_tokens = total_tokens_entrada + total_tokens_saida
        # Etapas ignoradas (skipped) não representam chamadas ao modelo.
        chamadas_registradas = sum(
            1 for item in etapas_gemini
            if str(item.get("status") or "").lower() != "skipped"
        )
        modelos = sorted({
            str(item.get("model_name"))
            for item in etapas_gemini
            if item.get("model_name")
        })

        st.divider()
        st.subheader("Consumo do Gemini")
        st.caption("Consumo consolidado de MultiQuery + Generator.")

        token1, token2, token3, token4 = st.columns(4)

        token1.metric(
            "Tokens de entrada",
            f"{total_tokens_entrada:,}".replace(",", "."),
        )
        token2.metric(
            "Tokens de saída",
            f"{total_tokens_saida:,}".replace(",", "."),
        )
        token3.metric(
            "Total de tokens",
            f"{total_tokens:,}".replace(",", "."),
        )
        token4.metric("Chamadas registradas", chamadas_registradas)

        consumo_por_etapa = []
        for nome_etapa, rotulo in (
            ("multi_query", "MultiQuery"),
            ("gemini", "Generator"),
        ):
            registros_etapa = [
                item for item in etapas_gemini
                if str(item.get("stage_name", "")).lower() == nome_etapa
            ]
            if not registros_etapa:
                continue

            entrada_etapa = sum(
                int(item.get("input_tokens") or 0)
                for item in registros_etapa
            )
            saida_etapa = sum(
                int(item.get("output_tokens") or 0)
                for item in registros_etapa
            )
            chamadas_etapa = sum(
                1 for item in registros_etapa
                if str(item.get("status") or "").lower() != "skipped"
            )
            consumo_por_etapa.append({
                "Etapa": rotulo,
                "Chamadas registradas": chamadas_etapa,
                "Tokens de entrada": entrada_etapa,
                "Tokens de saída": saida_etapa,
                "Total de tokens": entrada_etapa + saida_etapa,
            })

        st.dataframe(
            consumo_por_etapa,
            width="stretch",
            hide_index=True,
        )

        if modelos:
            st.caption("Modelos registrados: " + ", ".join(modelos))

    # --------------------------------------------------------
    # HISTÓRICO DAS EXECUÇÕES
    # --------------------------------------------------------
    st.divider()
    st.subheader("Histórico das execuções")

    historico = []

    for item in execucoes:
        inicio_local = converter_timestamp_local(item.get("started_at"))

        historico.append({
            "Início (UTC-3)": (
                inicio_local.strftime("%d/%m/%Y %H:%M:%S")
                if inicio_local else "—"
            ),
            "Duração (ms)": item.get("total_time_ms"),
            "Status": item.get("status"),
            "Etapa com erro": item.get("error_stage"),
        })

    st.dataframe(
        historico,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Período: últimos 30 dias · Limite de consulta: 500 execuções. "
        "Horários apresentados em UTC-3; armazenamento mantido em UTC. "
        "Sem identificação de usuários ou conteúdo das perguntas."
    )

# ============================================================
# 1.4. RENDERIZAÇÃO DO PAINEL ESTATÍSTICO
# ============================================================
# Quando o usuário seleciona o painel, renderizamos somente
# os indicadores administrativos e interrompemos a execução
# do restante da interface de conversação nesta rodada.
if area_selecionada == "Painel Estatístico":
    exibir_painel_metricas()
    st.stop()

# ============================================================
# 2. INICIALIZAÇÃO E RECUPERAÇÃO DO HISTÓRICO PERSISTENTE
# ============================================================
# O histórico deixa de depender exclusivamente do session_state. Na primeira
# execução após o login, carregamos as conversas autorizadas pelo backend e
# suas mensagens. O UUID do banco passa a ser a identidade da conversa.
usuario_id_atual = str(usuario_autenticado.get("id") or "")

if st.session_state.get("history_loaded_for_user") != usuario_id_atual:
    history_bootstrap_started = time.perf_counter()
    try:
        with st.spinner("Carregando seu histórico..."):
            # A sessão já foi validada por restore_session() no início do app.
            # Reutilizamos esse contexto somente durante este bootstrap, evitando
            # uma nova validação remota para cada conversa carregada.
            contexto_historico = (
                history_api.get_bootstrap_context()
                if AUTH_ENABLED
                else None
            )

            list_started = time.perf_counter()
            registros_conversas = (
                history_api.list_conversations(_context=contexto_historico)
                if AUTH_ENABLED
                else history_api.list_conversations()
            )
            print(
                f"[INIT][APP] list_conversations_call | {(time.perf_counter() - list_started) * 1000:.2f} ms | "
                f"conversations={len(registros_conversas)}",
                flush=True,
            )
            conversas_carregadas = {}
            for registro in registros_conversas:
                conversa_id = str(registro["id"])
                messages_started = time.perf_counter()
                mensagens_conversa = (
                    history_api.load_messages(
                        conversa_id,
                        _context=contexto_historico,
                    )
                    if AUTH_ENABLED
                    else history_api.load_messages(conversa_id)
                )
                print(
                    f"[INIT][APP] conversation_messages | {(time.perf_counter() - messages_started) * 1000:.2f} ms | "
                    f"messages={len(mensagens_conversa)}",
                    flush=True,
                )
                conversas_carregadas[conversa_id] = {
                    "title": registro.get("title") or "Nova conversa",
                    "messages": mensagens_conversa,
                    "user_id": registro.get("user_id"),
                    "created_at": registro.get("created_at"),
                    "updated_at": registro.get("updated_at"),
                }

        st.session_state.conversations = conversas_carregadas
        st.session_state.active_conversation = (
            next(iter(conversas_carregadas)) if conversas_carregadas else None
        )
        st.session_state.history_loaded_for_user = usuario_id_atual
        print(
            f"[INIT][APP] history_bootstrap_total | {(time.perf_counter() - history_bootstrap_started) * 1000:.2f} ms | "
            f"conversations={len(conversas_carregadas)}",
            flush=True,
        )
    except Exception as erro_historico:
        print(f"[HISTORY][ERRO] Falha ao carregar histórico ({type(erro_historico).__name__}).")
        st.error(
            "Não foi possível carregar o histórico. Verifique a configuração "
            "do ambiente e as permissões de acesso ao armazenamento."
        )
        st.stop()

# Cria uma conversa inicial quando a conta ainda não possui histórico.
if not st.session_state.conversations:
    try:
        primeira_conversa = history_api.create_conversation()
        primeira_id = str(primeira_conversa["id"])
        st.session_state.conversations[primeira_id] = {
            "title": primeira_conversa.get("title") or "Nova conversa",
            "messages": [],
            "user_id": primeira_conversa.get("user_id"),
            "created_at": primeira_conversa.get("created_at"),
            "updated_at": primeira_conversa.get("updated_at"),
        }
        st.session_state.active_conversation = primeira_id
    except Exception as erro_historico:
        print(f"[HISTORY][ERRO] Falha ao criar conversa inicial ({type(erro_historico).__name__}).")
        st.error(
            "Não foi possível iniciar uma conversa. Verifique a configuração "
            "do ambiente e o acesso ao armazenamento do histórico."
        )
        st.stop()

print(
    f"[INIT][APP] authenticated_bootstrap_total | {(time.perf_counter() - bootstrap_started) * 1000:.2f} ms | success",
    flush=True,
)

if "active_conversation" not in st.session_state or st.session_state.active_conversation not in st.session_state.conversations:
    st.session_state.active_conversation = next(iter(st.session_state.conversations))

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ============================================================
# 3. IDENTIFICAÇÃO DA CONVERSA ATUAL
# ============================================================

conversa_atual = st.session_state.conversations[st.session_state.active_conversation]
messages = conversa_atual["messages"]


# ============================================================
# 4. CABEÇALHO
# ============================================================

st.title("🤖 Assistente Corporativo")

st.write(
    "Olá! Sou seu assistente corporativo. "
    "Faça uma pergunta sobre viagens corporativas pela empresa."
)


# ============================================================
# FUNÇÃO: INDICADOR DE PROCESSAMENTO PERSONALIZADO
# ============================================================

def mostrar_processamento(rolar_apos_selecao=False):

    # HTML/CSS renderizado em um iframe próprio.
    # O avião permanece parado no lado esquerdo e gira sobre o próprio eixo.
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            html, body {
                margin: 0;
                padding: 0;
                width: 100%;
                background: transparent;
                overflow: hidden;
                font-family: sans-serif;
            }

            .loading-container {
                display: flex;
                align-items: center;
                justify-content: flex-start;
                gap: 10px;
                width: 100%;
                height: 42px;
                box-sizing: border-box;
                padding: 2px 0;
            }

            .loading-plane {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                flex: 0 0 28px;
                width: 28px;
                height: 28px;
                font-size: 24px;
                line-height: 1;
                transform-origin: center center;
                animation: spin-plane 1.7s linear infinite;
                will-change: transform;
            }

            @keyframes spin-plane {
                from {
                    transform: rotate(0deg);
                }
                to {
                    transform: rotate(360deg);
                }
            }

            .loading-text {
                color: #C7CBD2;
                font-size: 14px;
                line-height: 20px;
            }

            @media (prefers-reduced-motion: reduce) {
                .loading-plane {
                    animation: none;
                }
            }
        </style>
    </head>
    <body>
        <div class="loading-container">
            <div class="loading-plane">✈️</div>
            <div class="loading-text">
                Analisando documentos e preparando resposta...
            </div>
        </div>

        <script>
            // A rolagem só é executada quando o usuário seleciona
            // explicitamente uma pergunta recente na lateral.
            const deveRolar = __SCROLL_ON_RECENT_SELECTION__;

            if (deveRolar) {
                const rolarAteUltimaMensagem = () => {
                    try {
                        const documentoPai = window.parent.document;
                        const mensagens = documentoPai.querySelectorAll(
                            '[data-testid="stChatMessage"]'
                        );
                        const ultimaMensagem = mensagens.length
                            ? mensagens[mensagens.length - 1]
                            : null;

                        if (!ultimaMensagem) return;

                        // Mantém o mesmo destino da V2: a última mensagem.
                        // Repetimos a solicitação após a atualização do Streamlit,
                        // sem rolar todos os contêineres nem a página inteira.
                        ultimaMensagem.scrollIntoView({
                            behavior: 'smooth',
                            block: 'end'
                        });
                    } catch (erro) {
                        console.warn(
                            'Não foi possível rolar até a última mensagem:', erro
                        );
                    }
                };

                window.addEventListener('load', () => {
                    rolarAteUltimaMensagem();
                    window.setTimeout(rolarAteUltimaMensagem, 150);
                    window.setTimeout(rolarAteUltimaMensagem, 500);
                });
            }
        </script>
    </body>
    </html>
    """

    # A rolagem fica restrita à seleção de uma pergunta recente.
    # Em perguntas digitadas normalmente, o indicador não altera a posição da página.
    html = html.replace(
        "__SCROLL_ON_RECENT_SELECTION__",
        "true" if rolar_apos_selecao else "false",
    )

    st.iframe(
        html,
        height=44,
    )


# ============================================================
# 5. ORGANIZAÇÃO DAS COLUNAS
# ============================================================

col_conversa, col_recentes = st.columns(
    [7.5, 2.5],
    gap="large"
)


# ============================================================
# 6. ÁREA PRINCIPAL DA CONVERSA
# ============================================================

with col_conversa:

    # Divide o cabeçalho da conversa em duas áreas.
    col_titulo, col_botao = st.columns([7, 3])

    with col_titulo:
        st.subheader("💬 Conversa")

    with col_botao:
        # Cada conversa recebe seu UUID diretamente do PostgreSQL.
        if st.button("＋ Nova conversa", width="stretch"):
            try:
                registro_novo = history_api.create_conversation()
                novo_id = str(registro_novo["id"])
                st.session_state.conversations[novo_id] = {
                    "title": registro_novo.get("title") or "Nova conversa",
                    "messages": [],
                    "user_id": registro_novo.get("user_id"),
                    "created_at": registro_novo.get("created_at"),
                    "updated_at": registro_novo.get("updated_at"),
                }
                st.session_state.active_conversation = novo_id
                st.session_state.pending_question = None
                st.rerun()
            except Exception as erro_historico:
                print(f"[HISTORY][ERRO] Falha ao criar conversa ({type(erro_historico).__name__}).")
                st.error("Não foi possível criar uma nova conversa.")

    # Permite alterar o título sem modificar mensagens já gravadas.
    with st.expander("✏️ Renomear conversa"):
        titulo_atual = conversa_atual.get("title", "Nova conversa")
        titulo_editado = st.text_input(
            "Título da conversa",
            value=titulo_atual,
            max_chars=200,
            key=f"titulo_conversa_{st.session_state.active_conversation}",
        )
        if st.button("Salvar título", key=f"salvar_titulo_{st.session_state.active_conversation}"):
            try:
                history_api.rename_conversation(st.session_state.active_conversation, titulo_editado)
                conversa_atual["title"] = titulo_editado.strip()
                st.success("Título atualizado.")
                st.rerun()
            except Exception as erro_historico:
                print(f"[HISTORY][ERRO] Falha ao renomear conversa ({type(erro_historico).__name__}).")
                st.error("Não foi possível renomear esta conversa.")


    # Exibe as mensagens da conversa atual.
    # O índice permite criar identificadores únicos para os botões de download.
    for indice_mensagem, message in enumerate(messages):

        with st.chat_message(message["role"]):
            # Perguntas do colaborador são exibidas como texto literal.
            # Isso evita que caracteres como *, _, ` ou # sejam interpretados
            # como formatação Markdown ao consultar o histórico.
            if message["role"] == "user":
                st.text(message["content"])
            else:
                # Mantém a formatação Markdown das respostas do assistente.
                st.markdown(message["content"])

            # As métricas técnicas são exibidas somente para admin e support.
            # Cada mensagem recebe sua própria lista de métricas no momento da
            # execução; não consultamos "a última execução" no banco, evitando
            # associar dados de uma pergunta a outra.
            metricas_resposta = message.get("metrics", [])
            if (
                message["role"] == "assistant"
                and pode_visualizar_metricas_resposta
                and metricas_resposta
            ):
                with st.expander("📊 Métricas desta execução"):
                    metricas_por_etapa = {
                        item.get("stage_name"): item
                        for item in metricas_resposta
                        if item.get("stage_name")
                    }

                    # MultiQuery: expansão da pergunta antes das buscas vetoriais.
                    # A duração representa somente a chamada de expansão; o tempo
                    # das buscas no ChromaDB permanece contabilizado no Retriever.
                    metrica_multi_query = metricas_por_etapa.get("multi_query")
                    if metrica_multi_query:
                        st.markdown("**1. MultiQuery — expansão da pergunta**")

                        multi_query_col1, multi_query_col2, multi_query_col3 = st.columns(3)
                        multi_query_col1.metric(
                            "Tempo de expansão",
                            f"{float(metrica_multi_query.get('duration_ms') or 0):.2f} ms",
                        )
                        multi_query_col2.metric(
                            "Perguntas de entrada",
                            metrica_multi_query.get("input_items", 1),
                        )
                        multi_query_col3.metric(
                            "Reformulações geradas",
                            metrica_multi_query.get(
                                "generated_query_count",
                                metrica_multi_query.get("output_items", 0),
                            ),
                        )

                        tokens_entrada_multi_query = int(
                            metrica_multi_query.get("input_tokens") or 0
                        )
                        tokens_saida_multi_query = int(
                            metrica_multi_query.get("output_tokens") or 0
                        )
                        total_tokens_multi_query = (
                            tokens_entrada_multi_query + tokens_saida_multi_query
                        )
                        mq_token1, mq_token2, mq_token3 = st.columns(3)
                        mq_token1.metric(
                            "Tokens de entrada",
                            f"{tokens_entrada_multi_query:,}".replace(",", "."),
                        )
                        mq_token2.metric(
                            "Tokens de saída",
                            f"{tokens_saida_multi_query:,}".replace(",", "."),
                        )
                        mq_token3.metric(
                            "Total de tokens",
                            f"{total_tokens_multi_query:,}".replace(",", "."),
                        )
                        if metrica_multi_query.get("model_name"):
                            st.caption(f"Modelo: {metrica_multi_query['model_name']}")

                        quantidade_buscas = 1 + int(
                            metrica_multi_query.get(
                                "generated_query_count",
                                metrica_multi_query.get("output_items", 0),
                            ) or 0
                        )
                        st.caption(
                            f"Buscas planejadas: {quantidade_buscas} "
                            "(pergunta original + reformulações)"
                        )

                        if metrica_multi_query.get("fallback_to_original_query"):
                            st.info(
                                "A expansão não gerou reformulações. "
                                "A recuperação prosseguiu utilizando a pergunta original."
                            )
                        elif str(metrica_multi_query.get("status", "")).lower() == "skipped":
                            st.caption("Etapa sem reformulações adicionais nesta execução.")

                    # Retriever: documentos recuperados e suas distâncias.
                    metrica_retriever = metricas_por_etapa.get("retriever")
                    if metrica_retriever:
                        st.markdown("**2. Retriever — documentos recuperados**")
                        st.caption(
                            f"Tempo: {float(metrica_retriever.get('duration_ms') or 0):.2f} ms · "
                            f"Documentos: {metrica_retriever.get('output_items', 0)}"
                        )
                        recuperados = metrica_retriever.get("retrieved_details", [])
                        if recuperados:
                            dados_retriever = [
                                {
                                    "Posição": item.get("position"),
                                    "Documento": item.get("source"),
                                    "Consulta que recuperou": item.get("matched_query"),
                                    "Distância": item.get("distance"),
                                }
                                for item in recuperados
                            ]

                            st.dataframe(
                                dados_retriever,
                                column_config={
                                    "Posição": st.column_config.NumberColumn(
                                        "Posição",
                                        width="content",
                                    ),
                                    "Documento": st.column_config.TextColumn(
                                        "Documento",
                                        width="medium",
                                    ),
                                    "Consulta que recuperou": st.column_config.TextColumn(
                                        "Consulta que recuperou",
                                        width="small",
                                    ),
                                    "Distância": st.column_config.NumberColumn(
                                        "Distância",
                                        width="small",
                                        format="%.4f",
                                    ),
                                },
                                width="stretch",
                                hide_index=True,
                            )
                        else:
                            st.info("Detalhes dos documentos recuperados não disponíveis.")

                    # Reranker: documentos selecionados e scores individuais.
                    metrica_reranker = metricas_por_etapa.get("reranker")
                    if metrica_reranker:
                        st.markdown("**3. Reranker — documentos selecionados**")
                        st.caption(
                            f"Tempo: {float(metrica_reranker.get('duration_ms') or 0):.2f} ms · "
                            f"Documentos: {metrica_reranker.get('output_items', 0)}"
                        )
                        reclassificados = metrica_reranker.get("reranked_details", [])
                        if reclassificados:
                            dados_reranker = [
                                {
                                    "Posição": item.get("position"),
                                    "Documento": item.get("source"),
                                    "Consulta que recuperou": item.get("matched_query"),
                                    "Distância Retriever": item.get("distance"),
                                    "Score Reranker": item.get("score"),
                                }
                                for item in reclassificados
                            ]

                            st.dataframe(
                                dados_reranker,
                                column_config={
                                    "Posição": st.column_config.NumberColumn(
                                        "Posição",
                                        width="content",
                                    ),
                                    "Documento": st.column_config.TextColumn(
                                        "Documento",
                                        width="medium",
                                    ),
                                    "Consulta que recuperou": st.column_config.TextColumn(
                                        "Consulta que recuperou",
                                        width="small",
                                    ),
                                    "Distância Retriever": st.column_config.NumberColumn(
                                        "Distância Retriever",
                                        width="small",
                                        format="%.4f",
                                    ),
                                    "Score Reranker": st.column_config.NumberColumn(
                                        "Score Reranker",
                                        width="small",
                                        format="%.4f",
                                    ),
                                },
                                width="stretch",
                                hide_index=True,
                            )
                        else:
                            st.info("Detalhes dos scores do Reranker não disponíveis.")

                    # Gemini: consumo de tokens, modelo e duração da chamada.
                    metrica_gemini = metricas_por_etapa.get("gemini")
                    if metrica_gemini:
                        st.markdown("**4. Gemini — geração da resposta**")
                        tokens_entrada_gemini = int(metrica_gemini.get("input_tokens") or 0)
                        tokens_saida_gemini = int(metrica_gemini.get("output_tokens") or 0)
                        gemini_col1, gemini_col2, gemini_col3, gemini_col4 = st.columns(4)
                        gemini_col1.metric(
                            "Tokens de entrada",
                            f"{tokens_entrada_gemini:,}".replace(",", "."),
                        )
                        gemini_col2.metric(
                            "Tokens de saída",
                            f"{tokens_saida_gemini:,}".replace(",", "."),
                        )
                        gemini_col3.metric(
                            "Total de tokens",
                            f"{tokens_entrada_gemini + tokens_saida_gemini:,}".replace(",", "."),
                        )
                        gemini_col4.metric(
                            "Tempo da chamada",
                            f"{float(metrica_gemini.get('duration_ms') or 0):.2f} ms",
                        )
                        if metrica_gemini.get("model_name"):
                            st.caption(f"Modelo: {metrica_gemini['model_name']}")

                    # Tempo total da execução, medido pelo app.py.
                    if message.get("total_time_ms") is not None:
                        st.markdown(
                            f"**Tempo total da execução:** "
                            f"{float(message['total_time_ms']):.2f} ms"
                        )

                    # Exibe falhas de etapa sem mostrar conteúdo sensível.
                    etapas_com_erro = [
                        item for item in metricas_resposta
                        if str(item.get("status", "")).lower() == "error"
                    ]
                    if etapas_com_erro:
                        st.warning("Uma ou mais etapas apresentaram falha.")
                        for item in etapas_com_erro:
                            st.caption(
                                f"Etapa: {item.get('stage_name', 'não identificada')} · "
                                f"Código: {item.get('error_code') or 'não informado'}"
                            )

            # Exibe as fontes armazenadas junto à resposta do assistente.
            # Mensagens antigas, anteriores a esta funcionalidade, não possuem
            # a chave "sources" e continuam sendo exibidas normalmente.
            documentos_utilizados = message.get("sources", [])

            if message["role"] == "assistant" and documentos_utilizados:

                # Mantém os detalhes das fontes recolhidos para não ocupar
                # espaço desnecessário na conversa.
                with st.expander("📖 Documentos utilizados na resposta"):

                    for indice, documento in enumerate(documentos_utilizados, start=1):

                        # Recupera o nome do arquivo dentro dos metadados preservados
                        # pelo nó Rerank. O ChromaDB armazena a fonte nesse nível.
                        metadados = documento.get("metadata", {})
                        nome_arquivo = metadados.get("source", "Arquivo sem identificação")

                        # Apresenta somente o nome do arquivo, sem métricas técnicas.
                        # A interface do colaborador mostra apenas a fonte documental.
                        st.markdown(
                            f"**{nome_arquivo}**"
                        )

                        # Mostra o conteúdo do documento identificado pelo Gemini como utilizado.
                        st.text(documento["document"])

                        # Localiza o arquivo-fonte na pasta chunks para disponibilizar
                        # o próprio TXT utilizado na indexação, em vez de criar um arquivo
                        # a partir do trecho armazenado no estado do RAG.
                        caminho_documento = CHUNKS_DIR / nome_arquivo

                        try:
                            # Garante que a fonte apontada esteja diretamente dentro de
                            # CHUNKS_DIR. Essa validação impede caminhos externos à pasta.
                            caminho_resolvido = caminho_documento.resolve()
                            diretorio_chunks = CHUNKS_DIR.resolve()

                            if (
                                caminho_resolvido.is_file()
                                and caminho_resolvido.parent == diretorio_chunks
                            ):
                                # Lê os bytes do arquivo original da pasta chunks para
                                # preservar integralmente seu conteúdo no download.
                                conteudo_download = caminho_resolvido.read_bytes()

                                st.download_button(
                                    label="⬇️ Baixar documento",
                                    data=conteudo_download,
                                    file_name=nome_arquivo,
                                    mime="text/plain",
                                    key=(
                                        f"download_{st.session_state.active_conversation}_"
                                        f"{indice_mensagem}_{indice}"
                                    )
                                )
                            else:
                                # Informa quando a fonte está no banco vetorial, mas o
                                # respectivo arquivo não está disponível na pasta chunks.
                                st.caption("Download indisponível para este documento.")

                        except OSError as erro:
                            # Uma falha de leitura não deve interromper a conversa.
                            print(f"[AVISO] Não foi possível disponibilizar {nome_arquivo}: {erro}")
                            st.caption("Não foi possível disponibilizar o download deste documento.")

                        if indice < len(documentos_utilizados):
                            st.divider()


    # ============================================================
    # 11. ACOMPANHAMENTO DO PROCESSAMENTO EM SEGUNDO PLANO
    # ============================================================
    # O fragmento atualiza somente o estado do trabalho. O LangGraph e a gravação
    # da resposta continuam no worker mesmo quando o script principal sofre rerun
    # ou o usuário abre o Painel Estatístico.

    job_id_ativo = st.session_state.get("active_rag_job_id")

    if job_id_ativo:
        from src.background_jobs import get_job_status, forget_job

        @st.fragment(run_every="1s")
        def acompanhar_processamento_rag(job_id: str):
            estado_job = get_job_status(job_id)
            estado_anterior = st.session_state.get(f"rag_job_last_state_{job_id}")
            estado_atual = estado_job.get("state", "unknown")
            if estado_atual != estado_anterior:
                print(
                    f"[RAG][TRACE][UI] event=job_state_changed | job={job_id} "
                    f"| from={estado_anterior or 'not_seen'} | to={estado_atual}",
                    flush=True,
                )
                st.session_state[f"rag_job_last_state_{job_id}"] = estado_atual

            if estado_job.get("state") == "running":
                # Restaura o indicador visual personalizado (avião) durante todo o
                # processamento. O worker continua independente deste rerun.
                rolar_apos_selecao = st.session_state.pop(
                    "scroll_to_latest_message", False
                )
                mostrar_processamento(rolar_apos_selecao=rolar_apos_selecao)
                st.caption(
                    "O processamento continua em segundo plano. "
                    "Você pode navegar pelo painel; a resposta será salva no histórico."
                )
                return

            if estado_job.get("state") == "completed":
                # O worker persiste a resposta antes de marcar o Future como concluído.
                # O backend selecionado (Supabase ou SQLite) é abstraído por history_api.
                print(f"[RAG][TRACE][UI] event=completion_ui_refresh_start | job={job_id}", flush=True)
                try:
                    # A conversa é capturada no agendamento. O usuário pode
                    # navegar para outra conversa enquanto o worker executa.
                    conversa_id = st.session_state.get(
                        "active_rag_job_conversation_id"
                    )
                    if conversa_id:
                        mensagens_atualizadas = history_api.load_messages(conversa_id)
                        conversas = st.session_state.get("conversations", {})
                        conversa = conversas.get(conversa_id)
                        if conversa is not None:
                            conversa["messages"] = mensagens_atualizadas
                        print(
                            f"[RAG][TRACE][UI] event=completion_history_loaded | job={job_id} "
                            f"| conversation={conversa_id} | messages={len(mensagens_atualizadas)}",
                            flush=True,
                        )
                    print(
                        "[RAG][BACKGROUND] Resposta persistida e histórico atualizado "
                        f"(job={job_id})."
                    )
                except Exception as erro_historico:
                    print(
                        "[HISTORY][ERRO] Falha ao atualizar a interface após o worker "
                        f"({type(erro_historico).__name__}): {erro_historico}"
                    )
                    st.warning(
                        "A resposta foi salva no banco, mas não foi possível atualizar "
                        "a tela. Atualize a página para carregar o histórico."
                    )

                forget_job(job_id)
                st.session_state.pop(f"rag_job_last_state_{job_id}", None)
                st.session_state.pop("active_rag_job_id", None)
                st.session_state.pop("active_rag_job_conversation_id", None)
                st.rerun(scope="app")

            if estado_job.get("state") == "failed":
                st.error(
                    "O processamento terminou, mas ocorreu uma falha ao finalizar "
                    "ou salvar a resposta. A pergunta continua no histórico."
                )
                st.code(estado_job.get("error", "Falha não identificada."))
                print(
                    "[RAG][BACKGROUND][ERRO] Falha retornada à interface "
                    f"(job={job_id}): {estado_job.get('error', 'erro não informado')}"
                )
                forget_job(job_id)
                st.session_state.pop(f"rag_job_last_state_{job_id}", None)
                st.session_state.pop("active_rag_job_id", None)
                st.session_state.pop("active_rag_job_conversation_id", None)
                st.rerun(scope="app")

            if estado_job.get("state") == "unknown":
                # Pode ocorrer após reinicialização do processo. O histórico persistente
                # continua sendo a fonte da verdade; a sincronização é feita ao voltar
                # do painel ou ao atualizar a página.
                st.warning(
                    "O acompanhamento desta execução não está mais disponível neste "
                    "processo. Consulte o histórico; se a resposta não estiver lá, "
                    "envie a pergunta novamente."
                )
                st.session_state.pop(f"rag_job_last_state_{job_id}", None)
                st.session_state.pop("active_rag_job_id", None)
                st.session_state.pop("active_rag_job_conversation_id", None)
                st.rerun(scope="app")

        acompanhar_processamento_rag(job_id_ativo)

    # Campo de entrada de novas perguntas.
    pergunta_digitada = st.chat_input(
        "Digite sua pergunta...",
        disabled=bool(st.session_state.get("active_rag_job_id")),
    )
# ============================================================
# FUNÇÃO: LIMPEZA DE MARKDOWN PARA EXIBIÇÃO
# ============================================================

def limpar_markdown_exibicao(texto):
    """
    Remove marcadores Markdown para apresentar perguntas
    e títulos de forma limpa nos botões do Streamlit.

    IMPORTANTE:
    - Atua somente no texto exibido.
    - Não altera o conteúdo original do Supabase.
    - Não altera a pergunta enviada ao RAG.
    """

    texto = str(texto).strip()

    # Remove delimitadores de blocos e trechos de código.
    texto = re.sub(r"```[\w+-]*", "", texto)
    texto = texto.replace("`", "")

    # Preserva o texto de links, removendo a URL.
    texto = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        texto
    )

    # Remove marcadores de títulos Markdown.
    texto = re.sub(r"^\s{0,3}#{1,6}\s*", "", texto, flags=re.MULTILINE)

    # Remove marcadores de negrito, itálico e tachado.
    texto = re.sub(r"(\*\*|__|~~)(.*?)\1", r"\2", texto)
    texto = re.sub(r"(?<!\*)\*(?!\*)(.*?)\*(?!\*)", r"\1", texto)
    texto = re.sub(r"(?<!_)_(?!_)(.*?)_(?!_)", r"\1", texto)

    # Normaliza espaços e quebras de linha.
    texto = re.sub(r"\s+", " ", texto)

    # Remove caracteres residuais no início da pergunta.
    # Exemplos: (: "pergunta, ("pergunta, : pergunta
    texto = re.sub(r'^[\s\(\[\{,:;]+', '', texto)

    # Remove aspas residuais nas extremidades.
    texto = texto.strip().strip("\"'“”‘’").strip()

    # Remove eventuais fechamentos residuais no final.
    texto = texto.rstrip(")]}")

    return texto.strip()

# ============================================================
# 7. PAINEL LATERAL: PERGUNTAS RECENTES E HISTÓRICO
# ============================================================

with col_recentes:

    st.subheader("🕘 Perguntas recentes")

    st.caption(
        "Clique em uma pergunta para consultá-la novamente."
    )

    # Recupera somente as perguntas do usuário.
    perguntas_usuario = [
        message["content"]
        for message in messages
        if message["role"] == "user"
    ]

    # Organiza da mais recente para a mais antiga.
    perguntas_usuario.reverse()

    # Remove perguntas repetidas.
    perguntas_unicas = list(
        dict.fromkeys(perguntas_usuario)
    )

    # Seleciona as cinco perguntas mais recentes.
    ultimas_perguntas = perguntas_unicas[:5]

    if ultimas_perguntas:

        for i, pergunta_recente in enumerate(ultimas_perguntas):

            if st.button(
                limpar_markdown_exibicao(pergunta_recente),
                key=f"pergunta_{i}",
                width="stretch"
            ):

                st.session_state.pending_question = pergunta_recente
                # Mantém a rolagem automática somente na seleção de pergunta recente.
                st.session_state.scroll_to_latest_message = True
                st.rerun()

    else:

        st.info("Suas perguntas aparecerão aqui.")


    # ========================================================
    # 8. HISTÓRICO DE CONVERSAS
    # ========================================================

    st.divider()

    st.subheader("📚 Conversas anteriores")

    # As conversas foram carregadas do banco já ordenadas por updated_at DESC.
    for conversa_id, conversa in st.session_state.conversations.items():

        # Não exibe a conversa que já está aberta.
        if conversa_id == st.session_state.active_conversation:
            continue

        # Cria um botão para recuperar uma conversa anterior.
        if st.button(
            limpar_markdown_exibicao(conversa["title"]),
            key=f"historico_{conversa_id}",
            width="stretch"
        ):

            # Recupera a conversa selecionada.
            st.session_state.active_conversation = conversa_id

            st.session_state.pending_question = None

            st.rerun()


# ============================================================
# 9. IDENTIFICAÇÃO DA PERGUNTA
# ============================================================

# Prioriza uma pergunta digitada pelo usuário.
pergunta = pergunta_digitada

# Se houver uma pergunta selecionada na lateral,
# utiliza essa pergunta para executar o RAG.
if st.session_state.pending_question:

    pergunta = st.session_state.pending_question

    st.session_state.pending_question = None



# ============================================================
# FUNÇÃO: INDICADOR DE PROCESSAMENTO PERSONALIZADO
# ============================================================



# ============================================================
# 10. EXECUÇÃO DO ASSISTENTE CORPORATIVO
# ============================================================

if pergunta:

    # Recupera a conversa ativa e persiste a pergunta antes de agendar o RAG.
    # Assim, a pergunta permanece no histórico mesmo que o usuário navegue para
    # o Painel Estatístico durante o processamento.
    conversa_atual = st.session_state.conversations[
        st.session_state.active_conversation
    ]
    messages = conversa_atual["messages"]

    try:
        registro_pergunta = history_api.save_message(
            conversation_id=st.session_state.active_conversation,
            role="user",
            content=pergunta,
            sources=[],
        )
    except Exception as erro_historico:
        print(
            "[HISTORY][ERRO] Falha ao persistir pergunta "
            f"({type(erro_historico).__name__}): {erro_historico}"
        )
        st.error(
            "Sua pergunta não foi processada porque não foi possível "
            "salvá-la no histórico."
        )
        st.stop()

    # Atualiza a cópia local para que a pergunta apareça imediatamente.
    messages.append({
        "role": "user",
        "content": pergunta,
        "sources": [],
        "message_id": registro_pergunta.get("id"),
    })

    try:
        # O worker recebe um cliente Supabase somente nos ambientes integrados.
        # No local_demo, client=None sinaliza que a resposta e suas métricas
        # devem ser persistidas pelo backend SQLite (src.local_history).
        from src.background_jobs import submit_rag_job

        cliente_supabase = None
        if SUPABASE_ENABLED:
            # O cliente é obtido na thread principal, onde o contexto do
            # Streamlit está disponível, e depois entregue ao worker.
            from src.database import get_supabase_client
            cliente_supabase = get_supabase_client(required=True)

        conversa_id_job = st.session_state.active_conversation
        job_id = submit_rag_job(
            client=cliente_supabase,
            user_id=usuario_id_atual,
            conversation_id=conversa_id_job,
            question=pergunta,
        )
        st.session_state["active_rag_job_id"] = job_id
        st.session_state["active_rag_job_conversation_id"] = conversa_id_job
        print(f"[RAG][BACKGROUND] Execução agendada: {job_id}")
        st.rerun()

    except Exception as erro_agendamento:
        print(
            "[RAG][ERRO] Não foi possível agendar o processamento "
            f"({type(erro_agendamento).__name__}): {erro_agendamento}"
        )
        st.error(
            "Não foi possível iniciar o processamento da pergunta. "
            "A pergunta foi salva no histórico; tente enviá-la novamente."
        )
