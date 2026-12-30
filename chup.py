"""python3 chup.py trang.html anh.jpg"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--no-sandbox"])
    t = b.new_page(viewport={"width": 1080, "height": 800}, device_scale_factor=2)
    t.goto(Path(sys.argv[1]).resolve().as_uri())
    t.evaluate("document.fonts.ready")
    t.screenshot(path=sys.argv[2], full_page=True, type="jpeg", quality=90)
    b.close()
