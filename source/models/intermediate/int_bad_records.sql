create or replace table int_bad_records as
select *
from stg_transactions
where
  err_missing_timestamp = true
  or err_missing_receiving_address = true
  or err_missing_transaction_type = true
  or err_missing_amount = true
  or err_negative_amount = true
  or err_risk_score_out_of_range = true
  or err_invalid_transaction_type = true;
