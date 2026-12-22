select
    lead_id,
    user_id,
    created_at as criado_em,                          -- UTC
    {{ data_local('created_at') }} as data_lead,
    lower(trim(company_size)) as porte,
    lower(trim(segment)) as segmento,
    lower(trim(status)) as status
from {{ source('bruto', 'crm_leads') }}
