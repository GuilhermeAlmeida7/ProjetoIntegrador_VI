# ADR-0005: AUPRC como métrica de escolha, não a acurácia

- **Status:** aceito
- **Data:** 2026-11-10
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/1

## Contexto

Apenas 0,17% das transações são fraude. Com esse desbalanceamento, um modelo que chuta "tudo
normal" acerta 99,8% — e não pega nenhuma fraude. A métrica usada para comparar as 49
configurações de modelo decide qual modelo vai para a aplicação, então ela precisa refletir o
que importa: pegar fraude sem afogar a equipe em falsos alarmes.

## Decisão

Escolher modelos e configurações pela **AUPRC** (área sob a curva precision-recall). A acurácia
não entra na decisão; precision, recall, F1 e ROC AUC são reportados como apoio.

## Alternativas consideradas

- **Acurácia:** descartada. Enganosa com 0,17% de fraude; premia o modelo que ignora fraude.
- **ROC AUC:** descartada como métrica principal. Pouco sensível a falsos alarmes quando as
  transações normais dominam; a curva fica otimista.
- **F1:** descartada como métrica de escolha. Depende de um limite fixado; a AUPRC resume o
  desempenho em todos os limites de uma vez.

## Consequências

- **Positivas:** a comparação entre modelos reflete o custo real (fraude perdida × falso
  alarme); a decisão de qual modelo salvar ([ADR-0007](0007-lof-modelo.md)) fica baseada na
  métrica certa.
- **Negativas:** AUPRC é menos intuitiva de explicar que acurácia para quem é de fora; exige
  cuidado ao comunicar o resultado para a banca.
