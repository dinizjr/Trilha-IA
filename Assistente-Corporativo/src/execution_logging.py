
"""
Captura local de stdout/stderr para facilitar diagnóstico do Assistente.

A saída continua aparecendo no terminal e é copiada para um TXT em:
logs_execucao/execucao_AAAA-MM-DD_HH-MM-SS.txt

Não registra variáveis de ambiente automaticamente. Evite imprimir segredos
ou tokens nos próprios logs da aplicação.
"""
# permite adiar a avaliação das anotações de tipos.
from __future__ import annotations
# Trabalhar com data e hora
from datetime import datetime
# Manipular caminhos e diretórios.
from pathlib import Path
#Acessar recursos do Python, incluindo stdout e stderr.
import sys
# Trabalhar com threads para garantir que a escrita em arquivos seja segura.
import threading
# Tipagem para indicar que um objeto é um stream de texto.
from typing import TextIO

"""
- __file__: caminho do próprio arquivo Python.
- resolve(): resolve o caminho para sua localização absoluta.
- parent: sobe um nível na estrutura de diretórios.
- .parent novamente: sobe mais um nível.

"""
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs_execucao"
_LOG_LOCK = threading.RLock()
_LOG_PATH: Path | None = None


class _TeeStream:
    """Replica escritas para o stream original e para o arquivo de log."""

    def __init__(self, original: TextIO, log_path: Path):
        self._original = original
        self._log_path = log_path
        self._write_lock = _LOG_LOCK

    def write(self, message: str | bytes):
        """
        Escreve no stream original e no arquivo de log.

        Alguns componentes podem encaminhar bytes em vez de str.
        Nesse caso, convertemos o conteúdo para texto antes de escrever,
        evitando incompatibilidade com streams de texto do Python.
        """
        if not message:
            return 0

        # Normaliza mensagens binárias para texto.
        # Usa a codificação do stream original quando disponível.
        if isinstance(message, bytes):
            encoding = self.encoding or "utf-8"
            message = message.decode(encoding, errors="replace")

        with self._write_lock:
            # Mantém o comportamento normal do terminal/Streamlit.
            written = self._original.write(message)

            # Abre em append por escrita: evita manter descritor aberto durante
            # reruns e permite que o TXT seja lido mesmo com o app em execução.
            try:
                with self._log_path.open(
                    "a",
                    encoding="utf-8",
                    errors="replace"
                ) as log_file:
                    log_file.write(message)
                    log_file.flush()
            except Exception:
                # Uma falha no arquivo de diagnóstico não pode interromper o app.
                pass

        return written

    def flush(self):
        with self._write_lock:
            try:
                self._original.flush()
            except Exception:
                pass

    def isatty(self):
        try:
            return self._original.isatty()
        except Exception:
            return False

    @property
    def encoding(self):
        return getattr(self._original, "encoding", "utf-8")

    def __getattr__(self, name):
        # Preserva atributos esperados por bibliotecas que usam stdout/stderr.
        return getattr(self._original, name)


def configure_execution_logging() -> Path:
    """
    Cria a pasta de logs e instala a captura de stdout/stderr uma única vez.

    Se o Streamlit substituir os streams durante um rerun, a função os envolve
    novamente sem criar um novo arquivo para cada rerun.
    """
    global _LOG_PATH

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    with _LOG_LOCK:
        if _LOG_PATH is None:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            _LOG_PATH = LOG_DIR / f"execucao_{timestamp}.txt"

            with _LOG_PATH.open("a", encoding="utf-8") as log_file:
                log_file.write(
                    f"=== INÍCIO DA EXECUÇÃO: {datetime.now().isoformat()} ===\n"
                )

        if not isinstance(sys.stdout, _TeeStream):
            sys.stdout = _TeeStream(sys.stdout, _LOG_PATH)

        if not isinstance(sys.stderr, _TeeStream):
            sys.stderr = _TeeStream(sys.stderr, _LOG_PATH)

        return _LOG_PATH
