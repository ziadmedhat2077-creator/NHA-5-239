# User manual - Road Risk Studio

Owner: Ziad Medhat. Audience: analysts and project reviewers.

## Purpose

Explore the historical records and estimate their risk index for conditional scenarios. An index of 0.7 is not evidence of a 70% probability of an accident. No live traffic feed, mapping service or emergency alert is connected.

## Installation

Use Python and the tested package versions in requirements.txt. The reviewed environment used Python 3.15.2 on Windows and scikit-learn 1.9.1. Other environments require compatibility verification.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Run from the project folder to apply the included theme. The CSV/model paths are resolved from the source directory. No API key, database or account is needed. The cleaned CSV and trusted local model are included.

## Overview

Select Weather, Road type and a complete Record date range in the sidebar. Empty category selections include all categories. The count, mean index, high-index share, peak-hour share and charts use the intersection of these filters. Open View chart data and matching records to inspect tables. Download matching records (CSV) exports the filtered rows. Reset filters restores all records. An incomplete range or empty result shows guidance.

## Air quality

The Air quality tab is a complementary environmental module built on the UCI Air Quality station series (Lisbon, 2004). The four metrics summarise cleaned readings, mean CO, the peak-hour mean and the high-band share. Charts show CO by hour, CO by month and each feature's correlation with CO. Open the expander for the four-model comparison and the ordered feature list.

To estimate a reading, set the five sensor responses, temperature, humidity and the hour/weekday/month, then click Estimate CO reading. The result shows the estimate, its display band and the model. Bands are the observed terciles: Low <1.3; Moderate 1.3 to <2.4; High >=2.4. These are prototype display bands, not a health or regulatory index. Download air-quality estimate (JSON) exports the inputs and estimate. This tab is separate from the road-risk model and does not change its features or scenarios.

## Scenario lab

Choose Scenario weather, Visibility, Traffic density, Scenario road type, Number of lanes and Temperature. Select a valid Scenario date and Hour of day. The app derives calendar fields, weekend (Saturday/Sunday, matching this dataset), and peak hours (08-10 and 17-19). Select Traffic signal, Assumed cause and Vehicles involved (scenario). Cause and vehicle count are hypothetical inputs, not established pre-accident measurements.

Click Estimate risk index. The result shows the last submitted index, display band, model and submitted date. Low <0.35; Medium 0.35 to <0.65; High >=0.65. These are prototype display thresholds. Download scenario result (JSON) exports the exact submitted inputs and score. Editing fields does not change the previous result until resubmission. Sidebar filters do not alter the model/scenario.

## Model & data

Read the four-model road comparison, the four-model air-quality comparison, the feature dictionaries and limitations. R2 is explained variance, not classification accuracy. The reported development evaluation uses an 80/20 random split, seed 42; the test set was also used for model comparison. Provenance, target generation and prospective availability of conditional predictors need confirmation.

## Recovery

| Situation | Action |
|---|---|
| Missing cleaned CSV | Run all cells in clean.ipynb from the project folder; restart. |
| Missing/incompatible model | Use tested dependencies; run code.ipynb and restart. |
| Invalid data schema/ranges | Restore the included CSV and run its audit. |
| No records or incomplete date range | Select both dates, widen the range, or reset. |
| Missing comparison metrics | Run python scripts/evaluate_project.py, then reload. |
| Missing air-quality CSV/model | Restore Air-quality/AirQualityUCI.csv and run python scripts/train_air_quality.py; reload. |
| Port in use | Add --server.port 8502 and open the printed URL. |
| Stop server | Press Ctrl+C in the Streamlit terminal. |

Only load the trusted supplied joblib file. Serialized model files can execute code when loaded; the app does not accept model uploads.

## Three-minute demo

1. Show Overview with 20,000 records; filter fog and one road type.
2. Explain the changed counts/means and download CSV; reset.
3. Open Air quality: point to the CO-by-hour chart and submit one station reading.
4. Submit a default scenario, change visibility and resubmit.
5. Explain the index and conditional assumptions; download JSON.
6. Open Model & data and explain the evaluation limits for both models.
