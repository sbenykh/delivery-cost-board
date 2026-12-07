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
    pg.evaluate("setTab('branches')"); pg.wait_for_timeout(300)
    print(pg.inner_text('#brBluf'))
    cbs=pg.query_selector_all('#tblBrCars input[data-bsel]'); [c.check() for c in cbs[:4]]
    pg.fill('#brDate','2026-11-01'); pg.select_option('#brTo','UJ4'); pg.click('button[data-act="brmove"]'); pg.wait_for_timeout(300)
    cbs=pg.query_selector_all('#tblBrCars input[data-bsel]'); cbs[1].check()
    pg.fill('#brDate','2026-11-21'); pg.select_option('#brTo','UJ6'); pg.click('button[data-act="brmove"]'); pg.wait_for_timeout(300)
    pg.fill('#brMonth','2026-11'); pg.dispatch_event('#brMonth','change'); pg.wait_for_timeout(300)
    print(pg.inner_text('#tblBr')); print(pg.inner_text('#brBluf'))
    print(pg.evaluate("branchReport('2026-11').cars.slice(0,3).map(x=>[x.st.card.plate,JSON.stringify(x.L.days),Math.round(x.cc.total)])"))
    pg.screenshot(path="shots/x_br.png")
    pg.click('#tblBrCars [data-bopen]'); pg.wait_for_timeout(300); print(pg.inner_text('[data-out="loc"]')[:300])
    print(pg.inner_text('#tblFleet')[:200] if False else pg.evaluate("document.querySelector('#tblFleet thead').innerText"))
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+"#branches"); m.wait_for_timeout(400); m.evaluate("setTab('branches')"); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
