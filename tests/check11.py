import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
SRC = str(ROOT/"index.html")
os.makedirs("shots", exist_ok=True)
import json
from playwright.sync_api import sync_playwright
url = ""+BOARD+""
out = {}; errs = []; dialogs = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1366,"height":800})
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
    pg.on("dialog", lambda d: (dialogs.append(d.type), d.accept() if d.type=="beforeunload" else d.dismiss()))
    pg.goto(url); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    out["shared"] = pg.evaluate("[SHARED, S.fleet.length, Object.keys(S.drivers).length, S.card.plate]")
    out["bar0"] = pg.inner_text('#shareBar')
    pg.evaluate("setTab('sheet')"); pg.wait_for_timeout(100)
    pg.fill('#i_fieldsSheetCfg_cfg_tol_km', "7"); pg.wait_for_timeout(200)
    out["bar1"] = pg.inner_text('#shareBar')
    pg.reload(); pg.wait_for_timeout(400)
    out["draft_after_reload"] = pg.evaluate("[S.cfg.tol_km, document.getElementById('shareBar').classList.contains('dirty')]")
    pg.click('[data-sh="pub"]'); pg.wait_for_timeout(300)
    out["toast_no_runtime"] = pg.inner_text('#toast')
    pg.click('[data-sh="discard"]'); pg.wait_for_timeout(200)
    out["ask_open"] = pg.evaluate("document.getElementById('askDlg').open")
    pg.click('#askDlg [data-ask="1"]'); pg.wait_for_timeout(300)
    out["after_discard"] = pg.evaluate("[S.cfg.tol_km, document.getElementById('shareBar').classList.contains('dirty')]")
    pg.evaluate("setTab('fleet')"); pg.wait_for_timeout(100)
    pg.click('button[data-act="del"]'); pg.wait_for_timeout(200)
    out["del_dialog"] = pg.evaluate("[document.getElementById('askDlg').open, document.getElementById('askBody').innerText.slice(0,70)]")
    pg.click('#askDlg [data-ask="0"]'); pg.wait_for_timeout(200)
    out["fleet_after_cancel"] = pg.evaluate("S.fleet.length")
    pg.set_input_files('#fImport', str(ROOT/'private'/'board_state.json')); pg.wait_for_timeout(400)
    out["imp_dialog"] = pg.evaluate("document.getElementById('askBody').innerText.slice(0,80)")
    pg.click('#askDlg [data-ask="2"]'); pg.wait_for_timeout(300)
    out["imp_toast"] = pg.inner_text('#toast')
    out["native_dialogs"] = dialogs
    pg.evaluate("setTab('renew')"); pg.wait_for_timeout(100)
    out["renew_rows"] = pg.evaluate("document.querySelectorAll('#tblRenew tr[data-ruid]').length")
    m2 = b.new_page(viewport={"width":390,"height":844}); m2.goto(url); m2.wait_for_timeout(400)
    out["mob_overflow"] = m2.evaluate("document.documentElement.scrollWidth - innerWidth")
    b.close()
print(json.dumps(out, ensure_ascii=False, indent=1)); print("ERRS", errs)
