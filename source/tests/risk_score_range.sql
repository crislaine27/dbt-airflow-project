
select *
from stg_transactions
where risk_score is not null
  and (risk_score < 0 or risk_score > 100);
