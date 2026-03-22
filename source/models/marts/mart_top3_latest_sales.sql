create or replace table mart_top3_latest_sales as
with latest_sale_per_address as (
  select
    receiving_address,
    amount,
    timestamp,
    row_number() over (
      partition by receiving_address
      order by timestamp desc
    ) as rn
  from int_clean_transactions
  where transaction_type = 'sale'
    and receiving_address is not null
    and receiving_address <> ''
    and amount is not null
    and timestamp is not null
)
select
  receiving_address,
  amount,
  timestamp
from latest_sale_per_address
where rn = 1
order by amount desc
limit 3;
