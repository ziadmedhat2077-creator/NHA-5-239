# Defense notes and live demo

Suggested duration: 12-14 minutes plus questions. Speakers follow their assigned roles; review this allocation together before rehearsal.

| Slide | Suggested speaker | Cue |
|---|---|---|
| 1 | Ahmed | Introduce the project and six-member team. State research-prototype scope. |
| 2 | Mahdy | Explain stakeholders/use cases and the risk-index definition. |
| 3 | Ahmed / Abdelrahman | Explain raw/clean schema and audited cleaning decisions. |
| 4 | Mahdy | Trace offline training separately from runtime filtering/scoring. |
| 5 | Sama | Discuss recorded weather/visibility associations without causal claims. |
| 6 | Basmala Eid | Explain R2/MAE/RMSE and test-set reuse during selection. |
| 7 | Sama / Basmala Eid | Present the complementary air-quality model and why it is separate from the road index. |
| 8 | Ziad | Demonstrate filters, chart data and CSV export. |
| 9 | Ziad | Demonstrate the Air quality tab: charts and one CO estimate. |
| 10 | Ziad | Demonstrate valid-date scenario form and JSON export. |
| 11 | Mahdy | Show behavioral tests, notebook reproduction and measured latency scope. |
| 12 | Basmala Eid / Mahdy | Explain provenance and prospective-input limits. |
| 13 | Ahmed / all | Confirm the agreed responsibilities and what each owner reviewed. |
| 14 | Ziad / Mahdy | Point to deliverables and explicit handover steps. |

## Live demonstration

1. Launch `python -m streamlit run app.py` from the project root.
2. Show 20,000 records in Overview; choose fog and urban road filters.
3. Inspect the filtered count and chart table, download matching CSV, then reset.
4. Open Air quality. Point to the CO-by-hour chart and submit one station reading; explain the tercile bands and that this tab does not change the road model.
5. Open Scenario lab. Submit the current conditions and read the last-submitted result.
6. Change visibility and resubmit; explain that this is a conditional index, not probability.
7. Export JSON; show date/inputs/score. Open Model & data for both models' metrics and limits.

If a demo fails, use the documented screenshots and QA evidence, identify the failure accurately, and use User_Manual.md recovery steps. Do not claim an unobserved successful live run.

## Likely questions

**Is R2 0.8898 an 88.98% accuracy?** No. It measures explained variance in the supplied regression target on the development split.

**Can this predict an accident before it happens?** The delivered model estimates a recorded index under assumptions. Cause/vehicle count availability, target construction and independent prospective validation need review.

**Does the air-quality model improve the road result?** No, and it is not claimed to. The road and air records cover different cities and years, so they are never joined; air quality is delivered as supporting environmental context in its own tab. Its comparison also shows the same overfitting pattern (Random Forest 0.9905 vs 0.7833), which is why the simpler model is saved.

**Why no database/API?** The current scope is local CSV analysis and artifact inference with transient session state. Those services are not required or fabricated.

**What did QA establish?** Compatible artifacts, deterministic original notebook reproduction, correct inference encoding, working filters/scenario/air-quality/recovery and observed browser exports/mobile behavior. Human acceptance is separate.

**Was the project uploaded or approved?** No upload or lecturer approval is implied. Ahmed completes the official handover after review.
