# 2. Atributos de qualidade

Os três atributos mais importantes para este sistema, com os nomes da ISO/IEC 25010 (livro,
seção 2.3).

## 2.1 Adequação funcional → correção funcional

**Por que ele:** o sistema existe para pontuar fraude certo. Uma transação crua precisa passar
exatamente pelo pré-processamento do treino (scalers, PCA de Time/Amount, as 5 colunas), senão
o score sai errado sem nenhum erro aparente.

**Decisão:** o pré-processamento mora num lugar só, dentro do adaptador
([`DetectorSklearn._preparar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L54-L65)), carregado do mesmo pacote que o
treino salvou ([ADR-0002](../adrs/0002-pacote-do-modelo-e-dataset.md)).

**Medida:** a decisão de suspeita segue sempre o limite do modelo, e há teste provando a
equivalência ([`test_suspeita_segue_o_limite_do_detector`](../tests/test_pontuar.py)); a API
rejeita transação malformada com 400 ([`api_pontuar`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L160-L178)).

## 2.2 Manutenibilidade → modificabilidade e testabilidade

**Por que ele:** o modelo e a regra de decisão vão mudar (outro algoritmo, outra política), e
cada mudança dessas tem que caber num lugar só, sem tocar na tela.

**Decisão:** arquitetura de porta e adaptador
([ADR-0003](../adrs/0003-porta-deteccao-hexagonal.md)): a tela depende da porta
[`DetectorDeFraude`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/detector.py#L17-L32), e o algoritmo concreto é escolhido só na raiz
de composição ([`ml/pontuar.py`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pontuar.py#L39-L46)).

**Medida:** trocar LOF por Isolation Forest é trocar o estimador do pacote, sem alterar
`monitor/`; nos testes, um detector ou uma política são dublês de uma linha
([`tests/test_politica.py`](../tests/test_politica.py)); a suíte roda sem subir a tela em ~1,3 s
(`pytest`).

## 2.3 Eficiência de desempenho → comportamento temporal

**Por que ele:** o painel pontua transação a transação na frente do analista; se cada pontuação
demorasse, a tela travaria.

**Decisão:** o pacote do modelo é carregado uma vez e reaproveitado
([`carregar_pacote` com `lru_cache`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/ml/pacote.py#L22-L30)); a tela pede uma transação por
vez e o servidor pontua na hora.

**Medida:** o tempo de cada pontuação é medido e devolvido no campo `tempoMs`
([`api_transacao`](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L127-L145)); fica em torno de 20 ms por transação, já com
o pré-processamento.

## 2.4 Trade-off assumido

Para ganhar **correção e menos falsos alarmes** (2.1), o grupo escolheu o **LOF** em vez do
Isolation Forest ([ADR-0007](../adrs/0007-lof-modelo.md) e [ADR-0008](../adrs/0008-finalistas-pela-validacao.md)), aceitando **maior latência** e um
modelo que guarda os dados de treino. O Isolation Forest seria mais rápido e mais leve, mas teve
AUPRC de 0,580 contra 0,664 do LOF no conjunto de apresentação, com 40 falsos alarmes a mais.

Para ganhar **modificabilidade** (2.2), aceitamos **mais arquivos e uma indireção a mais**: a
porta e o adaptador em vez de a view chamar o scikit-learn direto. Uma chamada direta teria
menos código, mas acoplaria a tela à biblioteca de ML e tornaria os testes dependentes de um
modelo real.
