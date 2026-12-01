# ADR-0001: Monolito modular com Django

- **Status:** aceito
- **Data:** 2026-11-20
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

O sistema serve um modelo de detecção de fraude numa tela web: recebe uma transação,
pontua na hora e mostra o resultado. O modelo é Python (scikit-learn), o grupo tem cinco
pessoas e um semestre, e não há requisito de escalar partes separadamente. A pontuação e a
tela precisam estar no mesmo processo para a demonstração medir o tempo de resposta real.

## Decisão

Uma única aplicação Django implantada como uma unidade, dividida em dois módulos com
fronteiras explícitas: `ml` (domínio da detecção: detector, política, pacote do modelo) e
`monitor` (app Django com as rotas e a tela). A comunicação entre eles é por chamada de
função em processo. O estilo segue o **Monolito modular** do livro (cap. 6).

## Alternativas consideradas

- **Microsserviços** (um serviço de modelo, outro de tela): descartado. Separaria por rede
  duas partes que sempre mudam juntas, com custo de operação que o grupo não precisa nem
  conseguiria manter (cap. 9, seção 9.6 "Quando evitar").
- **Serverless** (uma função por rota): descartado. A partida a frio carregaria o modelo a
  cada chamada e perderia o cache em memória entre execuções (cap. 12).

## Consequências

- **Positivas:** uma implantação, um processo, pontuação em memória sem latência de rede;
  testes de ponta a ponta rodam sem serviços externos; atende "Quando adotar" do cap. 6
  (equipe pequena, um domínio, consistência em processo).
- **Negativas:** escala só como um todo e um erro grave derruba tudo. Aceitável para o volume
  de uma demonstração; a disciplina das fronteiras entre `ml` e `monitor` depende de revisão
  de código e da porta do [ADR-0003](0003-porta-deteccao-hexagonal.md).
