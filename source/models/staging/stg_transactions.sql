create or replace table stg_transactions as
with base as (
  select
    "timestamp"         as timestamp_raw,
    "sending_address"   as sending_address_raw,
    "receiving_address" as receiving_address_raw,
    "amount"            as amount_raw,
    "transaction_type"  as transaction_type_raw,
    "location_region"   as location_region_raw,
    "ip_prefix"         as ip_prefix_raw,
    "login_frequency"   as login_frequency_raw,
    "session_duration"  as session_duration_raw,
    "purchase_pattern"  as purchase_pattern_raw,
    "age_group"         as age_group_raw,
    "risk_score"        as risk_score_raw,
    "anomaly"           as anomaly_raw
  from read_csv_auto('data/df_fraud_credit.csv', header=true)
),
typed as (
  select
    timestamp_raw,
    sending_address_raw,
    receiving_address_raw,
    amount_raw,
    transaction_type_raw,
    location_region_raw,
    ip_prefix_raw,
    login_frequency_raw,
    session_duration_raw,
    purchase_pattern_raw,
    age_group_raw,
    risk_score_raw,
    anomaly_raw,
    try_cast(timestamp_raw as bigint)               as timestamp_epoch,
    to_timestamp(try_cast(timestamp_raw as bigint)) as timestamp,
    trim(sending_address_raw)                       as sending_address,
    trim(receiving_address_raw)                     as receiving_address,
    try_cast(amount_raw as double)                  as amount,
    lower(trim(transaction_type_raw))               as transaction_type,
    trim(location_region_raw)                       as location_region,
    try_cast(ip_prefix_raw as integer)              as ip_prefix,
    try_cast(login_frequency_raw as integer)        as login_frequency,
    try_cast(session_duration_raw as integer)       as session_duration,
    lower(trim(purchase_pattern_raw))               as purchase_pattern,
    lower(trim(age_group_raw))                      as age_group,
    try_cast(risk_score_raw as double)              as risk_score,
    lower(trim(anomaly_raw))                        as anomaly
  from base
)
select
  timestamp_raw,
  timestamp,
  sending_address,
  receiving_address,
  amount,
  transaction_type,
  location_region,
  ip_prefix,
  login_frequency,
  session_duration,
  purchase_pattern,
  age_group,
  risk_score,
  anomaly,
-- Data Quality flags
  (timestamp is null)                                     as err_missing_timestamp,
  (receiving_address is null or receiving_address = '')         as err_missing_receiving_address,
  (transaction_type is null or transaction_type = '')           as err_missing_transaction_type,
  (amount is null)                                              as err_missing_amount,
  (amount is not null and amount < 0)                           as err_negative_amount,
  (risk_score is not null and (risk_score < 0 or risk_score > 100)) as err_risk_score_out_of_range,
  (location_region is null
  or trim(location_region) = ''
  or lower(trim(location_region)) in ('0','unknown','na','n/a','null')) as err_missing_location_region,
  (transaction_type is null and transaction_type not in
    ('sale','purchase','transfer','refund', 'phishing'))     as err_invalid_transaction_type

from typed;
