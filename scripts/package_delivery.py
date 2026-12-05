"""Create an allowlisted delivery ZIP and verify each member against a manifest."""
from pathlib import Path
import hashlib,json,zipfile

ROOT=Path(__file__).resolve().parents[1]
roots=['docs','presentation','models','outputs','scripts','tests','.streamlit','Air-quality']
files=[ROOT/n for n in ['app.py','road_risk.py','air_quality.py','README.md','requirements.txt','.gitignore','clean.ipynb','code.ipynb','roads_dataset.csv','roads_dataset_cleaned.csv']]
for folder in roots:
 for p in (ROOT/folder).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.pyo') and p.name!='Delivery_Manifest.json':files.append(p)
files=sorted(set(files))
manifest={'scope':'Local verified research application and Ziad/Mahdy deliverables','excluded':['.venv','.delivery-build','Final_Project.rar','Road_Safety_Intelligence_System.ipynb','Grad-tutriol reference templates'],'files':[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
manifest_path=ROOT/'docs/Delivery_Manifest.json';manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
archive=ROOT/'Final_Project_Delivery.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in [*files,manifest_path]:z.write(p,Path('Final_Project')/p.relative_to(ROOT))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for entry in manifest['files']:
  raw=z.read('Final_Project/'+entry['path']);assert len(raw)==entry['bytes'];assert hashlib.sha256(raw).hexdigest()==entry['sha256']
required=['app.py','road_risk.py','air_quality.py','models/risk_model.joblib','models/air_quality_model.joblib','docs/Project_Documentation.pdf','presentation/Final_Presentation.pdf','presentation/Final_Presentation.pptx','presentation/Project_Infographic.png','tests/test_project.py']
assert all((ROOT/p).is_file() for p in required)
print(json.dumps({'archive':str(archive),'files':len(files)+1,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'checks':'ZIP integrity and all manifest hashes verified'},indent=2))
