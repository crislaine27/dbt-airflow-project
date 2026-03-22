from __future__ import annotations

import os
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.io import ensure_raw_data
from src.runner import default_config, run_models, run_tests, publish_results

PROJECT_ROOT = "/opt/airflow/project"
INPUT_PATH = os.path.join(PROJECT_ROOT, "data", "df_fraud_credit.csv")


def ingest_raw():
    ensure_raw_data(PROJECT_ROOT)


def models():
    cfg = default_config(PROJECT_ROOT)
    run_models(cfg)


def tests():
    cfg = default_config(PROJECT_ROOT)
    run_tests(cfg)


def publish():
    cfg = default_config(PROJECT_ROOT)
    publish_results(cfg)


with DAG(
    dag_id="transaction_status_pipeline",
    start_date=datetime(2025, 12, 1),
    schedule=None,
    catchup=False,
    tags=["transaction", "dbt", "sales"],
) as dag:

    t1 = PythonOperator(task_id="ingest_raw", python_callable=ingest_raw)
    t2 = PythonOperator(task_id="run_models", python_callable=models)
    t3 = PythonOperator(task_id="run_dq_tests", python_callable=tests)
    t4 = PythonOperator(task_id="publish_status", python_callable=publish)

    t1 >> t2 >> t3 >> t4
