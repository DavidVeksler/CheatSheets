#!/usr/bin/env python3
"""Render images/building-browser-worlds.png (1200x630) from the sheet's two city stills and a title."""
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "building-browser-worlds.png"
HTML = """<!doctype html><style>*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#1c1d1e;color:#f2f3f3;
font-family:Bahnschrift,"DIN Alternate","Arial Narrow",sans-serif;overflow:hidden}.p{display:grid;grid-template-columns:1fr 1fr;gap:6px}img{display:block;width:100%;height:430px;object-fit:cover}
.t{padding:26px 48px}h1{font-size:62px;line-height:1.05;font-weight:600}p{font-size:28px;margin-top:10px;color:#c9cdd0}</style>
<div class="p"><img src="building-browser-worlds/manhattan-park.webp"><img src="building-browser-worlds/concordia-rooftops.webp"></div>
<div class="t"><h1>Building Open Worlds in the Browser</h1><p>One city from survey data, one from a seed. Which methods to copy.</p></div>"""

page_file = ROOT / "images" / "_og.html"
page_file.write_text(HTML, encoding="utf-8")
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        page.goto(page_file.as_uri(), wait_until="networkidle")
        page.screenshot(path=str(OUT))
        browser.close()
finally:
    page_file.unlink()
Image.open(OUT).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(OUT, optimize=True)
print(OUT.name, OUT.stat().st_size // 1024, "KB")
