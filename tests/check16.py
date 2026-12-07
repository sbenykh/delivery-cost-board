import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
SRC = str(ROOT/"index.html")
os.makedirs("shots", exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: d.accept())
    pg.goto(""+BOARD+""); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    print("dirty at load", pg.evaluate("document.getElementById('shareBar').classList.contains('dirty')"))
    pg.evaluate("setTab('norms')"); pg.wait_for_timeout(200)
    print(pg.inner_text('#normBluf'))
    pg.fill('tr[data-nk="fuel"] [data-nf="v"]','90,5'); pg.keyboard.press("Tab"); pg.wait_for_timeout(300)
    print(pg.evaluate("[S.veh.fuel_price, S.fleet.filter(e=>(e.uid===S.active?S:e.data).veh.fuel_price===90.5).length, S.norms.log.length, document.getElementById('shareBar').classList.contains('dirty')]"))
    # manual override of one vehicle
    pg.evaluate("setTab('inputs')"); pg.wait_for_timeout(200)
    pg.fill('#i_fieldsL_veh_fuel_price','99'); pg.wait_for_timeout(200)
    print(pg.evaluate("[S.veh.fuel_price, S.veh.fuel_follow]"))
    pg.evaluate("setTab('norms')"); pg.fill('tr[data-nk="fuel"] [data-nf="v"]','91'); pg.keyboard.press("Tab"); pg.wait_for_timeout(300)
    print(pg.evaluate("[S.veh.fuel_price, S.fleet.filter(e=>(e.uid===S.active?S:e.data).veh.fuel_price===91).length]"))
    pg.fill('tr[data-nk="mzp"] [data-nf="v"]','9000'); pg.keyboard.press("Tab"); pg.wait_for_timeout(300)
    print(pg.evaluate("[MZP, ESV_MIN, S.renew.growth_pct]"), pg.inner_text('#tblNormLog')[:200])
    pg.screenshot(path="shots/x_norms.png")
    # norms seed precedence
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+"#norms"); m.wait_for_timeout(400)
    print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
