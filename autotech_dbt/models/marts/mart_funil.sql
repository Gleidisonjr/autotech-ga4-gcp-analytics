-- O funil por trimestre. Sessões contam pela data da visita.
-- Leads, demonstrações e contratos contam pelo trimestre em que o lead entrou (coorte),
-- então os trimestres mais recentes ainda têm negócios em aberto.
with topo as (
    select
        trimestre,
        count(*) as sessoes,
        count(*) filter (where engajada) as sessoes_engajadas,
        count(*) filter (where iniciou_formulario) as formularios_iniciados
    from {{ ref('int_sessoes') }}
    group by trimestre
),

fundo as (
    select
        trimestre,
        count(*) as leads,
        count(*) filter (where teve_demo) as demos,
        count(*) filter (where fechou_contrato) as contratos,
        coalesce(sum(valor_contratado_), 0) as valor_contratado
    from (select *, valor_contrato as valor_contratado_ from {{ ref('mart_leads') }})
    group by trimestre
)

select t.*, coalesce(f.leads, 0) as leads, coalesce(f.demos, 0) as demos, coalesce(f.contratos, 0) as contratos, coalesce(f.valor_contratado, 0) as valor_contratado
from topo t
left join fundo f using (trimestre)
