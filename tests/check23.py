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
    pg.select_option('select[data-tsz="0"][data-part="w"]','215'); pg.wait_for_timeout(150)
    pg.select_option('select[data-tsz="0"][data-part="p"]','65'); pg.wait_for_timeout(150)
    pg.select_option('select[data-tsz="0"][data-part="r"]','R16C'); pg.wait_for_timeout(150)
    print(pg.evaluate("S.tyres.items[0].size"), pg.evaluate("document.querySelectorAll('#dlTyBrand option').length"))
    pg.evaluate("S.tyres.items[1]={size:'225/70R15C',brand:'X',qty:1,price:1}; S.tyres.items.length; save(); renderFields(); render();")
    print(pg.evaluate("[...document.querySelectorAll('select[data-tsz=\"1\"]')].map(s=>s.value)"))
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+""); m.wait_for_timeout(300); m.evaluate("setTab('tires')"); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
