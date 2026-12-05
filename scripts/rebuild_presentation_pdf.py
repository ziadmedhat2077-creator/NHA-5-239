"""Insert a rendered air-quality page into the deck's static PDF companion.

The editable PowerPoint is built by scripts/add_air_quality_slide.py. PowerPoint
COM/LibreOffice are unavailable in this environment, so this script renders the
new slide with Pillow and splices it after page 6 of the existing 12-page PDF.
Running it twice is a no-op.
"""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "presentation" / "Final_Presentation.pdf"
FONTS = Path("C:/Windows/Fonts")
SCALE = 2
INK = (18, 38, 64)
MUTED = (82, 100, 122)
BLUE = (23, 103, 174)
SURFACE = (228, 241, 236)
STRIPE = (244, 247, 251)
WHITE = (255, 255, 255)
TABLE = [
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


def load_font(size, bold=False):
    return ImageFont.truetype(str(FONTS / ("arialbd.ttf" if bold else "arial.ttf")), int(round(size)))


def px(value):
    return int(round(value * SCALE))


def render_image():
    image = Image.new("RGB", (px(1280), px(720)), WHITE)
    draw = ImageDraw.Draw(image)
    draw.text((px(64), px(34)), "DEPI / AI & DATA SCIENCE / ROAD RISK STUDIO", font=load_font(11 * 4 / 3 * SCALE, True), fill=BLUE)
    draw.text((px(64), px(78)), "Complementary air-quality context", font=load_font(32 * 4 / 3 * SCALE, True), fill=INK)
    draw.text((px(64), px(154)), "A separate 2004 station series supports conditions; it is not fused with the road index",
              font=load_font(17 * 4 / 3 * SCALE), fill=MUTED)
    for index, line in enumerate(POINTS):
        draw.text((px(64), px(210 + index * 34)), line, font=load_font(15 * 4 / 3 * SCALE), fill=INK)

    left, top = 64, 330
    column_widths = [390, 190, 190, 190, 190]
    row_height = 42
    columns = [left]
    for width in column_widths:
        columns.append(columns[-1] + width)
    for r, row in enumerate(TABLE):
        row_top = top + r * row_height
        fill = INK if r == 0 else SURFACE if r == 1 else STRIPE if r % 2 else WHITE
        draw.rectangle([px(left), px(row_top), px(columns[-1]), px(row_top + row_height)], fill=fill, outline=(220, 229, 239))
        for c, value in enumerate(row):
            color = WHITE if r == 0 else INK
            font = load_font(16 * 4 / 3 * SCALE, r <= 1)
            center = px(row_top + row_height / 2)
            if c == 0:
                draw.text((px(columns[c] + 12), center), value, font=font, fill=color, anchor="lm")
            else:
                draw.text((px(columns[c + 1] - 12), center), value, font=font, fill=color, anchor="rm")

    draw.text((px(64), px(556)), "Air-quality bands are the observed target terciles (Low <1.3 / Moderate <2.4 / High).",
              font=load_font(13 * 4 / 3 * SCALE), fill=MUTED)
    draw.text((px(64), px(578)), "This is station-level context, not a regulatory index or a road-risk predictor.",
              font=load_font(13 * 4 / 3 * SCALE), fill=MUTED)
    draw.text((px(64), px(652)), "Source: UCI Air Quality series; scripts/train_air_quality.py and exported comparison",
              font=load_font(10 * 4 / 3 * SCALE), fill=MUTED)
    return image


def render_page():
    buffer = BytesIO()
    render_image().save(buffer, "PDF", resolution=192)
    buffer.seek(0)
    return PdfReader(buffer).pages[0]


def main():
    reader = PdfReader(str(PDF))
    if len(reader.pages) >= 13:
        print(f"{PDF.name} already has {len(reader.pages)} pages; nothing to do.")
        return
    writer = PdfWriter()
    for page in reader.pages[:6]:
        writer.add_page(page)
    writer.add_page(render_page())
    for page in reader.pages[6:]:
        writer.add_page(page)
    with PDF.open("wb") as handle:
        writer.write(handle)
    print(f"Spliced the air-quality page after page 6; {PDF.name} now has {len(writer.pages)} pages.")


if __name__ == "__main__":
    main()
