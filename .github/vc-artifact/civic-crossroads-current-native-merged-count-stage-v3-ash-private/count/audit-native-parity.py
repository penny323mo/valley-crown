"""Strict exact baseline/candidate independent native headless receipts; never fabricate evidence."""
from pathlib import Path
import json,sys,hashlib
base,new=map(Path,sys.argv[1:3])
rows=[]
for n in (2,4,6):
 p,q=[x/str(n)/'receipt.json' for x in (base,new)]
 b,c=[json.loads(x.read_bytes()) for x in (p,q)]
 assert b['schema']==c['schema']=='vc-r724-count-profile-native-headless-compare/1'
 assert b['native_only'] and c['native_only'] and not b['public'] and not c['public'] and not b['failures'] and not c['failures']
 x,y=b['result'],c['result'];assert x['actual_count']==y['actual_count']==n and x['candidate'] is False and y['candidate'] is True
 for k in ('map_metrics','actual_fog','actual_normalized_opening_sha256','actual_model_opening_sha256','actual_normalized_deck_sha256','actual_model_deck_sha256'):
  assert x[k]==y[k],(n,k)
 assert x['actual_contextual_presentation_command'] and y['actual_contextual_presentation_command']
 assert y['actual_merged_v3_default_and_dependency'] is True
 g=y['actual_ash_count_scope'];assert g['count']==n and g['default_absent'] and g['explicit_field']==(n==4) and g['actual_opening_hidden_rows']==0 and g['restored_absent'] and g['actual_other_count_wire_exact']
 assert [v['kind']for v in g['samples']]==['off-before','on','off-restored']
 packets={}
 for v in g['samples']:
  raw=(q.parent/('actual-ash-count-'+v['kind']+'.json')).read_bytes();assert hashlib.sha256(raw).hexdigest()==v['sha256'];packets[v['kind']]=json.loads(raw)
 off,on,rest=[packets[k]for k in ['off-before','on','off-restored']];assert 'ash_settlement_authority' not in off and 'ash_settlement_authority' not in rest and ('ash_settlement_authority'in on)==(n==4)
 if n==4:assert on['ash_settlement_authority']['rows']==[] and on['ash_settlement_authority']['eligible'] and on['ash_settlement_authority']['actual_full_current_only']
 assert rest['sequence']==on['sequence']+1==off['sequence']+2 and off['session']==on['session']==rest['session'] and off['tick']==on['tick']==rest['tick']
 def normalized(pkt):
  x=json.loads(json.dumps(pkt));x.pop('sequence');x.pop('ash_settlement_authority',None)
  for r in x['actors']:
   if 'visual'in r:r['visual'].pop('phase',None)
  for label in ['commands','lifecycle_commands']:
   for r in x['hud'][label]:r.pop('token',None)
   x['hud'][label].sort(key=lambda r:json.dumps(r,sort_keys=True))
  return x
 assert normalized(off)==normalized(on)==normalized(rest)
 rows.append({'count':n,'before_receipt':hashlib.sha256(p.read_bytes()).hexdigest(),'after_receipt':hashlib.sha256(q.read_bytes()).hexdigest(),'native_checks_before':b['checks'],'native_checks_after':c['checks'],'ordinary_model_opening_deck_parity':True,'private_count_scope_candidate_only':True,'actual_ash_four_only_field_and_other_count_wire_exact':True})
print(json.dumps({'actual_native_parity':True,'rows':rows,'webgpu_gameplay':False,'public':False},sort_keys=True,indent=2))
