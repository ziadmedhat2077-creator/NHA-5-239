"""Data access and scenario scoring shared by the dashboard and QA checks."""

from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CATEGORIES = ("day_of_week", "road_type", "weather", "visibility", "traffic_density", "cause")
NUMERIC_RANGES = {
    "hour": (0, 23), "is_weekend": (0, 1), "lanes": (1, 6),
    "traffic_signal": (0, 1), "temperature": (15, 40),
    "vehicles_involved": (1, 5), "is_peak_hour": (0, 1),
    "month": (1, 12), "day": (1, 31),
}
RAW_FEATURES = tuple(NUMERIC_RANGES) + CATEGORIES
DATA_COLUMNS = {
    "date", "hour", "day_of_week", "is_weekend", "road_type", "lanes",
    "traffic_signal", "weather", "visibility", "temperature", "traffic_density",
    "cause", "accident_severity", "vehicles_involved", "is_peak_hour", "risk_score",
}


class ProjectDataError(ValueError):
    """A local project artifact is missing or does not match its contract."""


def load_data(path=ROOT / "roads_dataset_cleaned.csv"):
    path = Path(path)
    if not path.is_file():
        raise ProjectDataError("The cleaned dataset is missing. Run clean.ipynb, then restart the app.")
    try:
        frame = pd.read_csv(path)
    except (OSError, ValueError) as exc:
        raise ProjectDataError("The cleaned dataset could not be read. Restore the project CSV.") from exc
    if not DATA_COLUMNS.issubset(frame.columns) or frame.empty:
        raise ProjectDataError("The cleaned dataset is empty or has an incompatible column schema.")
    if frame[list(DATA_COLUMNS)].isna().any().any():
        raise ProjectDataError("The cleaned dataset contains missing values. Run the data audit.")
    try:
        frame["record_date"] = pd.to_datetime(frame["date"], format="%d-%m-%Y", errors="raise")
        for column, (low, high) in NUMERIC_RANGES.items():
            if column in ("month", "day"):
                continue
            values = pd.to_numeric(frame[column], errors="raise")
            if not values.between(low, high).all():
                raise ValueError(column)
        scores = pd.to_numeric(frame["risk_score"], errors="raise")
        if not scores.between(0, 1).all():
            raise ValueError("risk_score")
    except (ValueError, TypeError) as exc:
        raise ProjectDataError("The dataset has invalid dates, numeric values, or risk scores.") from exc
    return frame


def category_options(frame):
    return {column: sorted(frame[column].astype(str).unique().tolist()) for column in CATEGORIES}


def load_model(path=ROOT / "models" / "risk_model.joblib"):
    path = Path(path)
    if not path.is_file():
        raise ProjectDataError("The prediction model is missing. Run code.ipynb, then restart the app.")
    try:
        bundle = joblib.load(path)
    except Exception as exc:
        raise ProjectDataError("The model could not be loaded. Use the tested dependencies and export it again.") from exc
    if not isinstance(bundle, dict) or not {"model", "feature_columns"}.issubset(bundle):
        raise ProjectDataError("The model bundle must contain model and feature_columns.")
    columns = bundle["feature_columns"]
    if not isinstance(columns, list) or not columns or not all(isinstance(c, str) for c in columns):
        raise ProjectDataError("The model feature schema is invalid.")
    if len(columns) != len(set(columns)) or any(c in columns for c in ("risk_score", "casualties", "accident_severity")):
        raise ProjectDataError("The model feature schema has duplicates or outcome columns.")
    if not callable(getattr(bundle["model"], "predict", None)):
        raise ProjectDataError("The model bundle does not contain a fitted predictor.")
    return bundle


def scenario_row(scenario_date, hour, road_type, lanes, traffic_signal, weather,
                 visibility, temperature, traffic_density, cause, vehicles_involved):
    if not isinstance(scenario_date, date):
        raise ProjectDataError("Choose a valid scenario date.")
    return {
        "hour": hour, "day_of_week": scenario_date.strftime("%A"),
        "is_weekend": int(scenario_date.weekday() >= 5), "road_type": road_type,
        "lanes": lanes, "traffic_signal": traffic_signal, "weather": weather,
        "visibility": visibility, "temperature": temperature,
        "traffic_density": traffic_density, "cause": cause,
        "vehicles_involved": vehicles_involved,
        "is_peak_hour": int(hour in (8, 9, 10, 17, 18, 19)),
        "month": scenario_date.month, "day": scenario_date.day,
    }


def encode_scenarios(rows, feature_columns, options):
    frame = pd.DataFrame(rows).copy()
    if frame.empty or not set(RAW_FEATURES).issubset(frame.columns):
        raise ProjectDataError("Complete all scenario fields before scoring.")
    for column in CATEGORIES:
        if not frame[column].isin(options[column]).all():
            raise ProjectDataError(f"Choose a supported value for {column.replace('_', ' ')}.")
    for column, (low, high) in NUMERIC_RANGES.items():
        values = pd.to_numeric(frame[column], errors="coerce")
        if not values.between(low, high).all() or (column != "temperature" and not (values % 1 == 0).all()):
            raise ProjectDataError(f"{column.replace('_', ' ').capitalize()} must be between {low} and {high}.")
        frame[column] = values
    encoded = pd.get_dummies(frame[list(RAW_FEATURES)], drop_first=False)
    return encoded.reindex(columns=feature_columns, fill_value=0)


def predict_scenarios(bundle, rows, options):
    encoded = encode_scenarios(rows, bundle["feature_columns"], options)
    try:
        scores = np.asarray(bundle["model"].predict(encoded), dtype=float)
    except Exception as exc:
        raise ProjectDataError("The model could not score this scenario. Check the exported feature schema.") from exc
    if scores.shape != (len(encoded),) or not np.isfinite(scores).all():
        raise ProjectDataError("The model returned an invalid score.")
    return np.clip(scores, 0.0, 1.0)


def risk_band(score):
    return "Low" if score < 0.35 else "Medium" if score < 0.65 else "High"


def filter_records(frame, weather=(), road_types=(), start=None, end=None):
    mask = pd.Series(True, index=frame.index)
    if weather:
        mask &= frame["weather"].isin(weather)
    if road_types:
        mask &= frame["road_type"].isin(road_types)
    if start is not None:
        mask &= frame["record_date"].dt.date >= start
    if end is not None:
        mask &= frame["record_date"].dt.date <= end
    return frame.loc[mask].copy()


def model_metrics(path=ROOT / "outputs" / "model_comparison.csv"):
    path = Path(path)
    if not path.is_file():
        return pd.DataFrame()
    return pd.read_csv(path)
