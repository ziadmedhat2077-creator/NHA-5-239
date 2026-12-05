# QA execution report

Owner: Mahdy Adel. Local verification is separate from human acceptance.

## Automated checks

The unittest run passed **13 tests**, zero failures/errors. Transcript: outputs/qa_test_run.log. Mapping: Test_Plan.md. The original cleaning notebook ran all **20 code cells** and modeling all **26 code cells** in isolation. The recreated cleaned CSV exactly matched the supplied CSV. All **20,000** inference vectors matched original training encoding. Saved/retrained Ridge test predictions matched within 1e-12. The original model SHA-256 remained 308217ef1c90a572dd3e95ab53593c153f1d1ef029d05ab92a8145aabc6147cc.

## Data and model results

20,000 rows x 16 columns; zero null cells and duplicate rows. Ridge Test R2 0.88983773, MAE 0.05135136, RMSE 0.07153424. Four-model measurements: outputs/model_comparison.csv.

Warm model.predict over 100 calls: median **1.178 ms**, p95 **1.458 ms** locally. This excludes loading, encoding, browser and network latency; it is not a service-level guarantee.

## Browser checks

Local server 127.0.0.1:8501 displayed 20,000 records, mean index 0.438, high-index share 24.1%, peak share 24.7% and charts. Scenario submission displayed the default index 0.477, Medium band, Ridge and submitted date. No browser console errors were returned in that check.

Browser downloads passed: the exported CSV exactly matched all 20,000 source rows; parsed JSON contained 15 model inputs, submitted date and a bounded score. At 390 x 844 pixels, document and main widths were 390 pixels with no page-width overflow. Screenshots are under docs/ui/ and exact details are in outputs/browser_verification.json.

## Boundaries

Source/target definition, prospective feature availability, independent temporal/geographic evaluation, human UAT, screen-reader testing, lecturer approval and official repo upload remain open. The evaluation uses random-split development results with selection reuse. Raw data, original notebooks and saved weights were preserved.
