"""
scheduler.py
------------
Deploys the Prefect pipeline to run every 30 minutes.
Run this once to register the schedule, then keep it running.
"""

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from prefect import serve
from datetime import timedelta
from pipeline import worldcup_pipeline

if __name__ == "__main__":
    print("Starting World Cup 2026 pipeline scheduler...")
    print("Pipeline will run every 30 minutes.")
    print("Press Ctrl+C to stop.\n")

    worldcup_pipeline.serve(
        name="worldcup-30min",
        interval=timedelta(minutes=30),
        tags=["worldcup", "football", "live"]
    )