"""Testes da aba Resultados, que lê resultados/painel.json."""

import pytest
from django.urls import reverse

from monitor import views


@pytest.fixture
def pasta(tmp_path, monkeypatch):
    monkeypatch.setattr(views, "PASTA_RESULTADOS", tmp_path)
    return tmp_path


def test_painel_envia_os_dados_do_json(client, pasta):
    (pasta / "painel.json").write_text('{"modelos": {"LOF": {"auprc": 0.5}}}', encoding="utf-8")
    resposta = client.get(reverse("monitor:painel"))
    assert resposta.context["dados"]["modelos"]["LOF"]["auprc"] == 0.5
    assert 'id="dados-painel"' in resposta.content.decode()


@pytest.mark.parametrize("conteudo", [None, "{quebrado"])
def test_painel_sem_json_valido_mostra_aviso(client, pasta, conteudo):
    if conteudo is not None:
        (pasta / "painel.json").write_text(conteudo, encoding="utf-8")
    resposta = client.get(reverse("monitor:painel"))
    assert resposta.status_code == 200
    html = resposta.content.decode()
    assert views.AVISO_SEM_PAINEL in html
    assert 'id="dados-painel"' not in html


def test_painel_rele_o_json_quando_o_arquivo_muda(client, pasta):
    arquivo = pasta / "painel.json"
    arquivo.write_text('{"versao": 1}', encoding="utf-8")
    assert client.get(reverse("monitor:painel")).context["dados"] == {"versao": 1}
    arquivo.write_text('{"versao": 22}', encoding="utf-8")
    assert client.get(reverse("monitor:painel")).context["dados"] == {"versao": 22}
