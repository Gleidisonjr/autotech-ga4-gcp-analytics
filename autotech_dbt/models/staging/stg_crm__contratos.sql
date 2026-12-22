select
    contract_id as contrato_id,
    lead_id,
    signed_at as assinado_em,                         -- UTC
    {{ data_local('signed_at') }} as data_contrato,
    lower(trim(plan_type)) as plano,
    monthly_revenue as mensalidade,
    contract_term_months as prazo_meses,
    monthly_revenue * contract_term_months as valor_contrato
from {{ source('bruto', 'crm_contratos') }}
