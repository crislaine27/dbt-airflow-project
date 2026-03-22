select *
from stg_transactions
where transaction_type is not null
  and transaction_type not in ('sale','purchase','transfer','scam','phishing');