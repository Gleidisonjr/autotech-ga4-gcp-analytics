-- Uma linha por lead, da primeira visita ao contrato.
with jornada as (
    select
        lead_id,
        max(total_de_sessoes) as sessoes_ate_o_lead,
        min(iniciada_em) as primeira_visita_em,
        max(canal) filter (where credito_primeiro_toque = 1) as canal_primeiro_toque,
        max(canal) filter (where credito_ultimo_nao_direto = 1) as canal_ultimo_nao_direto
    from {{ ref('int_pontos_de_contato') }}
    group by lead_id
),

demos as (
    select l.lead_id, min(s.iniciada_em) as demo_em
    from {{ ref('stg_crm__leads') }} l
    join {{ ref('int_sessoes') }} s using (user_id)
    where s.pediu_demo
    group by l.lead_id
)

select
    l.lead_id,
    l.criado_em,
    l.data_lead,
    {{ trimestre('l.data_lead') }} as trimestre,
    l.segmento,
    l.porte,
    l.status,
    j.canal_primeiro_toque,
    j.canal_ultimo_nao_direto,
    j.sessoes_ate_o_lead,
    date_diff('second', j.primeira_visita_em, l.criado_em) / 86400.0 as dias_ate_o_lead,
    d.demo_em is not null as teve_demo,
    d.demo_em,
    c.contrato_id is not null as fechou_contrato,
    c.data_contrato,
    c.plano,
    c.mensalidade,
    c.prazo_meses,
    c.valor_contrato,
    date_diff('second', l.criado_em, c.assinado_em) / 86400.0 as dias_do_lead_ao_contrato
from {{ ref('stg_crm__leads') }} l
left join jornada j using (lead_id)
left join demos d using (lead_id)
left join {{ ref('stg_crm__contratos') }} c using (lead_id)
