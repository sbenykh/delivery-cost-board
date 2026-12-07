"""check27 — журнал «Ремонти і ТО» в картці авто.
Рішення власника (07.12.2026): журнал не змінює планову собівартість (лише підказка);
факт місяця береться з журналів, якщо ручне поле порожнє; записи «ТО» і «Заміна оливи» зсувають нагадування.
Усі дані в тесті вигадані. Код виходу 1 — є FAIL."""
import pathlib, sys, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD = "file://" + str(ROOT/"dist"/"index.html")
from playwright.sync_api import sync_playwright

fails = []
def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  -> " + str(detail)))
    if not ok: fails.append(name)

today = datetime.date.today()
ym = today.strftime("%Y-%m")
d_now = today.strftime("%Y-%m-") + "01"              # цей місяць
old = (today.replace(day=1) - datetime.timedelta(days=400)).strftime("%Y-%m-%d")   # старше 12 міс.
prev = (today.replace(day=1) - datetime.timedelta(days=40)).strftime("%Y-%m-%d")   # у межах 12 міс., не цей місяць

# очікування — окремим обчисленням
E_SUM12 = 2500 + 6000 + 1200 + 800 + 3000      # to + repair + parts + oil + repair(prev); без запису, старшого за рік
E_CUR12 = 6000 + 1200 + 3000                   # «поточний ремонт» = ремонт + запчастини + інше за 12 міс.
KM_MONTH = 2000
E_CUR_KM = round(E_CUR12 / (KM_MONTH * 12), 2)  # 10200 / 24000 = 0.425 -> 0.43 (JS) / 0.42 (банківське) — порівнюємо з допуском
E_MONTH_SVC = 2500 + 6000 + 1200 + 800         # записи цього місяця
E_MONTH_TS = 700                               # шиномонтаж цього місяця

SETUP = """(a)=>{
  S.card.svc = [
    {d:a.now, km:48000, type:'to',     cost:2500, shop:'СТО-тест', note:''},
    {d:a.now, km:48100, type:'repair', cost:6000, shop:'', note:''},
    {d:a.now, km:0,     type:'parts',  cost:1200, shop:'', note:''},
    {d:a.now, km:45000, type:'oil',    cost:800,  shop:'', note:''},
    {d:a.prev,km:44000, type:'repair', cost:3000, shop:'', note:''},
    {d:a.old, km:30000, type:'repair', cost:99999,shop:'', note:''}
  ];
  S.card.tsvc = [{d:a.now, type:'repair', cost:700, note:''}];
  S.card.cur_km = 50000; S.card.next_service_km = 0;
  S.card.start_date = ''; S.card.cur_date = '';
  S.rep.to_interval = 10000; S.rep.current_km = 0;
  S.card.oil_km = 15000; S.card.oil_m = 0; S.card.oil_last_km = 20000; S.card.oil_last_date = '';
  S.ops.km_month = a.kmm;
  save(); renderFields(); render();
}"""

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    pg = b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BOARD); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("setTab('card')"); pg.wait_for_timeout(200)

    # 1. секція є
    has = pg.evaluate("!!document.querySelector('#cardWrap details[data-open-id=\"cSvc\"] [data-out=\"svc\"]')")
    ck("1 секція журналу в картці", has, has)
    if not has:
        print("ERRS", errs); b.close(); print("ПІДСУМОК: FAIL", len(fails)); sys.exit(1)
    pg.evaluate("S.card.svc = []; S.card.tsvc = []; save(); renderFields(); render(); document.querySelector('#cardWrap details[data-open-id=\"cSvc\"]').open = true")

    # 2. додати запис кнопкою, сума з комою, фокус не губиться під час набору
    total0 = pg.evaluate("calc(S).total")
    btn = pg.query_selector('button[data-act="svadd"][data-type="to"]')
    ck("2a кнопка «ТО»", bool(btn))
    if btn:
        btn.click(); pg.wait_for_timeout(200)
        ck("2b запис додано", pg.evaluate("(S.card.svc||[]).length") == 1, pg.evaluate("JSON.stringify(S.card.svc)"))
        inp = pg.query_selector('[data-k="card.svc.0.cost"]')
        ck("2c поле суми", bool(inp))
        if inp:
            inp.click(); pg.keyboard.type("2500,5", delay=30); pg.wait_for_timeout(150)
            v = pg.evaluate("[(S.card.svc[0]||{}).cost, (document.activeElement.dataset||{}).k||'', document.activeElement.value||'']")
            ck("2d сума 2500,5 і фокус на місці", v[0] == 2500.5 and v[1] == "card.svc.0.cost" and v[2] == "2500,5", v)
            t = pg.evaluate("(S.card.svc[0]||{}).type")
            ck("2e вид роботи = ТО", t == "to", t)

    # 3. підсумки журналу
    pg.evaluate(SETUP, {"now": d_now, "prev": prev, "old": old, "kmm": KM_MONTH}); pg.wait_for_timeout(200)
    si = pg.evaluate("(()=>{ const i = svcInfo(S); return {sum12:i.sum12, n12:i.n12, cur12:i.cur12, curKm:i.curKm}; })()")
    ck("3a сума за 12 міс. без старих записів", si["sum12"] == E_SUM12, si)
    ck("3b записів за 12 міс.", si["n12"] == 5, si)
    ck("3c поточний ремонт за 12 міс.", si["cur12"] == E_CUR12, si)
    ck("3d поточний ремонт грн/км", si["curKm"] is not None and abs(si["curKm"] - E_CUR12/(KM_MONTH*12)) < 1e-9, si)

    # 4. планова собівартість не залежить від журналу
    t_with = pg.evaluate("calc(S).total")
    t_without = pg.evaluate("(()=>{ const s = clone(S); s.card.svc = []; return calc(s).total; })()")
    ck("4 журнал не змінює планову собівартість", abs(t_with - t_without) < 1e-9, [t_with, t_without])

    # 5. текст підказки і кнопка «у норматив»
    txt = pg.inner_text('[data-out="svc"]')
    ck("5a у підказці є сума за 12 міс.", "13 500" in txt.replace("\u00a0", " ").replace("\u202f", " "), txt[:300])
    nb = pg.query_selector('button[data-act="svnorm"]')
    ck("5b кнопка «у норматив»", bool(nb))
    if nb:
        nb.click(); pg.wait_for_timeout(200)
        cur = pg.evaluate("S.rep.current_km")
        ck("5c норматив поточного ремонту оновлено", abs(cur - E_CUR12/(KM_MONTH*12)) <= 0.005 + 1e-9 and cur > 0, cur)
        t_after = pg.evaluate("calc(S).total")
        ck("5d після кнопки собівартість змінилась", abs(t_after - t_with) > 1, [t_after, t_with])

    # 14. молодий журнал: менше 3 міс. — замало даних; 3–12 міс. — середнє за період ведення
    r = pg.evaluate("""(a)=>{ const s = clone(S); s.card.svc = [{d:a.now, km:0, type:'repair', cost:6000}]; const i = svcInfo(s), h = svcSumHTML(s, calc(s));
        return {enough:i.enough, curKm:i.curKm, perMonth:i.perMonth, btn:h.includes('data-act="svnorm"'), few:h.includes('замало даних'), sum:i.sum12}; }""", {"now": d_now})
    ck("14a журнал < 3 міс.: без середнього й без кнопки «у норматив»", r == {"enough": False, "curKm": None, "perMonth": None, "btn": False, "few": True, "sum": 6000}, r)
    d181 = (today - datetime.timedelta(days=181)).strftime("%Y-%m-%d"); mcov = 181/30.4375
    r = pg.evaluate("""(a)=>{ const s = clone(S); s.card.svc = [{d:a.first, km:0, type:'repair', cost:6000},{d:a.now, km:0, type:'parts', cost:1200}]; s.ops.km_month = a.kmm; const i = svcInfo(s), h = svcSumHTML(s, calc(s));
        return {enough:i.enough, short:i.short, curKm:i.curKm, perMonth:i.perMonth, btn:h.includes('data-act="svnorm"'), few:h.includes('замало даних')}; }""", {"now": d_now, "first": d181, "kmm": KM_MONTH})
    ck("14b журнал 181 день: середнє за період, а не за 12 міс.", r["enough"] is True and r["short"] is True and r["btn"] is True and r["few"] is False
       and r["perMonth"] is not None and abs(r["perMonth"] - 7200/mcov) < 1e-6 and abs(r["curKm"] - 7200/(KM_MONTH*mcov)) < 1e-9, [r, 7200/mcov, 7200/(KM_MONTH*mcov)])

    # 6. факт місяця
    pg.evaluate("(k)=>{ S.log.months[k] = Object.assign(clone(MONTH0), {odo_start:48000, odo_end:50000}); S.log.sel = k; save(); renderFields(); render(); }", ym)
    row = pg.evaluate("(k)=>{ const f = calcFact(S,k); const r = ((f||{}).rows||[]).find(r=>r.name==='Ремонт і ТО'); return r ? [r.fact, r.src, r.plan] : null; }", ym)
    ck("6a факт із журналів (ремонти + шиномонтаж)", bool(row) and row[0] == E_MONTH_SVC + E_MONTH_TS and row[1] == "факт", row)
    row = pg.evaluate("(k)=>{ S.log.months[k].rep_uah = 1000; const f = calcFact(S,k); const r = f.rows.find(r=>r.name==='Ремонт і ТО'); S.log.months[k].rep_uah = ''; return [r.fact, r.src]; }", ym)
    ck("6b ручне число має пріоритет", row == [1000, "факт"], row)
    row = pg.evaluate("(k)=>{ const s = clone(S); s.card.svc = []; s.card.tsvc = []; const f = calcFact(s,k); const r = f.rows.find(r=>r.name==='Ремонт і ТО'); return [r.fact, r.src, r.plan]; }", ym)
    ck("6c без записів і без ручного — план", bool(row) and row[1] == "план" and abs(row[0] - row[2]) < 1e-9, row)
    pg.evaluate("setTab('fact')"); pg.wait_for_timeout(200)
    fph = pg.evaluate("(k)=>{ const e = document.querySelector('#factForm [data-k=\"log.months.'+k+'.rep_uah\"]'); return e ? e.getAttribute('placeholder')||'' : null; }", ym)
    ck("6d у полі факту — підказка із сумою журналів", fph is not None and "11 200" in fph.replace("\u00a0", " ").replace("\u202f", " "), fph)
    ftxt = pg.inner_text('#factForm').replace("\u00a0", " ").replace("\u202f", " ")
    ck("6e пояснення: ремонти 10 500 + шиномонтаж 700", "10 500" in ftxt and "шиномонтаж 700" in ftxt, ftxt[:400])
    wtxt = pg.evaluate("(k)=>{ S.log.months[k].rep_uah = 1000; render(); const t = document.getElementById('tblFact').innerText; S.log.months[k].rep_uah = ''; render(); return t; }", ym)
    ck("6f розбіжність ручного числа з журналами показано", "у журналах картки" in wtxt, wtxt[:300])
    pg.evaluate("setTab('card')"); pg.wait_for_timeout(150)

    # 7. нагадування
    ts = pg.evaluate("kmInfo(S).toService")
    ck("7a ТО: 48000 + 10000 − 50000 = 8000", ts == 8000, ts)
    ts = pg.evaluate("(()=>{ const s = clone(S); s.card.next_service_km = 60000; return kmInfo(s).toService; })()")
    ck("7b пізніше ручне значення ТО лишається", ts == 10000, ts)
    ts = pg.evaluate("(()=>{ const s = clone(S); s.card.svc = []; return kmInfo(s).toService; })()")
    ck("7c без журналу й ручного — немає даних", ts is None or ts != ts, ts)
    on = pg.evaluate("oilNext(S.card).km")
    ck("7d олива: 45000 + 15000 = 60000", on == 60000, on)
    on = pg.evaluate("(()=>{ const c = clone(S.card); c.svc = []; return oilNext(c).km; })()")
    ck("7e олива без журналу: 20000 + 15000 = 35000", on == 35000, on)

    # 8. видалення запису з підтвердженням
    n0 = pg.evaluate("S.card.svc.length")
    db = pg.query_selector('button[data-act="svdel"][data-i="0"]')
    ck("8a кнопка видалення", bool(db))
    if db:
        db.click(); pg.wait_for_timeout(200)
        yes = pg.query_selector('#askDlg [data-ask="1"]')
        ck("8b діалог підтвердження", bool(yes))
        if yes:
            yes.click(); pg.wait_for_timeout(250)
            n1 = pg.evaluate("S.card.svc.length")
            ck("8c запис видалено", n1 == n0 - 1, [n0, n1])

    # 9. текст із розміткою не виконується
    pg.evaluate("""()=>{ S.card.svc[0].note = '"><img src=x onerror="window.__x=1">'; S.card.svc[0].shop = '"><img src=x onerror="window.__y=1">'; save(); renderFields(); render(); }""")
    pg.wait_for_timeout(300)
    x = pg.evaluate("[window.__x||0, window.__y||0, document.querySelectorAll('[data-out=\"svc\"] img').length]")
    ck("9 розмітка в примітці не виконується", x == [0, 0, 0], x)
    pg.evaluate("S.card.svc[0].note = ''; S.card.svc[0].shop = ''; save(); renderFields(); render();")

    # 10. дані переживають перезавантаження (чернетка)
    n_before = pg.evaluate("S.card.svc.length")
    pg.reload(); pg.wait_for_timeout(500)
    n_after = pg.evaluate("(S.card.svc||[]).length")
    ck("10 журнал зберігається після перезавантаження", n_after == n_before and n_after > 0, [n_before, n_after])

    # 13. таблиця шиномонтажу: фокус не губиться під час набору суми (вада до 07.12.2026: «1500» записувалось як 1)
    pg.evaluate("S.card.tsvc = [{d:'%s', type:'repair', cost:0, note:''}]; S.open.cTires = true; save(); renderFields(); render();" % d_now); pg.wait_for_timeout(250)
    ti = pg.query_selector('[data-k="card.tsvc.0.cost"]')
    ck("13a поле суми шиномонтажу", bool(ti))
    if ti:
        ti.scroll_into_view_if_needed(); ti.click(); pg.keyboard.type("1500,5", delay=30); pg.wait_for_timeout(150)
        v = pg.evaluate("[S.card.tsvc[0].cost, (document.activeElement.dataset||{}).k||'', tsvcInfo(S).sum12]")
        ck("13b шиномонтаж: сума 1500,5, фокус на місці", v[0] == 1500.5 and v[1] == "card.tsvc.0.cost", v)
        stxt = pg.inner_text('[data-out="tires"]').replace("\u00a0", " ").replace("\u202f", " ")
        ck("13c підсумок шиномонтажу оновився під час набору", "1 501" in stxt or "1 500" in stxt, stxt[:260])

    # 16. олива: точка відліку — одна подія (пізніша з картки й журналу), а не окремі максимуми
    r = pg.evaluate("""(a)=>{ const c = clone(S.card); c.svc = [{d:a.now, km:0, type:'oil', cost:1}]; c.oil_last_km = 100000; c.oil_last_date = ''; c.oil_km = 10000; c.oil_m = 0; c.cur_km = 112000;
        const n = oilNext(c); return [n.fromJ, n.km===undefined ? null : n.km, !!n.needKm]; }""", {"now": d_now})
    ck("16a запис оливи без пробігу: км-нагадування не від старого пробігу", r == [True, None, True], r)
    r = pg.evaluate("""()=>{ const c = clone(S.card); c.svc = [{d:'2025-01-01', km:90000, type:'oil', cost:1}]; c.oil_last_km = 0; c.oil_last_date = '2026-05-01'; c.oil_km = 10000; c.oil_m = 0; c.cur_km = 112000;
        const n = oilNext(c); return [n.fromJ, n.km===undefined ? null : n.km]; }""")
    ck("16b старий запис журналу не перебиває пізнішу дату з картки", r == [False, None], r)
    r = pg.evaluate("""(a)=>{ const c = clone(S.card); c.svc = [{d:a.now, km:40000, type:'oil', cost:1}]; c.oil_last_km = 50000; c.oil_last_date = a.prev; c.oil_km = 10000; c.oil_m = 0; c.cur_km = 41000;
        const n = oilNext(c); return [n.fromJ, n.km]; }""", {"now": d_now, "prev": prev})
    ck("16c пізніша дата в журналі: і пробіг береться з того самого запису", r == [True, 50000], r)

    # 17. плановий пробіг 0 км/міс: норматив «на км» у місяць не перерахувати — порівняння не показуємо
    r = pg.evaluate("""(a)=>{ const s = clone(S); s.ops.km_month = 0; s.rep.current_km = 1.5; s.card.start_date = ''; s.card.cur_date = '';
        s.card.svc = [{d:a.old, km:0, type:'repair', cost:30000},{d:a.now, km:0, type:'repair', cost:30000}];
        const h = svcSumHTML(s, calc(s)); return [h.includes('порахувати не можна'), h.includes('факт вищий'), h.includes('факт нижчий')]; }""", {"now": d_now, "old": prev})
    ck("17 пробіг 0: без хибного «факт вищий за норматив»", r == [True, False, False], r)

    # 18. підказка в полі факту оновлюється одразу після правки журналу (без перебудови форми)
    ji = pg.query_selector('[data-k="card.svc.0.cost"]')
    ck("18a поле суми першого запису", bool(ji))
    if ji:
        before = pg.evaluate("(k)=>svcMonth(S,k).sum", ym)
        ji.scroll_into_view_if_needed(); ji.fill("7777"); pg.wait_for_timeout(200)
        r = pg.evaluate("""(k)=>{ const e = document.querySelector('#factForm [data-k="log.months.'+k+'.rep_uah"]'), sum = svcMonth(S,k).sum, want = fmt(sum,0);
            let p = e ? e.parentElement : null, hh = null; for(let i=0; i<3 && p && !hh; i++){ hh = p.querySelector('.h'); p = p.parentElement; }
            return {sum, ph: e ? e.getAttribute('placeholder') : null, want, hint: hh ? hh.textContent : null}; }""", ym)
        ck("18b сума місяця змінилась", r["sum"] != before and r["sum"] > 0, [before, r])
        ck("18c підказка поля факту — нова сума", r["ph"] is not None and r["want"] in r["ph"] and r["hint"] is not None and r["want"] in r["hint"], r)
        pg.evaluate("document.activeElement && document.activeElement.blur()")

    # 19. некоректні записи (з імпорту): розмітка в даті не потрапляє в HTML, порожній елемент і числова дата не валять розрахунок
    r = pg.evaluate("""(k)=>{ const s = clone(S); s.card.svc = [{d:'<img src=x onerror=1>', km:0, type:'repair', cost:5}];
        const h = svcSumHTML(s, calc(s)); let ok = true, err = '';
        try { const s2 = clone(S); s2.card.svc = [null, {d:20261201, km:0, type:'repair', cost:5}]; svcInfo(s2); svcMonth(s2,k); svcTableHTML(s2); svcSumHTML(s2, calc(s2)); calcFact(s2,k); } catch(e){ ok = false; err = String(e); }
        return [h.includes('<img'), ok, err, svcInfo(s).noDate, svcInfo(s).first]; }""", ym)
    ck("19a дата не у форматі РРРР-ММ-ДД = запис без дати, розмітка не потрапляє в HTML", r[0] is False and r[3] == 1 and r[4] == "", r)
    ck("19b порожній елемент і числова дата не валять розрахунок", r[1] is True, r)

    # 20. таблиця закріплень за філіями: фокус не губиться під час набору примітки
    pg.evaluate("S.card.loc_hist = [{d:'%s', br:'UJ4', note:''}]; S.open.cAssign = true; save(); renderFields(); render();" % d_now); pg.wait_for_timeout(250)
    li = pg.query_selector('[data-k="card.loc_hist.0.note"]')
    ck("20a поле примітки закріплення", bool(li))
    if li:
        li.scroll_into_view_if_needed(); li.click(); pg.keyboard.type("test-note", delay=30); pg.wait_for_timeout(150)
        v = pg.evaluate("[S.card.loc_hist[0].note, (document.activeElement.dataset||{}).k||'']")
        ck("20b примітка набрана повністю, фокус на місці", v == ["test-note", "card.loc_hist.0.note"], v)
        pg.evaluate("document.activeElement && document.activeElement.blur()")

    # 20c. таблиця закріплень: поле дати не губить фокус під час набору з клавіатури
    pg.evaluate("S.card.loc_hist = [{d:'%s', br:'UJ4', note:''}]; S.open.cAssign = true; save(); renderFields(); render();" % d_now); pg.wait_for_timeout(250)
    ld = pg.query_selector('[data-k="card.loc_hist.0.d"]')
    ck("20c поле дати закріплення", bool(ld))
    if ld:
        ld.scroll_into_view_if_needed(); ld.click(); pg.keyboard.type("11052026", delay=60); pg.wait_for_timeout(200)
        v = pg.evaluate("[(document.activeElement.dataset||{}).k||'', document.activeElement.type||'']")
        ck("20d фокус лишився в полі дати після набору", v == ["card.loc_hist.0.d", "date"], v)
        pg.evaluate("document.activeElement && document.activeElement.blur()")

    # 11. телефон: без горизонтального переповнення з відкритими журналом, пробігом, оливою, шинами
    pg.set_viewport_size({"width":375,"height":812})
    # стан на цей крок: запис «ТО» видалено на кроці 8 — створюємо його знову
    pg.evaluate("setTab('card'); S.card.svc.push({d:'%s', km:48000, type:'to', cost:2500, shop:'СТО-тест', note:'планове ТО'}); S.card.cur_km = 50000; S.card.next_service_km = 0; S.rep.to_interval = 10000; ['cSvc','cKm','cOil','cTires'].forEach(k=>{ S.open[k] = true; }); save(); renderFields(); render();" % d_now); pg.wait_for_timeout(400)
    opened = pg.evaluate("['cSvc','cKm','cOil','cTires'].map(k=>document.querySelector('#cardWrap details[data-open-id=\"'+k+'\"]').open)")
    ck("110 секції відкриті", opened == [True, True, True, True], opened)
    kmtxt = pg.inner_text('[data-out="km"]')
    ck("11c у блоці пробігу є позначка «за журналом»", "за журналом" in kmtxt, kmtxt[-200:])
    ov = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
    vis = pg.evaluate("(()=>{ const e = document.querySelector('[data-out=\"svc\"]'); const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })()")
    ck("11a телефон 375: немає переповнення", ov <= 0, ov)
    ck("11b журнал видимий на телефоні", vis[0] > 200 and vis[1] > 50, vis)

    # 21. копія авто не успадковує журнали й точку відліку оливи
    pg.set_viewport_size({"width":1280,"height":800})
    r = pg.evaluate("""(a)=>{ S.card.svc = [{d:a.now, km:150000, type:'to', cost:2500}]; S.card.tsvc = [{d:a.now, type:'repair', cost:700}]; S.card.oil_last_km = 140000; S.card.oil_last_date = a.now; S.rep.to_interval = 10000; save();
        const src = S.active, n0 = S.fleet.length; dupVehicle();
        return {isNew: S.active !== src, grew: S.fleet.length === n0 + 1, svc: (S.card.svc||[]).length, tsvc: (S.card.tsvc||[]).length, oilKm: S.card.oil_last_km, oilD: S.card.oil_last_date, toService: isFinite(kmInfo(S).toService)}; }""", {"now": d_now})
    ck("21 копія авто без чужих журналів", r == {"isNew": True, "grew": True, "svc": 0, "tsvc": 0, "oilKm": 0, "oilD": "", "toService": False}, r)

    ck("12 JS-помилок немає", errs == [], errs)
    print("ERRS", errs); b.close()

print("ПІДСУМОК:", "OK" if not fails else "FAIL %d: %s" % (len(fails), "; ".join(fails)))
sys.exit(1 if fails else 0)
