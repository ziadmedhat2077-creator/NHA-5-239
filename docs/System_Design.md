# System analysis and design

Owner: Mahdy Adel. Current implementation baseline: app.py, road_risk.py and air_quality.py. Mermaid files are editable diagram sources. SVG files are rendered portable views.

There is no relational database or HTTP inference API. The data model represents CSV/artifact/session structures; SQL ERD, keys and normalization are not applicable. Logical dictionaries/modules are not presented as implemented Python classes.

## Architecture
![Architecture](diagrams/architecture.svg)

Editable source: diagrams/architecture.mmd

## Use cases
![Use cases](diagrams/use_cases.svg)

Editable source: diagrams/use_cases.mmd

## Context DFD
![Context DFD](diagrams/dfd_context.svg)

Editable source: diagrams/dfd_context.mmd

## Level-1 DFD
![Level-1 DFD](diagrams/dfd_level1.svg)

Editable source: diagrams/dfd_level1.mmd

## Scenario sequence
![Scenario sequence](diagrams/sequence.svg)

Editable source: diagrams/sequence.mmd

## Activity
![Activity](diagrams/activity.svg)

Editable source: diagrams/activity.mmd

## State
![State](diagrams/state.svg)

Editable source: diagrams/state.mmd

## Logical classes and modules
![Logical classes and modules](diagrams/class_modules.svg)

Editable source: diagrams/class_modules.mmd

## Components
![Components](diagrams/component.svg)

Editable source: diagrams/component.mmd

## Local deployment
![Local deployment](diagrams/deployment.svg)

Editable source: diagrams/deployment.mmd

## Tabular data and artifact model
![Tabular data and artifact model](diagrams/data_model.svg)

Editable source: diagrams/data_model.mmd

## Planning baseline
![Planning baseline](diagrams/gantt.svg)

Editable source: diagrams/gantt.mmd

## Desktop wireframe
![Desktop wireframe](diagrams/wireframe_desktop.svg)

## Mobile wireframe
![Mobile wireframe](diagrams/wireframe_mobile.svg)

## Runtime contracts

The model bundle stores model and ordered feature_columns. Dataset categories supply inference options. Outputs use the original index and local display bands. App errors map to actionable recovery guidance. Results live in session memory and exported JSON; the server does not persist user predictions.

The complementary air_quality.py module mirrors those contracts for the UCI Air Quality series: it loads and cleans the station CSV, validates the saved air-quality bundle (model plus ordered 11-feature schema) and scores CO(GT) with tercile display bands. Its tab keeps a separate session result and exports its own JSON; the road artifacts and scenarios are untouched. Air-quality and road records are not joined.

The DFD sources describe all output flows. SVGs are summarized views; both levels separate offline preparation from runtime use. Sequence/Activity/State views cover the submitted scenario. Component/Deployment views match a single local Python process and local files.
