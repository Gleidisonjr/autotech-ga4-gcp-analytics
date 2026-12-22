-- Quantos contratos cada canal ganha ou perde quando o crédito sai do primeiro toque e vai para o último não direto?
select
    canal,
    round(sum(contratos) filter (where modelo = 'primeiro_toque'), 1) as primeiro_toque,
    round(sum(contratos) filter (where modelo = 'linear'), 1) as linear,
    round(sum(contratos) filter (where modelo = 'ultimo_nao_direto'), 1) as ultimo_nao_direto,
    round(sum(contratos) filter (where modelo = 'ultimo_nao_direto') - sum(contratos) filter (where modelo = 'primeiro_toque'), 1) as diferenca
from mart_atribuicao
group by canal
order by diferenca;
