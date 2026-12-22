-- Comportamento conhecido da exportação: só avisa quantos duplicados foram removidos.
{{ config(severity='warn') }}
select * from {{ ref('mart_qualidade_da_coleta') }} where duplicados_removidos > 0
