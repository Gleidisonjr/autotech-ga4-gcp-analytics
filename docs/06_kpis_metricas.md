# Indicadores

Definições usadas nos modelos e no painel. Os dados são fictícios.

## Funil

| Etapa | Definição | Modelo |
|-------|-----------|--------|
| Sessões | Pares distintos de `user_pseudo_id` e `ga_session_id`, sem tráfego interno | `int_sessoes` |
| Sessões engajadas | Sessões com `session_engaged = 1` | `int_sessoes` |
| Formulários iniciados | Sessões com `form_start` | `int_sessoes` |
| Leads | Registros do CRM | `stg_crm__leads` |
| Demonstrações | Leads com evento `demo_requested` depois do cadastro | `mart_leads` |
| Contratos | Registros de contrato ligados a um lead | `stg_crm__contratos` |

Sessões contam pela data da visita. Leads, demonstrações e contratos contam pelo período em que o lead entrou (coorte);
por isso os períodos recentes ainda têm negócios em aberto.

## Atribuição

Cada lead tem uma lista de sessões até o cadastro, limitada aos 90 dias anteriores (`janela_atribuicao_dias`).

| Modelo | Regra |
|--------|-------|
| Primeiro toque | Todo o crédito para a primeira sessão |
| Último não direto | Todo o crédito para a última sessão que não foi direta. Se todas foram diretas, vale a última |
| Linear | Crédito dividido por igual entre as sessões |

Em qualquer modelo, o total de leads, contratos e valor é o do CRM. Os testes do dbt garantem isso.

## Custo e valor

| Indicador | Definição |
|-----------|-----------|
| Custo de mídia | Soma de `custos.csv` por canal. Só canais pagos têm custo |
| Valor contratado | Mensalidade × prazo do contrato, em meses |
| Custo por contrato | Custo de mídia ÷ contratos creditados ao canal. Não inclui equipe nem ferramentas |

## Tempo

| Indicador | Definição |
|-----------|-----------|
| Dias até o lead | Da primeira sessão ao cadastro |
| Dias do lead ao contrato | Do cadastro à assinatura. O painel mostra a mediana e a faixa entre o 1º e o 3º quartil |
