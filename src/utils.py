from pathlib import Path

BRONZE_PATH = "data/lakehouse/bronze"
SILVER_PATH = "data/lakehouse/silver"
GOLD_PATH = "data/lakehouse/gold"


def ensure_dirs():
    Path(BRONZE_PATH).mkdir(parents=True, exist_ok=True)
    Path(SILVER_PATH).mkdir(parents=True, exist_ok=True)
    Path(GOLD_PATH).mkdir(parents=True, exist_ok=True)