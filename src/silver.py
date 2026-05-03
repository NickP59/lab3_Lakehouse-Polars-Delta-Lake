import polars as pl
from deltalake import DeltaTable
from deltalake.writer import write_deltalake
import os

SILVER_PATH = "data/lakehouse/silver"

# TRANSFORM (lazy)
def transform(df: pl.LazyFrame) -> pl.LazyFrame:
    return (
        df
        .filter(pl.col("Cancelled") == 0)
        .filter(pl.col("ArrDelay").is_not_null())
        .filter(pl.col("ArrDelay").abs() < 300)

        # сначала приводим дату
        .with_columns(
            pl.col("FlightDate")
            .str.strptime(pl.Date, strict=False)
            .alias("FlightDate")
        )

        # затем остальные признаки
        .with_columns([
            (pl.col("CRSDepTime") // 100).alias("hour"),

            pl.col("FlightDate").dt.weekday().alias("day_of_week"),

            pl.when(pl.col("Month").is_in([12, 1, 2])).then(pl.lit("winter"))
              .when(pl.col("Month").is_in([3, 4, 5])).then(pl.lit("spring"))
              .when(pl.col("Month").is_in([6, 7, 8])).then(pl.lit("summer"))
              .otherwise(pl.lit("autumn")).alias("season"),

            (pl.col("Origin") + "_" + pl.col("Dest")).alias("route"),
        ])

        .select([
            "Year", "Month", "FlightDate",
            "Origin", "Dest",
            "hour", "day_of_week",
            "season", "route",
            "ArrDelay"
        ])
    )



# MERGE INTO SILVER
def merge_silver(df_lazy: pl.LazyFrame):
    print("=== SILVER ===")

    df = transform(df_lazy).collect()

    merge_keys = [
        "Year", "Month",
        "FlightDate", "Origin", "Dest",
        "hour", "day_of_week", "season", "route"
    ]

    # убираем дубли
    df = (
        df.group_by(merge_keys)
          .agg(pl.mean("ArrDelay").alias("ArrDelay"))
    )

    if not os.path.exists(SILVER_PATH):
        print("Creating silver table...")

        write_deltalake(
            SILVER_PATH,
            df.to_arrow(),
            mode="overwrite",
            partition_by=["Year", "Month"]
        )
        return

    try:
        print("Running MERGE...")

        dt = DeltaTable(SILVER_PATH)

        (
            dt.merge(
                source=df.to_arrow(),
                predicate=" AND ".join([f"t.{k} = s.{k}" for k in merge_keys]),
                source_alias="s",
                target_alias="t"
            )
            .when_matched_update_all()
            .when_not_matched_insert_all()
            .execute()
        )

        print("MERGE OK")

    except Exception as e:
        print("MERGE FAILED -> fallback overwrite")
        print(e)

        write_deltalake(
            SILVER_PATH,
            df.to_arrow(),
            mode="overwrite",
            partition_by=["Year", "Month"]
        )