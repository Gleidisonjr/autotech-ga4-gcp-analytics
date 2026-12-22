-- Trocar o modelo muda quem leva o crédito, nunca o total: leads, contratos e valor precisam fechar com o CRM.
with crm as (
    select
        (select count(*) from {{ ref('stg_crm__leads') }}) as leads,
        (select count(*) from {{ ref('stg_crm__contratos') }}) as contratos,
        (select sum(valor_contrato) from {{ ref('stg_crm__contratos') }}) as valor
),
modelos as (
    select modelo, sum(leads) as leads, sum(contratos) as contratos, sum(valor_contratado) as valor
    from {{ ref('mart_atribuicao') }}
    group by modelo
)
select m.*
from modelos m, crm
where abs(m.leads - crm.leads) > 1e-6 or abs(m.contratos - crm.contratos) > 1e-6 or abs(m.valor - crm.valor) > 0.01
