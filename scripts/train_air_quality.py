"""Train, compare and export the complementary air-quality regressor.

The exploratory work lives in Air-quality/t.ipynb. This script reproduces that
feature set with the pinned runtime dependencies, saves the selected model and
writes the metrics/aggregates the dashboard reads.
"""

from pathlib import Path
import json
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from air_quality import MODEL_FEATURES, TARGET, clean_data  # noqa: E402

MODELS = ("Ridge Regression", "Linear Regression", "Gradient Boosting", "Random Forest")


def main():
    data = clean_data()
    features = data[list(MODEL_FEATURES)]
    target = data[TARGET]
    # Chronological hold-out matches the notebook (no shuffle) so the split respects time.
    x_train, x_test, y_train, y_test = train_test_split(features, target, test_size=0.2, shuffle=False)
    scaler = StandardScaler()
    x_train_scaled = scaler.fit_transform(x_train)
    x_test_scaled = scaler.transform(x_test)

    estimators = {
        "Ridge Regression": (Ridge(alpha=1.0), x_train_scaled, x_test_scaled),
        "Linear Regression": (LinearRegression(), x_train_scaled, x_test_scaled),
        "Gradient Boosting": (GradientBoostingRegressor(random_state=42), x_train, x_test),
        "Random Forest": (RandomForestRegressor(n_estimators=100, random_state=2), x_train, x_test),
    }
    rows = []
    for name, (model, train, test) in estimators.items():
        model.fit(train, y_train)
        prediction = model.predict(test)
        rows.append({
            "Model": name,
            "Train R2": model.score(train, y_train),
            "Test R2": r2_score(y_test, prediction),
            "MAE": mean_absolute_error(y_test, prediction),
            "RMSE": float(np.sqrt(mean_squared_error(y_test, prediction))),
        })
    comparison = pd.DataFrame(rows)
    outputs = ROOT / "outputs"
    outputs.mkdir(exist_ok=True)
    comparison.to_csv(outputs / "air_quality_model_comparison.csv", index=False, float_format="%.8f")

    # Gradient Boosting is the best held-out regressor in the notebook comparison.
    bundle = {"model": estimators["Gradient Boosting"][0], "feature_columns": list(MODEL_FEATURES), "target": TARGET}
    joblib.dump(bundle, ROOT / "models" / "air_quality_model.joblib")

    data.groupby("Hour")[TARGET].agg(["mean", "count"]).reindex(range(24)).to_csv(outputs / "air_quality_by_hour.csv")
    data.groupby("Month")[TARGET].agg(["mean", "count"]).reindex(range(1, 13)).to_csv(outputs / "air_quality_by_month.csv")
    columns = list(MODEL_FEATURES) + [TARGET]
    data[columns].corr()[TARGET].drop(TARGET).sort_values().to_csv(outputs / "air_quality_correlations.csv")

    summary = {
        "rows": int(len(data)),
        "columns": int(data.shape[1]),
        "target_range": [float(target.min()), float(target.max())],
        "target_terciles": [float(target.quantile(1 / 3)), float(target.quantile(2 / 3))],
        "selected_model": "Gradient Boosting",
        "test_r2": float(comparison.loc[comparison.Model == "Gradient Boosting", "Test R2"].iloc[0]),
    }
    (outputs / "air_quality_evidence.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(comparison.to_string(index=False))


if __name__ == "__main__":
    main()
