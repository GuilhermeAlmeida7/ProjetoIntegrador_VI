# 5. Clean Code

## Nomes claros

Nomes do domínio, em português, iguais aos que a operação usa: `pontuar`, `limite`, `suspeita`,
`DetectorDeFraude`, `OrcamentoDeRevisao`. O score cresce com a suspeita, e isso está dito no
código ([`detector.py`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L25-L28)).

## Funções pequenas, uma responsabilidade

O detector separa preparar de pontuar ([`_preparar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L54-L65) e
[`pontuar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L67-L71)); a fachada expõe funções curtas, uma por tarefa
([`ml/pontuar.py`](../ml/pontuar.py)). A view valida, pontua e responde em passos nomeados
([`api_pontuar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L160-L178)).

## Sem duplicação relevante

O pré-processamento do treino existe **uma vez**, no adaptador
([`_preparar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L54-L65)); a tela e o comando de análise chamam a mesma fachada
em vez de repetir o cálculo de score.

**Refactoring Guru:** a chamada direta ao scikit-learn dentro da view era **Inappropriate
Intimacy** (a camada web conhecia a API e o formato do modelo). A refatoração aplicou **Extract
Class** (o adaptador `DetectorSklearn`) e **Introduce Interface** (a porta `DetectorDeFraude`).

## Baixo acoplamento e alta coesão

- `ml/` não importa nada do Django; `monitor/` não importa o scikit-learn.
- cada arquivo de `ml/` trata de uma coisa: a porta e o adaptador, a estratégia, o acesso ao
  artefato e a composição.

## Comentários só para explicar o porquê

Exemplos: por que o aviso de "feature names" do sklearn é silenciado
([`detector.py`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L67-L71)) e por que a demo tem proporção aumentada de fraude
([`docs/projeto/06-decisoes-tecnicas.md`](projeto/06-decisoes-tecnicas.md), D17).

## Tratamento de erro explícito

- entrada inválida na API vira 400 com mensagem clara
  ([`api_pontuar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L160-L178));
- modelo ausente vira um erro com instrução de como gerá-lo
  ([`ModeloNaoEncontrado`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pacote.py#L18-L30));
- o health check devolve 503 quando o modelo não carrega
  ([`saude`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L192-L198)).

## Linter e formatador

- **Ferramentas:** `ruff` (lint e formatação), config versionada em
  [`pyproject.toml`](../pyproject.toml).
- **Regras ligadas além do padrão:** `E`, `F`, `I` (ordem de imports), `B` (bugbear), `UP`,
  `SIM`, `C90` (complexidade máx. 8), `RUF`.
- **Comandos:** `ruff check .` e `ruff format --check .`.

## Testes

- **Como rodar:** `pytest`.
- **O que cobrem:** a Strategy de decisão ([`test_politica.py`](../tests/test_politica.py)), a
  fachada e o adaptador ([`test_pontuar.py`](../tests/test_pontuar.py)) e a API HTTP, incluindo a
  validação de entrada e o health check ([`test_api.py`](../tests/test_api.py)).
