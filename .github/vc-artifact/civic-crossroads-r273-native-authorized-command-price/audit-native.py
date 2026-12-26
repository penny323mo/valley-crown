import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rows={}
for kind,fee in [('barracks',[0,70,0]),('stable',[0,84,0])]:
 q=p/'actual'/kind;a=json.loads((q/'receipt.json').read_bytes());x=a['result'];assert (q/'actual.exit').read_text().strip()=='0' and a['schema']=='vc-r273-actual-authorized-build-price-v1' and a['arm']==kind and not a['failures'] and a['native_only'] and not a['webgpu_rendered'] and not a['public'] and x['actual_paid'] and x['actual_default_wire_exact'] and x['actual_cancel_price_absent'] and x['fee']==fee
 s=json.loads((q/'actual-open-priced.json').read_bytes());z=json.loads((q/'actual-paid.json').read_bytes());assert s['lineage']==z['lineage']==3 and s['tick']==z['tick']==1 and s['hud']['selected']==[x['worker']]
 assert any(c['action']==kind and c['method']=='command' and c.get('display_cost')==fee for c in s['hud']['commands'])
 assert all(c['action'] in ['barracks','stable'] and c['method']=='command' for c in s['hud']['commands'] if 'display_cost' in c)
 assert [u-v for u,v in zip(x['bank_before'],x['bank_after'])]==fee and z['hud']['bank']==x['bank_after'] and s['hud']['bank']==x['bank_before'] and not z['hud']['pending']
 assert any(t['id']==x['actual_site'] and t['kind']==kind and t['owner']==0 for t in z['sites'])
 rows[kind]={'checks':a['checks'],'receipt_sha256':H(q/'receipt.json'),'actual_open_priced_sha256':H(q/'actual-open-priced.json'),'actual_paid_sha256':H(q/'actual-paid.json'),'bank_before':x['bank_before'],'bank_after':x['bank_after'],'fee':fee}
(p/'actual-native-price-audit.json').write_bytes((json.dumps({'schema':'vc-r273-actual-native-build-price-audit/1','actual_native_only':True,'actual_both_paid':True,'actual_both_exact_authorized_display_cost':True,'rows':rows,'public':False},sort_keys=True,indent=2)+'\n').encode());print(rows)
