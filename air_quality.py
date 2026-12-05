"""Complementary air-quality context shared by the dashboard and QA checks.

This module is deliberately separate from :mod:`road_risk`. The air-quality
source (UCI Air Quality, a 2004 Lisbon sensor series) does not overlap with the
road records in time or place, so its signal is exposed as a supporting
environmental context instead of being fused into the road-risk feature vector.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from road_risk import ProjectDataError

ROOT = Path(__file__).resolve().parent
SOURCE_CSV = ROOT / "Air-quality" / "AirQualityUCI.csv"
TARGET = "CO(GT)"

# Metal-oxide sensor responses, matching the exploratory notebook's feature set.
SENSOR_FEATURES = ("PT08.S1(CO)", "PT08.S2(NMHC)", "PT08.S3(NOx)", "PT08.S4(NO2)", "PT08.S5(O3)")
# Local weather instruments carried by the same station.
WEATHER_FEATURES = ("T", "RH", "AH")
# Calendar fields derived from the recorded timestamp.
TIME_FEATURES = ("Hour", "Day", "Month")
MODEL_FEATURES = SENSOR_FEATURES + WEATHER_FEATURES + TIME_FEATURES
# Columns the original notebook interpolates after the missing-value marker is removed.
INTERPOLATED = SENSOR_FEATURES + WEATHER_FEATURES
MISSING_MARKER = -200
RAW_COLUMNS = ("Date", "Time", TARGET, *MODEL_FEATURES)
# Prototype display bands for the predicted CO concentration. These are the cleaned
# target's observed terciles (1.3 and 2.4), not a regulatory air-quality index.
BAND_THRESHOLDS = (1.3, 2.4)


def clean_data(path=SOURCE_CSV):
    """Reproduce the exploratory notebook's cleaning on the air-quality CSV."""
    path = Path(path)
    if not path.is_file():
        raise ProjectDataError("The air-quality source CSV is missing. Restore Air-quality/AirQualityUCI.csv.")
    try:
        frame = pd.read_csv(path, sep=";", decimal=",")
    except (OSError, ValueError) as exc:
        raise ProjectDataError("The air-quality CSV could not be read. Restore the supplied file.") from exc
    frame = frame.dropna(axis=1, how="all").dropna(how="all").drop_duplicates()
    if TARGET not in frame.columns or "Date" not in frame.columns or "Time" not in frame.columns:
        raise ProjectDataError("The air-quality CSV is missing its date, time or CO(GT) columns.")
    try:
        frame = frame.replace(MISSING_MARKER, np.nan).dropna(subset=[TARGET])
        frame[list(INTERPOLATED)] = frame[list(INTERPOLATED)].interpolate().ffill().bfill()
        frame["DateTime"] = pd.to_datetime(
            frame["Date"] + " " + frame["Time"].str.replace(".", ":", regex=False),
            format="%d/%m/%Y %H:%M:%S", errors="raise",
        )
    except (KeyError, ValueError, TypeError) as exc:
        raise ProjectDataError("The air-quality CSV has invalid dates, times or sensor values.") from exc
    frame["Hour"] = frame["DateTime"].dt.hour
    frame["Day"] = frame["DateTime"].dt.day_of_week
    frame["Month"] = frame["DateTime"].dt.month
    for column in MODEL_FEATURES:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame.empty or frame[list(MODEL_FEATURES) + [TARGET]].isna().any().any():
        raise ProjectDataError("The cleaned air-quality table has missing model inputs.")
    return frame


def load_data(path=SOURCE_CSV):
    """Load and validate the cleaned air-quality table."""
    return clean_data(path)


def feature_bounds(frame):
    """Return (minimum, maximum, median) per model feature for form defaults and limits."""
    bounds = {}
    for column in MODEL_FEATURES:
        values = pd.to_numeric(frame[column], errors="raise")
        bounds[column] = (float(values.min()), float(values.max()), float(values.median()))
    return bounds


def load_model(path=ROOT / "models" / "air_quality_model.joblib"):
    """Load the saved air-quality regressor and its ordered feature schema."""
    path = Path(path)
    if not path.is_file():
        raise ProjectDataError("The air-quality model is missing. Run scripts/train_air_quality.py, then restart the app.")
    try:
        bundle = joblib.load(path)
    except Exception as exc:
        raise ProjectDataError("The air-quality model could not be loaded. Use the tested dependencies and export it again.") from exc
    if not isinstance(bundle, dict) or not {"model", "feature_columns"}.issubset(bundle):
        raise ProjectDataError("The air-quality bundle must contain model and feature_columns.")
    columns = bundle["feature_columns"]
    if list(columns) != list(MODEL_FEATURES):
        raise ProjectDataError("The air-quality feature schema does not match the model contract.")
    if not callable(getattr(bundle["model"], "predict", None)):
        raise ProjectDataError("The air-quality bundle does not contain a fitted predictor.")
    return bundle


def encode_scenarios(rows, feature_columns=MODEL_FEATURES):
    """Validate a batch of scenario rows and order the numeric model inputs."""
    frame = pd.DataFrame(rows)
    if frame.empty or not set(feature_columns).issubset(frame.columns):
        raise ProjectDataError("Complete all air-quality scenario fields before scoring.")
    for column in feature_columns:
        values = pd.to_numeric(frame[column], errors="coerce")
        if not np.isfinite(values).all():
            raise ProjectDataError(f"Provide a numeric value for {column}.")
        frame[column] = values
    return frame[list(feature_columns)]


def predict_air_quality(bundle, rows):
    """Score CO(GT) for the supplied rows and clip impossible negatives to zero."""
    encoded = encode_scenarios(rows, bundle["feature_columns"])
    try:
        scores = np.asarray(bundle["model"].predict(encoded), dtype=float)
    except Exception as exc:
        raise ProjectDataError("The air-quality model could not score this scenario. Check the exported schema.") from exc
    if scores.shape != (len(encoded),) or not np.isfinite(scores).all():
        raise ProjectDataError("The air-quality model returned an invalid score.")
    return np.clip(scores, 0.0, None)


def air_quality_band(value):
    """Map a predicted CO(GT) value to a prototype display band."""
    low, high = BAND_THRESHOLDS
    return "Low" if value < low else "Moderate" if value < high else "High"


def hourly_profile(frame):
    """Mean CO(GT) and sample count for every hour of the day."""
    return frame.groupby("Hour")[TARGET].agg(["mean", "count"]).reindex(range(24))


def monthly_profile(frame):
    """Mean CO(GT) and sample count for every calendar month."""
    return frame.groupby("Month")[TARGET].agg(["mean", "count"]).reindex(range(1, 13))


def feature_correlations(frame):
    """Correlation of each model feature with the CO(GT) target."""
    columns = list(MODEL_FEATURES) + [TARGET]
    return frame[columns].corr()[TARGET].drop(TARGET).sort_values()


def model_metrics(path=ROOT / "outputs" / "air_quality_model_comparison.csv"):
    """Read the exported air-quality model comparison, if present."""
    path = Path(path)
    if not path.is_file():
        return pd.DataFrame()
    return pd.read_csv(path)
