-- Sessões e custo de mídia por canal e trimestre.
with sessoes as (
    select trimestre, canal, count(*) as sessoes, count(*) filter (where engajada) as sessoes_engajadas
    from {{ ref('int_sessoes') }}
    group by all
),

custos as (
    select {{ trimestre('k.data_custo') }} as trimestre, coalesce(c.canal, 'Outros') as canal, sum(k.custo) as custo
    from {{ ref('stg_midia__custos') }} k
    left join {{ ref('canais') }} c using (source, medium)
    group by all
)

select
    trimestre,
    canal,
    coalesce(s.sessoes, 0) as sessoes,
    coalesce(s.sessoes_engajadas, 0) as sessoes_engajadas,
    coalesce(k.custo, 0) as custo
from sessoes s
full join custos k using (trimestre, canal)
