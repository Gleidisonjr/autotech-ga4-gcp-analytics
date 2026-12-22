select "date" as data_custo, source, medium, campaign as campanha, cost as custo
from {{ source('bruto', 'midia_custos') }}
