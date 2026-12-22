select 'sessoes' as o_que, sum(sessoes) as mart, (select count(*) from {{ ref('int_sessoes') }}) as origem
from {{ ref('mart_canais') }}
having sum(sessoes) <> (select count(*) from {{ ref('int_sessoes') }})
union all
select 'custo', sum(custo), (select sum(custo) from {{ ref('stg_midia__custos') }})
from {{ ref('mart_canais') }}
having sum(custo) <> (select sum(custo) from {{ ref('stg_midia__custos') }})
