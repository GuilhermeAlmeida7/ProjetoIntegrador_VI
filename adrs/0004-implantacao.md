# ADR-0004: Implantação como app Django, sem banco de negócio

- **Status:** aceito
- **Data:** 2026-11-24
- **PR:** https://github.com/GuilhermeAlmeida7/ProjetoIntegrador_VI/pull/3

## Contexto

Cada integrante usa um sistema diferente e o professor precisa rodar o projeto seguindo o
README. O sistema não guarda estado de negócio: ele pontua transações que chegam pela tela e
lê o modelo e a demo de arquivos. O repositório é público, então nenhum segredo pode ser
versionado.

## Decisão

- Rodar com o servidor de desenvolvimento do Django (`python manage.py runserver`) e as
  dependências fixadas em `requirements.txt`.
- **Sem banco de dados de negócio.** O SQLite padrão do Django existe só para a infraestrutura
  do framework (sessão, admin); os dados do domínio são o pacote do modelo e os CSV.
- A `SECRET_KEY` sai de uma variável de ambiente, com um valor de desenvolvimento como
  padrão ([`settings.py`](../projetointegrador_vi/settings.py)); em repositório público não se
  versiona segredo de produção.

## Alternativas consideradas

- **Banco relacional para as transações:** descartado. Não há estado a persistir; a demo sai de
  um CSV e a pontuação é sem efeito colateral.
- **Contêiner Docker:** considerado e adiado. Para o escopo (um processo Python, rodar local),
  `requirements.txt` + `runserver` é suficiente; o `Dockerfile` pode vir depois sem alterar o
  código.
- **PaaS obrigatório (Render, Railway):** descartado. O professor avalia o repositório, não uma
  URL no ar.

## Consequências

- **Positivas:** um comando para subir; ambiente reproduzível por `requirements.txt`; nenhum
  segredo real no histórico.
- **Negativas:** o `runserver` não é servidor de produção (precisaria de Gunicorn/WhiteNoise
  para isso); o `requirements.txt` fixa versões que envelhecem.
