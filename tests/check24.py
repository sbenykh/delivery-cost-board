import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
SRC = str(ROOT/"index.html")
os.makedirs("shots", exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(""+BOARD+""); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    print(pg.evaluate("S.fleet.map(e=>{const c=(e.uid===S.active?S:e.data).card;return c.plate+' '+c.model+' '+c.tires_size}).join(' | ')"))
    pg.evaluate("setTab('card'); document.querySelector('#cardWrap details[data-open-id=\"cTires\"]').open=true")
    print(pg.inner_text('[data-out="tires"]')[:400])
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+""); m.wait_for_timeout(300); m.evaluate("setTab('card')"); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
