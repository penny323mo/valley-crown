#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
W=D.parent
B=W/'vc-r196-integrated-field-roof-wool-helmet-private-source'
P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):
 assert sha(p)==h, str(p)
 return json.loads(p.read_text())
def dump(p,x):
 p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
base_import='78d5403ae96a3ab5956ba9174b8d4c1b283b7f3af8394dca3753c55e2fa11e44'
bi=read(B/'actual-import-receipt.json',base_import)
old=read(B/'actual-full-files.json',bi['full_files_sha256'])
old_source=read(B/'actual-source-files.json',bi['source_files_sha256'])
old_import=read(B/'actual-import-files.json',bi['import_files_sha256'])
assert old_source=={k:v for k,v in old.items() if not k.startswith('.godot/')}
assert old_import=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
patch={}
pins={}
raw={}
flags=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot']
def carry(p,h):
 x=read(p,h); pins[str(p.relative_to(W))]=h;return x
def add(rel,src,before,after,kind='source'):
 assert rel not in patch and old.get(rel)==before,(rel,'conflict or stale base')
 assert sha(src)==after,(rel,'changed candidate')
 if before is not None:assert sha(P/rel)==before
 patch[rel]={'before':before,'after':after,'from':str(src.relative_to(W)),'bytes':src.stat().st_size,'kind':kind}
 if kind=='new_immutable_raw':assert before is None;raw[rel]=patch[rel]
def base_guards(rows):
 for rel,hs in rows.items():
  assert old.get(rel)==hs and sha(P/rel)==hs,(rel,'guard mismatch')
# R198 exact two authentic original 2K auxiliary maps and original 2K color guard.
a=W/'vc-r198-native-dressed-stone-original-2k-prep'
r=carry(a/'source-receipt.json','b56b7ec67a4fc82bd562a7322790d6c84dba745a8d7bbc05964d86b82b39bcb3')
add(Path(r['base_file']).name,Path(r['replace_file']),r['base_sha256'],r['replace_sha256'])
for row in r['add_assets']:
 src=Path(row['from'])
 assert src.stat().st_size==row['bytes'] and row['dimensions']==[2048,2048] and row['no_upscale_or_derivation'] is True
 add(row['to'],src,None,row['sha256'],'new_immutable_raw')
row=r['add_credit'];add(row['to'],Path(row['from']),None,row['sha256'])
base_guards({'art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin':r['source_2k_diffuse_sha256']})
# Exact additional provenance include only; original 2K .bin maps already match the existing wildcard.
rel='export_presets.cfg'
orig=(P/rel).read_text()
old_anchor='art/native-r82-architecture/SOURCE-MAPS.json,'
assert orig.count(old_anchor)==1 and row['to'] not in orig
new=orig.replace(old_anchor,old_anchor+row['to']+',')
gen=D/'generated';gen.mkdir(exist_ok=True)
out=gen/rel;out.write_text(new)
add(rel,out,old[rel],sha(out))
# R199 exact existing authored spear garment role, no new raw.
a=W/'vc-r199-prep/spear-garment-hd'
r=carry(a/'receipt.json','2a041906e176a8417098a4c7f51fed3da813dc406b0dcd21a2220a89fa9e093b')
assert r['base_actual_import_receipt_sha256']==base_import
base_guards(r['original_atlas_pins']);base_guards(r['raw_source_map_pins'])
for row in r['overlay_files']:
 add(row['path'],a/'overlay'/row['path'],row['base_sha256'],row['sha256'])
flags.append(r['private_flag'])
# R200 actual current owned woodland medium art, existing exact asset sources.
a=W/'vc-r200-medium-authored-woodland-prep'
r=carry(a/'receipt.json','c159699577040e3404082503be114fcaa73bfbed992e9d144b9f93d66bb16dac')
assert r['base_actual_import_receipt_sha256']==base_import
base_guards(r['guard_pins'])
for rel,row in r['changed_source'].items():add(rel,a/rel,row['before'],row['after'])
# R201 actual current native resource choice; original models and save untouched.
a=W/'vc-r201-four-visible-resource-frontier-prep'
r=carry(a/'source-receipt.json','e8df4aa482d86384ba0cf38929d6677549dd7dfe3c1afe464f7d37f36a82aa43')
assert r['base_source_receipt_sha256']==base_import
for rel,row in r['patches'].items():add(rel,a/'overlay'/rel,row['before'],row['after'])
# R202 actual native quality ramp (same private flags, no new source dependencies).
a=W/'vc-r202-native-bounded-clarity-ramp-prep'
r=carry(a/'source-receipt.json','9239b07cc1551b92b73bb3875f2be437743bc939301053f304bb9a925b7350d2')
assert r['actual_base_import_sha256']==base_import
rel='frontier_r51_spacing_view.gd'
add(rel,a/rel,r['base_view_sha256'],r['new_view_sha256'])
# R203 current native terrain local source footprint; same three shader sources,
# direct guard pins, no art or native world change. Only environment overlaps R200.
a=W/'vc-r203-terrain-clarity-source-prep'
r=carry(a/'receipt.json','6da09cae1319e012851753e32f3088546a6ebf8f5ce092ea6b163155081233b9')
assert r['base_actual_import_receipt_sha256']==base_import and r['flags_added']==[]
def exact_one(t,anchor,replacement):
 assert t.count(anchor)==1,anchor
 return t.replace(anchor,replacement)
def replay_env(t):
 for old_pin,new_pin in r['shader_hash_substitutions'].items():t=exact_one(t,old_pin,new_pin)
 anchor=r['r82_merge_anchor']
 return exact_one(t,anchor['before'],anchor['after'])
rel='frontier_r82_native_environment.gd'
prior=patch[rel]
assert sha(a/rel)==r['changed_source'][rel]['after'] and replay_env((P/rel).read_text())==(a/rel).read_text()
r200=W/prior['from']
assert sha(r200)==prior['after']
merged=replay_env(r200.read_text())
gen=D/'generated';gen.mkdir(exist_ok=True);out=gen/rel;out.write_text(merged)
del patch[rel]
add(rel,out,prior['before'],sha(out))
patch[rel]['composition']={'r200_before_r203_sha256':prior['after'],'r203_original_overlay_sha256':r['changed_source'][rel]['after'],'exact_replayed_hashes':r['shader_hash_substitutions'],'exact_additive_receipt_anchor':r['r82_merge_anchor']}
for rel,row in r['changed_source'].items():
 if rel=='frontier_r82_native_environment.gd':continue
 add(rel,a/rel,row['before'],row['after'])
# Additional exact source-only overlay lanes will be inserted here.
# END EXTRA LANES
# No obsolete proof flags, no R192 unqualified river route, no Web mode change.
target=old|{k:v['after'] for k,v in patch.items()}
target_source={k:v for k,v in target.items() if not k.startswith('.godot/')}
target_import={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert target_import==old_import
side=sorted(k+'.uid' for k,v in patch.items() if v['before'] is None and Path(k).suffix in {'.gd','.gdshader'})
for name,data in [('source',target_source),('import',target_import),('pre-import-full',target)]:dump(D/f'expected-{name}-files.json',data)
receipt={'schema':'vc-r204-integrated-source-overlay/1','source_only':True,'actual_runtime':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_import,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'source_component_receipt_pins':pins,'changed_source':patch,'new_immutable_raw':raw,'actual_expected_new_source_sidecars':side,'private_existing_and_new_flags':flags,'pre_import_counts':{'source':len(target_source),'import':len(target_import),'full':len(target)},'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json')}
dump(D/'source-receipt.json',receipt)
print(sha(D/'source-receipt.json'))
