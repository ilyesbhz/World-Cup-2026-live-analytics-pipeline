"""
pipeline.py
-----------
Prefect flow — orchestrates the full World Cup ETL pipeline.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from prefect import flow, task, get_run_logger
from datetime import datetime, timezone

from extract.client  import FootballAPIClient
from extract.extract import extract_all
from load.load       import load_all
from rich.console    import Console

console = Console()


@task(retries=3, retry_delay_seconds=30)
def extract_task() -> dict:
    logger = get_run_logger()
    logger.info("Starting extraction...")
    client = FootballAPIClient()
    try:
        data = extract_all(client)
        logger.info(f"Extracted {sum(len(v) for v in data.values())} total rows")
        return {k: v.to_dict(orient="records") for k, v in data.items()}
    finally:
        client.close()


@task(retries=2, retry_delay_seconds=15)
def load_task(data_dicts: dict):
    import pandas as pd
    logger = get_run_logger()
    logger.info("Loading to PostgreSQL...")
    data = {k: pd.DataFrame(v) for k, v in data_dicts.items()}
    load_all(data)
    logger.info("Load complete")


@task
def dbt_task():
    """Run dbt transformations after load."""
    import subprocess
    logger = get_run_logger()

    dbt_path = (
        r"C:\Users\ilyesbhz\AppData\Local\Packages"
        r"\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0"
        r"\LocalCache\local-packages\Python313\Scripts\dbt.exe"
    )
    dbt_dir = os.path.join(
        os.path.dirname(__file__), "..", "dbt_wc"
    )

    result = subprocess.run(
        [dbt_path, "run"],
        cwd=dbt_dir,
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        logger.info("dbt run successful")
    else:
        logger.warning(f"dbt run issues:\n{result.stderr}")


@flow(name="worldcup2026-etl",
      description="World Cup 2026 live data pipeline")
def worldcup_pipeline():
    logger = get_run_logger()
    logger.info(
        f"Pipeline started at "
        f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}"
    )

    data = extract_task()
    load_task(data)
    dbt_task()

    logger.info("Pipeline complete")


if __name__ == "__main__":
    worldcup_pipeline()