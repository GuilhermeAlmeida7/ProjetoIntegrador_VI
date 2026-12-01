# 3. Arquitetura

## 3.1 Plano macro: monolito modular

O sistema é **uma aplicação Django implantada como uma unidade**, dividida em dois módulos com
fronteiras explícitas: `ml` (domínio da detecção) e `monitor` (tela e rotas)
([ADR-0001](../adrs/0001-monolito-modular-django.md)). É o estilo **Monolito modular** do livro
(cap. 6).

Justificativa pelas seções do capítulo do estilo:

- **Quando adotar (6.5):** equipe pequena (5 pessoas), um domínio só, nenhuma necessidade de
  escalar partes separadamente, e pontuação que precisa estar no mesmo processo da tela para
  medir o tempo de resposta real.
- **Quando evitar (6.6):** quando times diferentes precisam implantar partes de forma
  independente, ou quando partes têm carga muito diferente. Nada disso vale aqui.
- **Custo real (6.7):** escala só como um todo e uma falha grave derruba tudo. Aceitável para o
  volume de uma demonstração.

### Estilos considerados e descartados

| Estilo | Motivo do descarte |
| --- | --- |
| Microsserviços (cap. 9) | Separaria por rede o modelo e a tela, que sempre mudam juntos; custo de operação sem ganho para o volume. |
| Serverless (cap. 12) | Partida a frio carregaria o modelo a cada chamada e perderia o cache em memória entre execuções. |

## 3.2 Plano interno: Ports and Adapters (hexagonal)

[ADR-0003](../adrs/0003-porta-deteccao-hexagonal.md), livro cap. 7. As dependências apontam
sempre para dentro: `monitor → ml`, nunca o contrário.

```mermaid
flowchart LR
  subgraph monitor["monitor (adaptador de entrada)"]
    views["views.py e urls.py"]
  end
  subgraph ml["ml (domínio e composição)"]
    fachada["pontuar.py (fachada e raiz de composição)"]
    porta["DetectorDeFraude (porta)"]
    politica["PoliticaDeDecisao (porta Strategy)"]
    adaptador["DetectorSklearn (adaptador)"]
    pacote["pacote.py (acesso ao joblib)"]
  end
  arquivo["modelo_fraude.joblib"]

  views -->|chamada| fachada
  fachada -->|chamada| porta
  fachada -->|chamada| politica
  adaptador -. implementa .-> porta
  fachada -->|compõe| adaptador
  adaptador -->|chamada| pacote
  pacote -->|arquivo| arquivo
```

| Parte | Pasta/arquivo |
| --- | --- |
| Adaptador de entrada (HTTP) | [`monitor/`](../monitor) |
| Porta do domínio | [`DetectorDeFraude`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L17-L32) |
| Adaptador de saída (modelo) | [`DetectorSklearn`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L34-L71) |
| Estratégia de decisão | [`ml/politica.py`](../ml/politica.py) |
| Raiz de composição | [`ml/pontuar.py`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pontuar.py#L39-L46) |
| Acesso ao artefato | [`ml/pacote.py`](../ml/pacote.py) |

Prova da regra de dependência: nenhum arquivo de `ml/` importa de `monitor`, e a escolha do
algoritmo concreto aparece só na raiz de composição. Para conferir:

```bash
grep -rn "import monitor\|from monitor" ml/   # nada
```

## 3.3 C4: contexto

```mermaid
C4Context
  title Contexto do sistema Monitor de Fraude
  Person(analista, "Analista de fraude", "Acompanha transações e revisa as suspeitas")
  System(monitor, "Monitor de Fraude", "Pontua transações e mostra o resultado no painel")
  System_Ext(base, "Base de transações", "Credit Card Fraud (Kaggle/ULB), usada no treino offline")
  Rel(analista, monitor, "usa", "HTTP / navegador")
  Rel(base, monitor, "treina o modelo", "offline, notebook")
```

## 3.4 C4: contêineres

```mermaid
C4Container
  title Contêineres do sistema Monitor de Fraude
  Person(analista, "Analista de fraude")
  System_Boundary(sis, "Monitor de Fraude") {
    Container(web, "Painel e API", "Django 5, Python 3.12", "Rotas, tela e pontuação em processo")
    ContainerDb(modelo, "Pacote do modelo", "joblib", "LOF e as transformações aprendidas no treino")
  }
  Rel(analista, web, "usa", "HTTP / JSON")
  Rel(web, modelo, "carrega e pontua", "arquivo")
```

## 3.5 C4: componentes da API

```mermaid
C4Component
  title Componentes do contêiner Painel e API
  Person(analista, "Analista de fraude")
  Container_Boundary(web, "Painel e API") {
    Component(views, "Rotas e views", "monitor/views.py")
    Component(fachada, "Fachada de pontuação", "ml/pontuar.py (raiz de composição)")
    Component(detector, "Detector de fraude", "ml/detector.py (porta e adaptador sklearn)")
    Component(politica, "Política de decisão", "ml/politica.py (Strategy)")
    Component(pacote, "Acesso ao pacote", "ml/pacote.py")
  }
  ContainerDb(arquivo, "modelo_fraude.joblib", "joblib")
  Rel(analista, views, "chamada", "HTTP / JSON")
  Rel(views, fachada, "chamada")
  Rel(fachada, detector, "chamada")
  Rel(fachada, politica, "chamada")
  Rel(detector, pacote, "chamada")
  Rel(pacote, arquivo, "lê", "arquivo")
```

## 3.6 Sequência: pontuar uma transação

```mermaid
sequenceDiagram
  actor N as Navegador
  participant R as Rotas (api_transacao)
  participant F as Fachada (pontuar)
  participant D as DetectorSklearn
  participant M as Modelo (joblib)
  participant P as PoliticaDeDecisao

  N->>R: GET /api/transacao/{n}
  R->>F: pontuar_transacoes(transacao)
  F->>D: pontuar(transacao)
  D->>D: _preparar (scalers, PCA, colunas)
  D->>M: score_samples
  M-->>D: score bruto
  D-->>F: score
  F->>P: decidir(score)
  P-->>F: suspeita (sim/não)
  F-->>R: score e suspeita
  R-->>N: 200 JSON (id, hora, valor, score, tempoMs)
```

As fontes destes diagramas também estão em [`diagrams/`](../diagrams), com os modelos C4 em
Mermaid do Apêndice B.4 do livro.
