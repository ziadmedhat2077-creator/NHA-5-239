# Release and submission checklist

Local implementation and external acceptance have distinct statuses.

| Deliverable | Evidence | Status |
|---|---|---|
| Proposal/team allocation | Project_Proposal.md and original DOCX | Present; scope addendum below |
| Plan, risks, milestones | Project_Plan.md + Gantt | Prepared |
| Requirements/use cases | Requirements_Specification.md | Prepared |
| Architecture, DFD, UML | System_Design.md + diagrams/ | Prepared |
| Data model/dictionary | Data_Dictionary.csv + data_model diagram | Prepared; SQL DB N/A |
| UX/wireframes | UI_UX_Guide.md + diagrams/ui evidence | Prepared |
| Dashboard/scenario UI | app.py / road_risk.py | QA/browser evidence recorded |
| Air-quality module | air_quality.py, models/air_quality_model.joblib, Air quality tab | QA evidence recorded; separate from road model |
| Test cases/evidence/bugs | Test_Plan.md, QA_Report.md, Bug_Reports.md | Attached |
| Manual/README | User_Manual.md / README.md | Prepared |
| Presentation/infographic | presentation/ | Prepared; owner rehearsal needed |
| Delivery archive | Final_Project_Delivery.zip + manifest | Generated after final checks |
| Human UAT | Analyst/reviewer acceptance | Pending team |
| Lecturer feedback/approval/rubric | Lecturer review record | Pending lecturer; not fabricated |
| Source URL/license/target definition | Provenance record | Pending Ahmed/ML owners |
| Official organization upload | Actual invited Skills Dynamix repository | Pending Ahmed; no upload performed |

## Addendum to original proposal

The original proposal describes an intended pre-accident/leakage-free system. Verified delivery is a research dashboard and conditional index scorer. Cause/vehicle count remain assumptions, source/target definition is unverified, and the test split was used for model comparison. Current SRS/documentation/QA define achieved scope. Proposal intent must not be presented as proof of prospective validity.

## Handover

Role owners review files and rehearse the demo. Use the new ZIP and checksums, not Final_Project.rar. Keep virtual environments/caches outside GitHub. Proposed workflow: reviewed main branch, feature branches and PRs linked to QA evidence; existing commit history/CI is not claimed.

Optional video is not required by the supplied guide. Public deployment and CI/CD are not implemented. Local execution/rebuild instructions are supplied. Resolve source validity, compatibility and access policy before considering public hosting.
