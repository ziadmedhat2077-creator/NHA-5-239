# Defect and resolution log

Owner: Mahdy Adel. Observed integration/delivery defects.

| ID | Reproduction / impact | Resolution | Evidence |
|---|---|---|---|
| BUG-01 | Original app raises KeyError category_options on launch | Get categories from validated CSV; support original two-key model bundle | Legacy-bundle and UI tests |
| BUG-02 | UI requires absent model_name and metrics | Estimator type and measured comparison CSV | Model tab |
| BUG-03 | Separate date/day-of-week controls allow contradictions | One valid date derives calendar features | Date/leap-day tests |
| BUG-04 | Risk Percentage suggests accident probability | Risk index and defined prototype bands | Browser/docs review |
| BUG-05 | README omits Streamlit setup/launch | Tested dependencies, launch/recovery commands | Local startup |
| BUG-06 | Old RAR lacks current deliverables | New allowlisted ZIP with checksums | Release manifest |
| BUG-07 | Missing/invalid artifacts expose raw failure | Validation and recovery messages | Artifact/UI startup tests |
| BUG-08 | Single-row drop_first could erase category selection | Encode selected categories then align to trained schema | Category/full-data equivalence |

Earlier binary-IQR and stale df_encoded notebook fixes are retained historical work. Current notebook reproduction verifies their final state; this log does not assign new authorship to earlier work.

## Open research and handover items

DATA-01: source URL, license and risk_score generation rule need Ahmed/ML-owner confirmation. ML-01: assess prospective predictors and independent temporal/geographic evaluation before real use. SIGN-01: human UAT, lecturer acceptance and official organization-repository upload remain pending.
