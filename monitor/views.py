"""Telas e API do monitor de fraudes.

- painel: a página com as abas Ao vivo, Testar transação e Resultados.
- api_transacao: devolve a transação N da demo, pontuada pelo modelo na hora.
- api_amostra: sorteia uma transação (fraude ou normal) para a aba de teste.
- api_pontuar: pontua uma transação enviada pela tela (usada pelos controles).
- grafico: entrega as imagens geradas pelo notebook em resultados/.
- saude: health check para observabilidade (18.5).
"""

import json
import logging
import math
import random
import time
from functools import lru_cache

import pandas as pd
from django.http import FileResponse, Http404, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from ml import pontuar as pt

logger = logging.getLogger("monitor")

PASTA_RESULTADOS = pt.RAIZ / "resultados"

GRAFICOS = {
    "curvas_finais.png": "Curvas ROC e precision-recall no conjunto de apresentação",
    "matrizes_confusao.png": "Matrizes de confusão dos dois modelos no conjunto de apresentação",
    "comparacao_validacao.png": "Melhor AUPRC de cada modelo por subconjunto de colunas",
    "analise_limite.png": "Fraudes pegas e precisão conforme a fatia de transações revisadas",
    "ranking_info_mutua.png": "Informação mútua de cada coluna com a fraude (treino)",
    "fraude_por_hora.png": "Volume de transações e taxa de fraude por hora do dia",
    "valor_por_classe.png": "Valor das transações normais e das fraudes",
}

AVISO_SEM_PAINEL = "Rode o notebook 03 para gerar resultados/painel.json"


@lru_cache(maxsize=1)
def _ler_json(caminho, modificado_em):
    """Lê o JSON uma vez; `modificado_em` invalida o cache quando o arquivo muda."""
    return json.loads(caminho.read_text(encoding="utf-8"))


def _carregar_dados_painel():
    """Números da aba Resultados, gerados pelo notebook 03 (None se não houver arquivo válido)."""
    caminho = PASTA_RESULTADOS / "painel.json"
    try:
        return _ler_json(caminho, caminho.stat().st_mtime_ns)
    except FileNotFoundError:
        return None
    except ValueError:
        logger.warning("resultados/painel.json invalido")
        return None


def _hora(segundos):
    segundos = int(segundos) % 86400
    return f"{segundos // 3600:02d}:{segundos % 3600 // 60:02d}:{segundos % 60:02d}"


def _transacao_para_dict(linha):
    return {coluna: float(linha[coluna]) for coluna in pt.COLUNAS_ENTRADA}


def painel(request):
    try:
        pacote = pt.carregar_pacote()
        demo = pt.carregar_demo()
        score_min, score_max = pt.faixa_de_scores()
    except FileNotFoundError as erro:
        return render(request, "monitor/painel.html", {"erro": str(erro)})

    nome = pacote.get("nome", "Modelo")
    config = {
        "nomeModelo": nome,
        "colunas": pacote["colunas"],
        "faixas": pt.faixas_das_colunas(),
        "limite": pt.limite_decisao(),
        "scoreMin": score_min,
        "scoreMax": score_max,
        "totalDemo": len(demo),
        "fraudesDemo": int(demo["Class"].sum()),
        "csrf": get_token(request),
        "urls": {
            "transacao": reverse("monitor:api_transacao", args=[0])[:-2],
            "amostra": reverse("monitor:api_amostra"),
            "pontuar": reverse("monitor:api_pontuar"),
        },
    }
    contexto = {
        "erro": None,
        "nome_modelo": nome,
        "colunas": pacote["colunas"],
        "config": config,
        "dados": _carregar_dados_painel(),
        "aviso_sem_painel": AVISO_SEM_PAINEL,
    }
    return render(request, "monitor/painel.html", contexto)


@require_GET
def api_transacao(request, indice):
    demo = pt.carregar_demo()
    posicao = indice % len(demo)
    linha = demo.iloc[[posicao]]

    inicio = time.perf_counter()
    resultado = pt.pontuar_transacoes(linha).iloc[0]
    tempo_ms = (time.perf_counter() - inicio) * 1000

    registro = linha.iloc[0]
    return JsonResponse(
        {
            "indice": posicao,
            "id": f"#{100001 + posicao}",
            "hora": _hora(registro["Time"]),
            "valor": float(registro["Amount"]),
            "score": float(resultado["score"]),
            "classeReal": int(registro["Class"]),
            "tempoMs": round(tempo_ms, 1),
        }
    )


@require_GET
def api_amostra(request):
    demo = pt.carregar_demo()
    classe = 1 if request.GET.get("classe") == "1" else 0
    candidatas = demo.index[demo["Class"] == classe]
    linha = demo.loc[random.choice(list(candidatas))]
    return JsonResponse({"transacao": _transacao_para_dict(linha), "classeReal": classe})


@require_POST
def api_pontuar(request):
    try:
        dados = json.loads(request.body)["transacao"]
        valores = {coluna: float(dados[coluna]) for coluna in pt.COLUNAS_ENTRADA}
    except (ValueError, KeyError, TypeError):
        return JsonResponse(
            {"erro": "Envie a transação com Time, V1 a V28 e Amount numéricos."}, status=400
        )
    if not all(math.isfinite(valor) for valor in valores.values()):
        return JsonResponse({"erro": "Os valores precisam ser números finitos."}, status=400)

    resultado = pt.pontuar_transacoes(pd.DataFrame([valores])).iloc[0]
    suspeita = bool(resultado["suspeita"])
    if suspeita:
        # Log estruturado de observabilidade: toda transação marcada deixa rastro.
        logger.info(
            "transacao suspeita score=%.3f limite=%.3f", resultado["score"], pt.limite_decisao()
        )
    return JsonResponse({"score": float(resultado["score"]), "suspeita": suspeita})


@require_GET
def grafico(request, nome):
    if nome not in GRAFICOS:
        raise Http404("Gráfico não encontrado.")
    caminho = PASTA_RESULTADOS / nome
    if not caminho.exists():
        raise Http404("Gráfico não encontrado.")
    return FileResponse(open(caminho, "rb"), content_type="image/png")


@require_GET
def saude(request):
    """Health check: diz se a API está no ar e se o modelo carregou."""
    try:
        det = pt.detector()
        return JsonResponse({"status": "UP", "modelo": det.nome, "limite": round(det.limite, 4)})
    except FileNotFoundError as erro:
        return JsonResponse({"status": "DOWN", "erro": str(erro)}, status=503)
