select
    base_currency,
    target_currency,
    count(*) as row_count
from {{ ref('mart_latest_exchange_rates') }}
group by
    base_currency,
    target_currency
having count(*) > 1