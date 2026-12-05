// Build editable slides with native text, tables/charts and speaker notes.
// Requires the Codex bundled artifact-tool and presentation skill helper paths.
import fs from 'node:fs/promises';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {pathToFileURL, fileURLToPath} from 'node:url';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const BUILD=path.join(ROOT,'.delivery-build');
const runtime=process.env.STUDIO_RUNTIME_MODULES;
const skill=process.env.STUDIO_PRESENTATION_SKILL;
if(!runtime||!skill) throw new Error('Set STUDIO_RUNTIME_MODULES and STUDIO_PRESENTATION_SKILL to the bundled paths.');
const {Presentation,PresentationFile,registerPdfFontFace}=await import(pathToFileURL(path.join(runtime,'@oai/artifact-tool/dist/artifact_tool.mjs')).href);
for (const [file,weight,style] of [['arial.ttf',400,'normal'],['arialbd.ttf',700,'normal'],['ariali.ttf',400,'italic'],['arialbi.ttf',700,'italic']]) {
 registerPdfFontFace({family:'Arial',weight,style,source:await fs.readFile(path.join(process.env.WINDIR ?? 'C:/Windows','Fonts',file))});
}
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(path.join(skill,'container_tools/native_layout_slots.mjs')).href);
const {makeSpeakerNotesParagraphs,applyPresentationChartFont,finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
await fs.mkdir(BUILD,{recursive:true});
const P=Presentation.create({slideSize:{width:1280,height:720}});
const FONT='Arial',INK='#122640',MUTED='#52647a',BLUE='#1767ae',TEAL='#218275',PURPLE='#7057a3';
const bodyMaster=P.masters.add('Body master');
const layout=P.layouts.add('Project review'); layout.setParentLayoutId(bodyMaster.id);
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:64,top:76,width:1152,height:64},style:{typeface:FONT,fontSize:'32pt',bold:true,color:INK,insets:0}});
const subtitleSlot=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,position:{left:64,top:152,width:1152,height:56},style:{typeface:FONT,fontSize:'17pt',color:MUTED,insets:0}});
addSlideNumber(bodyMaster,{position:{left:1160,top:672,width:55,height:24},style:{typeface:FONT,fontSize:'11pt',color:MUTED,alignment:'right'}});
function box(s,name,x,y,w,h,text,size=17,color=INK,bold=false,fill='none'){
 const b=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}});
 b.text=text;b.text.style={typeface:FONT,fontSize:`${size}pt`,color,bold,verticalAlignment:'top',insets:0,wrap:'square',autoFit:'none'};return b;
}
function rect(s,name,x,y,w,h,fill){return s.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}});}
function body(title,subtitle,source,cues){
 const s=P.slides.add({layoutId:layout.id});s.background.fill='#ffffff';
 fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subtitleSlot,subtitle);
 box(s,'Brand',64,28,700,24,'DEPI / AI & DATA SCIENCE / ROAD RISK STUDIO',11,BLUE,true);
 box(s,'Source note',64,650,1060,36,source,10,MUTED);
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources:[source]});return s;
}
function points(s,items,x=64,y=248,w=1110,step=72,size=19){items.forEach((t,i)=>{box(s,`Point ${i+1}`,x,y+i*step,w,step-10,t,size,INK);});}
async function screenshot(s,file,x,y,w,h,alt){const bytes=await fs.readFile(path.join(ROOT,file));s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/jpeg',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});}
const evidence=JSON.parse(await fs.readFile(path.join(ROOT,'outputs/evaluation_evidence.json'),'utf8'));
const metricsText=await fs.readFile(path.join(ROOT,'outputs/model_comparison.csv'),'utf8');
const metricRows=metricsText.trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
const chartCsv=async name=>(await fs.readFile(path.join(ROOT,`outputs/risk_by_${name}.csv`),'utf8')).trim().split(/\r?\n/).slice(1).map(l=>l.split(','));

let s=P.slides.add();s.background.fill=INK;
box(s,'Brand',64,60,1150,35,'DIGITAL EGYPT PIONEERS INITIATIVE / AI & DATA SCIENCE',13,'#9ecbff',true);
box(s,'Title',64,205,1120,160,'Smart City\nRoad Risk Studio',44,'#ffffff',true);
box(s,'Subtitle',64,390,1110,90,'Historical road-condition analysis and conditional risk-index scenarios',22,'#d7e6f6');
box(s,'Team',64,530,1120,64,'Ahmed Harby / Abdelrahman Emad-Eldien / Sama Ahmed\nBasmala / Ziad Medhat / Mahdy Diab',15,'#d7e6f6');
s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:['Open by distinguishing a research risk index from accident probability. Introduce the six team roles.'],sources:['Project source code, data and verified QA evidence; current scope in docs/Requirements_Specification.md.']});

s=body('What the prototype delivers','A local workflow for exploration, scenario comparison and reproducible review','Source: Requirements specification and implemented Streamlit application',['Explain the two main use cases before opening the app. The score follows the supplied target, whose original definition is not verified.']);
points(s,['Explore 20,000 historical records by weather, road type and date.','Submit a conditional scenario and export its index with the exact inputs.','Inspect measured metrics, feature definitions and prototype limitations.','Target: reproduce the supplied index, not predict a calibrated accident probability.'],64,240,1140,84,20);

s=body('Data preparation and feature contract','The original notebooks remain the authoritative training workflow','Source: clean.ipynb, code.ipynb and isolated reproduction evidence',['Do not claim that removing coordinates proves geographical generalization. Show the dictionary if asked about any field.']);
points(s,['Raw table: 20,000 records and 24 columns. Clean table: 16 columns.','Drop sparse festival, casualties, identifiers, raw time and location columns.','Exclude accident_severity from predictors; derive month and day from date.','Saved model: Ridge plus an ordered schema of 27 encoded features.'],64,240,1140,84,20);

s=body('From source data to a scenario result','Offline preparation and interactive inference share an explicit feature schema','Source: system architecture and app.py / road_risk.py',['Describe the offline and runtime paths separately. The application supports the original model bundle without extra metadata.']);
const nodes=[['Raw CSV',64,245],['Cleaning',460,245],['Training + model',856,245],['Browser / form',64,445],['Validation / encoding',460,445],['Ridge / result / export',856,445]];
for(const [name,x,y] of nodes){rect(s,name+' background',x,y,340,100,'#edf3fa');box(s,name,x+20,y+25,300,65,name,21,INK,true);}
for(const [x,y,t] of [[414,275,'→'],[810,275,'→'],[414,475,'→'],[810,475,'→'],[1000,365,'↓']])box(s,'Flow connector '+x+' '+y,x,y,45,44,t,24,BLUE);

s=body('Recorded risk index varies by conditions','Descriptive means in the supplied dataset; associations are not causal evidence','Source: supplied cleaned dataset; reproduced aggregate CSVs',['Read weather and visibility as recorded associations. Correlated variables are not independent causal effects. Category sample counts are preserved in the source CSV.']);
for(const [column,x,title,color] of [['weather',64,'Weather',BLUE],['visibility',662,'Visibility',PURPLE]]){
 const rows=await chartCsv(column);box(s,title+' heading',x,225,540,40,title,20,INK,true);
 const chart=s.charts.add('bar',{position:{left:x,top:285,width:540,height:300},categories:rows.map(r=>r[0]),series:[{name:'Mean risk index',values:rows.map(r=>Number(r[1])),fill:color}],hasLegend:false,dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.000',textStyle:{fontSize:'17pt'}},xAxis:{textStyle:{fontSize:'17pt'}},yAxis:{min:0,max:1,numberFormatCode:'0.0',textStyle:{fontSize:'17pt'},majorGridlines:{style:'solid',fill:'#dce5ef',width:1}}});
 applyPresentationChartFont(chart,{fontFamily:FONT});
}

s=body('Model comparison on the fixed random split','Ridge provides R2 0.8898 with MAE 0.0514 on these held-out development records','Source: reproduced four-model comparison; 80/20 random split, seed 42',['The same test set was used to compare/select models. It is not an untouched independent final test. R2 is explained variance, not accuracy.']);
const vals=[['Model','Train R2','Test R2','MAE','RMSE'],...metricRows.map(r=>[r[0],...r.slice(1).map(x=>Number(x).toFixed(4))])];
const table=s.tables.add({rows:5,columns:5,left:64,top:250,width:1150,height:290,columnWidths:[390,190,190,190,190],values:vals});
table.borders.assign({style:'solid',fill:'#dce5ef',width:1});
for(let r=0;r<5;r++)for(let c=0;c<5;c++){const cell=table.getCell(r,c);cell.fill=r===0?INK:r===1?'#e4f1ec':r%2?'#f4f7fb':'#ffffff';cell.text.style={typeface:FONT,fontSize:'17pt',color:r===0?'#ffffff':INK,bold:r<=1,alignment:c===0?'left':'right',insets:12,verticalAlignment:'middle'};}
box(s,'Evaluation qualifier',64,570,1140,48,'Future-date performance, probability calibration and new-city generalization are not established.',17,MUTED);

s=body('Complementary air-quality context','A separate 2004 station series supports conditions; it is not fused with the road index','Source: UCI Air Quality series; scripts/train_air_quality.py and exported comparison',['Air quality is supporting context, not a road-risk predictor. The records cover different cities and years, so they are never joined. The Random Forest gap repeats the overfitting lesson from the road model.']);
points(s,['UCI Air Quality station series (Lisbon, 2004); 7,674 cleaned hourly readings.','Supporting environmental context only: the road and air records do not overlap, so nothing is fused.','Random Forest overfits (Train 0.9905 / Test 0.7833); Gradient Boosting is saved for its smaller gap.'],64,205,1150,34,15);
const airVals=[['Model','Train R2','Test R2','MAE','RMSE'],['Gradient Boosting (saved)','0.9317','0.8172','0.3656','0.5748'],['Linear Regression','0.8615','0.7856','0.4441','0.6225'],['Ridge Regression','0.8615','0.7856','0.4443','0.6226'],['Random Forest','0.9905','0.7833','0.4066','0.6259']];
const airTable=s.tables.add({rows:5,columns:5,left:64,top:330,width:1150,height:210,columnWidths:[390,190,190,190,190],values:airVals});
airTable.borders.assign({style:'solid',fill:'#dce5ef',width:1});
for(let r=0;r<5;r++)for(let c=0;c<5;c++){const cell=airTable.getCell(r,c);cell.fill=r===0?INK:r===1?'#e4f1ec':r%2?'#f4f7fb':'#ffffff';cell.text.style={typeface:FONT,fontSize:'16pt',color:r===0?'#ffffff':INK,bold:r<=1,alignment:c===0?'left':'right',insets:10,verticalAlignment:'middle'};}
box(s,'Air qualifier',64,556,1140,44,'Air-quality bands are the observed target terciles (Low <1.3 / Moderate <2.4 / High); station-level context, not a road-risk predictor.',13,MUTED);

s=body('A dashboard that follows the selected records','Weather, road type and date filters drive the displayed aggregates and CSV export','Source: implemented app and browser verification',['Demo fog and one road type. Show the changed count and download the exact matching records.']);
await screenshot(s,'docs/ui/overview_desktop.jpg',64,225,760,380,'Implemented dashboard with filters and recorded risk charts');
points(s,['Filter the historical records','Read means and sample counts','Inspect tables and export CSV'],865,250,345,100,18);

s=body('Scenarios retain their submitted assumptions','A valid date derives consistent calendar flags; the result stays until resubmission','Source: scenario UI, automated journeys and parsed JSON download',['Cause and vehicles involved are conditional inputs. Read the output as an index rather than probability.']);
await screenshot(s,'docs/ui/scenario_desktop.jpg',64,225,760,380,'Implemented scenario input and risk-index result');
points(s,['Choose conditions and assumptions','Submit once to score Ridge','Export date, inputs and index'],865,250,345,100,18);

s=body('Quality checks reproduce the delivered behavior','Automated checks complement notebook reproduction and a real browser review','Source: unittest log, evaluation evidence and browser verification',['Mention human acceptance and screen-reader testing remain separate from automated QA.']);
points(s,[`19 behavioral tests passed: data, encoding, filters, scenarios, air quality and recovery.`,`20 cleaning cells and 26 modeling cells executed successfully in isolation.`,`20,000 inference vectors matched training; saved Ridge predictions reproduced.`,`Warm model-only p95: ${evidence.inference_ms.p95.toFixed(2)} ms over 100 calls.`,`Browser: charts, scenario, CSV/JSON exports and 390-pixel layout checked.`],64,235,1140,72,19);

s=body('What still needs evidence','The local research workflow is verified; prospective deployment needs further work','Source: model/data limitations and release checklist',['These are specific research and acceptance boundaries, not missing invented cloud features.']);
points(s,['Confirm original dataset source, license and risk_score generation rule.','Review whether cause and vehicle count can be known before an accident.','Use independent temporal/geographic evaluation and a separate selection split.','Complete human UAT, lecturer review and official organization-repository upload.'],64,240,1140,84,20);

s=body('Team responsibilities','The agreed six-member allocation is preserved','Source: team proposal and role-deliverable map',['Each owner should review the generated deliverables. Do not infer individual authorship or lecturer approval from this slide.']);
const team=[['Ahmed Harby','Project Team Leader & Data Engineering Lead'],['Abdelrahman Emad-Eldien','Data Preparation & Preprocessing Engineer'],['Sama Ahmed','EDA & Machine Learning Engineer'],['Basmala','ML Evaluation & Modeling Engineer'],['Ziad Medhat','UI/UX, Dashboard & Presentation Lead'],['Mahdy Diab','System Analysis, QA Testing & Documentation Lead']];
team.forEach(([name,role],i)=>{const x=i%2?665:64,y=225+Math.floor(i/2)*126;box(s,name+' heading',x,y,540,38,name,22,INK,true);box(s,name+' role',x,y+45,540,60,role,17,MUTED);});

s=body('Delivery and next steps','A reproducible local package is ready for owner review and demonstration','Source: role deliverables, test evidence and release checklist',['Finish with the live three-minute demo or questions. Ahmed handles final organization upload after team/lecturer review.']);
points(s,['Application, original model/data, pinned dependencies and launch guide','System requirements, design diagrams, data dictionary and UX wireframes','Automated tests, measured QA, user manual and reproducibility scripts','Presentation, infographic, demo script and checksummed delivery package'],64,240,1140,84,20);

// Dedicated 16:9 executive infographic, kept separate from the defense deck.
const infographic=P.slides.add();infographic.background.fill='#f4f7fb';
box(infographic,'Brand',40,24,1200,30,'DEPI / Digital Egypt Pioneers Initiative / Track: AI & Data Science',12,BLUE,true);
box(infographic,'Title',40,78,1200,58,'Smart City / Road Risk Studio',30,INK,true);
box(infographic,'Subtitle',40,144,1200,40,'Historical conditions and conditional risk-index scenarios',17,MUTED);
const cards=[['01 / DATA','20,000 source records','24 raw / 16 clean columns','Validated local CSV'],['02 / MODEL','4 road / 4 air regressors','Ridge 0.8898 / GB 0.8172','27 + 11 encoded features'],['03 / EXPERIENCE','Filtered dashboard','Scenario form / index','Air-quality tab + JSON'],['04 / EVIDENCE','19 behavioral tests','46 notebook code cells','Browser + mobile review']];
cards.forEach(([head,...lines],i)=>{
 const x=40+i*310;
 rect(infographic,'Panel '+i,x,225,290,235,'#ffffff');
 box(infographic,'Panel heading '+i,x+18,245,220,45,head,16,BLUE,true);
 lines.forEach((line,j)=>box(infographic,`Panel ${i} line ${j}`,x+18,310+j*48,254,40,line,15,INK));
 const ix=x+250,iy=246;
 const outline=(name,geometry,left,top,width,height)=>infographic.shapes.add({name,geometry,position:{left,top,width,height},fill:'none',line:{style:'solid',fill:BLUE,width:2}});
 if(i===0){outline('Data store','rect',ix,iy+5,23,23);outline('Data top','ellipse',ix,iy,23,10);outline('Data bottom','ellipse',ix,iy+20,23,10);}
 if(i===1){outline('Model chip','rect',ix,iy,25,28);outline('Model core','rect',ix+7,iy+8,11,12);}
 if(i===2){outline('Dashboard screen','rect',ix-1,iy,28,24);outline('Dashboard stand','rect',ix+9,iy+24,8,5);}
 if(i===3){outline('Evidence circle','ellipse',ix-1,iy-1,29,29);box(infographic,'Evidence check',ix+4,iy+1,23,25,'✓',16,TEAL,true);}
 if(i<3)box(infographic,'Roadmap connector '+i,x+290,345,20,40,'→',16,BLUE);
});
box(infographic,'Architecture',40,500,1200,70,'CSV → Cleaning → Training / saved model → Dashboard / conditional scenarios',20,INK,true);
box(infographic,'Timeline',40,567,1200,32,'Planning → Requirements → Design → Implementation → QA and final delivery',14,PURPLE,true);
box(infographic,'Outcomes',40,600,1200,48,'Source code / UX / design diagrams / QA evidence / manual / presentation',16,BLUE,true);
box(infographic,'Qualifier',40,665,1200,30,'Research index, not accident probability. Provenance and prospective feature validity need confirmation.',11,MUTED);
infographic.speakerNotes.text=makeSpeakerNotesParagraphs({sources:['Verified local implementation, evaluation evidence and role deliverables.']});
const infPng=await P.export({slide:infographic,format:'png',scale:2});
await fs.writeFile(path.join(ROOT,'presentation/Project_Infographic.png'),new Uint8Array(await infPng.arrayBuffer()));
infographic.delete();
const candidate=path.join(BUILD,'candidate.pptx');await(await PresentationFile.exportPptx(P)).save(candidate);
execFileSync(process.env.STUDIO_RUNTIME_PYTHON,[path.join(ROOT,'scripts/style_chart_workbooks.py'),candidate],{stdio:'inherit'});
for(const [i,slide] of P.slides.items.entries()){
 const png=await P.export({slide,format:'png',scale:1});await fs.writeFile(path.join(BUILD,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:process.env.STUDIO_FINAL_PPTX ?? path.join(ROOT,'presentation/Final_Presentation.pptx'),pythonExecutable:process.env.STUDIO_RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','6'],fontPolicy:{basis:'design',families:[FONT]},requiredNativeTableOwnerSlides:[6,7],requiredNativeChartOwnerSlides:[5],nativeChartTargetApplication:'powerpoint',verifyArtifactToolImport:true,receiptPath:path.join(BUILD,`${path.basename(process.env.STUDIO_FINAL_PPTX ?? 'Final_Presentation.pptx')}.validation.json`)});
console.log(JSON.stringify({slides:P.slides.items.length,final:result.finalPath}));

