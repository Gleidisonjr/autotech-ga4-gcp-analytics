-- Todas as sessões de cada lead até o cadastro, com o crédito que cada uma recebe em três modelos de atribuição.
with contatos as (
    select
        l.lead_id,
        s.sessao_id,
        s.iniciada_em,
        s.canal,
        row_number() over (partition by l.lead_id order by s.iniciada_em) as ordem,
        count(*) over (partition by l.lead_id) as total_de_sessoes,
        -- última sessão que não foi direta; se todas foram diretas, vale a última
        row_number() over (partition by l.lead_id order by (s.canal <> 'Direto') desc, s.iniciada_em desc) as ordem_ultimo_nao_direto
    from {{ ref('stg_crm__leads') }} l
    join {{ ref('int_identidades') }} i using (user_id)
    join {{ ref('int_sessoes') }} s using (user_pseudo_id)
    where s.iniciada_em <= l.criado_em
      and s.iniciada_em >= l.criado_em - interval ({{ var('janela_atribuicao_dias') }}) day
)

select
    lead_id,
    sessao_id,
    iniciada_em,
    canal,
    ordem,
    total_de_sessoes,
    (ordem = 1)::int as credito_primeiro_toque,
    (ordem_ultimo_nao_direto = 1)::int as credito_ultimo_nao_direto,
    1.0 / total_de_sessoes as credito_linear
from contatos
