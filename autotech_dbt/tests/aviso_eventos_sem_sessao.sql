-- Visitantes sem consentimento de cookies não têm ga_session_id: ficam fora das sessões e geram só um aviso.
{{ config(severity='warn') }}
select * from {{ ref('mart_qualidade_da_coleta') }} where eventos_sem_sessao > 0
