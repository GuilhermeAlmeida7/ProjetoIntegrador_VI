# ADR-0002: Artefato do modelo como pacote joblib e dataset fora do Git

- **Status:** aceito
- **Data:** 2026-11-20
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

Uma transação nova chega crua: `Time`, `V1`–`V28`, `Amount`. Para o modelo pontuar, ela
precisa passar pelas **mesmas** transformações do treino (padronização e PCA de Time/Amount,
scaler geral e a lista exata de colunas selecionadas). Sem isso, o modelo recebe números em
outra escala e devolve score errado sem nenhum erro aparente. Além disso, a base
`creditcard.csv` (Kaggle/ULB) tem ~150 MB e não deve ir para o repositório.

## Decisão

- O treino salva em `modelos/modelo_fraude.joblib` um **pacote** (dicionário): o estimador, o
  scaler e o PCA de Time/Amount, o scaler geral e a lista de colunas.
- A pontuação carrega esse pacote e aplica as mesmas etapas ([`ml/pacote.py`](../ml/pacote.py),
  [`ml/detector.py`](../ml/detector.py)).
- A base de dados fica **fora do Git** (`data/*` no `.gitignore`); só o recorte compactado
  `data/creditcard.zip` e a demo (`demo/transacoes_demo.csv`) são versionados.

## Alternativas consideradas

- **Salvar só o estimador:** descartado. A transação crua chegaria sem as transformações e o
  score sairia errado silenciosamente.
- **`sklearn.pipeline.Pipeline`:** viável, mas a transformação de Time/Amount em V29/V30 não é
  um passo padrão do scikit-learn; o dicionário deixa cada peça visível e testável.
- **Versionar o dataset inteiro:** descartado pelo tamanho e por ser um dado público, baixável
  da fonte.

## Consequências

- **Positivas:** uma transação nova é pontuada com exatamente o pré-processamento do treino; o
  repositório fica leve; trocar o modelo é regerar um arquivo.
- **Negativas:** o `.joblib` é um binário versionado (diffs não legíveis); quem clona precisa
  baixar a base para re-treinar, e o pacote depende da versão do scikit-learn que o gerou.
