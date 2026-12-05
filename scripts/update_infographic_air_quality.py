"""Fold the air-quality module into the executive infographic.

Updates the editable one-slide PPTX text and re-renders the delivered PNG/PDF by
overlaying the affected regions (PowerPoint COM is unavailable here). The card
regions sit on flat fills, so the overlay matches the original design.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "presentation" / "Project_Infographic.pptx"
PNG = ROOT / "presentation" / "Project_Infographic.png"
PDF = ROOT / "presentation" / "Project_Infographic.pdf"
FONTS = Path("C:/Windows/Fonts")
INK = (18, 38, 64)
WHITE = (255, 255, 255)
PAGE = (244, 247, 251)

TEXT_EDITS = {
    "TextBox 26": "4 road / 4 air regressors",
    "TextBox 27": "Ridge 0.8898 / GB 0.8172",
    "TextBox 28": "27 + 11 encoded features",
    "TextBox 42": "19 behavioral tests",
    "TextBox 79": "CSV  \u2192  Cleaning  \u2192  Training / saved models (road + air)  \u2192  Dashboard + air-quality tab",
}


def font(size, bold=False):
    return ImageFont.truetype(str(FONTS / ("arialbd.ttf" if bold else "arial.ttf")), int(round(size)))


def edit_pptx():
    presentation = Presentation(PPTX)
    slide = presentation.slides[0]
    changed = False
    for shape in slide.shapes:
        if shape.name in TEXT_EDITS and shape.has_text_frame:
            new_text = TEXT_EDITS[shape.name]
            if shape.text_frame.text.strip() != new_text:
                shape.text_frame.paragraphs[0].runs[0].text = new_text
                changed = True
    if changed:
        presentation.save(PPTX)
    return changed


def overlay_png():
    image = Image.open(PNG).convert("RGB")
    draw = ImageDraw.Draw(image)
    # Card 02 model lines.
    draw.rectangle([732, 558, 1248, 776], fill=WHITE)
    for index, line in enumerate(["4 road / 4 air regressors", "Ridge 0.8898 / GB 0.8172", "27 + 11 encoded features"]):
        draw.text((736, 570 + index * 68), line, font=font(13 * 4 / 3 * 2), fill=INK)
    # Card 04 evidence count.
    draw.rectangle([1972, 558, 2488, 636], fill=WHITE)
    draw.text((1976, 570), "19 behavioral tests", font=font(13 * 4 / 3 * 2), fill=INK)
    # Architecture band.
    draw.rectangle([80, 1146, 2496, 1212], fill=PAGE)
    draw.text((80, 1152), TEXT_EDITS["TextBox 79"], font=font(16 * 4 / 3 * 2, True), fill=INK)
    image.save(PNG)
    image.save(PDF, "PDF", resolution=192)


def main():
    changed = edit_pptx()
    overlay_png()
    print(f"Infographic PPTX {'updated' if changed else 'already current'}; PNG and PDF re-rendered.")


if __name__ == "__main__":
    main()
