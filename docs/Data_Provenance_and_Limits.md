# Dataset provenance and model limits

Review owners: Ahmed Harby, Sama Ahmed and Basmala Eid. This record identifies evidence still needed; it does not invent provenance.

| Field | Current evidence |
|---|---|
| Dataset in delivery | roads_dataset.csv, 20,000 rows x 24 columns |
| Cleaned table | roads_dataset_cleaned.csv, 20,000 x 16 |
| Coverage in date field | 1 January 2022 to 15 April 2025 |
| Locations in raw data | Eight named Indian cities; removed from model predictors |
| Original publisher / URL | Not provided in the source package |
| License / permission to redistribute | Not provided; team must confirm before external publication |
| Observed vs synthetic origin | Not established from CSV alone |
| risk_score construction | Not provided; do not assume it is probability or an independent observed outcome |
| Cause and vehicles involved | Retained by original model; scenario assumptions in current UI |
| Validation | Random 80/20 split; test reused for model comparison |
| Independent temporal/geographic test | Not performed |

The prototype reproduces the supplied index under the dataset's conditions. Excluding accident_severity/casualties does not establish zero leakage while the target and other conditional inputs remain unverified. Removing coordinates does not prove geographic generalization. A small training/test gap does not prove zero overfitting. Association plots do not establish causal effects.

Before prospective use, document publisher/license and target construction, identify predictors available before the event, define the intended population, reserve independent selection/final evaluation data, and assess errors across relevant time/geography slices. These are review tasks for the data/ML owners; the current UI/QA work does not silently retrain a different model.
