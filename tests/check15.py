import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
SRC = str(ROOT/"index.html")
os.makedirs("shots", exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for vw in [(1280,800),(390,844)]:
        pg=b.new_page(viewport={"width":vw[0],"height":vw[1]}); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(""+BOARD+""); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
        r=[]
        r.append(pg.evaluate("[location.hash, document.querySelector('#tabs').innerText.replace(/\\n/g,' | '), document.querySelector('#subtabs').innerText.replace(/\\n/g,' | ')]"))
        pg.query_selector_all('#tblFleet tbody tr')[2].click(); pg.wait_for_timeout(300)
        r.append(pg.evaluate("[location.hash, !document.getElementById('cardBar').hidden, S.card.plate, [...document.querySelectorAll('#cardFields details.grp.lvl1')].filter(d=>d.offsetParent).length]"))
        pg.click('#cardBar [data-cstep="1"]'); pg.wait_for_timeout(300); r.append(pg.evaluate("S.card.plate"))
        for v in ["inputs","cardfact","cardval"]:
            pg.click(f'#cardSub [data-t="{v}"]'); pg.wait_for_timeout(200)
            r.append(pg.evaluate("[location.hash, document.querySelector('section.tab.on').id, [...document.querySelectorAll('#cardFields details.grp.lvl1')].filter(d=>d.offsetParent).map(d=>d.dataset.openId).join(','), document.documentElement.scrollWidth-innerWidth]"))
        if vw[0]>1000: pg.screenshot(path="shots/x_nav_card.png")
        pg.click('#tabs [data-sec="acct"]'); pg.wait_for_timeout(200); r.append(pg.evaluate("[location.hash, document.getElementById('cardBar').hidden]"))
        pg.click('#tabs [data-sec="price"]'); pg.wait_for_timeout(200); r.append(pg.evaluate("location.hash"))
        pg.click('#tabs [data-sec="park"]'); pg.click('#subtabs [data-t="drivers"]'); pg.wait_for_timeout(200)
        r.append(pg.evaluate("[location.hash, document.querySelectorAll('#driversFields tbody tr').length, document.documentElement.scrollWidth-innerWidth]"))
        pg.click('#subtabs [data-t="renew"]'); pg.wait_for_timeout(200); r.append(pg.evaluate("[!!document.querySelector('#t-renew #tblVal tr'), document.documentElement.scrollWidth-innerWidth]"))
        pg.goto(""+BOARD+"#inputs"); pg.wait_for_timeout(300); r.append(pg.evaluate("[location.hash, !document.getElementById('cardBar').hidden]"))
        print(vw, r)
    print(errs); b.close()
