-- No total, cada etapa do funil tem de ser menor ou igual à anterior.
select *
from (
    select sum(sessoes) as sessoes, sum(sessoes_engajadas) as engajadas, sum(formularios_iniciados) as formularios,
           sum(leads) as leads, sum(demos) as demos, sum(contratos) as contratos
    from {{ ref('mart_funil') }}
)
where not (sessoes >= engajadas and engajadas >= formularios and formularios >= leads and leads >= demos and demos >= contratos)
