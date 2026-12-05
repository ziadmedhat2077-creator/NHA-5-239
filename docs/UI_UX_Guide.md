# UI/UX specification

Owner: Ziad Medhat - UI/UX, Dashboard & Presentation Lead.

## Tasks and navigation

Overview supports filtering and historical comparisons. Air quality shows the complementary environmental series and a CO estimate. Scenario lab submits related inputs together, preserving the last result. Model & data holds metrics and technical limits. Project guide explains navigation. Sidebar filters affect only Overview. Desktop uses paired charts/forms; narrow screens stack content and use a collapsible sidebar.

Wireframes: diagrams/wireframe_desktop.svg and diagrams/wireframe_mobile.svg. Implemented browser evidence: ui/ screenshots and outputs/browser_verification.json.

## Design tokens

| Token | Value | Use |
|---|---|---|
| Ink | #122640 | Text/headings |
| Muted | #52647a | Secondary text |
| Primary | #1767ae | Actions, focus, chart series |
| Surface | #f4f7fb | Sidebar/grouped content |
| Border | #dce5ef | Boundaries/separators |
| Supporting series | #7057a3 / #218275 | Visibility/hourly charts |
| Spacing | 8/16/24/32 px | Content separation |
| Type | Streamlit sans-serif | Consistent interface family |

## Behavior and accessibility

Use persistent labels and native widgets. Buttons have a 44-pixel minimum target height; focus has an explicit outline. Loading uses a spinner. Invalid/missing files give recovery instructions. Incomplete/empty filters produce explanatory states. Results are labeled last submitted; changing controls requires resubmission. Score bands use text plus a graphic; charts include data tables/CSV alternatives. Reduced-motion preference is respected.

Use a single valid date to avoid impossible date/day-of-week combinations. Bound sliders to observed ranges. Describe cause/vehicle count as assumptions and the output as an index. R2 is not accuracy. Keep implementation details in Model & data. In Air quality, label the CO estimate as station-level context with tercile bands, keep it in its own form with a persistent result, and state that it does not change the road-risk features.

Automated AppTest verifies rendering, filters/reset, submit/persistence, empty-state and startup error behavior. Browser review records desktop/narrow-screen behavior. Screen-reader testing and human usability acceptance remain pending; no accessibility certification is claimed.
