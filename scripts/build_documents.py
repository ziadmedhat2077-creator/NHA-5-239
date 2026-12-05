"""Build PDF documentation and diagram previews using ReportLab and Poppler."""
from pathlib import Path
from html import escape
import re,subprocess,shutil,xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,Preformatted,KeepTogether

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'.delivery-build';BUILD.mkdir(exist_ok=True)
POPPLER=shutil.which('pdftoppm')
if not POPPLER:raise RuntimeError('pdftoppm is required for PDF previews')
fonts=Path('C:/Windows/Fonts')
for name,file in [('Studio','segoeui.ttf'),('StudioBold','segoeuib.ttf'),('StudioItalic','segoeuii.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
pdfmetrics.registerFontFamily('Studio',normal='Studio',bold='StudioBold',italic='StudioItalic',boldItalic='StudioBold')
INK=colors.HexColor('#122640');MUTED=colors.HexColor('#52647a');BLUE=colors.HexColor('#1767ae')


def color(value):
 if value in (None,'none'):return None
 if value.startswith('#') and len(value)==4:value='#'+''.join(ch*2 for ch in value[1:])
 return colors.HexColor(value)


def render_svg(source):
 root=ET.parse(source).getroot();width=float(root.attrib['width']);height=float(root.attrib['height'])
 target=source.with_suffix('.pdf');c=canvas.Canvas(str(target),pagesize=(width,height));c.setTitle(source.stem.replace('_',' ').title())
 for el in root:
  tag=el.tag.split('}')[-1];a=el.attrib
  if tag in ('defs','title','desc'):continue
  fill=color(a.get('fill'));stroke=color(a.get('stroke'))
  if fill:c.setFillColor(fill)
  if stroke:c.setStrokeColor(stroke)
  c.setLineWidth(float(a.get('stroke-width',1)))
  c.setDash([5,5] if a.get('stroke-dasharray') else [])
  if tag=='rect':
   x,y,w,h=map(float,[a.get('x',0),a.get('y',0),a['width'],a['height']]);c.roundRect(x,height-y-h,w,h,min(float(a.get('rx',0)),h/2),fill=int(fill is not None),stroke=int(stroke is not None))
  elif tag=='text':
   c.setFont('StudioBold' if a.get('font-weight')=='bold' else 'Studio',float(a.get('font-size',16)))
   draw=c.drawCentredString if a.get('text-anchor')=='middle' else c.drawString
   draw(float(a['x']),height-float(a['y']),''.join(el.itertext()))
  elif tag=='line':
   x1,y1,x2,y2=map(float,[a['x1'],a['y1'],a['x2'],a['y2']]);c.line(x1,height-y1,x2,height-y2)
   if 'marker-end' in a:arrow(c,x1,height-y1,x2,height-y2)
  elif tag=='path':
   tokens=re.findall(r'[MLHVZmlhvz]|-?\d+(?:\.\d+)?',a['d']);i=0;cmd=None;x=y=0;last=(0,0);p=c.beginPath()
   while i<len(tokens):
    if tokens[i].isalpha():cmd=tokens[i].upper();i+=1
    if cmd in ('M','L'):
     nx=float(tokens[i]);ny=float(tokens[i+1]);i+=2
     if cmd=='M':p.moveTo(nx,height-ny)
     else:p.lineTo(nx,height-ny)
     last=(x,y);x,y=nx,ny
    elif cmd=='H':last=(x,y);x=float(tokens[i]);i+=1;p.lineTo(x,height-y)
    elif cmd=='V':last=(x,y);y=float(tokens[i]);i+=1;p.lineTo(x,height-y)
    elif cmd=='Z':p.close();cmd=None
    else:break
   c.drawPath(p,fill=int(fill is not None),stroke=int(stroke is not None))
   if 'marker-end' in a:arrow(c,last[0],height-last[1],x,height-y)
 c.save()
 subprocess.run([POPPLER,'-scale-to','1500','-singlefile','-png',str(target),str(source.with_suffix(''))],check=True,capture_output=True)
 return target


def arrow(c,x1,y1,x2,y2):
 import math
 angle=math.atan2(y2-y1,x2-x1);size=8
 c.setFillColor(MUTED);p=c.beginPath();p.moveTo(x2,y2)
 p.lineTo(x2-size*math.cos(angle-.45),y2-size*math.sin(angle-.45));p.lineTo(x2-size*math.cos(angle+.45),y2-size*math.sin(angle+.45));p.close();c.drawPath(p,fill=1,stroke=0)

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='StudioBody',fontName='Studio',fontSize=10,leading=15,textColor=INK,spaceAfter=8))
styles.add(ParagraphStyle(name='StudioTitle',fontName='StudioBold',fontSize=23,leading=29,textColor=INK,spaceAfter=18))
styles.add(ParagraphStyle(name='StudioHeading',fontName='StudioBold',fontSize=14,leading=20,textColor=BLUE,spaceBefore=16,spaceAfter=8,keepWithNext=True))
styles.add(ParagraphStyle(name='StudioCell',fontName='Studio',fontSize=8,leading=12,textColor=INK,splitLongWords=True))
styles.add(ParagraphStyle(name='StudioCode',fontName='Courier',fontSize=8,leading=12,textColor=INK,spaceAfter=10))


def markup(text):
 text=escape(text)
 text=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',text)
 text=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',text)
 text=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1',text)
 return text


def footer(c,doc):
 c.saveState();w,h=A4;c.setStrokeColor(colors.HexColor('#dce5ef'));c.line(44,39,w-44,39)
 c.setFont('Studio',8);c.setFillColor(MUTED);c.drawString(44,26,'DEPI / Road Risk Studio');c.drawRightString(w-44,26,str(doc.page));c.restoreState()


def render_markdown(source):
 lines=source.read_text('utf-8-sig').splitlines();story=[];i=0
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line.startswith('```'):
   code=[];i+=1
   while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
   story.append(Preformatted('\n'.join(code),styles['StudioCode'],maxLineLength=90));i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch('[: -]+',x) for x in cells):rows.append(cells)
    i+=1
   if rows:
    n=len(rows[0]);width=507
    widths=[width/n]*n
    if n==2:widths=[width*.32,width*.68]
    elif n==3:widths=[width*.2,width*.5,width*.3]
    elif n==4:widths=[width*.13,width*.26,width*.44,width*.17]
    elif n==5:widths=[width*.2,width*.16,width*.16,width*.22,width*.26]
    table=Table([[Paragraph(markup(x),styles['StudioCell']) for x in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8f0f8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fb')]),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d5dfeb')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));story.extend([table,Spacer(1,10)])
   continue
  match=re.match(r'!\[([^]]*)\]\(([^)]+)\)',line)
  if match:
   img=source.parent/match.group(2)
   if img.suffix=='.svg':img=img.with_suffix('.png')
   if img.is_file():
    from PIL import Image as PILImage
    with PILImage.open(img) as im:w,h=im.size
    scale=min(507/w,440/h);story.append(Image(str(img),width=w*scale,height=h*scale));story.append(Spacer(1,10))
   i+=1;continue
  if line.startswith('# '):story.append(Paragraph(markup(line[2:]),styles['StudioTitle']))
  elif line.startswith('## '):
   heading=Paragraph(markup(line[3:]),styles['StudioHeading'])
   j=i+1
   while j<len(lines) and not lines[j].strip():j+=1
   if j<len(lines) and not lines[j].strip().startswith(('#','|','![','```','- ')):
    story.append(KeepTogether([heading,Paragraph(markup(lines[j].strip()),styles['StudioBody'])]));i=j+1;continue
   story.append(heading)
  elif line.startswith('- '):story.append(Paragraph('• '+markup(line[2:]),styles['StudioBody']))
  elif line=='---':story.append(Spacer(1,10))
  else:story.append(KeepTogether([Paragraph(markup(line),styles['StudioBody'])]))
  i+=1
 target=source.with_suffix('.pdf')
 SimpleDocTemplate(str(target),pagesize=A4,rightMargin=44,leftMargin=44,topMargin=42,bottomMargin=52,title=source.stem.replace('_',' '),author='Smart City project team').build(story,onFirstPage=footer,onLaterPages=footer)
 return target


if __name__=='__main__':
 for source in sorted((ROOT/'docs/diagrams').glob('*.svg')):render_svg(source)
 for source in sorted((ROOT/'docs').glob('*.md')):
  if source.name=='Project_Proposal.md':continue
  target=render_markdown(source);print(target.name)
