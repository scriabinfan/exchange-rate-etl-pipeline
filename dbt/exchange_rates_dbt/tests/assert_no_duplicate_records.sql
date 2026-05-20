with raw_duplicates as (
    select
        'raw_exchange_rates' as table_name,
        date::text as record_date,
        base_currency,
        target_currency,
        count(*) as row_count
    from public.raw_exchange_rates
    group by
        date,
        base_currency,
        target_currency
    having count(*) > 1
),

latest_mart_duplicates as (
    select
        'mart_latest_exchange_rates' as table_name,
        rate_date::text as record_date,
        base_currency,
        target_currency,
        count(*) as row_count
    from {{ ref('mart_latest_exchange_rates') }}
    group by
        rate_date,
        base_currency,
        target_currency
    having count(*) > 1
),

change_mart_duplicates as (
    select
        'mart_exchange_rate_changes' as table_name,
        rate_date::text as record_date,
        base_currency,
        target_currency,
        count(*) as row_count
    from {{ ref('mart_exchange_rate_changes') }}
    group by
        rate_date,
        base_currency,
        target_currency
    having count(*) > 1
)

select *
from raw_duplicates

union all

select *
from latest_mart_duplicates

union all

select *
from change_mart_duplicates