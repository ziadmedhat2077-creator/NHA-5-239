from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "traffic_accidents.csv"
MODEL_DIR = ROOT_DIR / "models"
REPORT_DIR = ROOT_DIR / "reports"
MODEL_PATH = MODEL_DIR / "best_model.joblib"
METRICS_PATH = REPORT_DIR / "model_metrics.json"
PREDICTION_TARGET = "crash_type"

CATEGORICAL_FEATURES = [
    "traffic_control_device", "weather_condition", "lighting_condition",
    "trafficway_type", "alignment", "roadway_surface_cond",
    "road_defect", "intersection_related_i",
]
NUMERIC_FEATURES = ["crash_hour", "crash_day_of_week", "crash_month"]
FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES
TARGET_CLASSES = ["NO INJURY / DRIVE AWAY", "INJURY AND / OR TOW DUE TO CRASH"]
TARGET_LABELS = {
    "NO INJURY / DRIVE AWAY": "No Injury / Drive Away",
    "INJURY AND / OR TOW DUE TO CRASH": "Injury and/or Tow",
}
