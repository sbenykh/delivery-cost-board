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
    print("plan svc", pg.evaluate("calc(S).sub.tireSvc.m"))
    pg.evaluate("setTab('tires')"); pg.wait_for_timeout(200)
    pg.click('button[data-act="tbuy"]'); pg.wait_for_timeout(200)
    pg.evaluate("Object.assign(S.tyres.items[0],{qty:8,price:4000,date:'2026-11-01'}); save(); renderFields(); render();")
    print(pg.inner_text('#tireBluf'))
    # bulk swap to winter for 3 cars with 600 грн
    cbs=pg.query_selector_all('#tblTyreCars input[data-tsel]'); [c.check() for c in cbs[:3]]
    pg.fill('#tsCost','600'); pg.click('button[data-act="tsbulk"][data-type="swap_w"]'); pg.wait_for_timeout(300)
    print(pg.inner_text('#toast'))
    print(pg.evaluate("S.fleet.slice(0,4).map(e=>{const d=e.uid===S.active?S:e.data; const t=tsvcInfo(d); return [d.card.plate,t.on,t.sum12,calc(Object.assign(clone(S),clone(d))).sub.tireSvc.m]})"))
    # summer swap on car 1 in December -> alert
    pg.evaluate("S.card.tsvc.push({d:'2026-12-05',type:'swap_s',cost:500}); save(); render();")
    print(pg.evaluate("alertsFor(S,S.active).map(a=>a.txt)"))
    pg.evaluate("setTab('card')"); pg.evaluate("document.querySelector('#cardWrap details[data-open-id=\"cTires\"]').open=true")
    print(pg.inner_text('[data-out="tires"]')[:400])
    pg.click('button[data-act="tsadd"][data-type="repair"]'); pg.wait_for_timeout(200); print(pg.evaluate("S.card.tsvc.length"))
    pg.screenshot(path="shots/x_tsvc.png", full_page=False)
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+"#tires"); m.wait_for_timeout(400); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
