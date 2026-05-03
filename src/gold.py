import polars as pl
from deltalake import write_deltalake, DeltaTable
from utils import SILVER_PATH

# AGGREGATES
def build_aggregates():
    df = pl.scan_delta(SILVER_PATH)

    columns_order = [
        "Origin", "hour", "season", "route",
        "avg_delay", "num_flights", "agg_type"
    ]

    # airport + hour
    agg_airport_hour = (
        df.group_by(["Origin", "hour"])
        .agg([
            pl.mean("ArrDelay").alias("avg_delay"),
            pl.count().alias("num_flights")
        ])
        .with_columns([
            pl.lit(None).cast(pl.Utf8).alias("season"),
            pl.lit(None).cast(pl.Utf8).alias("route"),
            pl.lit("airport_hour").alias("agg_type")
        ])
        .select(columns_order)
    )

    # season
    agg_season = (
        df.group_by(["season"])
        .agg([
            pl.mean("ArrDelay").alias("avg_delay"),
            pl.count().alias("num_flights")
        ])
        .with_columns([
            pl.lit(None).cast(pl.Utf8).alias("Origin"),
            pl.lit(None).cast(pl.Int32).alias("hour"),
            pl.lit(None).cast(pl.Utf8).alias("route"),
            pl.lit("season").alias("agg_type")
        ])
        .select(columns_order)
    )

    # route
    agg_route = (
        df.group_by(["route"])
        .agg([
            pl.mean("ArrDelay").alias("avg_delay"),
            pl.count().alias("num_flights")
        ])
        .with_columns([
            pl.lit(None).cast(pl.Utf8).alias("Origin"),
            pl.lit(None).cast(pl.Int32).alias("hour"),
            pl.lit(None).cast(pl.Utf8).alias("season"),
            pl.lit("route").alias("agg_type")
        ])
        .select(columns_order)
    )

    return pl.concat([agg_airport_hour, agg_season, agg_route])



# FEATURES
def build_features():
    return (
        pl.scan_delta(SILVER_PATH)
        .with_columns([
            (pl.col("ArrDelay") > 15).cast(pl.Int8).alias("is_delayed")
        ])
        .select([
            "hour",
            "day_of_week",
            "Month",
            "Year",
            "season",
            "route",
            "ArrDelay",
            "is_delayed"
        ])
    )



# WRITE GOLD
def write_gold(df: pl.LazyFrame, path: str):
    print(f"Writing GOLD → {path}")

    data = df.collect()

    write_deltalake(
        path,
        data.to_arrow(),
        mode="overwrite",
        schema_mode="merge"
    )

    dt = DeltaTable(path)
    print(f"GOLD version: {dt.version()}")