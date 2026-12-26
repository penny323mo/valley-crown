from pathlib import Path
import json,hashlib,sys
p,seed=map(Path,sys.argv[1:]);j=lambda q:json.loads(q.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
a,b=[j(p/x/'receipt.json')for x in ('baseline','candidate')];s=j(seed)['actual_seed_raw_files']
assert all(x['stage']=='terminal' and not x['failures'] and x['initial']==x['final'] and x['initial']=={k:v['sha256']for k,v in s.items()} and x['native_only'] and not x['actual_live_web_host'] and not x['public']for x in (a,b))
assert a['arm']=='baseline' and b['arm']=='candidate' and b['facts']['actual_native_sentinel_positive']==1 and b['facts']['actual_native_sentinel_negatives']==13
assert a['packets']==b['packets'],[k for k in a['packets'] if a['packets'][k]!=b['packets'][k]]
for arm in ('baseline','candidate'):
 for k,v in s.items():
  q=p/arm/'disposable-slots'/k;assert q.stat().st_size==v['bytes'] and H(q.read_bytes())==v['sha256']
o={'schema':'vc-r252j-actual-paired-native-optout-string-guard/1','baseline_checks':a['checks'],'candidate_checks':b['checks'],'all_four_native_lineages_exact_authority_packets':True,'four_raw_slots_exact_both':True,'actual_native_positive':1,'actual_native_negative':13,'actual_web_string_bridge_verified':False,'actual_browser_render_verified':False,'public':False}
(p/'paired-native-receipt.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
print(json.dumps(o))
