create or replace table mart_avg_risk_by_region as
select
  location_region,
  avg(risk_score) as avg_risk_score
from int_clean_transactions
where location_region is not null
  and location_region <> ''
  and risk_score is not null
group by location_region
order by avg_risk_score desc;
