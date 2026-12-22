-- O funil não pode perder nem inventar sessões, leads ou contratos.
with funil as (
    select sum(sessoes) as sessoes, sum(leads) as leads, sum(contratos) as contratos, sum(valor_contratado) as valor from {{ ref('mart_funil') }}
),
origem as (
    select
        (select count(*) from {{ ref('int_sessoes') }}) as sessoes,
        (select count(*) from {{ ref('stg_crm__leads') }}) as leads,
        (select count(*) from {{ ref('stg_crm__contratos') }}) as contratos,
        (select sum(valor_contrato) from {{ ref('stg_crm__contratos') }}) as valor
)
select * from funil, origem
where funil.sessoes <> origem.sessoes or funil.leads <> origem.leads or funil.contratos <> origem.contratos or funil.valor <> origem.valor
