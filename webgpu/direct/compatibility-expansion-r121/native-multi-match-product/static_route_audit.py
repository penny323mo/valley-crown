from pathlib import Path
import re,hashlib,json
S=Path('/workspace/scratch/539b1a9434de')
roots={'four':S/'vc-r119-four-fixed-worker-manual-save-private-source/project','two':S/'vc-r94-duel-ground-relief-web-source','six':S/'vc-r102-fair-six-native-proof/project'}
starts={'four':'frontier_r51_spacing_view.tscn','two':'frontier_r62_duel_art_view.tscn','six':'frontier_r46_parallel_fronts_view.tscn'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
closures={};rows={}
for mode,b in roots.items():
 todo=[starts[mode]]; seen=set(); hashes={}; absent=[]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);p=b/n
  if not p.is_file():absent.append(n);continue
  x=p.read_bytes();hashes[n]=hashlib.sha256(x).hexdigest()
  if p.suffix in {'.gd','.tscn','.tres'}:
   for q in re.findall(r'res://[^"\x27\s]+',x.decode(errors='replace')):
    if q[6:]!=n:todo.append(q[6:])
 closures[mode]=hashes
 rows[mode]={'root_name':b.parent.name if mode!='two' else b.name,'entry':starts[mode],'entry_sha256':sha(b/starts[mode]),'literal_closure':len(hashes),'literal_closure_bytes':sum((b/x).stat().st_size for x in hashes),'literal_unresolved_or_dynamic':sorted(absent)}
comparison={}
for mode in ['two','six']:
 d=closures[mode];f=closures['four'];common=set(d)&set(f)
 comparison[mode]={'exact_same_count':sum(d[x]==f[x] for x in common),'common_mismatch':{x:{'four_sha256':f[x],mode+'_sha256':d[x]} for x in sorted(common) if d[x]!=f[x]},'route_unique_files':{x:d[x] for x in sorted(set(d)-set(f))}}
p=roots['six']/'candidate-layout-balanced-r102.json'
comparison['six']['dynamic_manifest_required']={'path':p.name,'sha256':sha(p),'bytes':p.stat().st_size}
receipts={'actual_six_fairness':S/'vc-r102-fair-six-native-proof/actual-native-receipt.json','prior_duel_web':S/'vc-r90-duel-lightweight-web-actual/receipt.json','prior_six_web_wrong_map_profile':S/'vc-r88-six-integrated-browser-actual/receipt.json','duel_latest_fixture_free_source':S/'vc-r94-duel-ground-relief-proof-output/fixture-free-source-receipt.json'}
out={'schema':'vc-r121-native-multiroute-static-audit/1','scope':'literal static reference closure only; dynamic art paths/import dependencies separately audited before combined build; no runtime','routes':rows,'comparison_against_frozen_four':comparison,'actual_prior_receipts':{k:sha(v) for k,v in receipts.items()},'four_only_public_admission_unchanged':True,'actual_combined_runtime':False,'actual_combined_browser':False}
(Path(__file__).parent/'static-route-audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({m:{'same':v['exact_same_count'],'different':len(v['common_mismatch']),'unique':len(v['route_unique_files'])} for m,v in comparison.items()}))
