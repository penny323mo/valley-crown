from pathlib import Path
import json,hashlib,sys
D=Path(sys.argv[1]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
rows={}
for arm in ('new','old','new-optout'):
 a=D/arm;r=J(a/'receipt.json');assert (a/'actual.exit').read_text().strip()=='0' and r['arm']==arm and r['schema']=='vc-r229-actual-native-readonly-barracks-preview-v1' and r['native_only'] and not r['webgpu_rendered'] and not r['public'] and not r['failures'] and r['actual_paid'] and r['lineage']==3
 g=r['result'];assert g['actual_paid'] and g['fee']==[0,70,0] and [g['bank_before'][i]-g['bank_after'][i] for i in range(3)]==[0,70,0]
 assert r['actual_readonly_preview']==(arm=='new')
 rows[arm]={'receipt_sha256':H((a/'receipt.json').read_bytes()),'result':g,'checks':r['checks']}
p=rows['new']['result'];assert p['hidden_negative'] and p['road_negative']['legal']==False and p['positive_preview']['legal']==True and p['positive_preview']['payment']==False and p['positive_preview']['model_mutated']==False
for arm in ('old','new-optout'):
 q=rows[arm]['result'];assert all(p[k]==q[k] for k in ('worker','cell','bank_before','bank_after','fee','site','armed_model_guard','paid_model_guard'))
f=D/'actual-three-arm-preview-proof.json';f.write_text(json.dumps({'schema':'vc-r229-actual-native-preview-three-arm-proof-v1','actual_positive_negative_hidden_readonly':True,'actual_old_default_optout_no_preview':True,'actual_all_three_paid_exact70W_once':True,'actual_native_source_optin_behavior_only':True,'actual_browser':False,'public':False,'rows':rows},sort_keys=True,indent=2)+'\n');print(H(f.read_bytes()))
