# Modelagem

```mermaid
flowchart LR
  A[events_AAAAMMDD<br>leads, contratos, custos] --> B[bruto]
  B --> C[staging]
  C --> D[intermediário]
  D --> E[marts]
  E --> F[painel]
```

| Camada | Modelos | O que faz |
|--------|---------|-----------|
| bruto | `ga4_eventos`, `crm_leads`, `crm_contratos`, `midia_custos` | Cópia fiel dos arquivos, carregada por `pipeline/carga.py` |
| staging | `stg_ga4__eventos`, `stg_crm__leads`, `stg_crm__contratos`, `stg_midia__custos` | Remove eventos duplicados, abre `event_params` em colunas, marca tráfego interno, padroniza nomes e datas |
| intermediário | `int_sessoes`, `int_identidades`, `int_pontos_de_contato` | Monta sessões e a origem de cada uma, liga cookie e pessoa, lista as sessões de cada lead com o crédito em três modelos |
| marts | `mart_funil`, `mart_canais`, `mart_atribuicao`, `mart_leads`, `mart_mensal`, `mart_qualidade_da_coleta` | Tabelas prontas para o painel e para as consultas de `analises/` |

## Decisões

- **Sessão**: par `user_pseudo_id` + `ga_session_id`. Uma sessão que atravessa a meia-noite aparece em duas tabelas diárias e continua sendo uma só.
- **Origem da sessão**: primeiro evento da sessão com UTM em `collected_traffic_source`. O campo `traffic_source` não serve para isso, porque guarda a origem do primeiro acesso da pessoa.
- **Canal**: tabela `seeds/canais.csv`, que traduz origem e mídia em um nome de canal. Origem sem tradução vira "Outros" e gera aviso.
- **Datas**: os horários ficam em UTC; leads e contratos são datados no fuso da propriedade (variável `fuso_horas`).
- **Fora da conta**: eventos sem `ga_session_id` e tráfego do ambiente de testes. O modelo `mart_qualidade_da_coleta` mostra quantos.

## Testes

Chaves únicas e não nulas, valores aceitos, relações entre tabelas e seis conferências de negócio em `autotech_dbt/tests/`:
crédito de cada lead soma 1, atribuição fecha com o CRM, funil fecha com as origens, canais fecham com sessões e custos,
todo `lead_generated` tem lead no CRM e as etapas do funil só diminuem.
