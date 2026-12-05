# Project Proposal — Smart City Road Accident Risk Intelligence System

**Initiative:** Digital Egypt Pioneers Initiative (DEPI)  
**Project Name:** Smart City Road Accident Risk Intelligence System  
**Team Size:** 6 Members  
**Project Team Leader:** Ahmed Harby  

---

## 1. Objective
To design and build an end-to-end, leakage-free Machine Learning system that analyzes historical road accident data and predicts a continuous **Road Risk Score (`0.00` to `1.00`)** based on environmental, temporal, and traffic conditions—helping city planners and commuters identify high-risk road scenarios before accidents occur.

---

## 2. Description
Urban road safety is heavily impacted by dynamic factors such as low visibility, adverse weather (fog/rain), peak-hour congestion, and high traffic density. This project processes **20,000 road accident records** (`roads_dataset.csv`) spanning **2022-01-01 to 2025-04-15** across 8 major cities.

The workflow is divided into three core stages:
1. **Data Auditing & Cleaning (`clean.ipynb`):** Removing identifiers (`accident_id`), redundant columns (`time`, `state`), sparse columns (`festival` with 99.42% missingness), and post-accident leakage columns (`casualties`), plus excluding binary flags from IQR outlier checks to produce `roads_dataset_cleaned.csv` (`20,000 × 16`).
2. **EDA & Predictive Modeling (`code.ipynb`):** Analyzing how weather, visibility, traffic density, and peak hours drive `risk_score`; preventing data leakage by excluding `accident_severity` from predictors; and benchmarking 4 regression models (`Ridge`, `LinearRegression`, `GradientBoostingRegressor`, `RandomForestRegressor`), achieving **Test R² = 0.8898** (`MAE = 0.0514`, `RMSE = 0.0715`) and serializing the best model to `models/risk_model.joblib`.
3. **Interactive Deployment & Documentation:** Exposing the trained model through a clean Streamlit interface for live risk-score prediction, backed by full DEPI engineering documentation and QA testing.

---

## 3. Tools & Design
- **Development Environment:** VS Code, Jupyter Notebook
- **Version Control:** Git & GitHub (Skills Dynamix Organization Repository)
- **System Design:** Architecture Diagram, Data Flow Diagram (DFD), Use Case Diagram, Data Schema, UI Wireframes
- **Model Serialization:** Joblib

---

## 4. Technologies to Use
- **Language:** Python 3
- **Data Processing:** Pandas, NumPy
- **Visualization:** Matplotlib, Seaborn
- **Machine Learning:** Scikit-Learn (`Ridge`, `LinearRegression`, `GradientBoostingRegressor`, `RandomForestRegressor`)
- **Web Interface:** Streamlit

---

## 5. Team Members & Responsibilities

| Member | Role | Core Responsibilities |
| :--- | :--- | :--- |
| **Ahmed Harby** | **Project Team Leader & Data Engineering Lead** | Dataset research & acquisition (`roads_dataset.csv`), Data Quality Audit (leakage & redundancy detection), cleaning pipeline (`clean.ipynb`), and DEPI coordination / GitHub delivery. |
| **Abdelrahman Emad-Eldien** | **Data Preparation & Preprocessing Engineer** | Missing-value & duplicate verification, IQR outlier auditing, date/time consistency checks, and generating `roads_dataset_cleaned.csv`. |
| **Sama Ahmed** | **EDA & Machine Learning Engineer** | Exploratory Data Analysis visualizations, feature encoding (`pd.get_dummies`), and training/tuning tree-based models (`RandomForestRegressor`, `GradientBoostingRegressor`). |
| **Basmala Eid** | **ML Evaluation & Modeling Engineer** | Leakage prevention (`accident_severity` exclusion), linear/regularized modeling (`Ridge`, `LinearRegression`), metric benchmarking (`R²`, `MAE`, `RMSE`), feature importance, and saving `models/risk_model.joblib`. |
| **Ziad Medhat** | **UI/UX, Dashboard & Presentation Lead** | Building the Streamlit prediction UI (`app.py`), UI/UX wireframes, User Manual, Final Presentation (`PPT/PDF`), and the 16:9 DEPI Executive Infographic. |
| **Mahdy Adel** | **System Analysis, QA Testing & Documentation Lead** | Project Proposal, Requirements Gathering (`Stakeholders`, `User Stories`, `SRS`), System Diagrams (`Architecture`, `DFD`, `Use Case`, `Schema`), `Test Plan & Bug Reports`, and `README.md`. |

---

## 6. Weekly Plan & Deliverables (4-Week Execution Roadmap)

### Week 1: Planning, Requirements & Data Discovery
- **Ahmed Harby & Abdelrahman Emad-Eldien:** Acquire `roads_dataset.csv`, run initial schema/null/duplicate audit, and identify redundant & leakage columns.
- **Sama Ahmed & Basmala Eid:** Research regression baselines for road risk scoring and define evaluation KPIs (`R²`, `MAE`, `RMSE`).
- **Mahdy Adel:** Draft Project Proposal, Stakeholder Analysis, User Stories, and Functional/Non-Functional Requirements.
- **Ziad Medhat:** Sketch UI/UX wireframes for the risk prediction interface.
- **Deliverables:** Approved Project Proposal, Data Audit Summary, Requirements Specification.

### Week 2: Data Cleaning & Exploratory Data Analysis
- **Ahmed Harby & Abdelrahman Emad-Eldien:** Implement `clean.ipynb`, remove `festival` (99.42% NaN), `casualties`, `accident_id`, `time`, `city`, `state`, `latitude`, `longitude`, fix binary IQR check, and export `roads_dataset_cleaned.csv`.
- **Sama Ahmed & Basmala Eid:** Build EDA visualizations (`weather`, `visibility`, `traffic_density`, `is_peak_hour` vs. `risk_score`) and decompose `date` into `month` and `day`.
- **Mahdy Adel:** Draw System Architecture, Context/Level-1 DFD, Use Case Diagram, and Data Schema.
- **Ziad Medhat:** Prepare presentation structure and visual style aligned with DEPI guidelines.
- **Deliverables:** `clean.ipynb`, `roads_dataset_cleaned.csv`, EDA Charts, System Design Diagrams.

### Week 3: Machine Learning Modeling & Evaluation
- **Sama Ahmed & Basmala Eid:** Train and compare `RandomForestRegressor`, `GradientBoostingRegressor`, `Ridge`, and `LinearRegression` in `code.ipynb`; verify zero data leakage; export `models/risk_model.joblib`.
- **Ziad Medhat:** Connect `models/risk_model.joblib` to Streamlit UI for real-time prediction.
- **Mahdy Adel:** Execute `Test Cases` across data pipeline and model outputs; log resolved issues in `Bug Reports`.
- **Ahmed Harby & Abdelrahman Emad-Eldien:** Review model feature importance (`visibility_low`, `is_peak_hour`, `traffic_density`) against domain findings.
- **Deliverables:** `code.ipynb`, `models/risk_model.joblib`, Model Comparison Report, QA Test Log.

### Week 4: Integration, Documentation & Final Defense
- **All Members:** End-to-end verification, defense rehearsal, and role-based Q&A preparation.
- **Mahdy Adel:** Finalize `Project_Documentation.pdf`, `README.md`, and verify GitHub repository structure.
- **Ziad Medhat:** Finalize `Final_Presentation.pptx` and the 16:9 `Project_Infographic.png`.
- **Ahmed Harby (Team Leader):** Final review and submission to the Skills Dynamix GitHub Organization Repository.
- **Deliverables:** Complete GitHub Repository, Technical Documentation & User Manual, Final Presentation, DEPI Infographic.

## Current delivery scope addendum

The verified delivery is a local historical dashboard and conditional risk-index scorer. Original prospective/leakage-free statements above describe intended scope. Cause and vehicles involved remain assumptions; dataset origin and target generation are unverified. See Requirements_Specification.md, Data_Provenance_and_Limits.md and Release_Checklist.md for the achieved scope and pending sign-offs. The original DOCX is retained as the earlier proposal.
