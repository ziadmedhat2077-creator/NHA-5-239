# Project plan and resource allocation

Owner: Mahdy Adel. Reconstructed planning baseline, not proof of historical completion dates. Source: Grad-tutriol/Project DocumentationWith Info-Graph.pdf, page 1.

| Phase | Planned start | Planned finish | Lead / support | Milestone |
|---|---|---|---|---|
| Planning and roles | 2026-10-02 | 2026-10-16 | Ahmed / Mahdy, all | Proposal and allocation |
| Review and requirements | 2026-10-09 | 2026-10-16 | Mahdy / lecturer, all | Scope baseline |
| Analysis and design | 2026-10-09 | 2026-11-06 | Mahdy / Ziad | Diagrams, schema, wireframes |
| Implementation | 2026-10-16 | 2026-11-30 | Data/ML owners / Ziad | Dataset, model and app |
| Testing and final reports | 2026-10-16 | 2026-12-04 | Mahdy / Ziad, all | QA, presentation, delivery |

Visual timeline: diagrams/gantt.svg and gantt.mmd. The original proposal's four-week breakdown describes task sequence; this calendar follows the supplied DEPI schedule.

## Responsibility allocation

| Member | Role | Handover |
|---|---|---|
| Ahmed Harby | Project Team Leader & Data Engineering Lead | Provenance, coordination, official upload |
| Abdelrahman Emad-Eldien | Data Preparation & Preprocessing Engineer | Data audit/cleaning review |
| Sama Ahmed | EDA & Machine Learning Engineer | Analysis/model review |
| Basmala Eid | ML Evaluation & Modeling Engineer | Target/feature validity, evaluation |
| Ziad Medhat | UI/UX, Dashboard & Presentation Lead | App, UX/wireframes, manual, demo, presentation, infographic |
| Mahdy Adel | System Analysis, QA Testing & Documentation Lead | SRS/design, dictionary, plan, QA, defect log, docs/checklist |

These are assigned roles. Generated deliverables require each owner's review; they do not establish personal authorship or approval.

## Risks

| Risk | Mitigation | Owner |
|---|---|---|
| Unknown source/target | Obtain URL/license/calculation; limit claims to supplied index | Ahmed / ML owners |
| Conditional predictors unavailable before incident | Label assumptions; review prospective feature set | Sama / Basmala Eid |
| Artifact/runtime mismatch | Pin tested versions; schema checks and reproduction | Ziad / Mahdy |
| Incomplete package | Allowlisted ZIP and manifest | Mahdy / Ahmed |
| Overstated evaluation | State random split/selection reuse; independent evaluation later | Basmala Eid |
| Air module scope drift | Keep air quality a separate supporting model; document non-overlap with roads | Basmala Eid / Ziad |
| External acceptance absent | Explicit pending sign-offs | Ahmed / lecturer |
