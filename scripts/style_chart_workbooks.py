"""Normalize embedded chart workbook fonts and retain a readable source note."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZIP_DEFLATED
import sys,xml.etree.ElementTree as ET

S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
ET.register_namespace('',S)
path=Path(sys.argv[1])
with ZipFile(path) as package:
    entries={name:package.read(name) for name in package.namelist()}
for name,raw in list(entries.items()):
    if '/embeddings/' not in name or not name.endswith('.xlsx'):continue
    with ZipFile(BytesIO(raw)) as workbook:
        members={n:workbook.read(n) for n in workbook.namelist()}
    styles=ET.fromstring(members['xl/styles.xml'])
    fonts=styles.find(f'{{{S}}}fonts')
    for font in fonts:
        element=font.find(f'{{{S}}}name')
        if element is None:element=ET.SubElement(font,f'{{{S}}}name')
        element.set('val','Arial')
    members['xl/styles.xml']=ET.tostring(styles,encoding='utf-8',xml_declaration=True)
    for sheet_name in list(members):
        if not sheet_name.startswith('xl/worksheets/sheet') or not sheet_name.endswith('.xml'):continue
        sheet=ET.fromstring(members[sheet_name]);data=sheet.find(f'{{{S}}}sheetData')
        if data is not None:
            last=max([int(r.get('r','0')) for r in data] or [0]);row=ET.SubElement(data,f'{{{S}}}row',{'r':str(last+3)})
            cell=ET.SubElement(row,f'{{{S}}}c',{'r':f'A{last+3}','t':'inlineStr'})
            inline=ET.SubElement(cell,f'{{{S}}}is');ET.SubElement(inline,f'{{{S}}}t').text='Source: supplied cleaned road dataset; reproduced group means in outputs/risk_by_weather.csv and risk_by_visibility.csv. Risk index is not accident probability.'
        members[sheet_name]=ET.tostring(sheet,encoding='utf-8',xml_declaration=True)
    buf=BytesIO()
    with ZipFile(buf,'w',ZIP_DEFLATED) as workbook:
        for n,content in members.items():workbook.writestr(n,content)
    entries[name]=buf.getvalue()
with ZipFile(path,'w',ZIP_DEFLATED) as package:
    for name,raw in entries.items():package.writestr(name,raw)
print('Embedded chart workbook fonts and source notes set')
