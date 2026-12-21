#!/usr/bin/env python3
"""Render images/photorealism-blender-threejs.png (1200x630) from the street still and a title."""
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "photorealism-blender-threejs.png"
HTML = """<!doctype html><style>*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#1c1d1e;color:#f2f3f3;
font-family:Bahnschrift,"DIN Alternate","Arial Narrow",sans-serif;overflow:hidden}img{display:block;width:1200px;height:440px;object-fit:cover;object-position:50% 62%}
div{padding:24px 48px}h1{font-size:58px;line-height:1.05;font-weight:600}p{font-size:27px;margin-top:10px;color:#c9cdd0}</style>
<img src="photorealism/street.avif"><div><h1>Photorealism in Blender and Three.js</h1><p>Symptoms, tested fixes and a brief for coding agents</p></div>"""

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
