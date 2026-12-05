# Smart City Road Risk Studio - technical documentation

DEPI, AI & Data Science. Team: Ahmed Harby, Abdelrahman Emad-Eldien, Sama Ahmed, Basmala Eid, Ziad Medhat and Mahdy Adel.

Ziad: UI/UX, Dashboard & Presentation Lead. Mahdy: System Analysis, QA Testing & Documentation Lead.

## 1. Overview and verified scope

The local application explores supplied accident records and estimates their risk index for conditional scenarios. It combines a historical dashboard, validated form, saved Ridge model, model comparison and downloads. A separate **Air quality** tab exposes a complementary environmental model (UCI Air Quality station series, Lisbon 2004) whose own saved estimator is documented below.

The index is not calibrated accident probability. The data source/license and risk_score generation rule require confirmation. Cause and vehicles involved are assumptions whose prospective availability is not established. The original proposal describes intended pre-accident/leakage-free behavior; this document defines the verified research-prototype boundary.

## 2. Planning, roles and KPIs

README.md and Project_Plan.md retain the six agreed roles. The planning baseline, risk allocation and Gantt follow the dates in the supplied DEPI schedule. The plan is reconstructed, not proof of historical completion dates. Generated files do not establish individual authorship, lecturer approval or repository submission.

Success measures: no nulls/duplicates in the clean table; reproducible model metrics; inference matching the 27-feature schema; a functioning UI with recovery states; warm model-only prediction p95 <100 ms locally. QA_Report.md records measurements. Role_Deliverables.md maps Ziad/Mahdy tasks to files.

## 3. Lecturer review and domain context

Lecturer feedback, approval and grading rubric are pending external inputs. No marks or approvals are fabricated. Suggested improvements: confirm provenance/target definition, review prospective predictor availability, use independent temporal/geographic evaluation, then consider live integration.

This is an educational regression/dashboard prototype. Dataset associations do not establish causal road-safety findings. Engineering references below support the evaluation/testing/persistence workflow; no unsupported scientific literature claim is used to justify the system.

## 4. Requirements and use cases

Requirements_Specification.md defines stakeholders, FR-01 to FR-11, NFR-01 to NFR-06 and four use cases. Analyst flow: filters, aggregates, matching CSV. Scenario flow: valid conditions/date, derived flags, encoding, Ridge, bounded index, JSON. Reviewer flow: model/data limits. Maintainer flow: isolated notebook reproduction.

No account service, SQL database, web API, live feeds, map or production alerting is implemented. The alternative unexecuted severity notebook is outside this application's verified flow.

## 5. Architecture and system design

Streamlit in app.py handles UI/session state. road_risk.py resolves paths, validates artifacts/inputs, filters records, encodes the trained schema and performs inference. air_quality.py mirrors those responsibilities for the complementary air-quality series (load/clean the station CSV, validate the saved bundle, score CO(GT)). Original notebooks remain the training workflow; scripts separately produce evidence and delivery documents.

The saved bundle contains only model and feature_columns. Category options come from validated data, model name from estimator type, metrics from outputs/model_comparison.csv. This repairs the original metadata mismatch without changing model weights or the bundle format.

System_Design.md and diagrams/ contain Architecture, Use Case, context/level-1 DFD, Sequence, Activity, State, logical class/module, Component, Deployment and tabular data model views. Mermaid sources are editable; SVGs provide portable views. Logical entities are distinguished from actual Python classes.

There is no relational database or persistent prediction log. Data modeling therefore describes CSV records, derived vectors, the model artifact and transient session results. SQL ERD/physical schema and HTTP endpoint documentation are not applicable and are not fabricated.

## 6. Data contract

Raw data is 20,000 x 24. Cleaning drops festival, casualties, identifiers, raw time and location columns to yield 20,000 x 16. Data_Dictionary.csv defines columns/ranges. Removing location columns does not establish geographic generalization.

Training derives month/day from date, excludes risk_score and accident_severity from predictors, encodes categorical features using drop_first=True and makes an 80/20 random split, seed 42. Inference encodes selected categories then reindexes to the saved 27-column schema. Full-record and single-row equivalence checks confirm compatibility. One date input derives consistent day/weekend flags; peak hours are 08-10 and 17-19. Numeric sliders match observed ranges.

Source origin/license, synthetic-versus-observed status and target construction are unverified. Cause and vehicles_involved are conditional inputs. The supplied data is an accident-record dataset; no calibrated accident-occurrence probability is established.

The complementary air-quality series (UCI Air Quality) is 7,674 cleaned hourly readings from 10 March 2004 to 4 April 2005. Cleaning removes all-empty columns/rows, duplicates, the -200 missing marker, and rows without a recorded CO(GT), then interpolates the sensor/weather columns. Air-quality features are the five tin-oxide sensors (PT08), temperature, relative and absolute humidity, and derived hour/weekday/month. Its dashboard tab is intentionally separate: the road and air records do not overlap, so the air signal is supporting context rather than a road-risk predictor.

## 7. Evaluation

Ridge Test R2 = 0.8898, MAE = 0.0514, RMSE = 0.0715. Original training also compares Linear Regression, Gradient Boosting and tuned Random Forest; exact measurements are exported to outputs/model_comparison.csv.

The test split was used for model comparison/selection. Results describe development evaluation, not an untouched final test. A small train/test R2 gap is observed, but zero overfitting and prospective/geographic validity are not proved. No probability calibration is performed.

For the complementary air-quality module, four regressors were compared on a chronological (unshuffled) hold-out. Gradient Boosting was saved with Test R2 = 0.8172, MAE = 0.3656 and RMSE = 0.5748. Random Forest reached Train R2 = 0.9905 but Test R2 = 0.7833, a clear overfitting gap; the simpler booster is selected for the same reason Ridge is preferred for the road index. Metrics are exported to outputs/air_quality_model_comparison.csv.

## 8. UI and operation

Overview provides weather/road/date filters, four aggregate metrics, three charts, tables and CSV export. Scenario lab groups validated inputs and preserves the last submitted result. Bands are display rules: Low <0.35, Medium 0.35 to <0.65, High >=0.65. JSON includes submitted date, inputs and score.

Air quality provides four context metrics (cleaned readings, mean CO, peak-hour mean CO, high-band share), charts of CO by hour/month and feature correlation, the model comparison, and a station-reading form that estimates CO(GT) with the saved booster. Air-quality bands are the observed target terciles (Low <1.3, Moderate 1.3 to <2.4, High >=2.4) and are not a regulatory index. The tab states explicitly that it does not change the road-risk features.

Model & data explains evaluation and limits. Project guide explains navigation. UI_UX_Guide.md covers tokens, wireframes, focus/loading/empty/error states and accessibility considerations. User_Manual.md gives installation, usage, recovery and demo steps.

## 9. QA and defect handling

Test_Plan.md maps automated, integration, browser and human UAT cases to requirements. Tests cover contracts, bundle compatibility, encoding, invalid input, dates, filters, bands, UI render/reset/submit and startup recovery. The evaluation script runs original notebooks in a temporary folder and verifies outputs without replacing source artifacts.

QA_Report.md links actual results and measurements. Bug_Reports.md explains the metadata crash, contradictory date controls, probability wording, absent launch instructions and stale archive. Human acceptance, screen-reader review and lecturer sign-off remain pending; they are not counted as automated passes.

## 10. Local deployment and security

Follow README.md with pinned requirements. Reviewed environment: Windows, Python 3.15.2, scikit-learn 1.9.1. Artifact paths use the source directory; a caller's working directory cannot silently choose a different model. Run from root for theme settings.

Only the trusted included joblib is loaded; serialized model uploads are unsupported. No credentials or external services are required. Public hosting, authentication, HTTPS/reverse proxy, multi-user performance and CI/CD are not implemented. The Deployment diagram shows the current local browser/Python/files topology. Future public hosting requires its own decision and checks.

## 11. Delivery and handover

The package includes requirements/design/QA/manual, updated presentation, infographic and demo script. Release_Checklist.md records local completion and pending provenance/UAT/lecturer/upload actions. Optional video is not required by the reference. The old RAR and alternative severity experiment are excluded from the verified ZIP. Proposed branch/review workflow is documented without inventing commit or CI history.

## 12. Sources

- Scikit-learn, Common pitfalls: https://scikit-learn.org/stable/common_pitfalls.html
- Scikit-learn, Model persistence: https://scikit-learn.org/stable/model_persistence.html
- Streamlit, AppTest: https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest
- UCI Machine Learning Repository, Air Quality Data Set (AirQualityUCI): https://archive.ics.uci.edu/dataset/360/air+quality
- Local DEPI: Grad-tutriol/Project DocumentationWith Info-Graph.pdf, R5- Projects_Instructions_Final - For Trainees .pdf and Info Graphic Template Guide.pdf.
