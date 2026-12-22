-- O que entrou e o que ficou de fora da análise, para ninguém precisar adivinhar.
select
    (select count(*) from {{ source('bruto', 'ga4_eventos') }}) as eventos_recebidos,
    (select count(*) from {{ source('bruto', 'ga4_eventos') }}) - count(*) as duplicados_removidos,
    count(*) filter (where trafego_interno) as eventos_de_trafego_interno,
    count(*) filter (where sem_sessao and not trafego_interno) as eventos_sem_sessao,
    count(*) filter (where not sem_sessao and not trafego_interno) as eventos_analisados,
    (select count(*) from {{ ref('int_sessoes') }}) as sessoes,
    (select count(*) from {{ ref('int_identidades') }}) as pessoas_identificadas,
    (select count(*) from {{ ref('int_sessoes') }} s join {{ ref('int_identidades') }} i using (user_pseudo_id) where s.user_id is null) as sessoes_anonimas_ligadas_a_pessoas
from {{ ref('stg_ga4__eventos') }}
