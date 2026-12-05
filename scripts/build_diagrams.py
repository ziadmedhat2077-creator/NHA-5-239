"""Render portable SVG system diagrams and keep their Mermaid sources editable."""
from pathlib import Path
from html import escape
import math

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/diagrams';OUT.mkdir(parents=True,exist_ok=True)
INK='#122640'; MUTED='#52647a'; BLUE='#1767ae'; BORDER='#ccd8e6'


def svg_head(title,subtitle='',w=1200,h=650):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">',f'<rect width="{w}" height="{h}" fill="#fff"/>','<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" fill="#52647a"/></marker></defs>',f'<text x="40" y="48" font-family="Arial" font-size="26" font-weight="bold" fill="{INK}">{escape(title)}</text>',f'<text x="40" y="76" font-family="Arial" font-size="14" fill="{MUTED}">{escape(subtitle)}</text>']


def text(parts,x,y,lines,size=16,color=INK,bold=False):
 if isinstance(lines,str):lines=lines.split('\n')
 for i,line in enumerate(lines):parts.append(f'<text x="{x}" y="{y+i*(size+7)}" font-family="Arial" font-size="{size}" font-weight="{"bold" if bold else "normal"}" fill="{color}">{escape(line)}</text>')


def rect(parts,x,y,w,h,lines,kind='box'):
 parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2 if kind=="oval" else 12}" fill="#f4f7fb" stroke="{BORDER}" stroke-width="1.5"/>')
 text(parts,x+16,y+30,lines,15)


def graph(name,title,subtitle,nodes,edges,mermaid):
 parts=svg_head(title,subtitle)
 for source,target,label in edges:
  a=nodes[source];b=nodes[target];ax,ay,aw,ah=a[:4];bx,by,bw,bh=b[:4]
  if abs(ax-bx)>abs(ay-by):
   x1,y1=(ax+aw,ay+ah/2) if bx>ax else (ax,ay+ah/2)
   x2,y2=(bx,by+bh/2) if bx>ax else (bx+bw,by+bh/2)
   mid=(x1+x2)/2
   path=f'M{x1} {y1} H{mid} V{y2} H{x2}'
  else:
   x1,y1=(ax+aw/2,ay+ah) if by>ay else (ax+aw/2,ay)
   x2,y2=(bx+bw/2,by) if by>ay else (bx+bw/2,by+bh)
   mid=(y1+y2)/2
   path=f'M{x1} {y1} V{mid} H{x2} V{y2}'
  parts.append(f'<path d="{path}" fill="none" stroke="{MUTED}" stroke-width="1.7" marker-end="url(#arrow)"/>')
  if label:parts.append(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-9}" text-anchor="middle" font-family="Arial" font-size="12" fill="{MUTED}">{escape(label)}</text>')
 for node in nodes.values():rect(parts,*node[:5],node[5] if len(node)>5 else 'box')
 text(parts,40,625,'DEPI / Road Risk Studio / Current local architecture',12,MUTED)
 parts.append('</svg>');(OUT/f'{name}.svg').write_text('\n'.join(parts),encoding='utf-8');(OUT/f'{name}.mmd').write_text(mermaid.strip()+'\n',encoding='utf-8')


graph('architecture','System architecture','Offline training and local interactive use are separate paths.',{
 'raw':(40,135,210,85,'Raw CSV\n20,000 x 24'), 'clean':(340,135,210,85,'clean.ipynb\nAudit and selection'), 'train':(640,135,210,85,'code.ipynb\nEDA / train / export'), 'model':(940,135,210,85,'Model artifact\nRidge + 27 columns'),
 'browser':(40,430,210,90,'Browser\nFilters / scenario'), 'app':(340,430,210,90,'app.py\nUI and session state'), 'core':(640,430,210,90,'road_risk.py\nValidate / encode / score'), 'csv':(940,430,210,90,'Clean CSV / metrics\nLocal read-only artifacts')},[('raw','clean',''),('clean','train','Clean CSV'),('train','model',''),('browser','app',''),('app','core',''),('model','core','load'),('csv','core','read')],'''flowchart LR
subgraph Offline
 R[Raw CSV] --> C[clean.ipynb] --> D[Clean CSV] --> T[code.ipynb] --> M[Model bundle]
end
subgraph Runtime
 B[Browser] --> A[app.py] --> S[road_risk.py]
 S --> A
 A --> B
end
 D --> S
 M --> S
 E[Measured metrics CSV] --> A''')

graph('use_cases','Use cases','Actors interact with the local research application.',{
 'analyst':(40,200,200,90,'Analyst / reviewer','oval'), 'explore':(400,125,300,75,'UC-01 Explore / export CSV','oval'), 'score':(400,270,300,75,'UC-02 Score / export JSON','oval'), 'review':(400,415,300,75,'UC-03 Review model / limits','oval'), 'maint':(930,270,220,90,'Maintainer','oval'), 'repro':(820,470,330,75,'UC-04 Reproduce notebooks','oval')},[('analyst','explore',''),('analyst','score',''),('analyst','review',''),('maint','repro','')],'''flowchart LR
 U[Analyst or reviewer] --> E([Explore records and export CSV])
 U --> S([Score scenario and export JSON])
 U --> R([Review metrics and limits])
 M[Maintainer] --> N([Reproduce notebooks])''')

graph('dfd_context','DFD - context level','One system boundary, two external actors and explicit inputs/outputs.',{
 'user':(40,250,200,100,'Analyst / reviewer'), 'system':(430,250,330,100,'0. Road Risk Studio\nLocal research system','oval'), 'maint':(930,250,220,100,'Maintainer'), 'source':(430,110,330,65,'Supplied source data and model'), 'out':(430,490,330,75,'Charts / index / CSV / JSON')},[('user','system','filters / conditions'),('maint','system','run / inspect'),('source','system','artifacts'),('system','out','results')],'''flowchart LR
 U[Analyst] -->|Filters and scenarios| S([0 Road Risk Studio])
 M[Maintainer] -->|Run and inspect| S
 A[Supplied data and model] --> S
 S -->|Charts index exports| U
 S -->|QA evidence| M''')

graph('dfd_level1','DFD - level 1','Named stores and processes explain the data transformations.',{
 'raw':(35,140,200,80,'D1 Raw CSV'), 'p1':(325,140,230,80,'1.0 Clean records','oval'), 'clean':(650,140,220,80,'D2 Clean CSV'), 'train':(940,140,220,80,'2.0 Train models','oval'), 'user':(35,425,200,80,'User conditions / filters'), 'view':(325,425,230,80,'3.0 Filter / aggregate\nCharts / CSV output','oval'), 'pred':(650,425,220,80,'4.0 Validate / score\nIndex / JSON output','oval'), 'artifact':(940,425,220,80,'D3 Model + D4 metrics')},[('raw','p1',''),('p1','clean',''),('clean','train',''),('train','artifact',''),('user','view',''),('clean','view',''),('user','pred',''),('artifact','pred','')],'''flowchart LR
 D1[(D1 Raw CSV)] --> P1([1 Clean]) --> D2[(D2 Clean CSV)]
 D2 --> P2([2 Train]) --> D3[(D3 Model bundle)]
 P2 --> D4[(D4 Metrics evidence)]
 U[User] -->|Filters| P3([3 Filter and aggregate])
 D2 --> P3 -->|Charts and CSV| U
 U -->|Scenario| P4([4 Validate encode score])
 D3 --> P4 -->|Index and JSON| U
 D4 --> P5([5 Evaluation view]) --> U''')

graph('activity','Activity - submit a scenario','The form batches inputs; invalid data takes the recovery branch.',{
 'start':(40,270,170,70,'Open Scenario lab','oval'), 'input':(280,270,190,70,'Choose conditions'), 'valid':(540,270,190,70,'Validate inputs'), 'score':(800,270,190,70,'Encode / predict'), 'err':(510,440,250,80,'Show recovery guidance'), 'result':(800,440,300,80,'Bound index / band\nStore result / offer JSON')},[('start','input',''),('input','valid','submit'),('valid','score','valid'),('valid','err','invalid'),('score','result','')],'''flowchart TD
 Start([Open lab]) --> Input[Choose conditions] --> Submit[Submit]
 Submit --> Check{Valid?}
 Check -->|No| Recover[Show recovery] --> Input
 Check -->|Yes| Encode[Align 27 columns] --> Predict[Predict Ridge]
 Predict --> Bound[Clip to 0-1] --> Result[Store last result]
 Result --> Export[Offer JSON]''')

graph('state','UI state transitions','Runtime/session states of the scenario flow.',{
 'load':(40,165,210,80,'Loading artifacts'), 'ready':(370,165,210,80,'Ready / editing'), 'scoring':(700,165,210,80,'Scoring submitted form'), 'failed':(40,420,250,80,'Startup recovery'), 'result':(700,420,300,80,'Last result available\nEditing retains old result')},[('load','ready','valid'),('load','failed','missing / invalid'),('ready','scoring','submit'),('scoring','result','success'),('result','ready','edit / resubmit')],'''stateDiagram-v2
 [*] --> Loading
 Loading --> Ready: artifacts valid
 Loading --> Recovery: artifact failure
 Ready --> Scoring: submit
 Scoring --> Result: valid score
 Scoring --> Ready: validation or scoring error
 Result --> Result: filters rerun / download
 Result --> Scoring: submit new scenario''')

graph('component','Component dependencies','Only the Streamlit adapter depends on the UI framework.',{
 'ui':(40,150,230,90,'app.py\nStreamlit adapter'), 'core':(400,150,300,90,'road_risk.py\nLoad / validate / infer'), 'libs':(900,150,250,90,'Pandas / NumPy\nScikit-learn / Joblib'), 'tests':(40,430,300,90,'tests/test_project.py\nCore + AppTest journeys'), 'scripts':(470,430,300,90,'scripts/\nEvidence / docs / release'), 'files':(900,430,250,90,'CSV / model / metrics\nLocal artifacts')},[('ui','core','calls'),('core','libs','uses'),('core','files','reads'),('tests','ui','exercises'),('scripts','files','exports evidence')],'''flowchart LR
 UI[app.py / Streamlit] --> Core[road_risk.py]
 Core --> Lib[Pandas NumPy sklearn Joblib]
 Core --> Art[Local CSV and model]
 QA[unittest and AppTest] --> UI
 QA --> Core
 Scripts[Evidence and delivery scripts] --> Art''')

graph('deployment','Deployment - local demo','No external database, HTTP inference API or cloud service is deployed.',{
 'browser':(60,260,250,110,'Local browser\nStreamlit frontend'), 'server':(470,260,280,110,'Python / Streamlit\n127.0.0.1:8501'), 'storage':(900,260,250,110,'Local disk\nCSV / Joblib / reports')},[('browser','server','local HTTP / WebSocket'),('server','storage','filesystem reads')],'''flowchart LR
 subgraph Workstation
  Browser[Browser] <-->|HTTP and WebSocket localhost| Python[Python Streamlit process]
  Python --> Disk[Local disk: CSV model reports]
 end''')

graph('data_model','Tabular and artifact data model','Logical structures, not a relational database or invented persistent tables.',{
 'record':(40,145,320,140,'Clean record (CSV row)\n16 source attributes\nNo retained record primary key'), 'vec':(440,145,320,140,'Feature vector (derived)\n27 numeric columns\nDate decomposition + encoding'), 'bundle':(840,145,320,140,'Model bundle (Joblib)\nmodel: fitted Ridge\nfeature_columns: ordered list'), 'scenario':(40,415,320,120,'Scenario input (transient)\nValid date / conditions\nCause / vehicle assumptions'), 'result':(840,415,320,120,'Scenario result (session)\nscore / inputs / date\nDownloaded JSON, not DB row')},[('record','vec','training'),('scenario','vec','inference'),('vec','bundle','predict'),('bundle','result','bounded score')],'''classDiagram
 class CleanRecord {
  +string date
  +int hour
  +float risk_score
 }
 class FeatureVector {
  +float[] values
 }
 class ModelBundle {
  +Ridge model
  +string[] feature_columns
 }
 class ScenarioInput {
  +date calendar_date
  +dict conditions
 }
 class ScenarioResult {
  +float score
  +dict inputs
  +string date
 }
 CleanRecord --> FeatureVector : training encoding
 ScenarioInput --> FeatureVector : inference encoding
 FeatureVector --> ModelBundle : predict
 ModelBundle --> ScenarioResult : bounded index
''')

graph('class_modules','Logical class / module view','Ridge and ProjectDataError are classes; services and records are logical structures.',{
 'error':(40,145,300,100,'ProjectDataError : ValueError\nActual Python exception'), 'service':(440,145,320,180,'road_risk module (functions)\nload_data / load_model\nencode_scenarios\npredict_scenarios\nfilter_records'), 'ridge':(850,145,300,100,'sklearn Ridge\nActual fitted estimator\npredict(X)'), 'input':(40,435,300,100,'ScenarioInput (logical)\nDictionary from scenario_row'), 'result':(850,435,300,100,'ScenarioResult (logical)\nDictionary in session state')},[('service','error','raises'),('input','service','validated'),('service','ridge','calls'),('ridge','result','score')],'''classDiagram
 class ProjectDataError {
  <<exception>>
 }
 class RoadRiskModule {
  <<module>>
  +load_data()
  +load_model()
  +encode_scenarios()
  +predict_scenarios()
  +filter_records()
 }
 class Ridge {
  +predict(X)
 }
 class ScenarioInput {
  <<logical dictionary>>
 }
 class ScenarioResult {
  <<session dictionary>>
 }
 RoadRiskModule --> ProjectDataError : raises
 ScenarioInput --> RoadRiskModule
 RoadRiskModule --> Ridge : calls
 Ridge --> ScenarioResult
''')

# Sequence uses lifelines to distinguish message order from a data-flow graph.
p=svg_head('Sequence - scenario submission','One submitted form produces one stored result and an optional download.')
xs=[100,370,660,970];labels=['Reviewer','Streamlit app','road_risk service','Ridge model']
for x,label in zip(xs,labels):
 rect(p,x-75,110,175,55,label);p.append(f'<line x1="{x+12}" y1="165" x2="{x+12}" y2="580" stroke="{BORDER}" stroke-dasharray="5 5"/>')
for a,b,y,label in [(0,1,205,'Submit conditions'),(1,2,270,'Validate + encode'),(2,3,335,'predict(X)'),(3,2,400,'Numeric prediction'),(2,1,465,'Bounded index'),(1,0,530,'Show result / export JSON')]:
 x1=xs[a]+12;x2=xs[b]+12;p.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{MUTED}" marker-end="url(#arrow)"/>');text(p,min(x1,x2)+12,y-10,label,14)
p.append('</svg>');(OUT/'sequence.svg').write_text('\n'.join(p),encoding='utf-8');(OUT/'sequence.mmd').write_text('''sequenceDiagram
 actor U as Reviewer
 participant A as Streamlit app
 participant S as road_risk service
 participant M as Ridge model
 U->>A: Submit scenario
 A->>S: Validate and encode
 alt Invalid input
 S-->>A: ProjectDataError
 A-->>U: Recovery guidance
 else Valid input
 S->>M: predict(X)
 M-->>S: Numeric prediction
 S-->>A: Finite bounded index
 A-->>U: Last submitted result and JSON
 end
''',encoding='utf-8')

# Calendar timeline is a planning baseline from the provided schedule.
p=svg_head('Project timeline - planning baseline','Reconstructed from supplied DEPI dates; not a historical completion record.')
phases=[('Planning / roles',0,14),('Review / requirements',7,14),('Analysis / design',7,35),('Implementation',14,59),('Testing / final reports',14,63)]
for i,(name,start,end) in enumerate(phases):
 y=155+i*73;text(p,40,y+25,name,15);x=285+start*12;w=(end-start)*12;p.append(f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="6" fill="{[BLUE,"#7057a3","#218275",BLUE,"#7057a3"][i]}"/>')
for offset,label in [(0,'02 Oct'),(14,'16 Oct'),(35,'06 Nov'),(59,'30 Nov'),(63,'04 Dec')]:text(p,285+offset*12-18,565,label,12)
p.append('</svg>');(OUT/'gantt.svg').write_text('\n'.join(p),encoding='utf-8');(OUT/'gantt.mmd').write_text('''gantt
 title Reconstructed DEPI planning baseline
 dateFormat YYYY-MM-DD
 section Planning
 Planning and roles :2026-10-02,2026-10-16
 Review and requirements :2026-10-09,2026-10-16
 section Delivery
 Analysis and design :2026-10-09,2026-11-06
 Implementation :2026-10-16,2026-11-30
 Testing and final reports :2026-10-16,2026-12-04
''',encoding='utf-8')

for name,mobile in [('wireframe_desktop',False),('wireframe_mobile',True)]:
 p=svg_head('UI wireframe - '+('mobile' if mobile else 'desktop'),'Design view; see docs/ui for implemented screenshots.')
 if mobile:
  rect(p,390,110,380,500,'');text(p,415,145,'Menu / Road Risk Studio',19,INK,True);text(p,415,190,'Overview / Scenario / Model',15)
  for y,label in [(215,'Matching records'),(285,'Mean risk index'),(355,'Weather chart'),(445,'Visibility chart')]:rect(p,415,y,330,62,label)
  text(p,415,570,'Filters in collapsible sidebar',13,MUTED)
 else:
  rect(p,40,110,240,475,'Filters\nWeather\nRoad type\nDate range\nReset')
  text(p,325,145,'Road Risk Studio',25,INK,True);text(p,325,180,'Overview / Scenario lab / Model & data / Guide',15)
  for i,label in enumerate(['Records','Mean index','High share','Peak share']):rect(p,325+i*205,215,180,65,label)
  rect(p,325,320,380,160,'Weather chart');rect(p,745,320,380,160,'Visibility chart');rect(p,325,515,800,65,'Chart data / matching records / CSV download')
 p.append('</svg>');(OUT/f'{name}.svg').write_text('\n'.join(p),encoding='utf-8')

names=[('architecture','Architecture'),('use_cases','Use cases'),('dfd_context','Context DFD'),('dfd_level1','Level-1 DFD'),('sequence','Scenario sequence'),('activity','Activity'),('state','State'),('class_modules','Logical classes and modules'),('component','Components'),('deployment','Local deployment'),('data_model','Tabular data and artifact model'),('gantt','Planning baseline'),('wireframe_desktop','Desktop wireframe'),('wireframe_mobile','Mobile wireframe')]
md=['# System analysis and design','', 'Owner: Mahdy Diab. Current implementation baseline: app.py and road_risk.py. Mermaid files are editable diagram sources. SVG files are rendered portable views.','', 'There is no relational database or HTTP inference API. The data model represents CSV/artifact/session structures; SQL ERD, keys and normalization are not applicable. Logical dictionaries/modules are not presented as implemented Python classes.','']
for name,title in names:
 md.extend([f'## {title}',f'![{title}](diagrams/{name}.svg)',''])
 if (OUT/f'{name}.mmd').exists():md.extend([f'Editable source: diagrams/{name}.mmd',''])
md.extend(['## Runtime contracts','', 'The model bundle stores model and ordered feature_columns. Dataset categories supply inference options. Outputs use the original index and local display bands. App errors map to actionable recovery guidance. Results live in session memory and exported JSON; the server does not persist user predictions.','', 'The DFD sources describe all output flows. SVGs are summarized views; both levels separate offline preparation from runtime use. Sequence/Activity/State views cover the submitted scenario. Component/Deployment views match a single local Python process and local files.'])
(ROOT/'docs/System_Design.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print('Built',len(names),'SVG views and editable Mermaid sources')
