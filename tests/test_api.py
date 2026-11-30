"""Testes da API HTTP do monitor, pelo cliente de teste do Django."""

import json
import warnings

import pytest
from django.urls import reverse

from ml import pontuar as pt
from ml.detector import COLUNAS_ENTRADA

warnings.filterwarnings("ignore")


@pytest.fixture
def transacao_valida():
    linha = pt.carregar_demo().iloc[0]
    return {coluna: float(linha[coluna]) for coluna in COLUNAS_ENTRADA}


def test_api_pontuar_aceita_transacao_valida(client, transacao_valida):
    resposta = client.post(
        reverse("monitor:api_pontuar"),
        data=json.dumps({"transacao": transacao_valida}),
        content_type="application/json",
    )
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert "score" in corpo
    assert isinstance(corpo["suspeita"], bool)


def test_api_pontuar_rejeita_transacao_incompleta(client):
    resposta = client.post(
        reverse("monitor:api_pontuar"),
        data=json.dumps({"transacao": {"Time": 0.0}}),
        content_type="application/json",
    )
    assert resposta.status_code == 400
    assert "erro" in resposta.json()


def test_api_amostra_devolve_transacao_da_classe_pedida(client):
    resposta = client.get(reverse("monitor:api_amostra"), {"classe": "1"})
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["classeReal"] == 1
    assert set(COLUNAS_ENTRADA).issubset(corpo["transacao"].keys())


def test_health_reporta_modelo_carregado(client):
    resposta = client.get(reverse("monitor:saude"))
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["status"] == "UP"
    assert corpo["modelo"] == "LOF"
