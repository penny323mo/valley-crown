#!/usr/bin/env python3
"""Rebase only dormant four codec identities and exact detached closure, source-only."""
import hashlib,json,re,difflib
from pathlib import Path
D=Path(__file__).resolve().parent; W=D.parent
B=W/'vc-r342-integrated-private-source'; P=B/'project'
O=W/'vc-r341-r218-minimal-cold-save-prep'
def dig(b):return hashlib.sha256(b).hexdigest()
def sha(p):return dig(p.read_bytes())
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
def load(p,h):
 need(sha(p)==h,'exact '+str(p));return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
a=load(B/'actual-import-receipt.json','0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0')
src=load(B/'actual-source-files.json','ad792d8815deb3afd86786923dfb49db901b467bfb28b3e9b9c1cc3839ae83d4')
r=load(O/'source-receipt.json','f0af43d22fbe8b7998f67b5bd3fd2b15ce26d08fdf1cf0890a9da699f4bb561e')
prior=load(O/'minimal-authority-manifest.json',r['manifest_sha256'])
for k,h in r['approved_files'].items():need(sha(O/k)==h,'historical immutable '+k)
need(a['actual_import_exit']==0 and a['changed_imports']=={} and len(src)==2653,'exact R342')
pins={}
for k,row in prior['actual_exact_native_sources'].items():
 f=P/k;need(f.is_file() and not f.is_symlink() and sha(f)==src[k],'exact current '+k)
 pins[k]={'sha256':src[k],'bytes':f.stat().st_size}
changed=[k for k,row in pins.items() if row!=prior['actual_exact_native_sources'][k]]
need(changed==['frontier_v45_civic_parallel_fronts_match_candidate.gd'],'only V45 authority source changed')
# Recheck closure, not a blind old dependency list.
seeds=['frontier_r46_parallel_fronts_scope.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_compact_satellite_match_checkpoint.gd','frontier_r135_parallel_growth.gd','frontier_dirty_sight.gd']
view=prior['scope_string_only_exclusion']; todo=seeds[:]; seen=set(); exclusions=0
while todo:
 k=todo.pop()
 if k in seen:continue
 need(k in pins,'new unpinned dependency '+k);seen.add(k)
 if not k.endswith('.gd'):continue
 for line in (P/k).read_text().splitlines():
  for ref in re.findall(r'res://([^"\s]+)',line):
   if ref==view:
    need(k=='frontier_r46_parallel_fronts_scope.gd' and line=='const VIEW_PATH="res://frontier_r46_parallel_fronts_view.gd"','unexpected view reference');exclusions+=1;continue
   todo.append(ref)
need(exclusions==1 and set(pins)==seen|{'candidate-layout-balanced-r102.json','candidate-layout-balanced-r218.json'},'unchanged exact closure')
ev={}
for k in prior['semantic_source_evidence']:
 need(sha(P/k)==src[k],'native semantic evidence '+k);ev[k]=src[k]
ev[changed[0]]=src[changed[0]]
v=(P/'frontier_v15_civic_crossroads_product_preview_view.gd').read_text(); model=(P/'frontier_v35_civic_crossroads_food_access_match.gd').read_text()
need('for center:Vector2i in sim.pocket_flag_sight_sources(seat):sources.append([center,FlagModel.FLAG_LOCAL_SIGHT])' in v and 'for i:int in range(1,outposts.size()):' in model and 'flag.hp>0.0 and _live(owner) and allied(seat,owner)' in model and 'const FLAG_LOCAL_SIGHT:=4' in model,'native outer fog unchanged')
v45=(P/changed[0]).read_text()
need('func _r341_current_hostile_unit' in v45 and 'func _r341_unit_route_current' in v45 and 'func _attack_tick(a:Dictionary)' in v45,'actual current pursuit authority')
# No new stored fields in actual V45. New continuation policy means ALL
# nested build identities are re-pinned to avoid accepting older phase components.
names=['frontier_r218_geometry_stock_snapshot.gd','frontier_r218_actor_site_snapshot.gd','frontier_r218_ai_fog_view_snapshot.gd','frontier_r218_full_session_stage.gd']
rows={};builds=[];oldbuilds=[];patches=[]
for i,k in enumerate(names):
 old=prior['candidate_dormant_codecs'][k];f=W/old['source']
 need(sha(f)==old['sha256'] and k not in src and k+'.uid' not in src,'exact prior dormant '+k)
 s=f.read_text();ident=re.findall(r'const WIRE_BUILD="([a-f0-9]{64})"',s)
 need(len(ident)==1,'prior wire '+k)
 oldbuilds.append(ident[0]); new=dig(json.dumps({'prior_wire':ident[0],'phase':i+1,'exact_base_import':sha(B/'actual-import-receipt.json'),'exact_ledger':sha(B/'actual-source-files.json'),'prior_source':old['sha256'],'prior_phase_new_wire':builds[-1] if builds else None,'authority':pins},sort_keys=True,separators=(',',':')).encode())
 builds.append(new);t=s.replace(ident[0],new)
 if i:
  need(t.count(oldbuilds[i-1])==1,'prior nested wire');t=t.replace(oldbuilds[i-1],builds[i-1])
 if i==1:
  oldsha=prior['candidate_dormant_codecs'][names[0]]['sha256'];need(t.count(oldsha)==1,'phase1 exact source SHA ref');t=t.replace(oldsha,rows[names[0]]['sha256'])
 f=D/k;f.write_text(t);rows[k]={'source':str(f.relative_to(W)),'sha256':sha(f),'bytes':f.stat().st_size}
 patches.append(''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),fromfile='old/'+k,tofile='new/'+k)))
(D/'four-wire-rebase.patch').write_text(''.join(patches))
manifest={'base_import_sha256':sha(B/'actual-import-receipt.json'),'base_source_ledger_sha256':sha(B/'actual-source-files.json'),'actual_exact_native_sources':pins,'candidate_dormant_codecs':rows,'semantic_source_evidence':ev,'scope_string_only_exclusion':view,'authority_files':len(pins),'authority_bytes':sum(v['bytes'] for v in pins.values()),'codec_files':4,'codec_bytes':sum(v['bytes'] for v in rows.values()),'wire_build_phase1':builds[0],'wire_build_phase2':builds[1],'wire_build_phase3':builds[2],'wire_build_full':builds[3],'old_dormant_wire_rejected':True,'historical_r341_preserved':True,'actual_new_authority_paths':changed,'no_view_or_art_or_import_cache':True}
dump(D/'minimal-authority-manifest.json',manifest)
print(sha(D/'minimal-authority-manifest.json'))
