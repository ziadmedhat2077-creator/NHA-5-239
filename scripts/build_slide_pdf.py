"""Create a static PDF companion from the visually reviewed slide renderings."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
files=sorted((ROOT/'.delivery-build').glob('slide-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
assert len(files)==13, f'Expected 13 reviewed slide renderings, found {len(files)}'
target=ROOT/'presentation/Final_Presentation.pdf'
c=canvas.Canvas(str(target),pagesize=(960,540));c.setTitle('Smart City - Road Risk Studio');c.setAuthor('Smart City project team')
for p in files:
    c.drawImage(ImageReader(p),0,0,width=960,height=540)
    c.showPage()
c.save()
c=canvas.Canvas(str(ROOT/'presentation/Project_Infographic.pdf'),pagesize=(960,540))
c.setTitle('DEPI Road Risk Studio - Executive Infographic')
c.drawImage(ImageReader(ROOT/'presentation/Project_Infographic.png'),0,0,width=960,height=540)
c.showPage();c.save()
print('Built 13-page PDF companion and 16:9 infographic PDF. Text/charts remain editable in PPTX.')
