# 1. Contexto

## Problema

Fraude em cartão de crédito é rara (0,17% das transações) e muda de forma: um tipo de fraude
nunca visto não se parece com os antigos. Treinar um classificador com as fraudes conhecidas
aprende o padrão delas e erra nas novas. O **Monitor de Fraude** usa detecção de anomalia
(aprende só o comportamento normal) e marca para revisão o que foge dele, mostrando cada
decisão numa tela ao vivo.

**Para quem:** o analista de fraude, que acompanha as transações chegando e revisa as
suspeitas; e a operação, que precisa saber se o serviço está no ar e pontuando.

## Escopo

**Entra:**

- pontuação de uma transação crua (`Time`, `V1`–`V28`, `Amount`) pelo modelo salvo;
- painel ao vivo que pontua transação a transação e mede o tempo de resposta;
- ajuste do limite de decisão na tela e análise por orçamento de revisão;
- health check e log das suspeitas para observabilidade.

**Fica de fora:** ingestão real de transações de um provedor, autenticação, banco de
transações, re-treino do modelo em produção e a investigação da fraude depois de detectada.

## É o Projeto Integrador: o que já existia e o que mudou

O projeto é o PI VI do grupo. **Já existia:** o pipeline de ML (EDA, experimentos, modelo LOF
salvo) e o painel Django, documentados em [`docs/projeto/`](projeto/README.md).

**O que mudou por causa desta disciplina:**

- uma fronteira de domínio por **porta e adaptador** entre a tela e o modelo
  ([ADR-0003](../adrs/0003-porta-deteccao-hexagonal.md), [`ml/detector.py`](../ml/detector.py));
- a regra de decisão virou uma **estratégia** trocável ([`ml/politica.py`](../ml/politica.py));
- as decisões viraram **ADRs** no formato do livro ([`adrs/`](../adrs/));
- configuração do [Ruff](../pyproject.toml), [testes](../tests/) e pontos de observabilidade com [health check](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L192-L198) e [registro de suspeitas na API](https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/blob/80a8efe87ca3f6e723e663f8e91345cb5cfab0ac/monitor/views.py#L171-L178);
- um bug que impedia o app de subir foi corrigido (o `settings.py` listava um app `login`
  inexistente).

## Por que não é um CRUD

As regras que dão espaço aos conceitos da disciplina:

- uma transação crua precisa passar pelo **mesmo** pré-processamento do treino, ou o score sai
  errado sem erro aparente;
- o detector (modelo) e a política de decisão mudam por motivos diferentes e em ritmos
  diferentes;
- o modelo de detecção pode ser trocado (LOF, Isolation Forest) sem mexer na tela;
- o que conta como "suspeita" depende de uma política de negócio (limite fixo ou orçamento de
  revisão).
