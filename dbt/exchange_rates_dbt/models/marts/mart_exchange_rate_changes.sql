with rates_with_previous as (
    select
        rate_date,
        base_currency,
        target_currency,
        base_currency || '/' || target_currency as currency_pair,
        exchange_rate,
        lag(exchange_rate) over (
            partition by base_currency, target_currency
            order by rate_date
        ) as previous_exchange_rate,
        loaded_at
    from {{ ref('stg_exchange_rates') }}
)

select
    rate_date,
    base_currency,
    target_currency,
    currency_pair,
    exchange_rate,
    previous_exchange_rate,
    exchange_rate - previous_exchange_rate as rate_change,
    case
        when previous_exchange_rate is not null and previous_exchange_rate != 0
            then ((exchange_rate - previous_exchange_rate) / previous_exchange_rate) * 100
        else null
    end as rate_change_percent,
    loaded_at
from rates_with_previous