Data Pipeline – CSV → DuckDB (dbt) + Airflow

Este projeto implementa um pipeline de dados orquestrado com Apache Airflow,
utilizando DuckDB como data warehouse local e uma abordagem utilizando dbt para
modelagem, transformação e Data Quality.

O pipeline executa as seguintes etapas:
- Ingestão de um arquivo CSV
- Limpeza e validação dos dados (Data Quality)
- Materialização de tabelas intermediárias e finais
- Publicação dos resultados via logs e arquivos CSV


Arquitetura da Solução

Tecnologias utilizadas:
- Airflow: orquestração do pipeline
- DuckDB: data warehouse analítico local
- SQL (dbt): transformação e testes de dados
- Python: execução dos modelos, testes e publicação
- Docker / Docker Compose: ambiente isolado e reproduzível

Fluxo de dados:
CSV
 -> stg_transactions (staging + flags de qualidade)
 -> int_clean_transactions | int_bad_records
 -> mart_avg_risk_by_region
 -> mart_top3_latest_sales


Estrutura do Projeto

dags/
  transaction_status_dag.py
source/
  models/
    staging/
    intermediate/
    marts/
  tests/
data/
  df_fraud_credit.csv
out/
  mart_avg_risk_by_region.csv
  mart_top3_latest_sales.csv
  bad_records.csv
  dq_metrics.json
src/
  runner.py
  io.py
warehouse.duckdb
docker-compose.yml


Pré-requisitos
- Docker Desktop (ou Docker Engine + Docker Compose)
- Porta 8080 livre (Airflow UI)


Como Rodar o Projeto

1) Subir o ambiente com Docker

docker compose down -v
docker compose pull
docker compose up -d
docker compose logs airflow


2) Acessar o Airflow
URL: http://localhost:8080
rode comando no terminal - docker compose logs airflow,  para ver o log de execução do airflow


3) Executar a DAG
- Abrir a DAG transaction_sales_pipeline
- Clicar em Trigger DAG
- Acompanhar execução no Grid ou Graph


Resultados Gerados

Tabelas finais:

- mart_avg_risk_by_region
- mart_top3_latest_sales

Arquivos em out/:
- mart_avg_risk_by_region.csv
- mart_top3_latest_sales.csv
- bad_records.csv
- dq_metrics.json


Data Quality

Regras aplicadas:
- Campos obrigatórios não nulos
- Valores negativos de amount
- risk_score fora do intervalo esperado
- transaction_type inválido
- location não inválido

Métricas geradas:
- total_records
- inserted_records
- error_records
- error_records_pct
- conformity_error_pct
- tests_failed


Visualizar Logs das Tabelas
Airflow UI -> DAG -> task publish -> Logs


Inspecionar DuckDB para fazer consultas nas tabelas criadas


docker compose exec airflow python

import duckdb
con = duckdb.connect("/opt/airflow/project/warehouse.duckdb", read_only=True)
con.execute("show tables").fetchall()

Exemplos de comandos:

con.execute("""
  select *
  from int_bad_records
  limit 10
""").fetchdf()

con.execute("""
  select transaction_type, count(*) as qtd
  from stg_transactions
  group by 1
  order by qtd desc
""").fetchdf()

con.execute("""
  select *
  from stg_transactions
  limit 10
""").fetchdf()



Reprocessar do Zero

docker compose down -v
rm -rf out warehouse.duckdb
docker compose up -d


Observações
- DuckDB é usado como warehouse embarcado
- Data Quality é automatizado e auditável
- Solução open source e reproduzível
