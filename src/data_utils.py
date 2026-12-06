import pandas as pd
from src.config import DATA_PATH, FEATURES, PREDICTION_TARGET, TARGET_CLASSES


def load_and_clean_data(path=DATA_PATH):
    """Load data and apply documented, conservative cleaning."""
    df = pd.read_csv(path, low_memory=False)
    required = FEATURES + [PREDICTION_TARGET]
    missing_columns = [c for c in required if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    initial_rows = len(df)
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()
    after_dedup = len(df)

    # Validate the timestamp, but never use date text as a model input.
    invalid_dates = 0
    if "crash_date" in df.columns:
        parsed = pd.to_datetime(df["crash_date"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
        invalid_dates = int(parsed.isna().sum())
        df = df.loc[parsed.notna()].copy()

    before_target = len(df)
    df = df[df[PREDICTION_TARGET].isin(TARGET_CLASSES)].copy()
    unknown_target_rows = before_target - len(df)

    for col in FEATURES:
        if col in df.columns and (df[col].dtype == "object" or col in [
            "traffic_control_device", "weather_condition", "lighting_condition",
            "trafficway_type", "alignment", "roadway_surface_cond", "road_defect", "intersection_related_i"]):
            df[col] = df[col].fillna("UNKNOWN").astype(str).str.strip()
            df[col] = df[col].replace({"": "UNKNOWN", "nan": "UNKNOWN", "None": "UNKNOWN"})

    for col in ["crash_hour", "crash_day_of_week", "crash_month"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    before_numeric = len(df)
    df = df.dropna(subset=["crash_hour", "crash_day_of_week", "crash_month"])
    invalid_numeric_rows = before_numeric - len(df)
    valid = (df["crash_hour"].between(0, 23) & df["crash_day_of_week"].between(1, 7) & df["crash_month"].between(1, 12))
    invalid_range_rows = int((~valid).sum())
    df = df.loc[valid].copy()
    df["crash_hour"] = df["crash_hour"].astype(int)
    df["crash_day_of_week"] = df["crash_day_of_week"].astype(int)
    df["crash_month"] = df["crash_month"].astype(int)

    summary = {
        "rows_before_cleaning": int(initial_rows),
        "duplicates_removed": duplicate_count,
        "rows_after_deduplication": int(after_dedup),
        "invalid_dates_removed": invalid_dates,
        "unknown_target_rows_removed": int(unknown_target_rows),
        "invalid_numeric_rows_removed": int(invalid_numeric_rows),
        "out_of_range_rows_removed": invalid_range_rows,
        "rows_after_cleaning": int(len(df)),
        "missing_values_in_model_fields_after_cleaning": int(df[required].isna().sum().sum()),
    }
    return df, summary
