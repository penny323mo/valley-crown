from pathlib import Path
import json,hashlib,sys,re
P=Path(sys.argv[1]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
J=lambda f:json.loads(f.read_bytes())
arms={}
for arm in ('old','candidate'):
 o=P/arm;assert (o/'actual.exit').read_text().strip()=='0' and not re.search(r'SCRIPT ERROR|^ERROR:|SHADER ERROR',(o/'actual.log').read_text(),re.M)
 r=J(o/'receipt.json');p=J(o/'actual-paid-packet.json');a=J(o/'actual-before-paid-packet.json')
 assert r['schema']=='vc-current-native-construction-box-frozen/1' and r['native_only'] and r['actual_paid'] and r['actual_readonly_preview'] and not r['public'] and not r['failures'] and r['lineage']==3
 f=r['result']['foundation'];pay=r['result']['paid'];assert f['arm']==arm and pay['native_raw_accepted'] and pay['bank_after']==[pay['bank_before'][0],pay['bank_before'][1]-70,pay['bank_before'][2]]
 assert f['actual_builder']==pay['worker']==1 and f['actual_native_storage_unchanged'] and f['actual_remaining']>0 and len(pay['footprint'])==21
 row=next(t for t in p['sites'] if t['id']==pay['id']);assert row==f['actual_site_wire'] and row['footprint']==pay['footprint'] and not row['done']
 assert p['tick']==pay['tick']==a['tick'] and len(p['sites'])==len(a['sites'])+1 and p['terrain']['current_b64']==a['terrain']['current_b64'] and p['terrain']['explored_b64']==a['terrain']['explored_b64']
 m=f['actual_native_measured_box'];assert m['schema']=='vc-current-native-barracks-construction-box/1' and all(abs(q-v)<1e-5 for q,v in zip(m['size'],[3.08,.19,1.84])) and m['scale']==[1,1,1] and all(abs(q-v)<1e-5 for q,v in zip(m['center'],[row['world'][0],row['world'][1]+.095,row['world'][2]]))
 if arm=='old':assert 'yaw' not in row and 'construction_box' not in row
 else:assert row['construction_box']==m and row['yaw']==m['yaw']
 arms[arm]=(r,p,a,f)
r0,p0,a0,f0=arms['old'];r1,p1,a1,f1=arms['candidate']
assert r0['result']['paid']==r1['result']['paid'] and f0['actual_native_measured_box']==f1['actual_native_measured_box'] and f0['actual_paid_model_guard']==f1['actual_paid_model_guard'] and f0['actual_builder_goal']==f1['actual_builder_goal'] and f0['actual_remaining']==f1['actual_remaining']
x=dict(f1['actual_site_wire']);x.pop('yaw');x.pop('construction_box');assert x==f0['actual_site_wire']
for k in ['terrain','actors','stocks','keeps','flags','view','settlement_authority','stock_art_current','nonwood_stock_art_current']:
 assert p0[k]==p1[k],k
assert p0['tick']==p1['tick'] and p0['lineage']==p1['lineage']==3
o={'schema':'vc-actual-native-frozen-own-barracks-box-pair/1','actual_native_paid_exact':True,'actual_old_missing_yaw_reproduced':True,'actual_candidate_measured_source_box_exact':True,'actual_same_native_model_guard':True,'actual_same_native_art_authority':True,'actual_paid':r1['result']['paid'],'actual_box':f1['actual_native_measured_box'],'actual_builder_goal':f1['actual_builder_goal'],'actual_current_wire_delta_only':['yaw','construction_box'],'arms':{k:{n:H(P/k/n) for n in ['receipt.json','actual-before-paid-packet.json','actual-paid-packet.json','actual.log','actual.exit']} for k in arms},'actual_native_only':True,'actual_webgpu':False,'public':False}
(P/'actual-frozen-construction-pair-audit.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(json.dumps(o))
