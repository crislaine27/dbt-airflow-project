select * from int_clean_transactions where transaction_type is null or trim(transaction_type)='';
