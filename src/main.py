from bronze import load_all_days
from silver import merge_silver
from gold import build_aggregates, build_features, write_gold
from delta_ops import run_all
from ml import train
from utils import ensure_dirs


def main():
    ensure_dirs()
    
    # BRONZE
    df_lazy = load_all_days()   

    # SILVER
    merge_silver(df_lazy)

    # GOLD
    agg = build_aggregates()
    features = build_features()

    write_gold(agg, "data/lakehouse/gold/aggregates")
    write_gold(features, "data/lakehouse/gold/features")

    # DELTA OPS
    run_all()

    # ML
    train()


if __name__ == "__main__":
    main()