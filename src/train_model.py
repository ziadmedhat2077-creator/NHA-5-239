import json
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, classification_report)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from src.config import (DATA_PATH, MODEL_DIR, REPORT_DIR, MODEL_PATH, METRICS_PATH,
                        CATEGORICAL_FEATURES, NUMERIC_FEATURES, FEATURES, PREDICTION_TARGET)
from src.data_utils import load_and_clean_data


def build_preprocessor(scale_numeric=False):
    num_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))
    numeric = Pipeline(num_steps)
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=5)),
    ])
    return ColumnTransformer([
        ("numeric", numeric, NUMERIC_FEATURES),
        ("categorical", categorical, CATEGORICAL_FEATURES),
    ])


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError("ضع traffic_accidents.csv في المجلد الرئيسي للمشروع.")
    df, cleaning = load_and_clean_data(DATA_PATH)
    X, y = df[FEATURES], df[PREDICTION_TARGET]
    X_train_full, X_test, y_train_full, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    # Cap training rows for a practical run on a typical student laptop; keep the test set untouched.
    if len(X_train_full) > 30000:
        X_train, _, y_train, _ = train_test_split(
            X_train_full, y_train_full, train_size=30000, random_state=42, stratify=y_train_full
        )
    else:
        X_train, y_train = X_train_full, y_train_full
    candidates = {
        "Logistic Regression": Pipeline([
            ("preprocessor", build_preprocessor(True)),
            ("model", LogisticRegression(max_iter=500, class_weight="balanced", solver="liblinear")),
        ]),
        "Random Forest": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", RandomForestClassifier(n_estimators=50, min_samples_leaf=2,
                class_weight="balanced_subsample", random_state=42, n_jobs=-1)),
        ]),
        "Extra Trees": Pipeline([
            ("preprocessor", build_preprocessor()),
            ("model", ExtraTreesClassifier(n_estimators=50, min_samples_leaf=2,
                class_weight="balanced", random_state=42, n_jobs=-1)),
        ]),
    }
    results, fitted = {}, {}
    injury_label = "INJURY AND / OR TOW DUE TO CRASH"
    for name, pipe in candidates.items():
        print(f"\nTraining {name}...")
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        proba = pipe.predict_proba(X_test)
        classes = list(pipe.classes_)
        pos_idx = classes.index(injury_label)
        results[name] = {
            "accuracy": float(accuracy_score(y_test, pred)),
            "precision_macro": float(precision_score(y_test, pred, average="macro", zero_division=0)),
            "recall_macro": float(recall_score(y_test, pred, average="macro", zero_division=0)),
            "f1_macro": float(f1_score(y_test, pred, average="macro", zero_division=0)),
            "roc_auc": float(roc_auc_score((y_test == injury_label).astype(int), proba[:, pos_idx])),
            "confusion_matrix": confusion_matrix(y_test, pred, labels=classes).tolist(),
            "class_order": classes,
            "classification_report": classification_report(y_test, pred, zero_division=0, output_dict=True),
        }
        fitted[name] = pipe
        print({k: round(v, 4) for k, v in results[name].items() if isinstance(v, float)})

    best_name = max(results, key=lambda n: results[n]["f1_macro"])
    best_pipe = fitted[best_name]
    MODEL_DIR.mkdir(exist_ok=True); REPORT_DIR.mkdir(exist_ok=True)
    # Save category values from the cleaned data so the UI only offers observed choices.
    category_options = {c: sorted(df[c].astype(str).unique().tolist()) for c in CATEGORICAL_FEATURES}
    bundle = {"pipeline": best_pipe, "model_name": best_name, "features": FEATURES,
              "target": PREDICTION_TARGET, "classes": list(best_pipe.classes_),
              "category_options": category_options,
              "day_mapping": {"1": "Sunday", "2": "Monday", "3": "Tuesday", "4": "Wednesday", "5": "Thursday", "6": "Friday", "7": "Saturday"}}
    joblib.dump(bundle, MODEL_PATH)
    output = {
        "best_model": best_name, "selection_metric": "macro F1", "cleaning_summary": cleaning,
        "class_distribution_percent": y.value_counts(normalize=True).mul(100).round(3).to_dict(),
        "train_rows": int(len(X_train)), "test_rows": int(len(X_test)),
        "available_training_rows": int(len(X_train_full)),
        "models": results,
        "features_used": FEATURES,
        "features_excluded_for_leakage_or_scope": ["first_crash_type", "prim_contributory_cause", "damage", "most_severe_injury", "injuries_total", "injuries_fatal", "injuries_incapacitating", "injuries_non_incapacitating", "injuries_reported_not_evident", "injuries_no_indication", "num_units", "crash_date"],
        "scope_note": "Predicts crash_type conditional on an accident record; it does not predict whether an accident will happen. Location fields are not model inputs. Training records are from the supplied dataset, so removing location inputs does not guarantee generalization to other jurisdictions.",
    }
    METRICS_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"\nBest model by macro F1: {best_name}")
    print(f"Model: {MODEL_PATH}\nMetrics: {METRICS_PATH}")

if __name__ == "__main__":
    main()
