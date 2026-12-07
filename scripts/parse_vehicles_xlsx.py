import openpyxl, re, json, sys
path = sys.argv[1]
wb = openpyxl.load_workbook(path, data_only=True); ws = wb.worksheets[0]
rows = [list(r) for r in ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True)]
# column blocks: left (A/B desc, C,D,E nums) and right (J desc, L,M,N nums)
blocks = [dict(desc_cols=[0,1], nums=(2,3,4)), dict(desc_cols=[9,10], nums=(11,12,13))]
groups = {0:None, 1:None}
stop_left = False
veh = []
PLATE = re.compile(r'\b([A-ZА-ЯІЇЄ]{2})\s?(\d{4})\s?([A-ZА-ЯІЇЄ]{2})\b')
INV = re.compile(r'\b(\d{2}-\d{6}|\d{5})\b')
VIN = re.compile(r'\b([A-HJ-NPR-Z0-9]{17})\b')
for i,r in enumerate(rows, start=1):
    for bi,b in enumerate(blocks):
        cells = [r[c] for c in b['desc_cols']]
        desc = next((c for c in cells if isinstance(c,str) and c.strip()), None)
        c,d,e = (r[b['nums'][0]], r[b['nums'][1]], r[b['nums'][2]])
        if desc and c is None and d is None and e is None:
            if desc.strip() in ("Логістика та сервіс","ЛІБЕРТІ СТАР","Бровари стар"): groups[bi]=desc.strip()
            continue
        if desc and isinstance(c,(int,float)):
            if 'приклад' in desc or 'метод' in desc.lower() or 'вартість що' in desc: continue
            veh.append(dict(row=i, block=bi, group=groups[bi], desc=desc.strip(), cost=float(c), dep=float(d) if d is not None else None, resid=float(e) if e is not None else None))
# left block 'Бровари стар' header at row with group in col A
print(len(veh), "vehicles")
for v in veh:
    s = v['desc']
    m = PLATE.search(s.replace('  ',' '))
    v['plate'] = (m.group(1)+m.group(2)+m.group(3)) if m else None
    inv = [x for x in INV.findall(s) if not (m and x in (m.group(2),))]
    v['inv'] = inv[0] if inv else None
    vm = VIN.search(s.replace('-','')) 
    vin_raw = re.search(r'VIN\s+([A-Z0-9]{17})', s)
    v['vin'] = vin_raw.group(1) if vin_raw else None
    calc_res = v['cost'] - (v['dep'] or 0)
    v['resid_calc'] = round(calc_res,2)
    v['check'] = 'ok' if v['resid'] is None and abs(calc_res)<0.005 else ('ok' if v['resid'] is not None and abs(calc_res - v['resid'])<0.02 else f'MISMATCH resid file {v["resid"]} vs calc {calc_res:.2f}')
    print(f"r{v['row']:>2} b{v['block']} [{v['group']}] inv={v['inv']} plate={v['plate']} vin={v['vin']} cost={v['cost']:.2f} dep={v['dep']} resid={v['resid']} calc={v['resid_calc']} {v['check']} | {s}")
json.dump(veh, open('sys.argv[2] if len(sys.argv)>2 else 'private/parsed_vehicles.json'','w'), ensure_ascii=False, indent=1)
