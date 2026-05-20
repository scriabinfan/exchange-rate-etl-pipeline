with latest_dates as (
    select
        base_currency,
        target_currency,
        max(rate_date) as latest_rate_date
    from {{ ref('stg_exchange_rates') }}
    group by
        base_currency,
        target_currency
),

mart as (
    select
        base_currency,
        target_currency,
        rate_date
    from {{ ref('mart_latest_exchange_rates') }}
)

select
    mart.*
from mart
left join latest_dates
    on mart.base_currency = latest_dates.base_currency
    and mart.target_currency = latest_dates.target_currency
where mart.rate_date != latest_dates.latest_rate_date