-- Quantos dias um lead leva para fechar, por porte da empresa?
select
    porte,
    count(*) as contratos,
    round(quantile_cont(dias_do_lead_ao_contrato, 0.25)) as dias_p25,
    round(median(dias_do_lead_ao_contrato)) as dias_mediana,
    round(quantile_cont(dias_do_lead_ao_contrato, 0.75)) as dias_p75
from mart_leads
where fechou_contrato
group by porte
order by dias_mediana;
