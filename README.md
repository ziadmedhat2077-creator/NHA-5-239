# Road Risk Studio

**Smart City Graduation Project / DEPI / AI & Data Science**

Explore historical road conditions, compare conditional scenarios and inspect model results in one Streamlit dashboard.

[Quick start](#quick-start) | [Project structure](#project-structure) | [Model results](#model-results) | [Team](#team)

![Road Risk Studio dashboard showing record filters, risk summaries and charts](docs/ui/overview_desktop.jpg)

## Inside the dashboard

| Workspace | What you can do |
|:---|:---|
| **Overview** | Filter 20,000 records by weather, road type and date; inspect charts and download matching rows. |
| **Air quality** | Inspect a complementary 2004 Lisbon station series and estimate a CO reading with a separate model. |
| **Scenario lab** | Submit road conditions, compare the resulting risk index and export the inputs with the result. |
| **Model & data** | Review model metrics, feature definitions and interpretation limits. |
| **Project guide** | Find setup guidance and the team's responsibilities. |

## Quick start

From the project folder, run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal, normally **http://localhost:8501**. No credentials or external services are required.

**Verified environment:** Windows, Python 3.15.2 and scikit-learn 1.9.1. [Dependencies](requirements.txt) are pinned to the tested versions; other environments require compatibility checks.

For setup and recovery steps, see the [user manual](docs/User_Manual.md).

## Project structure

| Area | Contents | Open |
|:---|:---|:---|
| **Application** | Dashboard, input validation, filtering and scoring | [Dashboard](app.py) / [Scoring module](road_risk.py) |
| **Data preparation** | Original cleaning and modeling workflow | [Cleaning notebook](clean.ipynb) / [Modeling notebook](code.ipynb) |
| **Datasets** | Raw records and the cleaned analysis table | [Raw data](roads_dataset.csv) / [Clean data](roads_dataset_cleaned.csv) |
| **Trained model** | Saved Ridge estimator and ordered 27-feature schema | [Model artifact](models/risk_model.joblib) |
| **Air-quality context** | Complementary station series and its scoring module | [Source CSV](Air-quality/AirQualityUCI.csv) / [Scoring module](air_quality.py) |
| **Air-quality model** | Saved Gradient Boosting estimator and ordered 11-feature schema | [Air-quality artifact](models/air_quality_model.joblib) |
| **Documentation** | Requirements, design diagrams, plan and user guidance | [Technical report](docs/Project_Documentation.pdf) / [All documents](docs/) |
| **Quality assurance** | Behavioral tests, test cases and recorded results | [Tests](tests/) / [QA report](docs/QA_Report.pdf) |
| **Presentation** | Editable slides, infographic and demo script | [PowerPoint](presentation/Final_Presentation.pptx) / [Demo guide](presentation/Demo_Script.md) |
| **Results** | Metrics, chart data and verification evidence | [Evaluation outputs](outputs/) |
| **Build tools** | Reproduction, document generation and packaging | [Scripts](scripts/) |
| **Theme** | Streamlit appearance and configuration | [App configuration](.streamlit/config.toml) |

## Model results

Four regressors were compared using a random **80/20 split**, with seed **42**.

| Model | Train R² | Test R² | MAE | RMSE |
|:---|---:|---:|---:|---:|
| **Ridge Regression** | **0.8925** | **0.8898** | **0.0514** | **0.0715** |
| Linear Regression | 0.8925 | 0.8898 | 0.0514 | 0.0715 |
| Gradient Boosting | 0.8939 | 0.8894 | 0.0514 | 0.0717 |
| Random Forest (tuned) | 0.9267 | 0.8859 | 0.0525 | 0.0728 |

The same development test split was used for model selection. Performance on future records or another city has not been established.

> **Interpreting the score:** the model estimates the supplied `risk_score`; it is not a calibrated accident probability. Dataset provenance, licensing and target generation require confirmation. Cause and vehicle count are conditional assumptions whose availability before an accident is unverified. See [data and model limits](docs/Data_Provenance_and_Limits.md).

Display bands: **Low** < 0.35 / **Medium** 0.35 to < 0.65 / **High** ≥ 0.65.

### Complementary air-quality model

A second, independent series (**UCI Air Quality**, a 2004 Lisbon station) supports environmental context. It appears in its own dashboard tab and is **not fused** with the road-risk features, because the two datasets do not overlap in time or place. Gradient Boosting is saved on a chronological hold-out (**Test R² 0.8172**); the Random Forest train/test gap (**0.9905 / 0.7833**) is the overfitting warning that motivated the simpler selected model. See [air-quality comparison](outputs/air_quality_model_comparison.csv).

## Verify and reproduce

```powershell
python -m unittest discover -s tests -v
python scripts/evaluate_project.py
python scripts/train_air_quality.py
```

The recorded QA run passed **19 behavioral tests**. The evaluation script executes the original **20 cleaning cells** and **26 modeling cells** in a temporary directory, checks the reproduced data and saved Ridge predictions, then writes metrics and charts to [outputs](outputs/). The air-quality script reproduces the notebook's cleaning and comparison, then exports the saved Gradient Boosting artifact.

To retrain and export the model, run [cleaning](clean.ipynb) followed by [modeling](code.ipynb) in Jupyter from the project directory. See the [test plan](docs/Test_Plan.md) and [QA report](docs/QA_Report.md) for the verification scope.

## Team

| Member | Responsibility |
|:---|:---|
| **Ahmed Harby** | Project Team Leader & Data Engineering Lead |
| **Abdelrahman Emad-Eldien** | Data Preparation & Preprocessing Engineer |
| **Sama Ahmed** | EDA & Machine Learning Engineer |
| **Basmala Eid** | ML Evaluation & Modeling Engineer |
| **Ziad Medhat** | UI/UX, Dashboard & Presentation Lead |
| **Mahdy Adel** | System Analysis, QA Testing & Documentation Lead |

## Handover

Start with the [role deliverables](docs/Role_Deliverables.md) and [release checklist](docs/Release_Checklist.md). Team acceptance testing, lecturer approval, data-provenance confirmation and the official Skills Dynamix repository upload remain team handover steps.

Generate the delivery archive with:

```powershell
python scripts/package_delivery.py
```

<details>
<summary>Additional files in the local workspace</summary>

- `Road_Safety_Intelligence_System.ipynb` is a separate severity experiment with different path and schema expectations.
- `Final_Project.rar` is an older archive. Use the ZIP generated by the packaging script for the current delivery.
- Both files are excluded from the current delivery package.

</details>
