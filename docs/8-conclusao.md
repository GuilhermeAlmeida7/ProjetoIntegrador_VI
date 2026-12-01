# 8. Conclusão

## O que funcionou

- A **porta e o adaptador** pagaram o custo: trocar o modelo de Isolation Forest para LOF
  ([ADR-0006](../adrs/0006-isolation-forest-modelo.md) → [ADR-0007](../adrs/0007-lof-modelo.md))
  não tocou na tela, porque os dois algoritmos atendem a mesma porta. O retreino do
  [ADR-0008](../adrs/0008-finalistas-pela-validacao.md), que trocou as colunas do modelo, também não.
- Escrever a decisão como **Strategy** deu de graça a análise por orçamento de revisão
  (`python manage.py analise_limite`), que mostra quantas fraudes a equipe pega para cada fatia
  de transações revisadas.
- O **linter e os testes** pegaram problemas reais, inclusive um bug que impedia o app de subir
  (o `settings.py` listava um app `login` inexistente).

## O que não funcionou de primeira

- A primeira comparação de modelos usou os **parâmetros padrão** do scikit-learn e concluiu
  errado (Isolation Forest venceria). Ajustar o número de vizinhos do LOF e remover duplicadas
  inverteu o resultado — a causa da substituição do [ADR-0006](../adrs/0006-isolation-forest-modelo.md).
- A **grade de seleção de colunas** foi completada depois de o conjunto de apresentação já ter
  sido usado uma vez. O resultado do LOF quase não mudou (0,665 → 0,664), mas a apresentação deixou
  de ser totalmente inédita para essa escolha. Está declarado no notebook e no
  [ADR-0008](../adrs/0008-finalistas-pela-validacao.md).
- O **PCA de Time/Amount** com só duas colunas quase não muda o resultado (as componentes
  explicam 50,6% e 49,4% da variância); na prática equivale a padronizar. Manteve-se pelo padrão
  pedido, mas é um passo de efeito pequeno.

## O que faríamos diferente

- Empacotar em **Docker** para o professor rodar com um comando só, sem instalar dependências.
- **Log assíncrono** e métricas em série temporal se o volume crescer (hoje o log é síncrono).
- Testar um **classificador supervisionado** como linha de base, usado só para avaliação, para
  medir quanto se perde ao não depender de exemplos de fraude.

## Referências

- ABREU, Douglas Henrique Siqueira. *Estilos Arquiteturais de Software: guia de consulta*. 2026.
  (livro da disciplina)
- SHVETS, Alexander. *Refactoring Guru: Design Patterns e Refactoring*. 2014–2026.
  <https://refactoring.guru>
- ISO/IEC 25010:2023. *Systems and software engineering — Product quality model*.
  <https://www.iso.org/standard/78176.html>
- BROWN, Simon. *The C4 model for visualising software architecture*. <https://c4model.com>
- NYGARD, Michael. *Documenting Architecture Decisions*. 2011.
- scikit-learn: <https://scikit-learn.org> · Django: <https://www.djangoproject.com> ·
  ruff: <https://docs.astral.sh/ruff/> · pytest: <https://docs.pytest.org>
- BREUNIG et al. *LOF: Identifying Density-Based Local Outliers*. ACM SIGMOD, 2000.
- LIU, TING, ZHOU. *Isolation Forest*. IEEE ICDM, 2008.
- Base: *Credit Card Fraud Detection* (ULB / Kaggle).
