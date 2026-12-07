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
    pg.evaluate("setTab('tires')"); pg.click('button[data-act="tbuy"]'); pg.wait_for_timeout(200)
    pg.fill('[data-k="tyres.items.0.brand"]','Michelin'); pg.press('[data-k="tyres.items.0.brand"]','Tab'); pg.wait_for_timeout(300)
    print(pg.evaluate("document.querySelectorAll('#dlTyM0 option').length"))
    pg.fill('[data-tmodel="0"]','Agilis Alpin'); pg.press('[data-tmodel="0"]','Tab'); pg.wait_for_timeout(300)
    print(pg.evaluate("[S.tyres.items[0].model,S.tyres.items[0].season]"))
    print(pg.evaluate("document.querySelectorAll('#dlTyBrand option[label]').length"))
    print(errs); b.close()
