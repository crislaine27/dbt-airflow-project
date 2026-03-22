# Pipeline de Transações (dbt + Airflow)

Este repositório contém um pipeline de processamento de dados leve que integra código Python, DAGs do Airflow e modelos/dbt SQL. Ele inclui exemplos de transformação, testes SQL e um fluxo de execução via `run_pipeline.py`.

## Conteúdo principal

- **Descrição**: pipeline para processar e validar transações, calcular risco e gerar marts.
- **Orquestração**: DAGs em [dags/transaction_status_dag.py](dags/transaction_status_dag.py#L1).
- **Runner**: script de execução principal em [run_pipeline.py](run_pipeline.py#L1).
- **Código auxiliar**: lógica em [src/runner.py](src/runner.py#L1) e [src/io.py](src/io.py#L1).
- **Dependências**: [requirements.txt](requirements.txt#L1).

## Pré-requisitos

- Python 3.9+ (recomendado)
- Docker & Docker Compose (opcional, para serviços auxiliares)
- dbt (opcional, para executar testes e modelos se desejar)

## Instalação rápida

1. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

2. Instale dependências:

```bash
pip install -r requirements.txt
```

## Executando o pipeline

- Execução simples (modo local):

```bash
python run_pipeline.py
```

- Se usar serviços via Docker Compose:

```bash
docker-compose up
```

Observação: o comportamento concreto depende das configurações de ambiente e de conexões externas (ex.: bancos). Verifique os parâmetros e variáveis de ambiente no código se necessário.

## Estrutura do projeto (resumo)

- `dags/` — DAGs do Airflow; principal: [transaction_status_dag.py](dags/transaction_status_dag.py#L1)
- `source/models/` — modelos SQL (staging, intermediate, marts)
- `tests/` — testes SQL relacionados aos modelos
- `data/`, `sample_data/` — dados de exemplo
- `src/` — utilitários Python (I/O, runner)

## Executando testes (dbt / SQL)

Se quiser executar os testes SQL providos (necessário ter dbt configurado):

```bash
# Inicialize seu projeto dbt conforme sua configuração local
dbt test
```

Os testes disponíveis estão em `tests/` e verificam regras como não-nulos, intervalos de valores e tipos válidos.

## Como contribuir

- Abra uma issue para discutir mudanças.
- Envie PRs pequenas e focadas com descrições claras.

## Observações finais

- Este README é um ponto de partida; adapte instruções de execução e conexões conforme seu ambiente (Airflow, bancos, credenciais).
- Se quiser, posso atualizar o README com exemplos mais específicos (ex.: variáveis de ambiente, configuração do Airflow, passos detalhados do dbt). Basta dizer o que prefere.

---
Arquivo criado a partir do repositório local.
# dbt-like Pipeline (DuckDB) + Airflow (optional)

This project implements the technical challenge in a **dbt** :
- SQL models organized by layer: `staging/`, `intermediate/`, `marts/`
- SQL tests that fail the run if any row violates rules 
- DuckDB as an embedded analytical warehouse (single local file `warehouse.duckdb`)
- Airflow DAG for orchestration

## What gets created
### Models (tables)
- `stg_transactions`: raw ingestion + typed columns + error/anomaly flags
- `int_bad_records`: records that fail hard rules
- `int_clean_transactions`: valid records
- `mart_avg_risk_by_region`: avg risk_score by location_region (desc)
- `mart_top3_latest_sales`: top 3 receiving_address by amount, considering only latest sale per address

### Outputs
Under `out/`:
- `mart_avg_risk_by_region.csv`
- `mart_top3_latest_sales.csv`
- `dq_metrics.json`
- `bad_records.csv`

## Quick run (no Airflow)
```bash
python -m venv .venv
source .venv/bin/activate  
pip install -r requirements.txt

python run_pipeline.py --project-root .
```

## Airflow (docker)
```bash
docker compose up -d
```
Open Airflow UI at http://localhost:8080
- user: `airflow`
- password: shown in container logs

Run DAG: `transaction_status_pipeline`

### Where to see outputs
- Task logs in Airflow UI (tables printed)
- Local folder `out/` (mounted volume)

## Input
Default input is `data/df_fraud_credit.csv'
