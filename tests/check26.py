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
    print(pg.evaluate("S.fleet.map(e=>{const c=(e.uid===S.active?S:e.data).card;return c.model+':'+c.oil_visc+'/'+c.oil_vol}).slice(0,8).join(' | ')"))
    pg.evaluate("setTab('card'); S.card.cur_km=50000; S.card.oil_last_km=26000; S.card.oil_last_date='2026-01-10'; save(); renderFields(); render(); document.querySelector('#cardWrap details[data-open-id=\"cOil\"]').open=true")
    print(pg.inner_text('[data-out="oil"]')[:500]); print(pg.evaluate("alertsFor(S,S.active).map(a=>a.txt)"))
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+""); m.wait_for_timeout(300); m.evaluate("setTab('card')"); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
