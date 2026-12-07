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
    pg.evaluate("setTab('tires')"); pg.wait_for_timeout(200)
    print(pg.inner_text('#tireBluf'))
    pg.click('button[data-act="tbuy"]'); pg.click('button[data-act="tbuy"]'); pg.wait_for_timeout(200)
    pg.evaluate("Object.assign(S.tyres.items[0],{size:'215/65 R16C',season:'winter',qty:8,price:4000,date:'2026-11-01'}); Object.assign(S.tyres.items[1],{size:'215/65 R16C',season:'summer',qty:4,price:3500,date:'2026-04-01'}); save(); renderFields(); render();")
    print(pg.inner_text('#tireBluf'))
    print(pg.evaluate("[tyrePool(S).annual, tyrePool(S).perCar, calc(S).tirePoolM, calc(S).comps.find(c=>c[0].startsWith('Шини'))]"))
    # install 4 summer on car 1 via select (wrong season in Dec) 
    uid=pg.evaluate("S.fleet[0].uid")
    sel=pg.query_selector_all('#tyreStock select[data-tloc]')
    # find row with summer
    i=pg.evaluate("S.tyres.items.findIndex(x=>x.season==='summer')")
    pg.select_option(f'#tyreStock select[data-tloc="{i}"]', uid); pg.wait_for_timeout(300)
    print(pg.inner_text('#tireBluf')); print(pg.evaluate("alertsFor(S,S.active).map(a=>a.txt)"))
    # split winter 8 -> 4
    j=pg.evaluate("S.tyres.items.findIndex(x=>x.season==='winter')")
    pg.click(f'button[data-act="tsplit"][data-i="{j}"]'); pg.wait_for_timeout(200); pg.click('#askDlg [data-ask="4"]'); pg.wait_for_timeout(300)
    print(pg.evaluate("S.tyres.items.map(x=>x.season+':'+x.qty+':'+(x.loc||''))"))
    # scrap
    k=pg.evaluate("S.tyres.items.findIndex(x=>x.season==='summer')")
    pg.select_option(f'#tyreStock select[data-tloc="{k}"]', 'scrap'); pg.wait_for_timeout(300)
    print(pg.evaluate("[S.tyres.items.map(x=>x.status), tyrePool(S).annual]"))
    pg.screenshot(path="shots/x_tyres_pool.png", full_page=True)
    pg.evaluate("setTab('card')"); pg.evaluate("document.querySelector('#cardWrap details[data-open-id=\"cTires\"]').open=true")
    print(pg.inner_text('[data-out="tires"]')[:250])
    # switch to car mode
    pg.evaluate("setTab('tires')"); pg.select_option('#i_fieldsTyres_tyres_alloc','car'); pg.wait_for_timeout(300)
    print(pg.evaluate("[calc(S).poolMode, document.getElementById('tyreStockWrap').style.display, document.getElementById('tyreCarModeWrap').style.display]"))
    pg.select_option('#i_fieldsTyres_tyres_alloc','pool'); pg.wait_for_timeout(200)
    m=b.new_page(viewport={"width":390,"height":844}); m.goto(""+BOARD+"#tires"); m.wait_for_timeout(400); print("mob", m.evaluate("document.documentElement.scrollWidth-innerWidth"))
    print(errs); b.close()
