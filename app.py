"""Streamlit dashboard for historical road-risk analysis and scenario scoring."""

from datetime import date
import json
import logging

import pandas as pd
import streamlit as st
import air_quality

from road_risk import (
    ROOT, ProjectDataError, category_options, filter_records, load_data, load_model,
    model_metrics, predict_scenarios, risk_band, scenario_row,
)

st.set_page_config(page_title="Road Risk Studio", page_icon="🚦", layout="wide")
st.markdown("""
<style>
:root { --studio-ink:#122640; --studio-muted:#52647a; --studio-border:#dce5ef; --studio-accent:#1767ae; }
.block-container { max-width:1440px; padding-top:2rem; padding-bottom:3rem; }
h1,h2,h3 { color:var(--studio-ink); }
[data-testid="stMetric"] { border:1px solid var(--studio-border); padding:16px; border-radius:12px; background:#f7faff; }
[data-testid="stMetricLabel"] { color:var(--studio-muted); }
.studio-kicker { color:var(--studio-accent); font-size:12px; font-weight:700; letter-spacing:2px; margin-bottom:8px; }
.stButton button, .stFormSubmitButton button { min-height:44px; }
button:focus-visible, input:focus-visible { outline:3px solid var(--studio-accent); outline-offset:3px; }
@media(max-width:640px) { .block-container { padding:1rem; } h1 { font-size:2rem!important; } }
@media(prefers-reduced-motion:reduce) { * { animation:none!important; transition:none!important; } }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    dashboard_choice = st.radio("Choose a dashboard", ["Traffic risk", "Air quality"], key="dashboard_choice")
    st.divider()
if dashboard_choice == "Air quality":
    air_quality.render()
    st.stop()


@st.cache_data
def dashboard_data():
    return load_data()


@st.cache_resource
def dashboard_model():
    return load_model()


st.markdown('<div class="studio-kicker">DEPI / AI & DATA SCIENCE</div>', unsafe_allow_html=True)
st.title("Road Risk Studio")
st.write("Explore historical conditions. Compare a road scenario. Explain the result.")
st.caption("A research prototype: scores describe the dataset's risk index and are not calibrated accident probabilities.")

try:
    data = dashboard_data()
    bundle = dashboard_model()
    options = category_options(data)
except ProjectDataError as exc:
    st.error(str(exc))
    st.info("Use the setup and recovery steps in docs/User_Manual.md.")
    st.stop()


def reset_filters():
    st.session_state["filter_weather"] = []
    st.session_state["filter_roads"] = []
    st.session_state["filter_dates"] = (data.record_date.min().date(), data.record_date.max().date())


with st.sidebar:
    st.header("Explore the records")
    st.caption("These filters apply to the Overview tab.")
    chosen_weather = st.multiselect("Weather", options["weather"], key="filter_weather")
    chosen_roads = st.multiselect("Road type", options["road_type"], key="filter_roads")
    chosen_dates = st.date_input(
        "Record date range", value=(data.record_date.min().date(), data.record_date.max().date()),
        min_value=data.record_date.min().date(), max_value=data.record_date.max().date(), key="filter_dates",
    )
    st.button("Reset filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.caption(f"{len(data):,} historical records · 2022–2025")
    st.caption("Local CSV + saved Ridge model. No live traffic feed.")

overview, scenario, evaluation, guide = st.tabs(["Overview", "Scenario lab", "Model & data", "Project guide"])

with overview:
    st.header("Road conditions at a glance")
    if len(chosen_dates) != 2:
        st.info("Select both a start date and an end date to view records.")
        filtered = data.iloc[0:0]
    else:
        filtered = filter_records(data, chosen_weather, chosen_roads, *chosen_dates)
    if filtered.empty:
        st.info("No records match these filters. Widen the date range or reset the filters.")
    else:
        cols = st.columns(4)
        cols[0].metric("Matching records", f"{len(filtered):,}")
        cols[1].metric("Mean risk index", f"{filtered.risk_score.mean():.3f}")
        cols[2].metric("High-index records", f"{filtered.risk_score.ge(.65).mean():.1%}")
        cols[3].metric("Peak-hour records", f"{filtered.is_peak_hour.mean():.1%}")
        st.caption("High index means a recorded score ≥ 0.65. These bands are display thresholds chosen for this prototype.")
        left, right = st.columns(2)
        with left:
            st.subheader("Average index by weather")
            st.bar_chart(filtered.groupby("weather").risk_score.mean().rename("Mean risk index"), color="#1767ae")
        with right:
            st.subheader("Average index by visibility")
            st.bar_chart(filtered.groupby("visibility").risk_score.mean().reindex(["high", "medium", "low"]).dropna().rename("Mean risk index"), color="#7057a3")
        st.subheader("Records across the day")
        hourly = filtered.groupby("hour").size().reindex(range(24), fill_value=0).rename("Records")
        st.bar_chart(hourly, color="#218275", x_label="Hour of day", y_label="Records")
        with st.expander("View chart data and matching records"):
            st.dataframe(filtered.groupby(["weather", "visibility"], observed=True).risk_score.agg(["count", "mean"]).reset_index(), hide_index=True)
            st.dataframe(filtered.drop(columns="record_date"), hide_index=True, width="stretch")
        st.download_button("Download matching records (CSV)", filtered.drop(columns="record_date").to_csv(index=False), "road_risk_records.csv", "text/csv")

with scenario:
    st.header("Compare a road scenario")
    st.write("Choose conditions within the dataset's ranges to estimate its risk index.")
    st.info("Cause and vehicles involved are scenario assumptions. Their availability before an accident has not been established.")
    with st.form("scenario_form"):
        left, right = st.columns(2)
        with left:
            st.subheader("Environment & road")
            weather = st.selectbox("Scenario weather", options["weather"], key="scenario_weather")
            visibility = st.selectbox("Visibility", options["visibility"], key="scenario_visibility")
            traffic_density = st.selectbox("Traffic density", options["traffic_density"], key="scenario_density")
            road_type = st.selectbox("Scenario road type", options["road_type"], key="scenario_road")
            lanes = st.slider("Number of lanes", 1, 6, 3)
            temperature = st.slider("Temperature (°C)", 15, 40, 28)
        with right:
            st.subheader("Time & assumptions")
            scenario_date = st.date_input("Scenario date", value=date(2025, 4, 15), min_value=date(2022, 1, 1), max_value=date(2030, 12, 31), key="scenario_date")
            hour = st.slider("Hour of day", 0, 23, 18)
            traffic_signal = st.selectbox("Traffic signal", [1, 0], format_func=lambda x: "Present" if x else "Absent")
            cause = st.selectbox("Assumed cause", options["cause"])
            vehicles = st.slider("Vehicles involved (scenario)", 1, 5, 2)
            st.caption("Day of week, weekend and peak-hour flags come from the chosen date and hour.")
        submitted = st.form_submit_button("Estimate risk index", type="primary", width="stretch")
    if submitted:
        try:
            row = scenario_row(scenario_date, hour, road_type, lanes, traffic_signal, weather,
                               visibility, temperature, traffic_density, cause, vehicles)
            with st.spinner("Scoring this scenario…"):
                score = float(predict_scenarios(bundle, [row], options)[0])
            st.session_state["scenario_result"] = {"score": score, "inputs": row, "date": scenario_date.isoformat()}
        except ProjectDataError as exc:
            logging.exception("Scenario scoring failed")
            st.error(str(exc))
    result = st.session_state.get("scenario_result")
    if result:
        score = result["score"]
        st.subheader("Last submitted scenario")
        r1, r2, r3 = st.columns(3)
        r1.metric("Estimated risk index", f"{score:.3f} / 1.000")
        r2.metric("Display band", risk_band(score))
        r3.metric("Model", type(bundle["model"]).__name__)
        st.progress(score)
        st.caption(f"Submitted date: {result['date']}. Low < 0.35 · Medium 0.35–<0.65 · High ≥ 0.65. Submit again after changing fields.")
        st.download_button("Download scenario result (JSON)", json.dumps(result, indent=2), "road_risk_scenario.json", "application/json")
    else:
        st.caption("Your result will appear here after you submit a scenario.")

with evaluation:
    st.header("What the model has learned")
    st.write(f"Active model: **{type(bundle['model']).__name__}**, using **{len(bundle['feature_columns'])} encoded features**.")
    metrics = model_metrics()
    if metrics.empty:
        st.info("The evaluation report is not available. See the reproducibility guide in README.md.")
    else:
        st.dataframe(metrics, hide_index=True, width="stretch")
        st.caption("Fixed 80/20 random split, seed 42. R² is explained variance, not classification accuracy. The test split was also used for model selection.")
    st.subheader("How to interpret this prototype")
    st.markdown("""
- The target is the supplied `risk_score`; its original definition and the dataset's provenance need confirmation.
- `casualties` and `accident_severity` are excluded from scoring. Cause and vehicle count remain conditional inputs.
- Random-split evaluation does not establish performance on future dates or other cities.
- Removing location columns does not establish geographical generalization.
""")
    with st.expander("Data dictionary and model features"):
        dictionary = ROOT / "docs" / "Data_Dictionary.csv"
        if dictionary.is_file():
            st.dataframe(pd.read_csv(dictionary), hide_index=True, width="stretch")
        st.code("\n".join(bundle["feature_columns"]), language=None)

with guide:
    st.header("From records to a result")
    st.markdown("""
1. **Overview:** filter the historical records, read the charts and download the matching CSV.
2. **Scenario lab:** choose conditions, submit the form and download the estimated index with its inputs.
3. **Model & data:** inspect evaluation results, the feature dictionary and the prototype's limits.
""")
    st.subheader("Project responsibilities")
    st.write("Ziad Medhat — UI/UX, Dashboard & Presentation Lead")
    st.write("Mahdy Diab — System Analysis, QA Testing & Documentation Lead")
    st.caption("Full team responsibilities, system diagrams, test evidence and the user manual are included in docs/.")