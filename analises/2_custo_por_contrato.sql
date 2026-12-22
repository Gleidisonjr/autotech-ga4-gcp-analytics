-- Quanto custa um contrato em cada canal pago, pelo último clique não direto?
select
    c.canal,
    sum(c.custo) as custo,
    round(a.contratos, 1) as contratos,
    round(sum(c.custo) / nullif(a.contratos, 0)) as custo_por_contrato,
    round(a.valor / nullif(sum(c.custo), 0), 1) as retorno_por_real
from mart_canais c
join (
    select canal, sum(contratos) as contratos, sum(valor_contratado) as valor
    from mart_atribuicao where modelo = 'ultimo_nao_direto' group by canal
) a using (canal)
group by c.canal, a.contratos, a.valor
having sum(c.custo) > 0
order by custo_por_contrato;
