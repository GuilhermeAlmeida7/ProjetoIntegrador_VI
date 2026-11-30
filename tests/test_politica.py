"""Testes da Strategy de política de decisão."""

import pandas as pd
import pytest

from ml.politica import LimiteFixo, OrcamentoDeRevisao


def test_limite_fixo_marca_score_no_limite_ou_acima():
    scores = pd.Series([0.5, 1.0, 1.5, 2.0])
    decisao = LimiteFixo(1.5).decidir(scores)
    assert decisao.tolist() == [False, False, True, True]


def test_orcamento_revisa_os_maiores_scores_dentro_da_fracao():
    scores = pd.Series([1.0, 5.0, 2.0, 9.0, 3.0])  # 5 transações
    # 40% de 5 = 2 transações: as de score 9 e 5.
    decisao = OrcamentoDeRevisao(0.4).decidir(scores)
    assert decisao.tolist() == [False, True, False, True, False]


def test_orcamento_revisa_ao_menos_uma():
    scores = pd.Series([1.0, 2.0, 3.0])
    # Fração mínima ainda revisa a transação de maior score.
    assert OrcamentoDeRevisao(0.01).decidir(scores).sum() == 1


@pytest.mark.parametrize("fracao", [0, -0.1, 1.5])
def test_orcamento_rejeita_fracao_invalida(fracao):
    with pytest.raises(ValueError):
        OrcamentoDeRevisao(fracao)
