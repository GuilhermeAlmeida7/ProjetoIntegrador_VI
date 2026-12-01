# ADR-0008: Finalistas escolhidos pela validação na grade completa (LOF com Corr-5)

- **Status:** aceito; substitui o [ADR-0007](0007-lof-modelo.md)
- **Data:** 2026-11-29
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

O [ADR-0007](0007-lof-modelo.md) salvou o LOF com o **Top 5 da informação mútua** (MI-5) e
50 vizinhos. Esses finalistas tinham sido fixados à mão numa grade incompleta: o ranking por
correlação só tinha sido testado com 10 e 15 colunas. Ao completar a grade (Top 5, 10, 15 e 20
dos dois rankings), a melhor configuração de cada modelo na validação passou a ser outra, e
escolher à mão deixava a decisão sujeita a critério pessoal.

## Decisão

- Os finalistas passam a ser escolhidos **automaticamente pelo código**: a configuração de
  maior AUPRC na validação, entre 9 subconjuntos de colunas (MI-5 a MI-20, Corr-5 a Corr-20 e
  sem seleção) e os valores de parâmetro de cada modelo (63 configurações).
- O modelo salvo continua sendo o **LOF**, agora com o **Top 5 da correlação** (Corr-5:
  `V17`, `V14`, `V12`, `V10`, `V3`) e 50 vizinhos. A AUPRC na validação foi de 0,783, contra
  0,744 do MI-5.
- O Isolation Forest finalista passa a ser o Corr-10 com 100 árvores (0,699 na validação).

## Alternativas consideradas

- **Manter os finalistas fixos do ADR-0007:** descartado. A grade incompleta deixava de fora
  justamente a melhor configuração do LOF.
- **Trocar o finalista à mão a cada execução:** descartado. A escolha passaria a depender de
  quem roda o notebook. Com a regra no código, ela é reproduzível.

## Consequências

- **Positivas:** escolha reproduzível e explícita. No conjunto de apresentação, o LOF ficou com
  AUPRC de 0,664 contra 0,580 do Isolation Forest, pegou 73 das 95 fraudes e gerou **40 falsos
  alarmes a menos** (84 contra 124). A troca de colunas não tocou na tela: o pacote do modelo
  já leva a lista de colunas, e o adaptador ([ADR-0003](0003-porta-deteccao-hexagonal.md)) só
  aplica o que vem no pacote. O limite de decisão passou a ser 2,087.
- **Negativas:** a grade foi completada **depois** de o conjunto de apresentação ter sido usado
  uma vez com os finalistas antigos (LOF 0,665 e Isolation Forest 0,519). Isso está declarado
  no notebook por transparência. O resultado do LOF praticamente não mudou (0,665 → 0,664), mas a
  apresentação deixou de ser totalmente inédita para essa decisão.
