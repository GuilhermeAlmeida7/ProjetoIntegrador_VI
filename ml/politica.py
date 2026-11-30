"""Strategy (GoF): como um score vira a decisão de revisar ou não a transação.

A pontuação (`DetectorDeFraude`) é uma coisa; a política que transforma o score
em ação é outra, e a operação pode querer trocá-la sem mexer no modelo. Duas
estão implementadas: o limite fixo do modelo e o orçamento de revisão (revisar
as transações de maior score que cabem na capacidade da equipe).
"""

from abc import ABC, abstractmethod

import pandas as pd


class PoliticaDeDecisao(ABC):
    """Porta da estratégia: dado o score de cada transação, diz quais revisar."""

    @abstractmethod
    def decidir(self, scores: pd.Series) -> pd.Series:
        """Série booleana: True para as transações a revisar."""


class LimiteFixo(PoliticaDeDecisao):
    """Marca como suspeita toda transação com score no limite ou acima."""

    def __init__(self, limite: float):
        self._limite = limite

    def decidir(self, scores: pd.Series) -> pd.Series:
        return scores >= self._limite


class OrcamentoDeRevisao(PoliticaDeDecisao):
    """Revisa as transações de maior score até cobrir uma fração do volume.

    Reflete a análise de limite do projeto: a equipe de fraude só revisa uma
    fatia das transações, então prioriza as mais suspeitas dentro do orçamento.
    """

    def __init__(self, fracao: float):
        if not 0 < fracao <= 1:
            raise ValueError("fracao precisa estar entre 0 (exclusivo) e 1.")
        self._fracao = fracao

    def decidir(self, scores: pd.Series) -> pd.Series:
        quantidade = max(1, round(len(scores) * self._fracao))
        corte = scores.nlargest(quantidade).min()
        return scores >= corte
