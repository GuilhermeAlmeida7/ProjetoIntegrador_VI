# 4. SOLID

Cada princípio com o trecho onde aparece e o efeito no código.

## S: Responsabilidade única

**Onde:** cada peça do domínio tem um motivo para mudar.
[`DetectorSklearn`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L34-L71) só pontua,
[`PoliticaDeDecisao`](../ml/politica.py) só decide o que fazer com o score,
[`pacote.py`](../ml/pacote.py) só carrega o artefato, e as views só tratam HTTP.

**Efeito:** mudar a regra de decisão não toca no detector; mudar o formato do arquivo do modelo
não toca em quem pontua. Antes da refatoração, a view fazia as três coisas.

## O: Aberto/fechado

**Onde:** adicionar a política [`OrcamentoDeRevisao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/politica.py#L32-L47) não alterou a
fachada nem o detector — bastou uma classe nova que implementa a porta
[`PoliticaDeDecisao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/politica.py#L14-L19).

**Efeito:** uma regra de decisão nova (ex.: revisar por valor em risco) é uma classe nova,
registrada na composição, sem editar o que já funciona. O comando
[`analise_limite`](../monitor/management/commands/analise_limite.py) usa a política nova sem
mexer no resto.

## L: Substituição de Liskov

**Onde:** [`LimiteFixo`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/politica.py#L22-L29) e
[`OrcamentoDeRevisao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/politica.py#L32-L47) são intercambiáveis: `pontuar_transacoes`
funciona com qualquer uma ([`ml/pontuar.py`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pontuar.py#L54-L65)). O mesmo vale para o
detector: `DetectorSklearn` serve para LOF ou Isolation Forest sob a mesma porta.

**Efeito:** o [teste da política](../tests/test_politica.py) troca a estratégia sem que o
chamador perceba, e o teste de pontuação não sabe qual algoritmo está por baixo.

## I: Segregação de interfaces

**Onde:** as portas são mínimas. [`DetectorDeFraude`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L17-L32) tem `pontuar`,
`limite` e `nome`; [`PoliticaDeDecisao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/politica.py#L14-L19) tem um método só, `decidir`.

**Efeito:** quem implementa uma estratégia precisa escrever uma função de uma linha; quem
depende do detector não enxerga nada do scikit-learn.

## D: Inversão de dependência

**Onde:** a tela e a fachada dependem das **interfaces**; a classe concreta é instanciada só na
raiz de composição ([`detector()` e `politica_padrao()`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pontuar.py#L39-L46)).

**Efeito:** a troca de Isolation Forest para LOF ([ADR-0007](../adrs/0007-lof-modelo.md)) não
alterou `monitor/`. O `monitor` nunca importa o scikit-learn; quem conhece a biblioteca é só o
adaptador.
