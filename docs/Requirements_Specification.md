# Software requirements specification

Owner: Mahdy Adel. Baseline: local research prototype.

## Stakeholders and use cases

Analysts explore historical associations. Reviewers inspect scenarios/evaluation. Maintainers reproduce the pipeline. The team leader handles lecturer coordination and official repository submission.

UC-01 Explore records: open Overview, filter, inspect aggregates, export CSV. Alternate: incomplete/empty filters show guidance and reset.

UC-02 Score scenario: select valid conditions and assumptions, submit, inspect bounded index/band, export JSON. Alternate: invalid input/artifact gives recovery text. Previous results are labeled last submitted.

UC-03 Review model: inspect metrics, dictionary and limits. UC-04 Reproduce: run original notebooks in an isolated temporary folder and verify generated data/model predictions. UC-05 Air-quality context: inspect the complementary series, submit station readings, read the CO estimate/band and export JSON.

## Functional requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| FR-01 | Load/validate CSV schema, dates, nulls and ranges | Data/artifact tests |
| FR-02 | Filter by weather, road type and inclusive dates | Core/UI filter tests |
| FR-03 | Show matching aggregates, charts and tables | UI/browser checks |
| FR-04 | Export matching CSV | Parsed browser download |
| FR-05 | Accept supported conditions and derive consistent date/hour flags | Range/date/leap-day tests |
| FR-06 | Match original 27-feature encoding | Single/category/full-data equivalence |
| FR-07 | Score saved Ridge and display index/band | Bundle and UI tests |
| FR-08 | Export submitted inputs/score as JSON | Parsed browser download |
| FR-09 | Show measured comparison and limitations | Model & data / evidence CSV |
| FR-10 | Recover gracefully from missing/invalid artifacts | Startup/artifact tests |
| FR-11 | Reproduce notebooks without replacing source artifacts | Isolated evaluation evidence |
| FR-12 | Load/validate the air-quality series and score CO(GT) with the saved model | Air-quality data/artifact/band tests |

## Non-functional requirements

| ID | Requirement | Verification boundary |
|---|---|---|
| NFR-01 | Deterministic original model, seed 42 | Saved/retrained prediction equivalence |
| NFR-02 | Warm model prediction p95 <100 ms locally | 100 calls; excludes UI/loading/encoding |
| NFR-03 | Local demo needs no credentials/services | Runtime inspection |
| NFR-04 | Labeled input, loading/empty/error states | Automated/UI review |
| NFR-05 | Readable responsive layout and keyboard focus | UX/browser review; human UAT pending |
| NFR-06 | Preserve original data/notebooks/weights | Isolated run and model SHA-256 |

## Scope and open decisions

The target is the supplied risk_score, not accident probability. Dataset source/license and target calculation are unverified. Cause and vehicles_involved remain conditional assumptions. The random test split was reused for selection, so it is not an untouched final evaluation. Temporal/geographic validation is future ML work.

No account system, SQL database, web API, live feed, map or production alert service exists. The unexecuted alternative Road_Safety_Intelligence_System.ipynb expects a different path/schema and is outside the verified application flow.

FR-12 covers the complementary air-quality module (UCI Air Quality, Lisbon 2004). Its records do not overlap with the road dataset, so it is delivered as a separate environmental model and tab rather than as added road-risk predictors.
