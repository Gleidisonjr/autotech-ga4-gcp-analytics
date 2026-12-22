-- Liga o cookie do GA4 (user_pseudo_id) à pessoa do CRM (user_id).
-- O site só envia o user_id depois do cadastro; com esta tabela, as visitas anônimas anteriores também são dela.
select distinct user_pseudo_id, user_id
from {{ ref('stg_ga4__eventos') }}
where user_id is not null
