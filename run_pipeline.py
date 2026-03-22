from __future__ import annotations

import argparse
import os

from src.io import ensure_raw_data
from src.runner import default_config, run_models, run_tests, publish_results


def main() -> None:
    parser = argparse.ArgumentParser(description="dbt with DuckDB pipeline runner (run + test + publish).")
    parser.add_argument("--project-root", default=".", help="Project root (default: .)")
    parser.add_argument("--input", default=None, help="input CSV path to copy into data/transactions.csv")
    parser.add_argument("--gdrive-url", default=None, help="direct download URL for the CSV (If needed)")
    args = parser.parse_args()

    project_root = os.path.abspath(args.project_root)
    ensure_raw_data(project_root, input_path=args.input, gdrive_direct_url=args.gdrive_url)

    cfg = default_config(project_root)
    run_models(cfg)
    run_tests(cfg)
    publish_results(cfg)

    print(f"[done] Outputs are in: {cfg.out_dir}")
    print(f"[done] DuckDB warehouse file: {cfg.warehouse_path}")


if __name__ == "__main__":
    main()
