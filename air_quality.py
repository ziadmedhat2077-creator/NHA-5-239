"""Air-quality view for Road Risk Studio. Called from app.py when 'Air quality' is chosen."""

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "AirQualityUCI_cleaned.csv"
MODEL_FILE = ROOT / "models" / "air_model.joblib"
RESULTS_FILE = ROOT / "outputs" / "air_model_results.csv"

SENSORS = ["PT08.S1(CO)", "PT08.S2(NMHC)", "PT08.S3(NOx)", "PT08.S4(NO2)", "PT08.S5(O3)", "T", "RH", "AH"]
NUM_COLS = ["CO(GT)"] + SENSORS
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@st.cache_data
def load_air_data():
    if not DATA_FILE.is_file():
        return None
    return pd.read_csv(DATA_FILE, parse_dates=["DateTime"])


@st.cache_resource
def load_air_model():
    if not MODEL_FILE.is_file():
        return None
    return joblib.load(MODEL_FILE)


def iqr_bounds(series):
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


def render():
    st.markdown('<div class="studio-kicker">DEPI / AI & DATA SCIENCE</div>', unsafe_allow_html=True)
    st.title("Air Quality Studio")
    st.write("Explore hourly sensor readings, inspect outliers and predict CO(GT).")
    st.caption("A research prototype built from the UCI air-quality dataset. Predictions are estimates, not official measurements.")

    data = load_air_data()
    bundle = load_air_model()
    if data is None:
        st.error("AirQualityUCI_cleaned.csv was not found next to app.py. Run the export cell in the notebook first.")
        st.stop()

    bounds = {col: iqr_bounds(data[col]) for col in NUM_COLS}

    with st.sidebar:
        st.header("Explore the readings")
        st.caption("Filters apply to the Overview and Outliers tabs.")
        months = st.multiselect("Month", sorted(int(m) for m in data["Month"].unique()), key="air_months")
        hours = st.slider("Hour range", 0, 23, (0, 23), key="air_hours")
        handling = st.radio("Outlier handling (Overview charts)", ["Show all values", "Cap outliers (IQR)"], key="air_handling")
        st.divider()
        st.caption(f"{len(data):,} hourly records · {data['DateTime'].min():%b %Y} to {data['DateTime'].max():%b %Y}")

    raw = data[data["Hour"].between(*hours)]
    if months:
        raw = raw[raw["Month"].isin(months)]
    view = raw.copy()
    if handling == "Cap outliers (IQR)":
        for col in NUM_COLS:
            view[col] = view[col].clip(*bounds[col])

    overview, outliers, lab, evaluation = st.tabs(["Overview", "Outliers", "Prediction lab", "Model & data"])

    with overview:
        st.header("Air quality at a glance")
        if view.empty:
            st.info("No records match these filters. Widen the hour range or clear the month filter.")
        else:
            lo, hi = bounds["CO(GT)"]
            cols = st.columns(4)
            cols[0].metric("Matching records", f"{len(view):,}")
            cols[1].metric("Mean CO(GT)", f"{view['CO(GT)'].mean():.2f}")
            cols[2].metric("Max CO(GT)", f"{view['CO(GT)'].max():.2f}")
            cols[3].metric("CO(GT) outliers (IQR)", f"{((raw['CO(GT)'] < lo) | (raw['CO(GT)'] > hi)).mean():.1%}")
            st.caption("Outlier share uses the IQR rule on the uncapped values of the selected records.")
            left, right = st.columns(2)
            with left:
                st.subheader("Average CO(GT) by hour")
                st.line_chart(view.groupby("Hour")["CO(GT)"].mean().rename("Mean CO(GT)"), x_label="Hour of day", y_label="Mean CO(GT)")
            with right:
                st.subheader("Average CO(GT) by month")
                st.bar_chart(view.groupby("Month")["CO(GT)"].mean().rename("Mean CO(GT)"), color="#218275", x_label="Month", y_label="Mean CO(GT)")
            st.subheader("CO(GT) vs each feature")
            corrs = view[NUM_COLS].corr()["CO(GT)"].drop("CO(GT)").rename("Correlation")
            st.bar_chart(corrs, color="#1767ae", horizontal=True)
            with st.expander("Full correlation heatmap"):
                fig, ax = plt.subplots(figsize=(9, 6))
                sns.heatmap(view[NUM_COLS].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
                st.pyplot(fig)
                plt.close(fig)
            with st.expander("View matching records"):
                st.dataframe(view.drop(columns=["Date", "Time"], errors="ignore"), hide_index=True, width="stretch")
            st.download_button("Download matching records (CSV)", view.to_csv(index=False), "air_quality_records.csv", "text/csv")

    with outliers:
        st.header("Outlier check (IQR rule)")
        st.write(r"A value is flagged when it is below $Q_1 - 1.5 \times IQR$ or above $Q_3 + 1.5 \times IQR$. Bounds come from all records.")
        if raw.empty:
            st.info("No records match these filters.")
        else:
            rows = []
            for col in NUM_COLS:
                lo, hi = bounds[col]
                n = int(((raw[col] < lo) | (raw[col] > hi)).sum())
                rows.append({"Feature": col, "Lower bound": round(lo, 3), "Upper bound": round(hi, 3),
                             "Outliers": n, "Share": f"{n / len(raw):.2%}"})
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            feature = st.selectbox("Feature to inspect", NUM_COLS, key="air_outlier_feature")
            lo, hi = bounds[feature]
            fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharex=True)
            sns.boxplot(x=raw[feature], ax=axes[0], color="skyblue")
            axes[0].set_title(f"{feature} (all values)")
            sns.boxplot(x=raw[feature].clip(lo, hi), ax=axes[1], color="lightgreen")
            axes[1].set_title(f"{feature} (capped)")
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption("High CO(GT) readings can be real pollution peaks, so capping is an option here, not the default.")

    with lab:
        st.header("Predict CO(GT)")
        if bundle is None:
            st.info("models/air_model.joblib was not found. Run the model-saving cell in the notebook.")
        else:
            st.write("Choose sensor and time values within the dataset's ranges.")
            with st.form("air_form"):
                left, right = st.columns(2)
                values = {}
                with left:
                    st.subheader("Sensors & weather")
                    for col in SENSORS:
                        lo, hi = float(data[col].min()), float(data[col].max())
                        values[col] = st.slider(col, lo, hi, float(data[col].median()),
                                                step=max((hi - lo) / 200, 0.01), key=f"air_{col}")
                with right:
                    st.subheader("Time")
                    values["Hour"] = st.slider("Hour of day", 0, 23, 18, key="air_pred_hour")
                    values["Day"] = st.selectbox("Day of week", list(range(7)), format_func=lambda i: DAY_NAMES[i], key="air_pred_day")
                    values["Month"] = st.selectbox("Month", sorted(int(m) for m in data["Month"].unique()), key="air_pred_month")
                submitted = st.form_submit_button("Predict CO(GT)", type="primary", width="stretch")
            if submitted:
                row = pd.DataFrame([values])[bundle["feature_columns"]]
                st.session_state["air_result"] = {"prediction": float(bundle["model"].predict(row)[0]), "inputs": values}
            result = st.session_state.get("air_result")
            if result:
                st.subheader("Last submitted scenario")
                st.metric("Predicted CO(GT)", f"{result['prediction']:.2f}")
                st.caption("Submit again after changing fields.")
                st.download_button("Download prediction (JSON)", json.dumps(result, indent=2), "air_quality_prediction.json", "application/json")

    with evaluation:
        st.header("What the model has learned")
        if bundle is None:
            st.info("models/air_model.joblib was not found. Run the model-saving cell in the notebook.")
        else:
            st.write(f"Active model: **{type(bundle['model']).__name__}**, using **{len(bundle['feature_columns'])} features**.")
            if RESULTS_FILE.is_file():
                st.dataframe(pd.read_csv(RESULTS_FILE), hide_index=True, width="stretch")
                st.caption("Time-ordered 80/20 split (no shuffling). R² is explained variance.")
            if hasattr(bundle["model"], "feature_importances_"):
                st.subheader("Feature importance")
                importances = pd.Series(bundle["model"].feature_importances_, index=bundle["feature_columns"], name="Importance").sort_values()
                st.bar_chart(importances, color="#7057a3", horizontal=True)
        st.subheader("How to interpret this prototype")
        st.markdown("""
- The target is `CO(GT)`, the reference analyzer reading. Missing readings were stored as -200 and were removed or interpolated.
- The data come from one sensor device, so results may not transfer to other places or years.
- Time-ordered evaluation does not establish performance on future conditions.
""")