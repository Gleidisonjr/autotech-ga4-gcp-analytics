# Taxonomia de eventos e parâmetros

## Convenção

- **Eventos e parâmetros**: `snake_case`, em inglês, minúsculo (`form_start`, `page_location`).
- **Valores**: códigos estáveis (`fleet`, `demo`). Os nomes em português ficam só nos relatórios.

## Eventos

| Evento | Descrição | Parâmetros próprios |
|--------|-----------|---------------------|
| `first_visit` | Primeira visita do navegador (nativo) | |
| `session_start` | Início de sessão (nativo) | |
| `page_view` | Visualização de página (nativo) | |
| `user_engagement` | Tempo de engajamento (nativo) | `engagement_time_msec` |
| `view_item` | Página de solução | `item_id` |
| `form_start` | Início do formulário | `form_name` |
| `form_submit` | Envio do formulário | `form_name` |
| `lead_generated` | Lead criado, na página de agradecimento | `form_name` |
| `demo_requested` | Demonstração agendada | |

## Parâmetros presentes em todo evento

| Parâmetro | Tipo | Exemplo | Observação |
|-----------|------|---------|------------|
| `page_location` | texto | `https://www.autotech.example/demo` | Endereço da página |
| `page_title` | texto | Peça uma demonstração | Título da página |
| `ga_session_id` | inteiro | 1751381202 | Identifica a sessão junto com o `user_pseudo_id`. Falta em quem recusou cookies |
| `ga_session_number` | inteiro | 2 | Número da sessão da pessoa |
| `session_engaged` | texto | 1 | Presente quando a sessão é engajada |

## Campos fora de `event_params`

| Campo | Conteúdo |
|-------|----------|
| `traffic_source.source`, `.medium`, `.name` | Origem do **primeiro acesso** da pessoa |
| `collected_traffic_source.manual_source`, `.manual_medium`, `.manual_campaign_name` | UTMs coletadas no evento |
| `device.category` | desktop, mobile ou tablet |
| `geo.region` | Estado |
| `user_pseudo_id`, `user_id` | Cookie do GA4 e código do CRM |

## Exemplo de carga no dataLayer

```json
{
  "event": "form_submit",
  "form_name": "demo"
}
```

## Como o evento chega na exportação

```json
{
  "event_date": "20250701",
  "event_timestamp": 1751381385413343,
  "event_name": "lead_generated",
  "event_params": [
    {"key": "page_location", "value": {"string_value": "https://www.autotech.example/obrigado"}},
    {"key": "ga_session_id", "value": {"int_value": 1751381202}},
    {"key": "form_name", "value": {"string_value": "demo"}}
  ],
  "user_pseudo_id": "1545074785.1723929946",
  "user_id": "crm_42042273",
  "traffic_source": {"source": "google", "medium": "cpc", "name": "frota_search"}
}
```
