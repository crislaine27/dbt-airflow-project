select * from int_clean_transactions where receiving_address is null or trim(receiving_address)='';
