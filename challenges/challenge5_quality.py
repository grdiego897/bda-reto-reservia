"""Challenge 5 · The guard: stop the pipeline before it tells a lie."""
import polars as pl


def check(events: pl.DataFrame) -> None:
    known = {"booking_created", "booking_cancelled", "subscription_started", "subscription_cancelled"}
    unknown = set(events["event_type"]) - known
    if unknown:
        raise ValueError(f"Unknown event types: {unknown}")