import polars as pl
from deltalake import write_deltalake
from utils import BRONZE_PATH
import os
from deltalake import DeltaTable

SOURCE_PATH = "data/raw/flight_data.parquet"


def load_all_days():
    print("===BRONZE LOAD===")

    try:
        dt = DeltaTable(BRONZE_PATH)
        print("Bronze already exists -> skipping load")
        return pl.scan_delta(BRONZE_PATH)
    except Exception:
        print("Bronze not found or corrupted -> rebuilding")

    df = pl.read_parquet(SOURCE_PATH)

    df = df.with_columns([
        pl.col("Year").cast(pl.Int32),
        pl.col("Month").cast(pl.Int32),
        pl.col("ArrDelay").cast(pl.Float64),
        pl.col("DepDelay").cast(pl.Float64),
        pl.col("Cancelled").cast(pl.Int8),
        pl.col("CRSDepTime").cast(pl.Int32),
        pl.col("Origin").cast(pl.Utf8),
        pl.col("Dest").cast(pl.Utf8),
        pl.col("FlightDate").cast(pl.Utf8),
    ])

    days = df["FlightDate"].unique().to_list()

    for d in sorted(days):
        print(f"Processing {d}")

        batch = df.filter(pl.col("FlightDate") == d)

        write_deltalake(
            BRONZE_PATH,
            batch.to_arrow(),
            mode="append",
            schema_mode="merge"
        )

    return pl.scan_delta(BRONZE_PATH)