with ranked_rates as (
    select
        rate_date,
        base_currency,
        target_currency,
        exchange_rate,
        loaded_at,
        row_number() over (
            partition by base_currency, target_currency
            order by rate_date desc, loaded_at desc
        ) as row_number
    from {{ ref('stg_exchange_rates') }}
)

select
    rate_date,
    base_currency,
    target_currency,
    exchange_rate,
    loaded_at
from ranked_rates
where row_number = 1