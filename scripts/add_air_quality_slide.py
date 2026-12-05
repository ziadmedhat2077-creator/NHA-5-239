"""Insert the complementary air-quality slide into the defense deck (now 13 slides).

python-pptx mirrors slide 6 (the model comparison) so the new slide reuses the
same layout, brand strip and source note, then swaps in the air-quality table,
bullets and speaker notes. Running it twice is a no-op.
"""

from pathlib import Path
import copy

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "presentation" / "Final_Presentation.pptx"
PX = 9525  # EMU per source pixel at 1280 x 720
INK = RGBColor(0x12, 0x26, 0x40)
MUTED = RGBColor(0x52, 0x64, 0x7A)
SURFACE = RGBColor(0xE4, 0xF1, 0xEC)
FONT = "Arial"
TITLE = "Complementary air-quality context"
TABLE_ROWS = [
    ["Model", "Train R2", "Test R2", "MAE", "RMSE"],
    ["Gradient Boosting (saved)", "0.9317", "0.8172", "0.3656", "0.5748"],
    ["Linear Regression", "0.8615", "0.7856", "0.4441", "0.6225"],
    ["Ridge Regression", "0.8615", "0.7856", "0.4443", "0.6226"],
    ["Random Forest", "0.9905", "0.7833", "0.4066", "0.6259"],
]
POINTS = [
    "UCI Air Quality station series (Lisbon, 2004); 7,674 cleaned hourly readings.",
    "Supporting environmental context only: the road and air records do not overlap, so nothing is fused.",
    "Random Forest overfits (Train 0.9905 / Test 0.7833); Gradient Boosting is saved for its smaller gap.",
]
SOURCE = "Source: UCI Air Quality series; scripts/train_air_quality.py and exported comparison"


def textbox(slide, name, x, y, w, h, lines, size, color, bold=False, spacing=None):
    box = slide.shapes.add_textbox(x * PX, y * PX, w * PX, h * PX)
    box.name = name
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.font.name = FONT
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = color
        paragraph.font.bold = bold
        if spacing is not None:
            paragraph.space_after = Pt(spacing)
    return box


def main():
    presentation = Presentation(DECK)
    if any(s.shapes.title and s.shapes.title.text.strip() == TITLE for s in presentation.slides):
        print("Air-quality slide already present; nothing to do.")
        return

    source = presentation.slides[5]
    slide = presentation.slides.add_slide(source.slide_layout)
    for shape in list(slide.shapes):
        shape._element.getparent().remove(shape._element)
    for shape in source.shapes:
        slide.shapes._spTree.append(copy.deepcopy(shape._element))
    for shape in list(slide.shapes):
        if getattr(shape, "has_table", False) or shape.name in ("Evaluation qualifier", ""):
            shape._element.getparent().remove(shape._element)

    for shape in slide.shapes:
        if shape.is_placeholder and shape.placeholder_format.idx == 0:
            shape.text_frame.text = TITLE
        elif shape.is_placeholder and shape.placeholder_format.idx == 1:
            shape.text_frame.text = "A separate 2004 station series supports conditions; it is not fused with the road index"
        elif shape.name == "Source note":
            shape.text_frame.text = SOURCE

    textbox(slide, "Air points", 64, 205, 1150, 110, POINTS, 15, INK, spacing=6)

    table_shape = slide.shapes.add_table(len(TABLE_ROWS), 5, 64 * PX, 330 * PX, 1150 * PX, 210 * PX)
    table = table_shape.table
    table.columns[0].width = 390 * PX
    for column in range(1, 5):
        table.columns[column].width = 190 * PX
    for r, row in enumerate(TABLE_ROWS):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = INK
            elif r == 1:
                cell.fill.fore_color.rgb = SURFACE
            else:
                cell.fill.fore_color.rgb = RGBColor(0xF4, 0xF7, 0xFB) if r % 2 else RGBColor(0xFF, 0xFF, 0xFF)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            frame = cell.text_frame
            frame.text = value
            paragraph = frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            run = paragraph.runs[0]
            run.font.name = FONT
            run.font.size = Pt(16)
            run.font.bold = r <= 1
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if r == 0 else INK

    textbox(slide, "Air qualifier", 64, 556, 1150, 40,
            ["Air-quality bands are the observed target terciles (Low <1.3 / Moderate <2.4 / High).",
             "This is station-level context, not a regulatory index or a road-risk predictor."], 13, MUTED, spacing=2)

    slide.notes_slide.notes_text_frame.text = (
        "Notes\n"
        "Introduce this as supporting environmental context, not a fused road-risk predictor. "
        "The road and air records cover different cities and years, so they are never joined. "
        "Point out that Random Forest overfits here too, which is why the smaller-gap Gradient Boosting is saved.\n\n"
        f"Sources\n{SOURCE}"
    )

    slide_id_list = presentation.slides._sldIdLst
    new_id = list(slide_id_list)[-1]
    slide_id_list.remove(new_id)
    slide_id_list.insert(6, new_id)
    presentation.save(DECK)
    print(f"Inserted '{TITLE}' as slide 7; deck now has {len(presentation.slides)} slides.")


if __name__ == "__main__":
    main()
