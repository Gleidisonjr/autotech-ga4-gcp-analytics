-- Série mensal: visitas, custo, leads que entraram e contratos assinados no mês.
with meses as (
    select date_trunc('month', data_sessao)::date as mes, count(*) as sessoes from {{ ref('int_sessoes') }} group by 1
),
custos as (
    select date_trunc('month', data_custo)::date as mes, sum(custo) as custo from {{ ref('stg_midia__custos') }} group by 1
),
leads as (
    select date_trunc('month', data_lead)::date as mes, count(*) as leads from {{ ref('mart_leads') }} group by 1
),
contratos as (
    select date_trunc('month', data_contrato)::date as mes, count(*) as contratos, sum(valor_contrato) as valor_contratado
    from {{ ref('mart_leads') }} where fechou_contrato group by 1
)

select
    mes,
    m.sessoes,
    coalesce(k.custo, 0) as custo,
    coalesce(l.leads, 0) as leads,
    coalesce(c.contratos, 0) as contratos,
    coalesce(c.valor_contratado, 0) as valor_contratado
from meses m
left join custos k using (mes)
left join leads l using (mes)
left join contratos c using (mes)
