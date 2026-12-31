"""Challenge 4 · The full pipeline, with one command.

Run:  python -m challenges.challenge4_pipeline
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import polars as pl

from challenges.challenge2_ingest import ingest
from challenges.challenge3_clean import clean, monthly_churn
from challenges.challenge5_quality import check
from lib.connection import buckets, read_parquet, s3, upload_parquet


def main(until: str | None = None) -> pl.DataFrame:
    ingest()
    events = read_parquet("raw", "events.parquet")
    users = read_parquet("raw", "users.parquet")
    if until:
        limit = pl.lit(datetime.fromisoformat(until)).dt.replace_time_zone("UTC")
        events = events.filter(pl.col("ts") < limit)
    events = clean(events, users)
    check(events)
    churn = monthly_churn(events, users)
    if "clean" not in buckets():
        s3().create_bucket(Bucket="clean")
    upload_parquet(events, "clean", "events.parquet")
    upload_parquet(churn, "clean", "monthly_churn.parquet")
    with pl.Config(tbl_formatting="MARKDOWN", tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True):
        Path("report.md").write_text(str(churn))
    return churn


if __name__ == "__main__":
    print(main())