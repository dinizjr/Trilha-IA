# Streamlit: biblioteca utilizada para construir a interface web do Assistente Corporativo.
import streamlit as st

# Components: permite incorporar HTML e JavaScript personalizados,
# incluindo o indicador de carregamento e a rolagem automática da página.
import streamlit.components.v1 as components

# Re: biblioteca para trabalhar com expressões regulares,
# utilizada para localizar, validar ou manipular padrões em textos.
import re

# Time: fornece funções relacionadas à medição de tempo e pausas,
# utilizada para calcular a duração das etapas de processamento.
import time

# CHUNKS_DIR: diretório dos arquivos TXT que servem como fontes documentais do RAG.
from src.config import CHUNKS_DIR

# Funções responsáveis pela autenticação individual dos usuários.
# O módulo auth.py utiliza a chave pública do Supabase e respeita as políticas RLS.
from src.auth import (
    sign_in,
    sign_out,
    restore_session,
    AuthenticationError,
    SESSION_USER,
)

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
# e o limite absoluto de 10 minutos contado desde o login.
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
    )

    for chave in chaves_aplicacao:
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
                use_container_width=True,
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


# Verifica a sessão antes de permitir a execução do restante da aplicação.
# restore_session() também aplica o limite máximo de duração configurado
# no auth.py e revalida o perfil do usuário.
sessao_autenticada = restore_session()

if not sessao_autenticada:
    exibir_tela_login()
    st.stop()


# Uma restauração bem-sucedida confirma que existe uma sessão Supabase
# válida e que o perfil do usuário foi revalidado pelo módulo auth.py.


# Identifica o usuário e seu papel para uso na interface e nas próximas
# etapas de controle de acesso por perfil.
usuario_autenticado = st.session_state.get(SESSION_USER, {})
perfil_autenticado = st.session_state.get("auth_profile", {})


# Monitoramento periódico do limite absoluto de sessão.
# O fragmento verifica a sessão a cada 30 segundos. Quando o prazo expira,
# auth.py encerra a sessão e remove os dados de autenticação; em seguida,
# uma reexecução completa apresenta novamente a tela de login.
@st.fragment(run_every="30s")
def monitorar_expiracao_sessao():
    if not restore_session():
        st.rerun(scope="app")


monitorar_expiracao_sessao()


# ============================================================
# 1.2. FAIXA SUPERIOR DA CONTA
# ============================================================
# Os dados de identificação e o logout ficam no topo da página,
# sem reservar uma coluna lateral permanente para esses controles.
col_identificacao, col_saida = st.columns([8, 1.5], vertical_alignment="center")

with col_identificacao:
    st.caption(
        f"Conectado: {usuario_autenticado.get('email', 'Usuário')} "
        f"  ·  Perfil: {perfil_autenticado.get('role', 'Não identificado')}"
    )

with col_saida:
    if st.button("Sair da conta", use_container_width=True):
        sign_out()
        limpar_estado_aplicacao()
        st.rerun()

st.divider()


# Remove o indicador nativo de execução do Streamlit.
# Utilizaremos nosso próprio indicador personalizado.
st.markdown(
    """
    <style>
        [data-testid="stStatusWidget"] {
            display: none;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 2. INICIALIZAÇÃO DAS VARIÁVEIS DE SESSÃO
# ============================================================

# Armazena todas as conversas criadas durante a sessão.
if "conversations" not in st.session_state:
    st.session_state.conversations = {
        1: {
            "title": "Nova conversa",
            "messages": []
        }
    }

# Identifica qual conversa está aberta.
if "active_conversation" not in st.session_state:
    st.session_state.active_conversation = 1

# Controla o identificador da próxima conversa.
if "next_conversation_id" not in st.session_state:
    st.session_state.next_conversation_id = 2

# Armazena perguntas selecionadas na lateral.
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ============================================================
# 3. IDENTIFICAÇÃO DA CONVERSA ATUAL
# ============================================================

# Recupera a conversa que está aberta no momento.
conversa_atual = st.session_state.conversations[
    st.session_state.active_conversation
]

# Recupera as mensagens da conversa atual.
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

        # Cria uma nova conversa quando o botão é acionado.
        if st.button(
            "＋ Nova conversa",
            use_container_width=True
        ):

            novo_id = st.session_state.next_conversation_id

            # Registra a nova conversa sem apagar as anteriores.
            st.session_state.conversations[novo_id] = {
                "title": "Nova conversa",
                "messages": []
            }

            # Atualiza o identificador da conversa ativa.
            st.session_state.active_conversation = novo_id

            # Atualiza o próximo identificador disponível.
            st.session_state.next_conversation_id += 1

            # Limpa qualquer pergunta que estivesse selecionada.
            st.session_state.pending_question = None

            # Atualiza a interface.
            st.rerun()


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


    # Campo de entrada de novas perguntas.
    pergunta_digitada = st.chat_input(
        "Digite sua pergunta..."
    )
# ============================================================
# FUNÇÃO: PROTEÇÃO CONTRA FORMATAÇÃO MARKDOWN
# ============================================================

def escapar_markdown(texto):

    # Escapa caracteres especiais para que o Streamlit
    # apresente o conteúdo como texto simples.
    caracteres_especiais = r'([\\`*_~])'

    return re.sub(
        caracteres_especiais,
        r'\\\1',
        texto
    )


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
                escapar_markdown(pergunta_recente),
                key=f"pergunta_{i}",
                use_container_width=True
            ):

                st.session_state.pending_question = pergunta_recente
                st.rerun()

    else:

        st.info("Suas perguntas aparecerão aqui.")


    # ========================================================
    # 8. HISTÓRICO DE CONVERSAS
    # ========================================================

    st.divider()

    st.subheader("📚 Conversas anteriores")

    # Percorre as conversas registradas.
    for conversa_id, conversa in reversed(
        list(st.session_state.conversations.items())
    ):

        # Não exibe a conversa que já está aberta.
        if conversa_id == st.session_state.active_conversation:
            continue

        # Cria um botão para recuperar uma conversa anterior.
        if st.button(
            escapar_markdown(conversa["title"]),
            key=f"historico_{conversa_id}",
            use_container_width=True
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

def mostrar_processamento():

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
            // Solicita à página principal do Streamlit que role até o final.
            // O componente HTML é renderizado em um iframe; por isso, acessamos
            // o documento pai para localizar a área que possui a rolagem.
            function rolarPaginaPrincipal() {
                try {
                    const documentoPai = window.parent.document;

                    // O Streamlit pode usar diferentes contêineres de rolagem
                    // conforme a versão. Tentamos os seletores mais comuns.
                    const seletores = [
                        '[data-testid="stAppViewContainer"]',
                        '[data-testid="stMain"]',
                        'section.main',
                        'body'
                    ];

                    seletores.forEach(function(seletor) {
                        const elemento = documentoPai.querySelector(seletor);

                        if (elemento) {
                            elemento.scrollTo({
                                top: elemento.scrollHeight,
                                behavior: 'smooth'
                            });
                        }
                    });

                    // Também solicita a rolagem da janela principal como alternativa.
                    window.parent.scrollTo({
                        top: documentoPai.documentElement.scrollHeight,
                        behavior: 'smooth'
                    });
                } catch (erro) {
                    // Se o navegador bloquear o acesso ao documento pai,
                    // o aplicativo continua funcionando normalmente.
                    console.warn('Não foi possível rolar a página automaticamente:', erro);
                }
            }

            // Repete a solicitação porque o Streamlit ainda pode estar
            // atualizando o layout quando o indicador de processamento aparece.
            window.addEventListener('load', function() {
                rolarPaginaPrincipal();
                setTimeout(rolarPaginaPrincipal, 150);
                setTimeout(rolarPaginaPrincipal, 500);
            });
        </script>
    </body>
    </html>
    """

    # Renderiza o HTML com components.html para manter o acesso do JavaScript
    # ao documento principal do Streamlit e recuperar a rolagem automática.
    # Esta API está marcada como obsoleta em versões recentes do Streamlit,
    # mas é mantida aqui porque a implementação atual depende desse acesso.
    components.html(
        html,
        height=44,
        scrolling=False
    )


# ============================================================
# 10. EXECUÇÃO DO ASSISTENTE CORPORATIVO
# ============================================================

if pergunta:

    # Recupera novamente a conversa ativa.
    conversa_atual = st.session_state.conversations[
        st.session_state.active_conversation
    ]

    messages = conversa_atual["messages"]

    # Armazena a pergunta do usuário.
    messages.append({
        "role": "user",
        "content": pergunta
    })

    # Exibe imediatamente a pergunta enviada, antes de iniciar o processamento
    # do RAG. Assim, o colaborador consegue conferir o que perguntou mesmo
    # quando a recuperação dos documentos ou a API Gemini demoram a responder.
    with col_conversa:
        with st.chat_message("user"):
            st.text(pergunta)

    # Define o título da conversa a partir da primeira pergunta.
    if conversa_atual["title"] == "Nova conversa":

        conversa_atual["title"] = pergunta[:45]

        if len(pergunta) > 45:
            conversa_atual["title"] += "..."


    # Inicializa a coleta de métricas de forma opcional.
    # Se o módulo/Supabase não estiver disponível, o RAG continua normalmente.
    metrics_api = None
    execution_id = None
    inicio_execucao = time.perf_counter()
    status_execucao = "error"

    try:
        from src import metrics as metrics_api
        execution_id = metrics_api.start_execution()
    except Exception as erro_metricas:
        print(
            "[METRICS][AVISO] Não foi possível iniciar o registro "
            f"({type(erro_metricas).__name__}). O RAG continuará sem persistência."
        )
        metrics_api = None

    try:

        # Exibe nosso indicador personalizado antes de carregar os modelos.
        mostrar_processamento()

        # Importação sob demanda: o grafo e os modelos pesados só são
        # carregados quando a primeira pergunta é enviada.
        # Após a primeira importação, o Python mantém os módulos em cache,
        # evitando carregar novamente os modelos a cada rerun do Streamlit.
        # Mede separadamente a importação do grafo. Na primeira pergunta,
        # esse intervalo inclui a carga dos modelos E5 e CrossEncoder.
        # Nas perguntas seguintes, os módulos permanecem no cache do Python.
        inicio_importacao = time.perf_counter()
        from src.graph import app as rag_graph
        print(f"[TEMPO] Importação do grafo (inclui carga inicial dos modelos): {time.perf_counter() - inicio_importacao:.2f} s")

        # Mede a execução do grafo depois que os módulos já foram importados.
        # Essa medição inclui Retrieve, Rerank e, quando aplicável, Generate.
        inicio_grafo = time.perf_counter()

        # O estado inicial recebe a lista vazia para acumular as métricas
        # de cada nó. O execution_id identifica esta execução no Supabase.
        estado_inicial = {
            "query": pergunta,
            "stage_metrics": [],
        }
        if execution_id:
            estado_inicial["execution_id"] = execution_id

        resultado = rag_graph.invoke(estado_inicial)
        print(f"[TEMPO] Tempo total do invoke do LangGraph: {time.perf_counter() - inicio_grafo:.2f} s")

        # Recupera a resposta produzida pelo grafo.
        resposta = resultado["answer"]

        # Recupera somente os documentos efetivamente enviados ao Gemini.
        # O grafo preenche esse campo apenas quando a etapa Generate é executada.
        documentos_utilizados = resultado.get("used_documents", [])

        # Persiste as métricas coletadas pelo LangGraph.
        # Cada chamada de persistência é protegida no próprio metrics.py;
        # uma falha no Supabase não deve interromper a resposta ao usuário.
        metricas_etapas = resultado.get("stage_metrics", [])
        if any(item.get("stage_name") == "gemini" for item in metricas_etapas):
            status_execucao = "success"
        else:
            status_execucao = "no_documents"

        if metrics_api and execution_id:
            for metrica in metricas_etapas:
                try:
                    campos_permitidos = {
                        "input_items",
                        "output_items",
                        "best_score",
                        "input_tokens",
                        "output_tokens",
                        "model_name",
                        "status",
                        "error_code",
                    }
                    detalhes = {
                        chave: valor
                        for chave, valor in metrica.items()
                        if chave in campos_permitidos
                    }
                    metrics_api.save_stage_metric(
                        execution_id=execution_id,
                        stage_name=metrica["stage_name"],
                        duration_ms=metrica["duration_ms"],
                        **detalhes,
                    )
                except Exception as erro_metricas:
                    print(
                        "[METRICS][AVISO] Falha ao encaminhar métrica "
                        f"({type(erro_metricas).__name__})."
                    )

    except Exception as erro:

        print(f"Erro na execução do RAG: {erro}")
        status_execucao = "error"

        resposta = (
            "Não foi possível processar sua pergunta. "
            "Tente novamente."
        )

        # Em caso de erro, não há documentos associados a uma resposta gerada.
        documentos_utilizados = []

    finally:
        # Finaliza o registro mesmo quando o processamento do RAG falhar.
        # O tempo total inclui a carga inicial dos modelos quando aplicável.
        if metrics_api and execution_id:
            try:
                metrics_api.finish_execution(
                    execution_id=execution_id,
                    started_perf_counter=inicio_execucao,
                    status=status_execucao,
                )
            except Exception as erro_metricas:
                print(
                    "[METRICS][AVISO] Falha ao finalizar execução "
                    f"({type(erro_metricas).__name__})."
                )


    # Armazena a resposta do assistente.
    # As fontes ficam vinculadas à mensagem para continuarem disponíveis
    # ao alternar entre conversas durante a mesma sessão.
    messages.append({
        "role": "assistant",
        "content": resposta,
        "sources": documentos_utilizados
    })

    # Atualiza a interface com a nova mensagem.
    st.rerun()
