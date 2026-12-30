#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r214-integrated-private-source';P=B/'project';R204=W/'vc-r204-integrated-private-source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,(p,sha(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
r214=read(B/'actual-import-receipt.json','cdd21ca22b9761ffb5c901fa7e27b838a8bcdbade00423b80d964d08d4f92600')
assert r214['source_receipt_sha256']=='ab203b958ab66d1485d193233d5d798d5866baf173156669d01d2628a225b48e' and sha(B/'source-receipt.json')==r214['source_receipt_sha256'] and r214['actual_import_exit']==0 and r214['actual_extracted_pixels_verified']
old=read(B/'actual-full-files.json',r214['full_files_sha256']);os=read(B/'actual-source-files.json',r214['source_files_sha256']);oi=read(B/'actual-import-files.json',r214['import_files_sha256'])
assert len(old)==3470 and len(os)==2586 and len(oi)==796 and os=={k:v for k,v in old.items() if not k.startswith('.godot/')} and oi=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
r204=read(R204/'actual-import-receipt.json','a0616314a576d7d46ceb9771904287d5084f08450c3c0f4707f03d4103e1f6ef')
old204=read(R204/'actual-source-files.json',r204['source_files_sha256'])
recipe214=read(W/'vc-r214-duel-stump-bark-optional-aa-prep/source-receipt.json',r214['candidate_overlay_receipt_sha256'])
view='frontier_r51_spacing_view.gd'
assert recipe214['changed_source'][view]['before']==old204[view] and recipe214['changed_source'][view]['after']==old[view] and sha(P/view)==old[view]
changes={};pins={}
def add(rel,src,before,after):
 assert rel not in changes and old.get(rel)==before and sha(src)==after,rel
 if before is not None:assert sha(P/rel)==before,rel
 changes[rel]={'before':before,'after':after,'from':str(src.relative_to(W)),'bytes':src.stat().st_size}
def carry(p,h):
 pins[str(p.relative_to(W))]=h;return read(p,h)
def guard_current(rel,h):
 assert old204.get(rel)==h and sha(R204/'project'/rel)==h,rel
 if rel==view:
  assert sha(P/rel)==old[rel] and recipe214['changed_source'][view]['before']==h
 else:assert old.get(rel)==h and sha(P/rel)==h,rel
# R212 published exact view four textual anchors. Replay against old R204
# and check entire authored overlay SHA/bytes, then forward only the
# same four independent unique anchors into actual R214 R210/MSAA view.
x=W/'vc-r212-native-owned-keep-logistics-prep'
r212=carry(x/'receipt.json','4b43b9602b0eba97ccc44488da9e0980024482333dc14a83332b5c42a60c85b1')
assert r212['base_actual_import_receipt_sha256']==sha(R204/'actual-import-receipt.json') and not r212['new_raw_assets']
for rel,h in r212['guard_pins'].items():guard_current(rel,h)
helper='frontier_r212_native_keep_logistics.gd';row=r212['changed_source'][helper];add(helper,x/helper,row['before'],row['after'])
def replay(t):
 for row in r212['view_additive_anchors']:
  assert t.count(row['old'])==1 and row['new'] not in t,row['old']
  t=t.replace(row['old'],row['new'],1)
 return t
def undo(t):
 for row in reversed(r212['view_additive_anchors']):
  assert t.count(row['new'])==1,row['new'];t=t.replace(row['new'],row['old'],1)
 return t
assert len(r212['view_additive_anchors'])==4
orig=(R204/'project'/view).read_text();actual=(P/view).read_text();authored=(x/view).read_text()
assert replay(orig)==authored and sha(x/view)==r212['changed_source'][view]['after']
merged=replay(actual);assert undo(merged)==actual
gen=D/view;gen.write_text(merged);add(view,gen,old[view],sha(gen))
# Explicitly demonstrate original R210 branches and exact route remain,
# using full inverse-anchor reconstruction rather than approximated grep.
assert 'R210_MSAA_ARG="--r210-native-msaa2-private"' in merged
# R213 disjoint helper; current R214 old ridge helper/geometry/stock/texture
# exact same as R204. R210 changed view but the native ridge hook remains
# exact, and R212 forward view additive anchors do not alter that hook.
x=W/'vc-r213-native-ridge-authentic-outcrop-prep'
r213=carry(x/'final-receipt.json','b6929f03d781b3bf86d106a1901af1f32fc21b02cdf9a53922f6fc69e3db479d')
assert r213['base_actual_import_receipt_sha256']==sha(R204/'actual-import-receipt.json') and r213['new_raw_bytes']==0
for rel,h in r213['guard_pins'].items():guard_current(rel,h)
for hook in ['var r134_ridges=R134Ridges.new()','result["native_existing_authoritative_ridges"]=r134_ridges.receipt(self)','r134_ridges.tick(self)','r134_ridges.reset()','var r122_ore=R122Ore.new()','r122_ore.tick(self)']:
 assert orig.count(hook)==actual.count(hook)==merged.count(hook)==1,hook
for rel,row in r213['changed_source'].items():add(rel,x/r213['replacement_file'],row['before'],row['after'])
# No edits to router or previous source/import resources. Preserve exact
# R214 actual SHA for every other path including prior stump import closure.
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
assert oi=={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
for name,data in [('expected-pre-import-full-files',target),('expected-source-files',ts),('expected-import-files',oi)]:dump(D/(name+'.json'),data)
meta={'schema':'vc-r217-native-keep-logistics-ridge-source-only-integration/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_full_files_sha256':r214['full_files_sha256'],'base_source_files_sha256':r214['source_files_sha256'],'base_import_files_sha256':r214['import_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'new_immutable_raw':{},'actual_new_raw_bytes':0,'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_source_count':len(ts),'expected_pre_import_full_count':len(target),'expected_pre_import_import_count':len(oi),'actual_expected_new_source_sidecars':[helper+'.uid'],'expected_postimport_source_count':len(ts)+1,'expected_postimport_import_count':len(oi),'view_anchors_exact_inverse_verifies_R214_R210_view_unchanged':True,'R214_router_other_paths_untouched':True,'scope':'R212 actual owned keep logistics props and R213 currently explored existing blocked ridge natural rocks. No new binary assets/import textures or native game/query/placement/fog changes. Two source triangles caps608 props /4080 ridge. Previously imported R205/R208/R207 retained. Future actual new R212 .gd UID predicted only; no fake UID or native/raster claims. Exact R214 base source remains untouched.'}
dump(D/'source-receipt.json',meta);print(sha(D/'source-receipt.json'),len(changes),len(ts),len(target))
