"""Testes da fachada de pontuação e do adaptador do detector."""

import warnings

from ml import pontuar as pt
from ml.detector import COLUNAS_ENTRADA

warnings.filterwarnings("ignore")


def _transacao_demo():
    return pt.carregar_demo().head(1)[[*COLUNAS_ENTRADA, "Class"]]


def test_pontuar_devolve_score_e_suspeita_por_transacao():
    demo = pt.carregar_demo().head(10)
    resultado = pt.pontuar_transacoes(demo)
    assert list(resultado.columns) == ["score", "suspeita"]
    assert len(resultado) == 10
    assert resultado["suspeita"].dtype == bool


def test_suspeita_segue_o_limite_do_detector():
    demo = pt.carregar_demo()
    resultado = pt.pontuar_transacoes(demo)
    limite = pt.limite_decisao()
    # Toda transação marcada tem score no limite ou acima, e vice-versa.
    esperado = resultado["score"] >= limite
    assert resultado["suspeita"].equals(esperado)


def test_detector_e_lof_pela_raiz_de_composicao():
    assert pt.detector().nome == "LOF"


def test_mesma_transacao_tem_score_estavel():
    uma = _transacao_demo()
    s1 = pt.pontuar_transacoes(uma)["score"].iloc[0]
    s2 = pt.pontuar_transacoes(uma)["score"].iloc[0]
    assert s1 == s2
