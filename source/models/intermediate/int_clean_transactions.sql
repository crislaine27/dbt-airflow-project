create or replace table int_clean_transactions as
select *
from stg_transactions
where
  err_missing_timestamp = false
  and err_missing_receiving_address = false
  and err_missing_transaction_type = false
  and err_missing_amount = false
  and err_negative_amount = false
  and err_risk_score_out_of_range = false
  and err_invalid_transaction_type = false
  and err_missing_location_region = false;
