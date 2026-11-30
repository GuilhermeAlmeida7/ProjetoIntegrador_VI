"""Carregamento do pacote do modelo salvo pelo notebook 03_analise_completa.

O arquivo `modelos/modelo_fraude.joblib` guarda, além do estimador, as
transformações aprendidas no treino: o scaler e o PCA de Time/Amount, o scaler
geral e a lista de colunas usadas. Separar o acesso ao arquivo do resto deixa o
domínio (detector, política) sem conhecer o joblib nem o caminho em disco.
"""

from functools import lru_cache
from pathlib import Path

import joblib

RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_MODELO = RAIZ / "modelos" / "modelo_fraude.joblib"


class ModeloNaoEncontrado(FileNotFoundError):
    """O arquivo do modelo não foi gerado ainda."""


@lru_cache(maxsize=1)
def carregar_pacote() -> dict:
    """Carrega o pacote do modelo uma única vez e guarda em memória."""
    if not CAMINHO_MODELO.exists():
        raise ModeloNaoEncontrado(
            f"Modelo não encontrado em {CAMINHO_MODELO}. "
            "Rode a seção 12 do notebook 03_analise_completa.ipynb para gerá-lo."
        )
    return joblib.load(CAMINHO_MODELO)
