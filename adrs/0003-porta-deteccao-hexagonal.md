# ADR-0003: Fronteira de domínio por porta (Ports and Adapters)

- **Status:** aceito
- **Data:** 2026-11-24
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/3

## Contexto

Na primeira versão, a view do `monitor` chamava o scikit-learn direto: carregava o `.joblib`,
montava as colunas e chamava `score_samples`. A camada web conhecia o formato do modelo e a
biblioteca de ML. Trocar de algoritmo, ou testar a tela sem carregar um modelo real, exigiria
mexer na view. O livro trata isso no cap. 7 (Hexagonal — Ports and Adapters).

## Decisão

- Uma **porta** no domínio, [`DetectorDeFraude`](../ml/detector.py), com `pontuar(transacoes)`
  e `limite`.
- Um **adaptador**, [`DetectorSklearn`](../ml/detector.py), que traduz um estimador de anomalia
  do scikit-learn (LOF, Isolation Forest) para essa porta.
- Uma **estratégia** de decisão à parte, [`PoliticaDeDecisao`](../ml/politica.py), que
  transforma score em "revisar ou não" ([ADR-0005](0005-auprc-metrica.md) e
  [GoF: Strategy](../docs/6-gof.md)).
- A **raiz de composição** em [`ml/pontuar.py`](../ml/pontuar.py) é o único lugar que escolhe o
  algoritmo concreto e a política. O `monitor` depende só da fachada, não do scikit-learn.

## Alternativas consideradas

- **Manter a chamada direta ao scikit-learn na view:** descartado. Acopla a camada web à
  biblioteca de ML e ao formato do pacote; os testes passariam a exigir um modelo real.
- **Camadas tradicionais (view → service → repository) com o estimador exposto:** descartado. O
  serviço ainda dependeria do scikit-learn; a porta isola melhor a troca de modelo.

## Consequências

- **Positivas:** trocar LOF por outro detector muda um adaptador, não a tela; a política de
  decisão é testável sozinha; os testes usam dublês de uma linha (inversão de dependência,
  [docs/4-solid.md](../docs/4-solid.md)).
- **Negativas:** mais um nível de indireção (porta + adaptador) que a chamada direta; quem chega
  ao projeto precisa entender a regra de dependência `monitor → ml`, nunca o contrário.
