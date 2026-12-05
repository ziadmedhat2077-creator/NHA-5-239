# QA execution report

Owner: Mahdy Adel. Local verification is separate from human acceptance.

## Automated checks

The unittest run passed **19 tests**, zero failures/errors. Transcript: outputs/qa_test_run.log. Mapping: Test_Plan.md. The original cleaning notebook ran all **20 code cells** and modeling all **26 code cells** in isolation. The recreated cleaned CSV exactly matched the supplied CSV. All **20,000** inference vectors matched original training encoding. Saved/retrained Ridge test predictions matched within 1e-12. The original model SHA-256 remained 308217ef1c90a572dd3e95ab53593c153f1d1ef029d05ab92a8145aabc6147cc.

## Data and model results

20,000 rows x 16 columns; zero null cells and duplicate rows. Ridge Test R2 0.88983773, MAE 0.05135136, RMSE 0.07153424. Four-model measurements: outputs/model_comparison.csv.

Air-quality series: 7,674 cleaned hourly readings (10 Mar 2004 to 4 Apr 2005), no missing model inputs. Gradient Boosting Test R2 0.81722222, MAE 0.36563931, RMSE 0.57481524 on a chronological hold-out; Random Forest overfits (Train R2 0.99047 vs Test R2 0.78330). Measurements: outputs/air_quality_model_comparison.csv.

Warm model.predict over 100 calls: median **1.178 ms**, p95 **1.458 ms** locally. This excludes loading, encoding, browser and network latency; it is not a service-level guarantee.

## Browser checks

Local server 127.0.0.1:8501 displayed 20,000 records, mean index 0.438, high-index share 24.1%, peak share 24.7% and charts. Scenario submission displayed the default index 0.477, Medium band, Ridge and submitted date. No browser console errors were returned in that check. The complementary Air quality tab is verified automatically (AppTest) rather than in the recorded browser pass; a live browser review of that tab remains to be run.

Browser downloads passed: the exported CSV exactly matched all 20,000 source rows; parsed JSON contained 15 model inputs, submitted date and a bounded score. At 390 x 844 pixels, document and main widths were 390 pixels with no page-width overflow. Screenshots are under docs/ui/ and exact details are in outputs/browser_verification.json.

## Boundaries

Source/target definition, prospective feature availability, independent temporal/geographic evaluation, human UAT, screen-reader testing, lecturer approval and official repo upload remain open. The evaluation uses random-split development results with selection reuse. Raw data, original notebooks and saved weights were preserved. The air-quality module is a separate supporting model from a different city/period; it is not a merged predictor and is not a regulatory air-quality index.
