-- Uma linha por sessão. A sessão é o par usuário + ga_session_id, e pode atravessar a meia-noite.
-- Ficam de fora o tráfego interno e os eventos sem ga_session_id (sem consentimento de cookies).
with eventos as (
    select * from {{ ref('stg_ga4__eventos') }}
    where not trafego_interno and not sem_sessao
),

sessoes as (
    select
        sessao_id,
        any_value(user_pseudo_id) as user_pseudo_id,
        max(user_id) as user_id,
        max(ga_session_number) as numero_da_sessao,
        min(ocorrido_em) as iniciada_em,
        arg_min(data_evento, ocorrido_em) as data_sessao,
        -- a origem vem do primeiro evento que trouxe UTMs; sem nenhum, a sessão é direta
        coalesce(arg_min(origem_coletada, ocorrido_em) filter (where origem_coletada is not null), '(direct)') as source,
        coalesce(arg_min(midia_coletada, ocorrido_em) filter (where midia_coletada is not null), '(none)') as medium,
        arg_min(campanha_coletada, ocorrido_em) filter (where campanha_coletada is not null) as campanha,
        any_value(dispositivo) as dispositivo,
        arg_min(pagina, ocorrido_em) filter (where event_name = 'page_view') as pagina_de_entrada,
        count(*) filter (where event_name = 'page_view') as paginas_vistas,
        coalesce(sum(engagement_time_msec), 0) / 1000.0 as segundos_engajados,
        coalesce(bool_or(sessao_engajada), false) as engajada,
        count(*) filter (where event_name = 'form_start') > 0 as iniciou_formulario,
        count(*) filter (where event_name = 'form_submit') > 0 as enviou_formulario,
        count(*) filter (where event_name = 'lead_generated') > 0 as gerou_lead,
        count(*) filter (where event_name = 'demo_requested') > 0 as pediu_demo
    from eventos
    group by sessao_id
)

select
    s.*,
    coalesce(c.canal, 'Outros') as canal,
    coalesce(c.pago, false) as canal_pago,
    {{ trimestre('s.data_sessao') }} as trimestre
from sessoes s
left join {{ ref('canais') }} c using (source, medium)
