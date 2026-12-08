"""
Teste isolado do módulo de autenticação do Assistente Corporativo.

Objetivos:
- Verificar o login real pelo Supabase Auth.
- Validar a recuperação do perfil do usuário.
- Confirmar que o cliente autenticado está disponível.
- Verificar periodicamente o limite máximo de duração da sessão.
- Permitir testar o logout.

Este arquivo é temporário e independente do app.py.
Não utiliza nem modifica o fluxo principal do RAG.
"""

import streamlit as st

# Importa somente as funções e constantes necessárias para este teste.
# A validação do tempo máximo é feita pelo próprio módulo auth.py,
# evitando duplicar aqui a regra de expiração da sessão.
from src.auth import (
    sign_in,
    sign_out,
    restore_session,
    get_authenticated_client,
    AuthenticationError,
)


# ---------------------------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA DE TESTE
# ---------------------------------------------------------------------
# O Streamlit fornece o contexto necessário para utilizar session_state,
# que é utilizado pelo módulo auth.py para manter a sessão do usuário.

st.set_page_config(
    page_title="Teste de autenticação",
    page_icon="🔐",
    layout="centered",
)

st.title("Teste de autenticação")
st.caption("Validação isolada do Supabase Auth")


# ---------------------------------------------------------------------
# FORMULÁRIO DE LOGIN
# ---------------------------------------------------------------------
# O formulário evita executar o login a cada alteração dos campos.
# O campo de senha utiliza type=password para não exibir o conteúdo.

with st.form("form_login"):

    email = st.text_input(
        "E-mail da conta cadastrada no Supabase"
    )

    senha = st.text_input(
        "Senha",
        type="password",
    )

    enviar = st.form_submit_button("Entrar")


# ---------------------------------------------------------------------
# EXECUÇÃO DO LOGIN
# ---------------------------------------------------------------------
# A autenticação só acontece quando o formulário é enviado.
# A senha é transmitida diretamente à função sign_in e não é exibida,
# impressa no terminal ou armazenada manualmente neste arquivo.

if enviar:

    if not email.strip() or not senha:
        st.warning("Informe o e-mail e a senha.")

    else:
        try:
            with st.spinner("Validando credenciais..."):

                # Executa a autenticação real pelo Supabase Auth.
                # A função também consulta e valida o perfil correspondente
                # ao usuário autenticado e inicia a contagem dos 10 minutos.
                sign_in(email.strip(), senha)

                st.success("Login realizado com sucesso!")

        except AuthenticationError as erro:

            st.error(f"Falha na autenticação: {erro}")

            # Exibe a causa técnica original da exceção,
            # sem apresentar senha, tokens ou credenciais.
            causa = erro.__cause__

            if causa:
                st.error(
                    f"Tipo do erro: {type(causa).__name__}"
                )

                st.code(str(causa))

        except Exception:

            # Evita expor detalhes internos, tokens ou credenciais.
            st.error(
                "Ocorreu um erro inesperado durante o teste. "
                "Confira o terminal para investigar a causa."
            )


# ---------------------------------------------------------------------
# MONITORAMENTO AUTOMÁTICO DA SESSÃO
# ---------------------------------------------------------------------
# O fragmento é executado inicialmente junto com a página e, enquanto
# ela permanecer aberta, é reexecutado a cada 30 segundos.
#
# Em cada verificação, restore_session() valida a sessão e chama
# enforce_session_timeout(), que aplica o limite absoluto de 10 minutos
# contado desde o login.
#
# A atividade do usuário e a renovação dos tokens não reiniciam esse prazo.
# A verificação periódica atualiza a interface, mas a proteção principal
# permanece no auth.py e também é aplicada quando funções protegidas
# solicitam o cliente autenticado.

st.divider()
st.subheader("Estado da autenticação")


@st.fragment(run_every="30s")
def monitorar_sessao():
    """
    Verifica periodicamente a validade da sessão autenticada.

    O fragmento atualiza somente esta área da página a cada 30 segundos,
    sem exigir a reexecução completa do formulário de login.
    """

    try:
        # A restauração também verifica o limite máximo de 10 minutos.
        # Se o prazo tiver terminado, auth.py encerra a sessão e limpa
        # os tokens, o cliente e os dados do usuário.
        sessao_valida = restore_session()

        if sessao_valida:
            # Obtém o cliente somente depois da validação da sessão.
            cliente = get_authenticated_client()

            if cliente is not None:
                st.success("Sessão autenticada e cliente disponível.")

                st.caption(
                    "A sessão será encerrada automaticamente ao completar "
                    "10 minutos desde o login, mesmo que haja atividade."
                )

                # O botão permite encerrar manualmente a sessão de teste.
                if st.button("Sair da conta", key="botao_logout"):
                    sign_out()
                    st.info("Logout executado.")
                    st.rerun()

            else:
                st.warning(
                    "Sessão validada, mas cliente autenticado indisponível."
                )

        else:
            st.info(
                "Nenhuma sessão autenticada disponível. "
                "Se o limite de 10 minutos foi atingido, entre novamente."
            )

    except Exception:
        # Não exibe informações internas que possam conter dados sensíveis.
        st.info("Não foi possível validar a sessão. Aguardando nova tentativa.")


# Executa o monitoramento inicial e agenda as verificações seguintes.
monitorar_sessao()
