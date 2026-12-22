-- De cada etapa, quantos chegam à seguinte?
select
    sum(sessoes) as sessoes,
    sum(sessoes_engajadas) as sessoes_engajadas,
    sum(formularios_iniciados) as formularios_iniciados,
    sum(leads) as leads,
    sum(demos) as demos,
    sum(contratos) as contratos,
    round(100.0 * sum(leads) / sum(formularios_iniciados), 1) as pct_formulario_vira_lead,
    round(100.0 * sum(demos) / sum(leads), 1) as pct_lead_vira_demo,
    round(100.0 * sum(contratos) / sum(demos), 1) as pct_demo_vira_contrato
from mart_funil;
