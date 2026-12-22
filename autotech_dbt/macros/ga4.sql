{# Lê um parâmetro de event_params, a lista de chave e valor da exportação do GA4. #}
{% macro param_texto(chave) -%}
    list_filter(event_params, lambda p: p.key = '{{ chave }}')[1].value.string_value
{%- endmacro %}

{% macro param_inteiro(chave) -%}
    list_filter(event_params, lambda p: p.key = '{{ chave }}')[1].value.int_value
{%- endmacro %}

{# Converte um horário em UTC para a data no fuso da propriedade do GA4. #}
{% macro data_local(coluna) -%}
    cast({{ coluna }} + interval ({{ var('fuso_horas') }}) hour as date)
{%- endmacro %}

{% macro trimestre(coluna) -%}
    year({{ coluna }}) || ' T' || quarter({{ coluna }})
{%- endmacro %}
