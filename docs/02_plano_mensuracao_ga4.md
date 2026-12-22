# Plano de mensuração GA4

## Escopo

Plano de implementação do **Google Analytics 4** para o cenário AutoTech B2B: os eventos, parâmetros e dimensões
necessários para medir o funil (site → lead → demonstração → contrato) e o desempenho dos canais.

## Objetivos de mensuração

| Objetivo | Evento principal |
|----------|------------------|
| Tráfego e engajamento | `session_start`, `page_view`, `user_engagement` |
| Interesse por solução | `view_item` |
| Início do funil | `form_start`, `form_submit` |
| Conversão em lead | `lead_generated` |
| Pedido de demonstração | `demo_requested` |

## Eventos

| Evento | Quando dispara | Parâmetros |
|--------|----------------|------------|
| `page_view` | Em toda página (nativo do GA4) | `page_location`, `page_title` |
| `view_item` | Página de solução | `item_id` (fleet, dealership ou insurance) |
| `form_start` | Foco no primeiro campo do formulário | `form_name` (demo ou contato) |
| `form_submit` | Envio do formulário | `form_name` |
| `lead_generated` | Página de agradecimento | `form_name` |
| `demo_requested` | Confirmação do agendamento | |

Os nomes e exemplos de carga estão em [03_taxonomia_eventos_parametros.md](03_taxonomia_eventos_parametros.md).

## Origem do tráfego

- Toda campanha paga usa `utm_source`, `utm_medium` e `utm_campaign`.
- Na exportação, a origem coletada em cada evento fica em `collected_traffic_source`.
  O campo `traffic_source` guarda só a origem do **primeiro acesso** da pessoa e não muda depois.
- A origem de cada sessão é calculada no modelo `int_sessoes`, a partir do primeiro evento com UTM. Sem UTM, a sessão é direta.

## Identificação da pessoa

- `user_pseudo_id`: cookie do GA4, existe desde a primeira visita.
- `user_id`: enviado pelo site **depois** do cadastro, com o mesmo código que o CRM usa.
- O modelo `int_identidades` liga os dois. Assim, as visitas anônimas anteriores ao cadastro também entram na jornada do lead.

## Exportação

A exportação diária do GA4 cria uma tabela por dia (`events_AAAAMMDD`), com uma linha por evento e os parâmetros na lista
`event_params`. Os dados fictícios deste repositório seguem esse formato; trocar pelo dado real exige só apontar a carga para a exportação.

## Conferência

Antes e depois de publicar as tags, seguir [04_checklist_gtm_ga4_qa.md](04_checklist_gtm_ga4_qa.md).
