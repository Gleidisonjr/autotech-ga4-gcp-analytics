-- O GA4 pode exportar o mesmo evento mais de uma vez: fica só a primeira cópia.
with numerado as (
    select
        *,
        row_number() over (partition by user_pseudo_id, event_timestamp, event_name order by tabela_origem) as copia
    from {{ source('bruto', 'ga4_eventos') }}
),

parametros as (
    select
        md5(user_pseudo_id || '|' || event_timestamp || '|' || event_name) as evento_id,
        strptime(event_date, '%Y%m%d')::date as data_evento,   -- data no fuso da propriedade
        make_timestamp(event_timestamp) as ocorrido_em,        -- horário em UTC
        event_name,
        user_pseudo_id,
        user_id,
        {{ param_inteiro('ga_session_id') }} as ga_session_id,
        {{ param_inteiro('ga_session_number') }} as ga_session_number,
        {{ param_texto('page_location') }} as page_location,
        {{ param_texto('page_title') }} as page_title,
        {{ param_inteiro('engagement_time_msec') }} as engagement_time_msec,
        {{ param_texto('session_engaged') }} = '1' as sessao_engajada,
        {{ param_texto('form_name') }} as form_name,
        {{ param_texto('item_id') }} as item_id,
        device.category as dispositivo,
        geo.region as regiao,
        -- origem do primeiro acesso da pessoa: no GA4, traffic_source é do usuário, não da sessão
        traffic_source.source as primeira_origem,
        traffic_source.medium as primeira_midia,
        -- origem coletada neste evento (UTMs): é com ela que se descobre a origem de cada sessão
        collected_traffic_source.manual_source as origem_coletada,
        collected_traffic_source.manual_medium as midia_coletada,
        collected_traffic_source.manual_campaign_name as campanha_coletada
    from numerado
    where copia = 1
)

select
    *,
    user_pseudo_id || '-' || ga_session_id as sessao_id,
    regexp_extract(page_location, '^https?://([^/]+)', 1) as host,
    coalesce(nullif(regexp_extract(page_location, '^https?://[^/]+(/[^?#]*)', 1), ''), '/') as pagina,
    regexp_extract(page_location, '^https?://([^/]+)', 1) in ({% for h in var('hosts_internos') %}'{{ h }}'{{ ', ' if not loop.last }}{% endfor %}) as trafego_interno,
    ga_session_id is null as sem_sessao
from parametros
