/* VigIA — Terminal de Auditoria, Espaço Radar & Gráficos Nativos Chart.js com Lightbox */
(function () {
  "use strict";

  const config = JSON.parse(document.getElementById("config").textContent);
  const $ = (id) => document.getElementById(id);
  // Lê uma cor do tema atual (variáveis CSS em :root), para canvas e Chart.js.
  const cor = (nome) => getComputedStyle(document.documentElement).getPropertyValue(nome).trim();

  const MAX_PONTOS_RADAR = 60;

  const estado = {
    indice: 0,
    rodando: false,
    timer: null,
    historico: [],
    limite: config.limite,
  };

  const fmtInt = (n) => n.toLocaleString("pt-BR");
  const fmtEuro = (n) => "R$ " + n.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const fmtEuroCurto = (n) => "R$ " + Math.round(n).toLocaleString("pt-BR");
  const fmtScore = (n) => n.toLocaleString("pt-BR", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

  // ---------------------------------------------------------------- Abas
  document.querySelectorAll(".aba-botao").forEach((botao) => {
    botao.addEventListener("click", () => {
      document.querySelectorAll(".aba-botao").forEach((b) => b.setAttribute("aria-selected", "false"));
      document.querySelectorAll(".aba").forEach((a) => { a.hidden = true; });
      botao.setAttribute("aria-selected", "true");
      $(botao.dataset.aba).hidden = false;
    });
  });

  // ---------------------------------------------------------------- Resultados (resultados/painel.json)
  const elDados = $("dados-painel");
  const dados = elDados ? JSON.parse(elDados.textContent) : null;

  const fmtCasas = (n, casas) => n.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
  const FORMATOS = {
    inteiro: fmtInt,
    metrica: fmtScore,
    diferenca: (n) => (n >= 0 ? "+" : "−") + fmtScore(Math.abs(n)),
    pct1: (n) => fmtCasas(n, 1) + "%",
    pct2: (n) => fmtCasas(n, 2) + "%",
  };
  const SIGLAS = { "Isolation Forest": "IF" };

  // Junta o JSON do notebook com os valores derivados que a tela mostra.
  function montarVisao() {
    const nomePrincipal = dados.modelo_final.nome;
    const nomeOutro = Object.keys(dados.modelos).find((n) => n !== nomePrincipal);
    const resumo = (nome) => {
      const m = dados.modelos[nome];
      const pctFraudes = m.alertas ? (m.fraudes_pegas / m.alertas) * 100 : 0;
      return {
        ...m, nome, sigla: SIGLAS[nome] || nome,
        pct_fraudes: pctFraudes, pct_alarmes: m.alertas ? 100 - pctFraudes : 0,
      };
    };
    const principal = resumo(nomePrincipal);
    const outro = resumo(nomeOutro);
    const picos = [...dados.horario].sort((a, b) => b.taxa_fraude_pct - a.taxa_fraude_pct).slice(0, 2);
    return {
      principal, outro,
      diferenca_auprc: principal.auprc - outro.auprc,
      base: { pct_fraude: (dados.base.fraudes / dados.base.transacoes) * 100 },
      picos_hora: picos.map((h) => `${h.hora}h`).join(" e "),
    };
  }

  function preencherResultados() {
    const visao = montarVisao();
    const valor = (caminho) => caminho.split(".").reduce((o, chave) => o[chave], visao);

    document.querySelectorAll("[data-campo]").forEach((el) => {
      const formatar = FORMATOS[el.dataset.formato] || String;
      el.textContent = formatar(valor(el.dataset.campo));
    });
    document.querySelectorAll("[data-largura]").forEach((el) => {
      el.style.width = valor(el.dataset.largura) + "%";
    });
    document.querySelectorAll("[data-grid-fraudes]").forEach((el) => {
      const m = valor(el.dataset.gridFraudes);
      el.innerHTML =
        '<div class="fraude-quadrado capturada" title="Fraude capturada"></div>'.repeat(m.matriz.tp) +
        '<div class="fraude-quadrado escapou" title="Fraude escapou"></div>'.repeat(m.matriz.fn);
    });

    const quadro = (classe, n, rotulo) =>
      `<div class="m-quadro ${classe}"><span class="m-val">${fmtInt(n)}</span><span class="m-lbl">${rotulo}</span></div>`;
    $("matrizes-confusao").innerHTML = [visao.outro, visao.principal].map(({ nome, matriz }) =>
      `<div class="matriz-bloco"><span class="matriz-titulo">${nome.toUpperCase()}</span><div class="matriz-quadros">` +
      quadro("neg", matriz.tn, "verdadeiro negativo") + quadro("alarme", matriz.fp, "falso alarme") +
      quadro("perdida", matriz.fn, "fraude perdida") + quadro("capturada", matriz.tp, "fraude capturada") +
      "</div></div>").join("");
  }

  // ---------------------------------------------------------------- Limite
  function definirLimite(valor) {
    estado.limite = valor;
    $("ticker-corte").textContent = fmtScore(valor);
    if ($("sim-corte")) $("sim-corte").textContent = fmtScore(valor);
    if ($("kpi-corte-val")) $("kpi-corte-val").textContent = fmtScore(valor);
    if ($("btn-limite-padrao")) $("btn-limite-padrao").disabled = valor === config.limite;
    atualizarTudo();
  }

  const ctrlRange = $("limite-range");
  if (ctrlRange) {
    const logMin = Math.log10(config.scoreMin);
    const logMax = Math.log10(config.scoreMax);
    ctrlRange.min = logMin;
    ctrlRange.max = logMax;
    ctrlRange.step = (logMax - logMin) / 300;
    ctrlRange.value = Math.log10(config.limite);
    ctrlRange.addEventListener("input", () => definirLimite(Math.pow(10, Number(ctrlRange.value))));
  }

  const btnLimitePadrao = $("btn-limite-padrao");
  if (btnLimitePadrao) {
    btnLimitePadrao.addEventListener("click", () => {
      if (ctrlRange) ctrlRange.value = Math.log10(config.limite);
      definirLimite(config.limite);
    });
  }

  // ---------------------------------------------------------------- Ticker Tape & KPIs
  function atualizarKPIs() {
    let alertas = 0, pegas = 0, falsos = 0, passaram = 0, fraudes = 0, valorPego = 0, valorFraude = 0, tempo = 0;
    estado.historico.forEach((item) => {
      const suspeita = item.score >= estado.limite;
      const fraude = item.classeReal === 1;
      if (suspeita) alertas++;
      if (fraude) { fraudes++; valorFraude += item.valor; }
      if (suspeita && fraude) { pegas++; valorPego += item.valor; }
      if (suspeita && !fraude) falsos++;
      if (!suspeita && fraude) passaram++;
      tempo += item.tempoMs;
    });

    const total = estado.historico.length;
    const tempoMedio = total ? (tempo / total).toFixed(1) : "0,0";

    $("ticker-analisadas").textContent = fmtInt(total);
    $("ticker-alertas").textContent = fmtInt(alertas);
    $("ticker-fraudes").textContent = `${pegas}/${fraudes}`;
    $("ticker-falsos").textContent = fmtInt(falsos);
    $("ticker-valor").textContent = fmtEuroCurto(valorPego);
    $("ticker-latencia").textContent = `${tempoMedio} ms`;

    $("kpi-lat-analisadas").textContent = fmtInt(total);
    $("kpi-lat-alertas").textContent = fmtInt(alertas);
    $("kpi-lat-pegas").textContent = fmtInt(pegas);
    $("kpi-lat-passaram").textContent = fmtInt(passaram);
    $("kpi-lat-falsos").textContent = fmtInt(falsos);
    $("kpi-lat-valor").textContent = fmtEuroCurto(valorPego);
  }

  // ---------------------------------------------------------------- Feed Tape (Com histórico completo acumulado)
  function atualizarFeed() {
    const corpo = $("feed-tape");
    if (!corpo) return;
    
    // Inverte a lista para exibir as transações mais recentes no topo, mantendo todo o histórico acumulado abaixo para scroll
    const hist = [...estado.historico].reverse();
    
    if (!hist.length) {
      corpo.innerHTML = '<tr><td colspan="3" style="text-align:center; color:var(--texto-mutado);">Aguardando simulação...</td></tr>';
      return;
    }

    let html = "";
    hist.forEach((item) => {
      const eFraude = item.classeReal === 1;
      html += `<tr class="${eFraude ? 'linha-fraude' : ''}">
        <td>${item.id}</td>
        <td class="num">${fmtEuro(item.valor)}</td>
        <td class="num">${fmtScore(item.score)}</td>
      </tr>`;
    });
    corpo.innerHTML = html;
  }

  // ---------------------------------------------------------------- Canvas Radar PCA
  const canvas = $("radar-canvas");
  const ctx = canvas ? canvas.getContext("2d") : null;

  function desenharRadar() {
    if (!ctx) return;
    const w = canvas.width = canvas.parentElement.clientWidth;
    const h = canvas.height = canvas.parentElement.clientHeight || 360;
    const cx = w / 2;
    const cy = h / 2;
    const raioMax = Math.min(w, h) * 0.4;

    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = cor("--cartao-borda");
    ctx.lineWidth = 1;
    [0.3, 0.6, 0.85, 1.0].forEach((fator) => {
      ctx.beginPath();
      ctx.arc(cx, cy, raioMax * fator, 0, 2 * Math.PI);
      ctx.stroke();
    });

    const raioLimite = raioMax * 0.7;
    ctx.strokeStyle = cor("--azul-forte");
    ctx.setLineDash([4, 4]);
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(cx, cy, raioLimite, 0, 2 * Math.PI);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = cor("--ciano");
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(`limite ${fmtScore(estado.limite)}`, cx + 10, cy - raioLimite - 4);

    ctx.fillStyle = cor("--ciano");
    ctx.beginPath();
    ctx.arc(cx, cy, 3, 0, 2 * Math.PI);
    ctx.fill();
    ctx.fillText("centroide", cx + 8, cy + 3);

    const pontos = estado.historico.slice(-MAX_PONTOS_RADAR);
    pontos.forEach((p, idx) => {
      const angulo = (idx * 137.5) * (Math.PI / 180);
      const distNormalizada = Math.min(1.2, (p.score / (estado.limite * 1.5))) * raioLimite;
      const px = cx + distNormalizada * Math.cos(angulo);
      const py = cy + distNormalizada * Math.sin(angulo);

      const suspeita = p.score >= estado.limite;
      const fraude = p.classeReal === 1;

      ctx.beginPath();
      if (fraude) {
        ctx.fillStyle = cor("--rosa-fraude");
        ctx.arc(px, py, 5, 0, 2 * Math.PI);
        ctx.shadowColor = cor("--rosa-fraude");
        ctx.shadowBlur = 8;
      } else if (suspeita) {
        ctx.fillStyle = cor("--amarelo-alerta");
        ctx.arc(px, py, 4, 0, 2 * Math.PI);
        ctx.shadowBlur = 0;
      } else {
        ctx.fillStyle = cor("--ciano");
        ctx.arc(px, py, 2.5, 0, 2 * Math.PI);
        ctx.shadowBlur = 0;
      }
      ctx.fill();
      ctx.shadowBlur = 0;
    });
  }

  function atualizarTudo() {
    atualizarKPIs();
    atualizarFeed();
    desenharRadar();
  }

  // ---------------------------------------------------------------- Simulação
  async function buscarProxima() {
    if (!estado.rodando) return;
    try {
      const resposta = await fetch(`${config.urls.transacao}${estado.indice}/`);
      if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
      const item = await resposta.json();
      item.chegada = new Date().toLocaleTimeString("pt-BR");
      estado.historico.push(item);
      estado.indice = item.indice + 1;
      atualizarTudo();
    } catch (erro) {
      pausar();
      return;
    }
    if (estado.rodando) estado.timer = setTimeout(buscarProxima, 400);
  }

  function iniciar() {
    estado.rodando = true;
    $("btn-rodar").textContent = "Pausar";
    buscarProxima();
  }

  function pausar() {
    estado.rodando = false;
    clearTimeout(estado.timer);
    $("btn-rodar").textContent = estado.historico.length ? "Continuar" : "Iniciar Simulação";
  }

  $("btn-rodar").addEventListener("click", () => (estado.rodando ? pausar() : iniciar()));
  $("btn-reiniciar").addEventListener("click", () => {
    pausar();
    estado.indice = 0;
    estado.historico = [];
    $("btn-rodar").textContent = "Iniciar Simulação";
    atualizarTudo();
  });

  // ---------------------------------------------------------------- Simulador
  const teste = { original: null, atual: null, score: null };

  function montarControlesSimulador() {
    const caixa = $("controles-sim");
    if (!caixa) return;
    caixa.innerHTML = "";
    config.colunas.forEach((coluna) => {
      const faixa = config.faixas[coluna] || { min: -10, max: 10 };
      const linha = document.createElement("div");
      linha.className = "ctrl-row";

      const rotulo = document.createElement("label");
      rotulo.textContent = coluna;

      const entrada = document.createElement("input");
      entrada.type = "range";
      entrada.min = Math.min(faixa.min, teste.atual[coluna]);
      entrada.max = Math.max(faixa.max, teste.atual[coluna]);
      entrada.step = 0.01;
      entrada.value = teste.atual[coluna];

      const saida = document.createElement("output");
      saida.textContent = Number(teste.atual[coluna]).toFixed(2);

      entrada.addEventListener("input", () => {
        teste.atual[coluna] = Number(entrada.value);
        saida.textContent = Number(entrada.value).toFixed(2);
        pontuarTeste();
      });

      linha.append(rotulo, entrada, saida);
      caixa.appendChild(linha);
    });
  }

  async function pontuarTeste() {
    const resposta = await fetch(config.urls.pontuar, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": config.csrf },
      body: JSON.stringify({ transacao: teste.atual }),
    });
    const dados = await resposta.json();
    teste.score = dados.score;
    atualizarTesteSimulador();
  }

  function atualizarTesteSimulador() {
    if (teste.score === null) return;
    const suspeita = teste.score >= estado.limite;
    const badge = $("sim-badge");
    badge.textContent = suspeita ? "CRÍTICO — SUSPEITA DE FRAUDE" : "APROVADA — PADRÃO NORMAL";
    badge.className = "badge-status " + (suspeita ? "suspeita" : "aprovada");

    const numScore = $("sim-score-num");
    numScore.textContent = fmtScore(teste.score);
    numScore.className = "score-numero " + (suspeita ? "" : "normal");
  }

  async function sortearSimulador(classe) {
    const resposta = await fetch(`${config.urls.amostra}?classe=${classe}`);
    const dados = await resposta.json();
    teste.original = { ...dados.transacao };
    teste.atual = { ...dados.transacao };
    montarControlesSimulador();
    pontuarTeste();
  }

  if ($("btn-sortear-fraude-sim")) $("btn-sortear-fraude-sim").addEventListener("click", () => sortearSimulador(1));
  if ($("btn-sortear-normal-sim")) $("btn-sortear-normal-sim").addEventListener("click", () => sortearSimulador(0));

  // ---------------------------------------------------------------- Renderização e Lightbox de Gráficos Nativos
  let construtores = {};  // id do canvas -> função que devolve uma configuração nova
  let graficosAtivos = [];
  let chartModalInstancia = null;
  let chartModalId = null;

  // Configurações dos gráficos, com os dados do notebook e as cores do tema atual.
  function montarConstrutores() {
    const c = {
      eixo: cor("--texto-suave"), grade: cor("--cartao-borda"), tooltipFundo: cor("--topo-fundo"),
      tooltipTitulo: cor("--texto-forte"), ciano: cor("--ciano"), roxo: cor("--roxo-accent"),
      rosa: cor("--rosa-fraude"), neutro: cor("--texto-mutado"), apagado: cor("--trilho"),
    };
    const ESTILOS = { "LOF": { cor: c.ciano, traco: [] }, "Isolation Forest": { cor: c.roxo, traco: [4, 4] } };
    const nomes = Object.keys(ESTILOS).filter((n) => dados.modelos[n]);

    const opcoes = (tituloX, tituloY, extra = {}) => {
      const eixo = (titulo, cfg) => ({
        ticks: { color: c.eixo, font: { size: 10 } }, grid: { color: c.grade },
        title: { display: Boolean(titulo), text: titulo, color: c.eixo, font: { size: 10 } }, ...cfg,
      });
      return {
        responsive: true,
        maintainAspectRatio: false,
        locale: "pt-BR",
        indexAxis: extra.indexAxis || "x",
        interaction: { mode: "nearest", intersect: false },
        plugins: {
          legend: { labels: { color: c.eixo, font: { family: "sans-serif", size: 11 } } },
          tooltip: {
            backgroundColor: c.tooltipFundo, titleColor: c.tooltipTitulo, bodyColor: c.eixo,
            borderColor: c.grade, borderWidth: 1, callbacks: extra.tooltip || {},
          },
        },
        scales: { x: eixo(tituloX, extra.x), y: eixo(tituloY, extra.y) },
      };
    };
    const linha = (nome, label, pontos, raio) => ({
      label, data: pontos, borderColor: ESTILOS[nome].cor, backgroundColor: ESTILOS[nome].cor,
      borderWidth: 2, borderDash: ESTILOS[nome].traco, pointRadius: raio, tension: 0,
    });
    const referencia = (pontos) => ({
      label: "Aleatório", data: pontos, borderColor: c.neutro, backgroundColor: c.neutro,
      borderWidth: 1, borderDash: [2, 2], pointRadius: 0,
    });
    const pares = (xs, ys) => xs.map((x, i) => ({ x, y: ys[i] }));
    const unitario = { type: "linear", min: 0, max: 1 };
    const unitarioY = { min: 0, max: 1 };

    const curva = (tipo, chaveX, chaveY, metrica, rotulo, tituloX, tituloY, base) => () => ({
      type: "line",
      data: {
        datasets: [
          ...nomes.map((n) => linha(n, `${n} (${rotulo} ${fmtScore(dados.modelos[n][metrica])})`,
            pares(dados.curvas[n][tipo][chaveX], dados.curvas[n][tipo][chaveY]), 0)),
          referencia(base),
        ],
      },
      options: opcoes(tituloX, tituloY, {
        x: unitario, y: unitarioY,
        tooltip: {
          title: () => "",
          label: (t) => `${t.dataset.label}: (${fmtScore(t.parsed.x)}; ${fmtScore(t.parsed.y)})`,
        },
      }),
    });

    // Taxa de fraude do conjunto de apresentação: o que um modelo aleatório teria de precision.
    const m = dados.modelos[nomes[0]].matriz;
    const baseFraude = (m.tp + m.fn) / (m.tn + m.fp + m.fn + m.tp);

    const pctFatias = [...new Set(dados.fatias.map((f) => f.pct_revisado))].sort((a, b) => a - b);
    const porFatia = (metrica, tituloY) => () => ({
      type: "line",
      data: {
        labels: pctFatias.map((p) => p.toLocaleString("pt-BR") + "%"),
        datasets: nomes.map((n) => linha(n, n, pctFatias.map((p) => {
          const f = dados.fatias.find((x) => x.modelo === n && x.pct_revisado === p);
          return f ? f[metrica] : null;
        }), 3)),
      },
      options: opcoes("% das transações revisadas", tituloY, {
        y: unitarioY,
        tooltip: {
          label: (t) => {
            const f = dados.fatias.find((x) => x.modelo === t.dataset.label && x.pct_revisado === pctFatias[t.dataIndex]);
            return `${t.dataset.label}: ${fmtScore(t.parsed.y)} (${fmtInt(f.fraudes_pegas)} fraudes pegas)`;
          },
        },
      }),
    });

    const horas = dados.horario.map((h) => `${h.hora}h`);
    const taxas = dados.horario.map((h) => h.taxa_fraude_pct);
    const picos = [...taxas].sort((a, b) => b - a).slice(0, 2);

    return {
      "chart-roc": curva("roc", "fpr", "tpr", "roc_auc", "ROC AUC",
        "Taxa de falsos positivos", "Recall", [{ x: 0, y: 0 }, { x: 1, y: 1 }]),
      "chart-pr": curva("pr", "recall", "precision", "auprc", "AUPRC",
        "Recall", "Precision", [{ x: 0, y: baseFraude }, { x: 1, y: baseFraude }]),
      "chart-subconjuntos": () => ({
        type: "bar",
        data: {
          labels: dados.subconjuntos.map((s) => s.experimento),
          datasets: nomes.map((n) => ({
            label: n, data: dados.subconjuntos.map((s) => s[n]), backgroundColor: ESTILOS[n].cor,
          })),
        },
        options: opcoes("AUPRC", "", {
          indexAxis: "y", x: { min: 0 },
          // autoSkip desligado: os nomes de todos os subconjuntos precisam aparecer.
          y: { ticks: { color: c.eixo, font: { size: 10 }, autoSkip: false } },
          tooltip: { label: (t) => `${t.dataset.label}: ${fmtScore(t.parsed.x)}` },
        }),
      }),
      "chart-recall-fatia": porFatia("recall", "Recall"),
      "chart-precision-fatia": porFatia("precision", "Precision"),
      "chart-info-mutua": () => ({
        type: "bar",
        data: {
          labels: dados.ranking.map((r) => r.coluna),
          datasets: [{
            label: "Informação mútua", data: dados.ranking.map((r) => r.info_mutua),
            backgroundColor: dados.ranking.map((r) => (r.top10 ? c.ciano : c.apagado)),
          }],
        },
        options: opcoes("", "", { tooltip: { label: (t) => `Informação mútua: ${fmtCasas(t.parsed.y, 4)}` } }),
      }),
      "chart-volume-hora": () => ({
        type: "bar",
        data: { labels: horas, datasets: [{ label: "Transações", data: dados.horario.map((h) => h.transacoes), backgroundColor: c.roxo }] },
        options: opcoes("", ""),
      }),
      "chart-taxa-hora": () => ({
        type: "bar",
        data: {
          labels: horas,
          datasets: [{ label: "% de fraude", data: taxas, backgroundColor: taxas.map((t) => (picos.includes(t) ? c.rosa : c.ciano)) }],
        },
        options: opcoes("", "", { tooltip: { label: (t) => `Fraude: ${fmtCasas(t.parsed.y, 2)}%` } }),
      }),
    };
  }

  // (Re)cria todos os gráficos com as cores do tema atual.
  function criarGraficos() {
    graficosAtivos.forEach((g) => g.destroy());
    construtores = montarConstrutores();
    graficosAtivos = Object.keys(construtores).map((id) => new Chart($(id), construtores[id]()));
  }

  function abrirGraficoNoModal(chartId) {
    if (chartModalInstancia) chartModalInstancia.destroy();
    chartModalInstancia = construtores[chartId] ? new Chart($("modal-canvas"), construtores[chartId]()) : null;
    chartModalId = chartId;
  }

  function configurarModal() {
    // Configurar Cliques para Abrir no Modal
    document.querySelectorAll(".grafico-clicavel").forEach((card) => {
      card.addEventListener("click", () => {
        const canvasEl = card.querySelector("canvas");
        if (!canvasEl) return;
        const chartId = canvasEl.id;
        const titulo = card.dataset.titulo || "Visualização Gráfica";

        $("modal-titulo").textContent = titulo;
        $("modal-grafico").hidden = false;
        abrirGraficoNoModal(chartId);
      });
    });

    $("modal-fechar").addEventListener("click", () => {
      $("modal-grafico").hidden = true;
      if (chartModalInstancia) {
        chartModalInstancia.destroy();
        chartModalInstancia = null;
      }
      chartModalId = null;
    });

    $("modal-grafico").addEventListener("click", (e) => {
      if (e.target === $("modal-grafico")) {
        $("modal-fechar").click();
      }
    });
  }

  window.addEventListener("resize", desenharRadar);
  if (dados) {
    preencherResultados();
    criarGraficos();
    configurarModal();
  }
  definirLimite(config.limite);

  // Troca de tema: redesenha radar e gráficos com as novas cores.
  document.addEventListener("vigia:tema", () => {
    if (dados) criarGraficos();
    if (chartModalId) abrirGraficoNoModal(chartModalId);
    desenharRadar();
  });
})();