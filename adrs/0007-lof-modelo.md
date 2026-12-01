# ADR-0007: LocalOutlierFactor como modelo da aplicação

- **Status:** substituído pelo [ADR-0008](0008-finalistas-pela-validacao.md) (substituía o [ADR-0006](0006-isolation-forest-modelo.md))
- **Data:** 2026-11-16
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

O [ADR-0006](0006-isolation-forest-modelo.md) escolheu o Isolation Forest comparando os modelos
com os parâmetros padrão. Duas correções mudaram o quadro: remover as duplicadas do treino em
cada subconjunto de colunas e testar o LOF com 50 e 100 vizinhos (antes só 20). Com isso o LOF
passou a vencer em **todos os sete subconjuntos** de colunas na validação.

## Decisão

Salvar o **LocalOutlierFactor** (MI-5, 50 vizinhos, `novelty=True`, `contamination=0,00167`)
como modelo da aplicação ([`modelos/modelo_fraude.joblib`](../modelos)). O Adaptador
([ADR-0003](0003-porta-deteccao-hexagonal.md)) atende os dois algoritmos pela mesma porta, então
a troca não tocou na tela.

## Alternativas consideradas

- **Manter o Isolation Forest:** descartado. No conjunto de apresentação (inédito), AUPRC de
  0,665 do LOF contra 0,519 do Isolation Forest, com 36 falsos alarmes a menos e vantagem nos
  quatro conjuntos.
- **LOF MI-10 em vez de MI-5:** empate prático (0,74–0,75); MI-5 é mais simples, mais rápido e
  deixa a aba "Testar transação" com 5 controles em vez de 10.

## Consequências

- **Positivas:** melhor AUPRC e menos falsos alarmes; pega 73 das 95 fraudes do conjunto de
  apresentação; latência (~20 ms/transação com pré-processamento) aceitável para a tela.
- **Negativas:** o LOF guarda os dados de treino (modelo maior) e é mais lento que o Isolation
  Forest. **Lição registrada:** comparar modelos com parâmetros padrão pode levar à conclusão
  errada — a causa da substituição deste ADR.
