select
    id,
    date::date as rate_date,
    upper(base_currency) as base_currency,
    upper(target_currency) as target_currency,
    rate::numeric as exchange_rate,
    loaded_at
from public.raw_exchange_rates
where rate is not null