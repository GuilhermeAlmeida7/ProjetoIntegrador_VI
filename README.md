# Monitor de Fraude

Detecção de fraude em cartão de crédito por detecção de anomalia (Local Outlier Factor), com um
painel Django que pontua transações em tempo real e mostra cada decisão.

Projeto Integrador VI, com a camada de **Arquitetura e Padrões de Software** (Sistemas de
Informação, PUC-Campinas, 2026-2).

## Integrantes

| Nome | RA |
| --- | --- |
| Eduardo Sanvido Apolinario | 24013995 |
| Guilherme Lopes de Almeida | 24017565 |
| Laura Nogueira Pereira | 24013968 |
| Matheus Felis Lino | 24007502 |
| Nando Balzaneli Porzia | 24014674 |

## Como rodar

Requer Python 3.12 ou mais novo.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate       # tabelas internas do Django (sessão, admin)
python manage.py runserver
```

O painel abre em <http://localhost:8000>. O modelo já vem treinado em
`modelos/modelo_fraude.joblib`.

### Como atualizar o modelo e os resultados

O notebook `notebooks/03_analise_completa.ipynb` é a única fonte dos números da aba
"Resultados do modelo". Nenhum deles é digitado no HTML ou no JavaScript.

1. Com o ambiente do `requirements.txt`, rode o notebook **inteiro**, a partir da pasta `notebooks/`
   (leva alguns minutos).
2. Ele grava `modelos/modelo_fraude.joblib`, `demo/transacoes_demo.csv` e a pasta `resultados/`
   (CSVs, imagens e `painel.json`). Se rodou em outra máquina, copie **todos** esses arquivos juntos:
   o modelo e o `painel.json` precisam ser da mesma execução.
3. Reinicie o servidor, para carregar o modelo novo.

Sem o `resultados/painel.json`, a aba mostra um aviso e o resto da tela continua funcionando.

### Endpoints

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/` | Painel (abas Ao vivo, Testar transação e Resultados) |
| GET | `/api/transacao/<n>/` | Pontua a transação N da demo |
| GET | `/api/amostra/?classe=1` | Sorteia uma transação (fraude ou normal) |
| POST | `/api/pontuar/` | Pontua uma transação enviada (`{"transacao": {...}}`) |
| GET | `/health/` | Saúde da API e modelo carregado |

### Análise por orçamento de revisão

```bash
python manage.py analise_limite --fracoes 0.005 0.01 0.02 0.05
```

## Qualidade

```bash
pip install ruff pytest pytest-django
ruff check .            # linter
ruff format --check .   # formatação
pytest -q               # testes
```

Os mesmos passos rodam no GitHub Actions em todo PR ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

## Documentação

A camada desta disciplina está em [`docs/`](docs/README.md): contexto, atributos de qualidade,
arquitetura (C4 e sequência), SOLID, Clean Code, padrões GoF e observabilidade, mais os
[ADRs](adrs/) e os [diagramas](diagrams/). A documentação de ML do projeto (modelo, métricas,
experimentos) está em [`docs/projeto/`](docs/projeto/README.md).

## Estrutura

```
ml/          domínio da detecção: porta, adaptador sklearn, política (Strategy), fachada
monitor/     app Django: rotas, views, tela e comando de análise
projetointegrador_vi/  configuração do projeto Django
modelos/     pacote do modelo treinado (joblib)
demo/        transações da demonstração
notebooks/   EDA e experimentos
docs/, adrs/, diagrams/   documentação da disciplina
tests/       testes automatizados (pytest)
```

## Como contribuir

- O `main` é protegido: toda mudança entra por pull request revisado por outro integrante.
- Um ramo por mudança: `feat/...`, `fix/...`, `refactor/...`, `docs/...`.
- Mensagens no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/).
- Estratégia de merge única (merge commit) em todos os PRs.
