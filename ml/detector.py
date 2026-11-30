"""Porta do domínio de detecção e o adaptador para o scikit-learn.

`DetectorDeFraude` é a interface que o resto do sistema enxerga: recebe
transações cruas e devolve um score (quanto maior, mais suspeita). Nenhum
consumidor precisa saber qual biblioteca ou qual algoritmo está por baixo.
"""

import warnings
from abc import ABC, abstractmethod

import pandas as pd

# Colunas cruas de uma transação, na ordem em que o modelo foi treinado.
COLUNAS_ENTRADA = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]


class DetectorDeFraude(ABC):
    """Porta: pontua transações e expõe o limite natural de decisão."""

    @property
    @abstractmethod
    def nome(self) -> str: ...

    @abstractmethod
    def pontuar(self, transacoes: pd.DataFrame) -> pd.Series:
        """Score de cada transação (maior = mais suspeita)."""

    @property
    @abstractmethod
    def limite(self) -> float:
        """Score a partir do qual a transação é considerada suspeita."""


class DetectorSklearn(DetectorDeFraude):
    """Adapter (GoF): traduz um estimador de anomalia do scikit-learn
    (LocalOutlierFactor, IsolationForest) para a porta DetectorDeFraude.

    O "pacote" salvo em joblib traz, além do estimador, as transformações
    aprendidas no treino (scalers, PCA de Time/Amount e a lista de colunas).
    Trocar de algoritmo é trocar o estimador do pacote, sem tocar em quem usa.
    """

    def __init__(self, pacote: dict):
        self._pacote = pacote

    @property
    def nome(self) -> str:
        return self._pacote.get("nome", "Modelo")

    @property
    def colunas(self) -> list[str]:
        return self._pacote["colunas"]

    def _preparar(self, transacoes: pd.DataFrame) -> pd.DataFrame:
        """Aplica nas transações cruas as mesmas etapas do treino."""
        pacote = self._pacote
        X = transacoes[COLUNAS_ENTRADA].astype(float).copy()
        novos = pacote["pca_time_amount"].transform(
            pacote["scaler_time_amount"].transform(X[["Time", "Amount"]])
        )
        X["V29"] = novos[:, 0]
        X["V30"] = novos[:, 1]
        X = X.drop(columns=["Time", "Amount"])
        X = pd.DataFrame(pacote["scaler_geral"].transform(X), columns=X.columns, index=X.index)
        return X[pacote["colunas"]]

    def pontuar(self, transacoes: pd.DataFrame) -> pd.Series:
        X = self._preparar(transacoes)
        # As colunas de X já são exatamente as de treino (feature_names_in_).
        # O aviso de "feature names" do sklearn aqui é ruído de versão
        # (pandas 3 / sklearn 1.9), não um descompasso real.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*valid feature names.*")
            scores = -self._pacote["modelo"].score_samples(X)
        return pd.Series(scores, index=transacoes.index, name="score")

    @property
    def limite(self) -> float:
        return float(-self._pacote["modelo"].offset_)
