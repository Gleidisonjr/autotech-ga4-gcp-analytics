-- Em cada modelo, o crédito de um lead precisa somar exatamente 1.
select lead_id, sum(credito_primeiro_toque) as primeiro, sum(credito_ultimo_nao_direto) as ultimo, sum(credito_linear) as linear
from {{ ref('int_pontos_de_contato') }}
group by lead_id
having sum(credito_primeiro_toque) <> 1 or sum(credito_ultimo_nao_direto) <> 1 or abs(sum(credito_linear) - 1) > 1e-9
