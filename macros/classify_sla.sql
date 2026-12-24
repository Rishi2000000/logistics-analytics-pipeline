{% macro classify_sla_target(ship_mode_col) -%}
case
    when trim({{ ship_mode_col }}) = 'Same Day' then 0
    when trim({{ ship_mode_col }}) = 'First Class' then 2
    when trim({{ ship_mode_col }}) = 'Second Class' then 3
    when trim({{ ship_mode_col }}) = 'Standard Class' then 5
    else 5
end
{%- endmacro %}
