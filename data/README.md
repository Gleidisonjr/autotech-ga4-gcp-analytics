# Dados

Todos os dados são **fictícios** e saem de `gerador/gera_dados.py`, com semente fixa. A pasta `raw/` não vai para o Git:
rode o gerador para criá-la.

| Arquivo | Conteúdo |
|---------|----------|
| `raw/ga4/events_AAAAMMDD.json.gz` | Eventos do site, um arquivo por dia, no formato da exportação do GA4 para o BigQuery |
| `raw/crm/leads.csv` | Leads, com porte, segmento e situação |
| `raw/crm/contratos.csv` | Contratos assinados, com plano, mensalidade e prazo |
| `raw/midia/custos.csv` | Gasto diário por campanha paga |

## O que o gerador imita de uma coleta real

| Situação | Quanto | Como o projeto trata |
|----------|--------|----------------------|
| Evento exportado em duplicidade | cerca de 0,3% | Removido em `stg_ga4__eventos` |
| Visitante sem consentimento de cookies, sem `ga_session_id` | cerca de 0,5% dos visitantes | Fora das sessões, contado em `mart_qualidade_da_coleta` |
| Tráfego do ambiente de testes | cerca de 0,4% dos visitantes | Ignorado pelo host da página |
| `user_id` só depois do cadastro | todos os leads | Visitas anteriores ligadas pelo cookie em `int_identidades` |
| Sessão que atravessa a meia-noite | algumas | Continua uma sessão só |
| Contratos ainda em negociação no fim do período | leads recentes | O painel avisa que os períodos recentes estão em aberto |

## Limite

Os padrões foram escolhidos no gerador: qual canal converte mais, quanto tempo um contrato leva, quanto custa um clique.
Os resultados mostram o método de análise, não o mercado.
