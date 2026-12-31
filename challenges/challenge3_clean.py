"""Challenge 3 · Data that you can trust, and one metric.

The two functions receive DataFrames with the same columns as the tables
(`events`: id, user_id, event_type, ts, payload; `users`: id, email, plan, signup_date).
Write your decisions in DEFINITION.md.
"""
import polars as pl


def clean(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    real = users.filter(~pl.col("email").str.ends_with("@reservia.test"))
    return (
        events.join(real, left_on="user_id", right_on="id", how="semi")
        .unique(pl.col("payload").str.json_path_match("$.event_id"), keep="first", maintain_order=True)
        .with_columns(pl.col("event_type").replace("subscription_canceled", "subscription_cancelled"))
    )


def monthly_churn(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    real = users.filter(~pl.col("email").str.ends_with("@reservia.test"))
    cancels = (
        events.filter(pl.col("event_type") == "subscription_cancelled")
        .group_by("user_id")
        .agg(cancel=pl.col("ts").min().dt.date())
    )
    customers = real.join(cancels, left_on="id", right_on="user_id", how="left")

    rows = []
    for month in events["ts"].dt.date().dt.truncate("1mo").unique().sort():
        base = customers.filter(
            (pl.col("signup_date") < month) & (pl.col("cancel").is_null() | (pl.col("cancel") >= month))
        ).height
        churned = customers.filter(pl.col("cancel").dt.truncate("1mo") == month).height
        rows.append((f"{month:%Y-%m}", base, churned, churned / base))

    return pl.DataFrame(rows, schema=["month", "base", "churned", "rate"], orient="row")