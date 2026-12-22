# autotech-ga4

[![Testes](https://github.com/Gleidisonjr/autotech-ga4-gcp-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Gleidisonjr/autotech-ga4-gcp-analytics/actions/workflows/ci.yml)

**[Abrir o painel](https://gleidisonjr.github.io/autotech-ga4-gcp-analytics/)** · [Plano de mensuração](docs/02_plano_mensuracao_ga4.md) · [Modelagem](docs/05_modelagem.md) · [Indicadores](docs/06_kpis_metricas.md) · [Guia dos dados](data/README.md)

Do clique ao contrato em uma empresa B2B fictícia de tecnologia para frotas. O projeto parte de eventos no **formato da
exportação do GA4 para o BigQuery**, junta com CRM e custo de mídia e responde: onde as pessoas saem do funil, qual canal
merece o crédito e quanto custa um contrato.

[![Abertura do painel: o funil como uma estrada, da sessão ao contrato](site/painel.png)](https://gleidisonjr.github.io/autotech-ga4-gcp-analytics/)

## O que o painel mostra

- **O funil inteiro**, de 67 mil sessões a 130 contratos, com a taxa de passagem entre as etapas.
- **Três regras de atribuição lado a lado.** Em 37% dos leads, o canal da primeira visita não é o da última. Pela primeira
  visita, o Google Ads fica com 40 contratos; pelo último clique, com 22.
- **Custo por contrato** de cada canal pago, que muda conforme a regra escolhida.
- **Tempo até fechar**: mediana de 24 dias para empresas pequenas e de 58 para as grandes.
- **O que ficou fora da conta**: duplicados, tráfego interno e eventos sem sessão.

Os números vêm de dados fictícios. Eles mostram o método, não o mercado.

## O que o projeto resolve do GA4

| Situação na exportação | Onde é tratada |
|---|---|
| Parâmetros em lista (`event_params`) | Macros `param_texto` e `param_inteiro`, em [`macros/ga4.sql`](autotech_dbt/macros/ga4.sql) |
| `traffic_source` é a origem do primeiro acesso, não da sessão | Origem da sessão calculada em [`int_sessoes`](autotech_dbt/models/intermediario/int_sessoes.sql) |
| `user_id` só existe depois do cadastro | Cookie ligado à pessoa em [`int_identidades`](autotech_dbt/models/intermediario/int_identidades.sql) |
| Eventos duplicados, tráfego interno e eventos sem sessão | [`stg_ga4__eventos`](autotech_dbt/models/staging/stg_ga4__eventos.sql), com contagem no painel |
| Sessão que atravessa a meia-noite | Sessão montada por usuário e `ga_session_id`, não por dia |

## Como funciona

```mermaid
flowchart LR
  A[Gerador<br>formato GA4] --> B[(DuckDB)]
  B -->|dbt: 13 modelos, 40 testes| C[Marts]
  C --> D[Painel]
```

| Etapa | Onde | O que faz |
|---|---|---|
| Coleta planejada | [`docs/`](docs/) | Plano de mensuração, taxonomia de eventos e roteiro de conferência no GTM |
| Dados | [`gerador/`](gerador/) | Cria um ano de eventos, leads, contratos e custos, sempre iguais a cada execução |
| Carga | [`pipeline/carga.py`](pipeline/carga.py) | Copia os arquivos para o DuckDB sem transformar |
| Modelos | [`autotech_dbt/`](autotech_dbt/) | Sessões, identidade, pontos de contato, atribuição e marts |
| Perguntas | [`analises/`](analises/) | Quatro consultas de negócio prontas |
| Painel | [`site/`](site/) | Página em HTML, CSS e JavaScript, sem framework |

A cada mudança, o GitHub roda tudo de novo. O painel só é publicado se os testes passarem.

## Rodar no seu computador

Precisa de Python 3.11 ou mais novo. No Windows, troque `source .venv/bin/activate` por `.venv\Scripts\activate`.

```bash
git clone https://github.com/Gleidisonjr/autotech-ga4-gcp-analytics.git
cd autotech-ga4-gcp-analytics
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python gerador/gera_dados.py
python pipeline/carga.py
cd autotech_dbt && dbt build --profiles-dir . && cd ..
python pipeline/exporta_painel.py
python -m http.server -d site      # abra http://localhost:8000
```

O `dbt build` mostra dois avisos esperados: eventos duplicados e eventos sem sessão. Estão explicados no [guia dos dados](data/README.md).

## Limites

- Os dados são fictícios e os padrões foram escolhidos no gerador.
- O custo por contrato considera só mídia paga.
- O projeto roda em DuckDB. O formato dos eventos é o da exportação do GA4, mas os modelos não foram executados no BigQuery.

## Primeira versão

A primeira versão, de fevereiro de 2026, rodou no BigQuery com Looker Studio e está preservada em [`nuvem/`](nuvem/),
com os scripts SQL, a carga e as capturas de tela.

## Autor

**Gleidison Jr** · [LinkedIn](https://www.linkedin.com/in/gleidisonjr/) · [GitHub](https://github.com/Gleidisonjr)

Código sob licença [MIT](LICENSE). Fonte Overpass sob a [SIL OFL](site/fontes/LICENCA.txt).
