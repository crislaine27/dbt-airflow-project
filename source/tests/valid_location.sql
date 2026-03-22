select location_region
from int_clean_transactions
where (location_region is null
  or trim(location_region) = ''
  or lower(trim(location_region)) in ('0','unknown','na','n/a','null'))