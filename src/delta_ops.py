from deltalake import DeltaTable
import polars as pl
from utils import SILVER_PATH


def run_all():
    dt = DeltaTable(SILVER_PATH)

    print("OPTIMIZE")
    dt.optimize.compact()

    print("Z-ORDER")
    dt.optimize.z_order(["Origin"])

    print("VACUUM")
    dt.vacuum(retention_hours=168)

    print("TIME TRAVEL")
    df = pl.scan_delta(SILVER_PATH, version=0)
    print(df.collect().head())