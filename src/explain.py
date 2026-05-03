import polars as pl

print(
    pl.scan_delta("data/lakehouse/silver")
    .filter(pl.col("ArrDelay") > 0)
    .select(["Origin", "ArrDelay"])
    .explain()
)