"""Reproduce the original notebooks in a temporary folder and export evidence."""

import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from road_risk import category_options, encode_scenarios, load_data, load_model


def main():
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    figures = output / "charts"
    figures.mkdir(exist_ok=True)
    namespace = {"__name__": "__main__", "display": lambda *args, **kwargs: None}
    evidence = {"date": "2026-12-04", "notebooks": [], "model_unchanged": True}
    original_hash = hashlib.sha256((ROOT / "models/risk_model.joblib").read_bytes()).hexdigest()
    previous = Path.cwd()
    original_show = plt.show
    plt.show = lambda *args, **kwargs: plt.close("all")
    try:
        with tempfile.TemporaryDirectory(prefix="road_risk_reproduce_") as tmp:
            shutil.copy2(ROOT / "roads_dataset.csv", Path(tmp) / "roads_dataset.csv")
            os.chdir(tmp)
            with (output / "notebook_execution.log").open("w", encoding="utf-8") as log:
                for name in ("clean.ipynb", "code.ipynb"):
                    start = time.perf_counter()
                    notebook = json.loads((ROOT / name).read_text(encoding="utf-8"))
                    cells = 0
                    for index, cell in enumerate(notebook["cells"]):
                        if cell["cell_type"] != "code":
                            continue
                        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                            exec(compile("".join(cell["source"]), f"{name}:cell-{index}", "exec"), namespace)
                        cells += 1
                    evidence["notebooks"].append({"file": name, "code_cells": cells, "status": "PASS", "seconds": round(time.perf_counter() - start, 3)})
            pd.testing.assert_frame_equal(pd.read_csv(Path(tmp) / "roads_dataset_cleaned.csv"), pd.read_csv(ROOT / "roads_dataset_cleaned.csv"))
            evidence["cleaned_csv_reproduced"] = True
            os.chdir(previous)
    finally:
        os.chdir(previous)
        plt.show = original_show
    metrics = []
    for title, key in [("Ridge Regression", "ridge"), ("Linear Regression", "lr"), ("Gradient Boosting", "gb"), ("Random Forest (tuned)", "rf")]:
        model = namespace[key + "_model"]
        pred = model.predict(namespace["X_test"])
        metrics.append({"Model": title, "Train R2": model.score(namespace["X_train"], namespace["y_train"]), "Test R2": r2_score(namespace["y_test"], pred), "MAE": mean_absolute_error(namespace["y_test"], pred), "RMSE": float(np.sqrt(mean_squared_error(namespace["y_test"], pred)))})
    pd.DataFrame(metrics).to_csv(output / "model_comparison.csv", index=False, float_format="%.8f")
    data = load_data()
    bundle = load_model()
    inputs = data.drop(columns=["record_date", "risk_score", "accident_severity", "date"]).copy()
    inputs["month"] = data.record_date.dt.month
    inputs["day"] = data.record_date.dt.day
    options = category_options(data)
    encoded = encode_scenarios(inputs, bundle["feature_columns"], options)
    reference = namespace["X"].reindex(columns=bundle["feature_columns"])
    np.testing.assert_allclose(encoded.astype(float).to_numpy(), reference.astype(float).to_numpy())
    np.testing.assert_allclose(bundle["model"].predict(namespace["X_test"]), namespace["ridge_pred"], atol=1e-12)
    evidence["all_record_encoding_matches_training"] = True
    evidence["saved_model_matches_retrained_ridge"] = True
    sample = encoded.iloc[:1]
    bundle["model"].predict(sample)
    timings = []
    for _ in range(100):
        start = time.perf_counter()
        bundle["model"].predict(sample)
        timings.append((time.perf_counter() - start) * 1000)
    evidence["inference_ms"] = {"median": float(np.median(timings)), "p95": float(np.percentile(timings, 95)), "samples": 100, "scope": "warm model.predict only; excludes browser, data loading and encoding"}
    evidence["rows"] = len(data)
    evidence["columns"] = 16
    evidence["null_cells"] = int(data.isna().sum().sum())
    evidence["duplicate_rows"] = int(data.drop(columns="record_date").duplicated().sum())
    evidence["model_sha256"] = original_hash
    assert hashlib.sha256((ROOT / "models/risk_model.joblib").read_bytes()).hexdigest() == original_hash
    (output / "evaluation_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    for column, title in [("weather", "Average recorded risk index by weather"), ("visibility", "Average recorded risk index by visibility"), ("traffic_density", "Average recorded risk index by traffic density")]:
        values = data.groupby(column).risk_score.agg(["mean", "count"])
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        ax.bar(values.index, values["mean"], color=["#1767ae", "#7057a3", "#218275"])
        ax.set(title=title, ylabel="Mean risk index", ylim=(0, 1))
        for i, row in enumerate(values.itertuples()):
            ax.text(i, row.mean + .025, f"{row.mean:.3f}\nn={row.count:,}", ha="center", fontsize=10)
        fig.savefig(figures / f"risk_by_{column}.png", dpi=180)
        plt.close(fig)
        values.to_csv(output / f"risk_by_{column}.csv")
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.scatter(namespace["y_test"], namespace["ridge_pred"], s=7, alpha=.2, color="#1767ae")
    ax.plot([0, 1], [0, 1], color="#d07b30", linestyle="--")
    ax.set(xlabel="Recorded risk index", ylabel="Predicted risk index", title="Ridge: held-out records", xlim=(0, 1), ylim=(0, 1))
    fig.savefig(figures / "ridge_actual_vs_predicted.png", dpi=180)
    plt.close(fig)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
