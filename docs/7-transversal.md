# 7. Padrão transversal

## Observabilidade: registros de suspeitas, métricas e health check (livro, 18.5)

**Por que este sistema precisa:** quem opera o monitor precisa saber se ele está no ar e se o
modelo carregou, e precisa de rastro das transações que o sistema marcou como suspeitas. O
painel ainda mostra o desempenho do modelo (precision, recall, AUPRC) para a análise.

**Onde está:**

- **Health check** em `GET /health/` ([`saude`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L192-L198)): devolve
  `status`, o nome do modelo e o limite, ou 503 se o modelo não carregar. É o ponto que um
  orquestrador consulta para saber se a aplicação está sã.
- **Registro de suspeitas:** a API emite uma mensagem no nível INFO com o score e o limite
  quando a transação é marcada como suspeita ([`api_pontuar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L171-L178)).
- **Métrica de latência:** o tempo de cada pontuação é medido e devolvido no campo `tempoMs`
  ([`api_transacao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L127-L145)), e aparece na tela.
- **Métricas do modelo:** precision, recall, F1, AUPRC e ROC AUC do conjunto de apresentação,
  lidas de `resultados/painel.json` e mostradas no painel
  ([`_carregar_dados_painel`](../monitor/views.py)).

Exemplo de linha de log:

```
transacao suspeita score=3.812 limite=2.087
```

**O que ficou de fora, de propósito:** métricas agregadas em série temporal (Prometheus) e
rastreamento distribuído (18.6). Com um processo só e volume de demonstração, o health check e o registro de suspeitas atendem à demonstração.
