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
 rows.append({'count':n,'before_receipt':hashlib.sha256(p.read_bytes()).hexdigest(),'after_receipt':hashlib.sha256(q.read_bytes()).hexdigest(),'native_checks_before':b['checks'],'native_checks_after':c['checks'],'ordinary_model_opening_deck_parity':True,'private_count_scope_candidate_only':True})
print(json.dumps({'actual_native_parity':True,'rows':rows,'webgpu_gameplay':False,'public':False},sort_keys=True,indent=2))
