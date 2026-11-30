"""Fachada (GoF Facade) da detecção de fraude.

Esconde a montagem do detector e da política de decisão atrás de funções
simples. O resto do sistema (as views do monitor, os testes) chama só daqui e
não conhece o scikit-learn nem o formato do pacote salvo.

A raiz de composição está em `detector()` e `politica_padrao()`: é o único
lugar que escolhe o algoritmo concreto (hoje o LocalOutlierFactor) e a regra de
decisão. Trocar de modelo ou de política muda só aqui.
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from ml.detector import COLUNAS_ENTRADA, DetectorDeFraude, DetectorSklearn
from ml.pacote import carregar_pacote
from ml.politica import LimiteFixo, PoliticaDeDecisao

RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_DEMO = RAIZ / "demo" / "transacoes_demo.csv"

__all__ = [
    "COLUNAS_ENTRADA",
    "carregar_demo",
    "carregar_pacote",
    "detector",
    "faixa_de_scores",
    "faixas_das_colunas",
    "limite_decisao",
    "politica_padrao",
    "pontuar_transacoes",
]


@lru_cache(maxsize=1)
def detector() -> DetectorDeFraude:
    """Raiz de composição: monta o detector concreto uma única vez."""
    return DetectorSklearn(carregar_pacote())


def politica_padrao() -> PoliticaDeDecisao:
    """Política usada pela aplicação: o limite natural do modelo."""
    return LimiteFixo(detector().limite)


def limite_decisao() -> float:
    """Score a partir do qual o modelo marca a transação como suspeita."""
    return detector().limite


def pontuar_transacoes(
    transacoes: pd.DataFrame, politica: PoliticaDeDecisao | None = None
) -> pd.DataFrame:
    """Devolve, para cada transação, o score e se deve ser revisada.

    Sem `politica`, usa o limite do modelo (comportamento padrão da tela).
    """
    det = detector()
    scores = det.pontuar(transacoes)
    regra = politica or politica_padrao()
    return pd.DataFrame(
        {"score": scores, "suspeita": regra.decidir(scores)}, index=transacoes.index
    )


@lru_cache(maxsize=1)
def carregar_demo() -> pd.DataFrame:
    """Transações da demonstração (saem do conjunto de apresentação, inédito ao modelo)."""
    if not CAMINHO_DEMO.exists():
        raise FileNotFoundError(
            f"Arquivo da demo não encontrado em {CAMINHO_DEMO}. "
            "Rode a célula que gera transacoes_demo.csv no notebook 03_analise_completa.ipynb."
        )
    return pd.read_csv(CAMINHO_DEMO)


@lru_cache(maxsize=1)
def faixa_de_scores() -> tuple[float, float]:
    """Faixa típica de scores na demo, usada para a escala do controle de limite."""
    scores = pontuar_transacoes(carregar_demo())["score"]
    return float(np.percentile(scores, 1)), float(np.percentile(scores, 99.5))


def faixas_das_colunas() -> dict[str, dict[str, float]]:
    """Mínimo e máximo de cada coluna usada pelo modelo, para os controles da tela."""
    demo = carregar_demo()
    faixas = {}
    for coluna in detector().colunas:
        if coluna in demo:
            faixas[coluna] = {
                "min": float(np.floor(demo[coluna].min())),
                "max": float(np.ceil(demo[coluna].max())),
            }
    return faixas
