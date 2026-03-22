from __future__ import annotations

import os
import shutil
from typing import Optional

import requests


def ensure_raw_data(
    project_root: str,
    input_path: Optional[str] = None,
    gdrive_direct_url: Optional[str] = None,
) -> str:
    """
    Ensures the pipeline input CSV
    """
    data_dir = os.path.join(project_root, "data")
    os.makedirs(data_dir, exist_ok=True)
    target = os.path.join(data_dir, "df_fraud_credit.csv")

    if input_path:
        shutil.copyfile(input_path, target)
        print(f"[ingest_raw] Copied input file to: {target}")
        return target

    if gdrive_direct_url:
        print(f"[ingest_raw] Downloading CSV to: {target}")
        r = requests.get(gdrive_direct_url, timeout=60)
        r.raise_for_status()
        with open(target, "wb") as f:
            f.write(r.content)
        return target

    if not os.path.exists(target):
        raise FileNotFoundError(f"Input CSV not found at {target}. Provide input_path or gdrive_direct_url.")
    print(f"[ingest_raw] Using existing input at: {target}")
    return target
