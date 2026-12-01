# 6. Padrões GoF

Três padrões, com o nome e a categoria como no catálogo do Refactoring Guru.

## 6.1 Adapter (estrutural)

**Problema:** o modelo é um estimador do scikit-learn, com `score_samples` e `offset_`. A tela
não deve conhecer essa API nem o formato do pacote salvo, e trocar de algoritmo não deve mexer
nas rotas.

**Código:** [`DetectorSklearn`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L34-L71), PR `refactor/porta-detector`.

```mermaid
classDiagram
  class DetectorDeFraude {
    <<interface>>
    +nome: str
    +pontuar(transacoes) Series
    +limite: float
  }
  class DetectorSklearn {
    -pacote: dict
    +pontuar(transacoes) Series
    +limite: float
    -_preparar(transacoes) DataFrame
  }
  class EstimadorSklearn {
    <<biblioteca externa>>
    +score_samples(X)
    +offset_
  }
  DetectorDeFraude <|.. DetectorSklearn
  DetectorSklearn --> EstimadorSklearn : adapta
  Fachada --> DetectorDeFraude : usa
```

**Benefício:** a conversão (DataFrame cru → score) fica num lugar só e testada; trocar de
provedor de modelo é escrever outro adaptador. **Custo:** uma classe e um nível de indireção a
mais; um campo novo do modelo só chega ao resto se o adaptador for alterado.

## 6.2 Strategy (comportamental)

**Problema:** transformar o score em "revisar ou não" é uma regra de negócio que muda sem o
modelo mudar: o limite fixo do modelo, ou um orçamento de revisão (revisar as N mais suspeitas
que a equipe consegue olhar).

**Código:** [`ml/politica.py`](../ml/politica.py), PR `feat/politica-decisao`.

```mermaid
classDiagram
  class PoliticaDeDecisao {
    <<interface>>
    +decidir(scores) Series
  }
  class LimiteFixo {
    -limite: float
    +decidir(scores) Series
  }
  class OrcamentoDeRevisao {
    -fracao: float
    +decidir(scores) Series
  }
  PoliticaDeDecisao <|.. LimiteFixo
  PoliticaDeDecisao <|.. OrcamentoDeRevisao
  Fachada --> PoliticaDeDecisao : escolhe na composição
```

**Benefício:** regra de decisão nova é uma classe nova, sem tocar no detector nem na tela; cada
uma é testável sozinha. **Custo:** mais um ponto de configuração na composição; quem lê a tela
não vê qual política está ativa sem olhar a raiz de composição.

## 6.3 Facade (estrutural)

**Problema:** pontuar envolve carregar o pacote, montar o detector, montar a política e juntar
score com decisão. A tela e os testes não deveriam conhecer essa montagem.

**Código:** [`ml/pontuar.py`](../ml/pontuar.py), PR `refactor/porta-detector`.

```mermaid
classDiagram
  class Fachada {
    <<module ml/pontuar>>
    +detector() DetectorDeFraude
    +politica_padrao() PoliticaDeDecisao
    +pontuar_transacoes(transacoes, politica) DataFrame
    +limite_decisao() float
    +carregar_demo() DataFrame
  }
  class DetectorDeFraude { <<interface>> }
  class PoliticaDeDecisao { <<interface>> }
  class Pacote {
    <<module ml/pacote>>
    +carregar_pacote() dict
  }
  Fachada --> DetectorDeFraude
  Fachada --> PoliticaDeDecisao
  Fachada --> Pacote
```

**Benefício:** a tela chama uma função (`pontuar_transacoes`) e ignora a montagem; a raiz de
composição fica num lugar único. **Custo:** a fachada precisa acompanhar a porta — um método novo
no detector que a tela queira usar passa por ela.
