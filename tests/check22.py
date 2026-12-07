import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
SRC = str(ROOT/"index.html")
os.makedirs("shots", exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    pg.goto(""+BOARD+""); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("setTab('tires')"); pg.click('button[data-act="tbuy"]'); pg.click('button[data-act="tbuy"]'); pg.wait_for_timeout(200)
    pg.evaluate("Object.assign(S.tyres.items[0],{brand:'Michelin',model:'Agilis 3',size:'215/65 R16C',season:'winter',qty:8,price:4200,date:'2026-11-01'}); Object.assign(S.tyres.items[1],{brand:'Michelin',model:'Agilis 3',size:'215/65 R16C',season:'winter',qty:4,price:4300,date:'2026-11-20'}); save(); renderFields(); render();")
    pg.fill('[data-toffn="0"]','3'); pg.click('button[data-act="toff"][data-i="0"]'); pg.wait_for_timeout(200); print(pg.inner_text('#toast'))
    pg.fill('[data-toffn="0"]','9'); pg.click('button[data-act="toff"][data-i="0"]'); pg.wait_for_timeout(200); print(pg.inner_text('#toast'))
    print(pg.inner_text('#tyreStock')[:700]); print(pg.inner_text('#tireBluf'))
    pg.screenshot(path="x_tyre.png", full_page=True)
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+""); m.wait_for_timeout(300); m.evaluate("setTab('tires')"); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
