# Test plan and requirement traceability

Owner: Mahdy Adel. Evidence: QA_Report.md, outputs/qa_test_run.log, outputs/evaluation_evidence.json and outputs/browser_verification.json.

## Strategy

Standard-library unittest checks core contracts; Streamlit AppTest checks widgets. Original notebooks execute in a disposable folder for reproducibility. Real-browser checks cover rendering, downloads and narrow screens. No external API is needed.

| ID | Case | Expected result | Requirement |
|---|---|---|---|
| TC-01 | Data quality | 20,000 rows, 16 source columns, no nulls/duplicates, valid dates/day | FR-01 |
| TC-02 | Original two-key bundle | Finite score without extra metadata | FR-07 |
| TC-03 | Single-row encoding | Same vector as full-data reference | FR-06 |
| TC-04 | Every category | Single/batch vectors agree including baseline categories | FR-06 |
| TC-05 | Unsupported/range input | Reject unknown weather, invalid hour/lanes, NaN and fractional counts | FR-05 |
| TC-06 | Date flags | Correct leap-day, weekend and peak flags | FR-05 |
| TC-07 | Missing/malformed artifacts | Actionable ProjectDataError | FR-01/10 |
| TC-08 | Combined/empty filters | Correct intersection and empty future range | FR-02 |
| TC-09 | Band boundaries | Transitions exactly at 0.35 and 0.65 | FR-07 |
| TC-10 | UI load/filter/reset | Initial full count; correct fog count; reset restores all | FR-02/03 |
| TC-11 | Submit/persist | Score displayed and retained across filter reset | FR-07 |
| TC-12 | Partial date range | Guidance without exception | FR-02/10 |
| TC-13 | Startup model failure | Recovery text, no raw UI exception | FR-10 |
| TC-14 | Air-quality data quality | 7,674 readings; complete model inputs; non-negative target | FR-12 |
| TC-15 | Air-quality model and bands | Finite non-negative score; transitions at 1.3 and 2.4 | FR-12 |
| TC-16 | Air-quality invalid/missing artifact | Reject NaN input and missing/malformed bundle | FR-10/12 |
| IT-01 | Cleaning notebook | All 20 code cells pass; CSV exactly matches | FR-11 |
| IT-02 | Modeling notebook | All 26 code cells pass; four-model metrics reproduce | FR-11 |
| IT-03 | Full-data/model compatibility | 20,000 vectors match; saved/retrained Ridge predictions agree | FR-06/07 |
| IT-04 | Air-quality training script | Cleaning and comparison reproduce notebook metrics; artifact saved | FR-11/12 |
| PERF-01 | Warm prediction | 100-call median/p95 recorded | NFR-02 |
| BT-01 | Live dashboard | Charts and metrics visible | FR-03 |
| BT-02 | Live scenario | Score, band, model and submitted date visible | FR-07 |
| BT-03 | CSV/JSON download | Parse actual exported records and inputs/score | FR-04/08 |
| BT-04 | Narrow screen | Stacked usable content; no page-width overflow | NFR-05 |
| UAT-01 | Analyst demo | Human can filter, explain and export | Pending human |
| UAT-02 | Lecturer review | Scope and evidence accepted | Pending lecturer |

Run `python -m unittest discover -s tests -v`, then `python scripts/evaluate_project.py` and `python scripts/train_air_quality.py`. Automated checks, notebook reproduction and documented browser checks are local exit criteria. Human acceptance, screen-reader validation and official submission remain separate. No production-load or future-date-accuracy claim is included.
