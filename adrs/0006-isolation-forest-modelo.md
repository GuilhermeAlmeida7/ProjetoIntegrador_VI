# ADR-0006: Isolation Forest como modelo da aplicação

- **Status:** substituído pelo [ADR-0007](0007-lof-modelo.md)
- **Data:** 2026-11-12
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

Na primeira rodada de experimentos (notebook `02_modelagem`), os dois detectores foram
comparados com os parâmetros padrão do scikit-learn. O LOF, com `n_neighbors=20` e sem remover
duplicadas por subconjunto de colunas, foi muito mal: AUPRC de 0,08 a 0,14 nos subconjuntos com
seleção, contra ~0,68 do Isolation Forest. O Isolation Forest ainda é mais rápido e não guarda
os dados de treino, o que é melhor para pontuar em tempo real.

## Decisão

Usar o **Isolation Forest** (MI-10, 200 árvores) como modelo salvo da aplicação.

## Alternativas consideradas

- **LOF:** descartado nesta rodada pelo resultado ruim com os parâmetros padrão.
- **Classificador supervisionado:** fora de escopo; o projeto é de detecção de anomalia
  (treina só com transações normais).

## Consequências

- **Positivas:** rápido, leve, não guarda os dados de treino.
- **Negativas:** a comparação foi feita com o LOF nos parâmetros padrão. Como mostrou o
  [ADR-0007](0007-lof-modelo.md), isso levou à conclusão errada: ajustar vizinhos e remover
  duplicadas inverteu o resultado. Este ADR foi **substituído**.
