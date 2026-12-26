from pathlib import Path
import json,sys,hashlib
p=Path(sys.argv[1]);J=lambda q:json.loads(q.read_bytes());H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
def normalize(x):
 # Actual renderer pose phase and UI instance token may differ across
 # isolated native processes. Keep every authoritative position, action,
 # command geometry, status, model bank, current fog and art field exact.
 x=json.loads(json.dumps(x))
 x.pop('sequence',None);x.pop('session',None)
 for a in x['actors']:a.pop('visual',None)
 for name in ['commands','lifecycle_commands']:
  for a in x['hud'][name]:a.pop('token',None)
 return x
rows=[]
for n in [2,4,6]:
 a=p/f'original-{n}';b=p/f'candidate-{n}'
 for q in [a,b]:
  r=J(q/'receipt.json');assert not r['failures'] and int((q/'actual.exit').read_text())==0
 x=J(a/'actual-optout-packet.json');y=J(b/'actual-optout-packet.json');z=J(b/'actual-nonwood-packet.json')
 assert x['tick']==y['tick']==z['tick']==20 and x['lineage']==y['lineage']==z['lineage']==3
 assert 'nonwood_stock_art_current' not in x and 'nonwood_stock_art_current' not in y
 assert normalize(x)==normalize(y),n
 actual=z.pop('nonwood_stock_art_current');assert normalize(y)==normalize(z)
 assert actual['schema']=='vc-r210-current-nonwood-stock-art/1' and actual['rows']==J(b/'receipt.json')['actual_masks'][-1]['current']
 assert actual['rows']==J(a/'receipt.json')['actual_masks'][-1]['current']
 rows.append({'count':n,'original_optout_sha256':H(a/'actual-optout-packet.json'),'candidate_optout_sha256':H(b/'actual-optout-packet.json'),'candidate_optin_sha256':H(b/'actual-nonwood-packet.json'),'actual_rows':len(actual['rows']),'actual_old_candidate_authority_equal':True})
(p/'actual-nonwood-wire-parity.json').write_text(json.dumps({'schema':'vc-r216-current-nonwood-live-native-wire-parity','actual':True,'public':False,'native_only':True,'rows':rows},indent=2)+'\n')
