"""Render presentation/Defense_Script_AR.md to the RTL HTML companion."""

from pathlib import Path
import mistune

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "presentation" / "Defense_Script_AR.md"
TARGET = ROOT / "presentation" / "Defense_Script_AR.html"
TEMPLATE = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>سكربت المناقشة — Road Risk Studio</title>
<style>
  :root {{ --ink:#122640; --muted:#52647a; --blue:#1767ae; --line:#dce5ef; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:"Segoe UI", Tahoma, Arial, sans-serif; color:var(--ink);
         max-width:960px; margin:0 auto; padding:32px 28px; line-height:1.85; background:#fff; }}
  h1 {{ font-size:26px; border-bottom:3px solid var(--blue); padding-bottom:8px; }}
  h2 {{ font-size:21px; color:var(--blue); margin-top:28px; }}
  h3 {{ font-size:17px; margin-top:20px; }}
  h4 {{ font-size:15px; color:var(--muted); }}
  table {{ border-collapse:collapse; width:100%; margin:12px 0; font-size:14px; }}
  th,td {{ border:1px solid var(--line); padding:7px 10px; text-align:right; vertical-align:top; }}
  th {{ background:#eef3fa; }}
  blockquote {{ background:#f4f7fb; border-right:4px solid var(--blue); margin:14px 0; padding:12px 16px; color:var(--ink); }}
  code {{ background:#eef3fa; padding:1px 5px; border-radius:4px; font-family:Consolas, monospace; direction:ltr; display:inline-block; }}
  hr {{ border:0; border-top:1px solid var(--line); margin:22px 0; }}
  ul {{ padding-right:22px; }}
  strong {{ color:#0f1e33; }}
  @media print {{ body {{ padding:0; }} h2 {{ break-after:avoid; }} }}
</style>
</head>
<body>
{body}
</body>
</html>
"""


def main():
    renderer = mistune.create_markdown(plugins=["table", "strikethrough"])
    body = renderer(SOURCE.read_text(encoding="utf-8"))
    TARGET.write_text(TEMPLATE.format(body=body), encoding="utf-8")
    print(f"Wrote {TARGET.name}")


if __name__ == "__main__":
    main()
