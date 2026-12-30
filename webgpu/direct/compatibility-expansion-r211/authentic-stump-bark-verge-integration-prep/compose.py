#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,struct
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r204-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,(str(p),sha(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
bi=read(B/'actual-import-receipt.json','a0616314a576d7d46ceb9771904287d5084f08450c3c0f4707f03d4103e1f6ef')
assert bi['source_receipt_sha256']=='a4f0f17a16a4ffd9dfb938aaee45aaf1312ee091ea3722f0952a87e2f19e0a0e' and sha(B/'source-receipt.json')==bi['source_receipt_sha256']
old=read(B/'actual-full-files.json',bi['full_files_sha256']);os=read(B/'actual-source-files.json',bi['source_files_sha256']);oi=read(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(old)==3447 and len(os)==2572 and len(oi)==788 and os=={k:v for k,v in old.items() if not k.startswith('.godot/')} and oi=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
changes={};raw={};pins={}
def add(rel,src,before,after,immutable=False):
 assert rel not in changes and old.get(rel)==before and sha(src)==after,rel
 if before is not None:assert sha(P/rel)==before,rel
 rec={'before':before,'after':after,'from':str(src.relative_to(W)),'bytes':src.stat().st_size}
 changes[rel]=rec
 if immutable:
  assert before is None
  raw[rel]=rec
def carry(p,h):
 pins[str(p.relative_to(W))]=h
 return read(p,h)
p205=carry(W/'vc-r205-authentic-managed-stump-prep/actual-converted-source-receipt.json','3d439cc4384c17249b79aee72d6aca81a77897500b6adcb72ba2a20f6b2ef427')
assert sha(Path(p205['actual_original']['path']))==p205['actual_original']['sha256'] and Path(p205['actual_original']['path']).stat().st_size==309612
add('frontier_grand_woodlot_art.gd',Path(p205['replacement_source']),p205['canonical_sha256'],p205['replacement_sha256'])
for x in p205['actual_converted_asset_files']:
 assert Path(x['path']).stat().st_size==x['bytes']
 add(x['destination'],Path(x['path']),None,x['sha256'],x['destination'].endswith('.glb'))
pcv=next(x for x in p205['actual_converted_asset_files'] if x['destination'].endswith('ASSET-CONVERSION-RECEIPT.json'))
cv=read(Path(pcv['path']),p205['actual_conversion_receipt_sha256'])
assert cv['sourceTriangles']==2500 and cv['sourceMeshCount']==1 and cv['sourceNodeCount']==1 and cv['noUpscaling'] and cv['nodeMeshMaterialSceneArraysUnchanged']
glb=next(x for x in p205['actual_converted_asset_files'] if x['destination'].endswith('.glb'))
assert glb['sha256']==cv['output']['sha256'] and glb['bytes']==cv['output']['bytes']==689644
p208=carry(W/'vc-r208-authentic-bark-normal-prep/source-receipt-medium.json','bf72e943d9802eb2a61ce59ef84568abadeb34072333e5073d130669e3f0f164')
add('frontier_r82_native_environment.gd',Path(p208['replacement']),p208['base_sha256'],p208['replacement_sha256'])
for x in p208['add_assets']:
 assert Path(x['from']).stat().st_size==x['bytes'];add(x['to'],Path(x['from']),None,x['sha256'],x['to'].endswith('.bin'))
# R207 independently verified against exact R204. Its two write paths
# are disjoint. Its R82 guard is forwarded only after comparing the relevant
# unchanged ground shader pins + full ground binding/normal loader body.
p207=carry(W/'vc-r207-native-opening-woodland-verges-prep/receipt.json','889fda0f0df2b21631629db28a5d9334624be636508d3cc931e079e4e6f63caa')
assert p207['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and p207['base_actual_source_files_sha256']==bi['source_files_sha256']
for rel,h in p207['guard_pins'].items():assert old.get(rel)==h and sha(P/rel)==h,rel
assert not set(p207['changed_source'])&set(changes)
orig_env=(P/'frontier_r82_native_environment.gd').read_text();overlay_env=Path(p208['replacement']).read_text()
def body(t,start,end):
 return t[t.index(start):t.index(end)]
assert body(orig_env,'const GROUND_SHAS=','const TREES=')==body(overlay_env,'const GROUND_SHAS=','const TREES=')
assert body(orig_env,'func _normal(role:String)','func _walk(')==body(overlay_env,'func _normal(role:String)','func _walk(')
assert body(orig_env,'func _current(v,c:Vector2i)','func _r200_restore(')==body(overlay_env,'func _current(v,c:Vector2i)','func _r200_restore(')
for rel,row in p207['changed_source'].items():add(rel,W/'vc-r207-native-opening-woodland-verges-prep'/rel,row['before'],row['after'])
# Existing export filter includes native-r96 *.bin + *.json and all resources; add only R205 source/CC0 docs.
t=(P/'export_presets.cfg').read_text();anchor='art/native-r96-forest/*.bin,art/native-r96-forest/*.json,'
assert t.count(anchor)==1 and 'art/native-r205-woodlot/' not in t and 'export_filter="all_resources"' in t
gen=D/'export_presets.cfg';gen.write_text(t.replace(anchor,anchor+'art/native-r205-woodlot/*.json,',1))
add('export_presets.cfg',gen,old['export_presets.cfg'],sha(gen))
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
assert {k:v for k,v in target.items() if k.startswith('.godot/imported/')}==oi
for name,data in [('expected-pre-import-full-files',target),('expected-source-files',ts),('expected-import-files',oi)]:dump(D/(name+'.json'),data)
# Exact importer path convention already proved for existing R204 GLB.
prefix=Path(glb['destination']).with_suffix('').as_posix()
images={prefix+'_'+row['name']+'.png':row for row in cv['textureTopMipDecode']}
src_add=set(images)|{x+'.import' for x in images}|{glb['destination']+'.import'}
def imported_prefix(rel):return '.godot/imported/'+Path(rel).name+'-'+hashlib.md5(('res://'+rel).encode()).hexdigest()
new_import={imported_prefix(glb['destination'])+'.scn',imported_prefix(glb['destination'])+'.md5'}
for path in images:new_import|={imported_prefix(path)+'.ctex',imported_prefix(path)+'.md5'}
assert len(src_add)==7 and len(new_import)==8
assert not (src_add&set(ts)) and not (new_import&set(oi))
meta={'schema':'vc-r211-source-only-authentic-stump-bark-integration/1','actual_base_import':True,'actual_new_import':False,'new_runtime':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_full_files_sha256':bi['full_files_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'new_immutable_raw':raw,'actual_new_raw_bytes':sum(v['bytes'] for v in raw.values()),'actual_new_source_asset_and_credit_bytes':sum(v['bytes'] for v in changes.values() if v['before'] is None),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_source_count':len(ts),'expected_pre_import_full_count':len(target),'expected_pre_import_import_count':len(oi),'expected_postimport_source_additions':sorted(src_add),'expected_postimport_import_additions':sorted(new_import),'expected_extracted_png_decoded_rgba':images,'expected_new_uid_sidecars':[],'expected_new_import_uid_records':4,'expected_postimport_source_count':len(ts)+len(src_add),'expected_postimport_import_count':len(oi)+len(new_import),'future_import_note':'Exact 4.6.3 importer names and 7 source sidecars /8 cache entries predicted by existing importer naming; actual output required, no invented UID. All 788 old imports/source retained, new extracted pixels must match actual conversion receipt. Actual imported resource dimensions and path identity still need native runtime. R207 exact two disjoint helper changes included; all original guard pins verified against R204, R208 forwarded R82 guard only after exact ground shader-pin, native binding function and current/fog/near geometry code equality checks.','scope':'R207 bounded real verge composition; R205 authentic exact existing paid stump prop; R208 actual original 512x1024/256x1024 bark normals; no unrelated geometry/physics/input/stock/fog changes. Original stump map dimensions 1024/320/128, no claim 2K or actual pixel improvement. Source and preparation only.'}
dump(D/'source-receipt.json',meta);print(sha(D/'source-receipt.json'),meta['actual_new_raw_bytes'],len(changes),len(ts),len(target))
