-- Leads, contratos e valor contratado por canal, em cada modelo de atribuição.
-- No modelo linear o crédito é dividido entre as sessões, então os números podem ser fracionados.
with creditos as (
    {% for modelo, coluna in [('primeiro_toque', 'credito_primeiro_toque'), ('ultimo_nao_direto', 'credito_ultimo_nao_direto'), ('linear', 'credito_linear')] %}
    select lead_id, canal, '{{ modelo }}' as modelo, sum({{ coluna }}) as credito
    from {{ ref('int_pontos_de_contato') }}
    group by lead_id, canal
    having sum({{ coluna }}) > 0
    {{ 'union all' if not loop.last }}
    {% endfor %}
)

select
    l.trimestre,
    c.modelo,
    c.canal,
    sum(c.credito) as leads,
    sum(c.credito) filter (where l.teve_demo) as demos,
    coalesce(sum(c.credito) filter (where l.fechou_contrato), 0) as contratos,
    coalesce(sum(c.credito * l.valor_contrato), 0) as valor_contratado
from creditos c
join {{ ref('mart_leads') }} l using (lead_id)
group by all
