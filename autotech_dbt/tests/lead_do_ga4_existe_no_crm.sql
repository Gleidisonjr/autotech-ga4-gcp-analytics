-- Todo lead_generated do site precisa ter um lead no CRM, e todo lead do CRM precisa ter o evento.
select coalesce(e.user_id, l.user_id) as user_id, e.user_id is null as falta_no_ga4, l.user_id is null as falta_no_crm
from (select distinct user_id from {{ ref('stg_ga4__eventos') }} where event_name = 'lead_generated') e
full join {{ ref('stg_crm__leads') }} l using (user_id)
where e.user_id is null or l.user_id is null
