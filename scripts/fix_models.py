import json
P='private/board_state.json'
s=json.load(open(P,encoding='utf-8'))
MAP={ # (make, model) -> (make, model, modification, trim)
 ('Opel','Combo L1'):('Opel','Combo','L1',''),
 ('Renault','Master TFG'):('Renault','Master','TFG',''),
 ('Hyundai','TUCSON NX4 PE'):('Hyundai','Tucson','NX4 PE',''),
 ('Renault','Master 3,5т.'):('Renault','Master','3,5 т',''),
 ('FIAT','DOBLO CARGO B.1.4'):('Fiat','Doblo','Cargo','B.1.4'),
 ('FIAT','Fiorini CARGO'):('Fiat','Fiorino','Cargo',''),
 ('FIAT','Fiorini'):('Fiat','Fiorino','',''),
 ('ЗАЗ','Lanos'):('ЗАЗ','Lanos','',''),
 ('ЗАЗ','Lanos Cargo Comfort 1,5 М/Т'):('ЗАЗ','Lanos','Cargo','Comfort 1,5 М/Т'),
 ('FIAT','Fiorino Cargo'):('Fiat','Fiorino','Cargo',''),
 ('Renault','EXPRESS'):('Renault','Express','',''),
 ('Renault','DOKKER VAN'):('Renault','Dokker','Van',''),
 ('Fiat','Doblo'):('Fiat','Doblo','',''),
 ('FIAT','Doblo Cargo'):('Fiat','Doblo','Cargo',''),
}
def fix(d,i):
    c=d['card']; k=(c['make'],c['model']); mk,mo,mod,tr=MAP[k]
    c.update(make=mk,model=mo,modification=mod,trim=tr,id='CAR-%03d'%i)
    d['veh']['name']=' '.join(x for x in (mk,mo,mod) if x)
for i,e in enumerate(s['fleet'],1): fix(e['data'],i)
act=[e for e in s['fleet'] if e['uid']==s['active']][0]['data']
for k in act: s[k]=json.loads(json.dumps(act[k]))
json.dump(s,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
for e in s['fleet']: c=e['data']['card']; print(c['id'],c['plate'],c['make'],c['model'],c['modification'],'|',c['trim'],'| inv',c['inv_no'])
