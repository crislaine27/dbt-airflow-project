from __future__ import annotations

import glob
import json
import os
from dataclasses import dataclass
from typing import List, Tuple

import duckdb
import pandas as pd


@dataclass(frozen=True)
class Config:
    project_root: str
    warehouse_path: str
    models_dir: str
    tests_dir: str
    out_dir: str
    data_path: str


def default_config(project_root: str) -> Config:
    return Config(
        project_root=project_root,
        warehouse_path=os.path.join(project_root, "warehouse.duckdb"),
        models_dir=os.path.join(project_root, "source", "models"),
        tests_dir=os.path.join(project_root, "source", "tests"),
        out_dir=os.path.join(project_root, "out"),
        data_path=os.path.join(project_root, "data", "df_fraud_credit.csv"),
    )


def _read_sql(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _discover_models(models_dir: str) -> List[str]:
    # dbt execution order: staging -> intermediate 
    order = ["staging", "intermediate", "marts"]
    paths: List[str] = []
    for layer in order:
        layer_glob = os.path.join(models_dir, layer, "*.sql")
        paths.extend(sorted(glob.glob(layer_glob)))
    return paths


def _discover_tests(tests_dir: str) -> List[str]:
    return sorted(glob.glob(os.path.join(tests_dir, "*.sql")))


def _log_table(df: pd.DataFrame, name: str, rows: int = 20) -> None:
    print("\n" + "=" * 96)
    print(f"TABLE: {name}")
    print(f"Rows: {len(df):,} | Cols: {len(df.columns)}")
    print("-" * 96)

    if len(df) == 0:
        print("(empty)")
    else:
        print(" | ".join(df.columns))

        for _, row in df.head(rows).iterrows():
            print(" | ".join("" if pd.isna(v) else str(v) for v in row.values))

        if len(df) > rows:
            print(f"... ({len(df) - rows:,} more rows)")

    print("=" * 96 + "\n")


def ensure_dirs(cfg: Config) -> None:
    os.makedirs(cfg.out_dir, exist_ok=True)


def run_models(cfg: Config) -> None:
    """
    runs SQL models in order and materializes them as DuckDB tables.
    """
    ensure_dirs(cfg)

    if not os.path.exists(cfg.data_path):
        raise FileNotFoundError(f"Missing input data: {cfg.data_path}")

    con = duckdb.connect(cfg.warehouse_path)
    try:
        
        con.execute(f"SET file_search_path='{cfg.project_root}';")

        model_paths = _discover_models(cfg.models_dir)
        print(f"[run_models] Warehouse: {cfg.warehouse_path}")
        print(f"[run_models] Models found: {len(model_paths)}")

        for p in model_paths:
            sql = _read_sql(p)
            name = os.path.relpath(p, cfg.project_root)
            print(f"[run_models] Executing: {name}")
            con.execute(sql)

        print("[run_models] Done.")
    finally:
        con.close()


def run_tests(cfg: Config) -> dict:
    """
    Runs SQL tests. A test FAILS if it returns any rows.
    Returns a dict with Data Quality metrics.
    """
    ensure_dirs(cfg)

    con = duckdb.connect(cfg.warehouse_path)
    try:
        con.execute(f"SET file_search_path='{cfg.project_root}';")

        # Run tests

        tests = _discover_tests(cfg.tests_dir)
        print(f"[run_tests] Tests found: {len(tests)}")

        failed = []
        for p in tests:
            sql = _read_sql(p)
            name = os.path.splitext(os.path.basename(p))[0]
            df = con.execute(sql).df()
            if len(df) > 0:
                print(f"[FAIL] {name}: {len(df):,} failing rows")
                failed.append({"test": name, "failing_rows": int(len(df))})
            else:
                print(f"[PASS] {name}")

        
        # DQ metrics 
        total = con.execute("select count(*) from stg_transactions").fetchone()[0]
        inserted = con.execute("select count(*) from int_clean_transactions").fetchone()[0]
        error = total - inserted

        error_rate_pct = round((error / total) * 100, 2) if total else 0.0
        conformity_rate_pct = round((inserted / total) * 100, 2) if total else 0.0

        metrics = {
            "total_records": int(total),
            "inserted_records": int(inserted),
            "error_records": int(error),
            "error_rate_pct": error_rate_pct,
            "conformity_rate_pct": conformity_rate_pct,
            "tests_failed": failed,
        }

        out_path = os.path.join(cfg.out_dir, "dq_metrics.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)

        print(f"[run_tests] Wrote metrics: {out_path}")
        return metrics
    finally:
        con.close()


def publish_results(cfg: Config) -> None:
    """
    Prints the final marts as 'tables' in logs and exports them as CSV under out/.
    Also exports bad_records.csv for auditing and prints Data Quality metrics.
    """
    ensure_dirs(cfg)

    # publish is read-only,
    con = duckdb.connect(cfg.warehouse_path, read_only=True)
    try:

        avg_df = con.execute(
            "select * from mart_avg_risk_by_region"
        ).df()

        top3_df = con.execute(
            "select * from mart_top3_latest_sales"
        ).df()

        bad_df = con.execute(
            """
            select
              timestamp,
              transaction_type,
              receiving_address,
              amount,
              risk_score,
              location_region,
              err_missing_timestamp,
              err_missing_transaction_type,
              err_missing_receiving_address,
              err_missing_amount,
              err_negative_amount,
              err_risk_score_out_of_range,
              err_invalid_transaction_type,
              err_missing_location_region
            from int_bad_records
            """
        ).df()

        _log_table(avg_df, "mart_avg_risk_by_region", rows=10)
        _log_table(top3_df, "mart_top3_latest_sales", rows=3)
        _log_table(bad_df, "int_bad_records (audit)", rows=3)

      
        avg_df.to_csv(
            os.path.join(cfg.out_dir, "mart_avg_risk_by_region.csv"),
            index=False
        )
        top3_df.to_csv(
            os.path.join(cfg.out_dir, "mart_top3_latest_sales.csv"),
            index=False
        )
        bad_df.to_csv(
            os.path.join(cfg.out_dir, "bad_records.csv"),
            index=False
        )

        print("[publish] Exported CSV outputs to out/.")

        dq_path = os.path.join(cfg.out_dir, "dq_metrics.json")

        if os.path.exists(dq_path):
            with open(dq_path, "r", encoding="utf-8") as f:
                dq_metrics = json.load(f)

            print("\n" + "=" * 96)
            print("DATA QUALITY METRICS")
            print("=" * 96)

            for key, value in dq_metrics.items():
                print(f"{key}: {value}")

            print("=" * 96 + "\n")
        else:
            print("[publish] WARNING: dq_metrics.json not found.")

    finally:
        con.close()
