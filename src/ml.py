import polars as pl
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, accuracy_score
import mlflow
import mlflow.sklearn
from deltalake import DeltaTable
import numpy as np


def load_data():
    print("Loading data from GOLD...")

    df = (
        pl.scan_delta("data/lakehouse/gold/features")
        .collect()
        .sample(fraction=0.1)
        .to_pandas()
    )

    print(f"Shape: {df.shape}")

    df = pd.get_dummies(df, columns=["season"])
    df = df.drop(columns=["route"])

    X = df.drop(columns=["ArrDelay", "is_delayed"])
    y_reg = df["ArrDelay"]
    y_cls = df["is_delayed"]

    print(f"Features: {X.shape}")

    return train_test_split(X, y_reg, y_cls, test_size=0.2, random_state=42)


def train():
    print("===ML===")

    X_train, X_test, y_reg_train, y_reg_test, y_cls_train, y_cls_test = load_data()

    print("Starting MLflow run...")

    with mlflow.start_run():

        
        # REGRESSION (RF)
        print("Training RandomForestRegressor...")

        reg = RandomForestRegressor(n_estimators=20, random_state=42)
        reg.fit(X_train, y_reg_train)

        preds = reg.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_reg_test, preds))

        print(f"RMSE (RF): {rmse:.3f}")

        
        # REGRESSION (Linear)
        print("Training LinearRegression...")

        linreg = LinearRegression()
        linreg.fit(X_train, y_reg_train)

        preds_lr = linreg.predict(X_test)
        rmse_lr = np.sqrt(mean_squared_error(y_reg_test, preds_lr))

        print(f"RMSE (Linear): {rmse_lr:.3f}")

        
        # CLASSIFICATION
        print("Training RandomForestClassifier...")

        clf = RandomForestClassifier(n_estimators=20, random_state=42)
        clf.fit(X_train, y_cls_train)

        preds_cls = clf.predict(X_test)
        acc = accuracy_score(y_cls_test, preds_cls)

        print(f"Accuracy: {acc:.3f}")

        
        # FEATURE IMPORTANCE
        importances = dict(zip(X_train.columns, reg.feature_importances_))

        
        # DELTA VERSION
        dt = DeltaTable("data/lakehouse/gold/features")

        print(f"Gold version: {dt.version()}")

        
        # LOGGING
        mlflow.log_param("gold_version", dt.version())
        mlflow.log_param("rf_n_estimators", 20)

        mlflow.log_metric("rmse_rf", rmse)
        mlflow.log_metric("rmse_linear", rmse_lr)
        mlflow.log_metric("accuracy", acc)

        mlflow.log_dict(importances, "feature_importance.json")

        mlflow.sklearn.log_model(reg, name="rf_regressor", serialization_format="cloudpickle")
        mlflow.sklearn.log_model(linreg, name="linear_regressor", serialization_format="cloudpickle")
        mlflow.sklearn.log_model(clf, name="rf_classifier", serialization_format="cloudpickle")

    print("ML finished")