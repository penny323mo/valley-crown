import json,hashlib,os
from pathlib import Path
B=Path('../vc-r169-integrated-production-ridge-ai-private-source');P=B/'project'
H=Path('../vc-r170-prep/steel-helmet');Y=Path('../vc-r171-native-satellite-berry-prep');O=Path('overlay');O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def emit(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');return sha(p)
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
base=js(B/'actual-source-files.json');full=js(B/'actual-full-files.json');imp=js(B/'actual-import-files.json')
assert sha(B/'actual-source-files.json')=='fb2efc9f016976a6a0f52f9e9d4d2d38e9930e6b73714ba6b6610db1818763ec'
assert sha(B/'actual-import-files.json')=='3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b'
assert sha(H/'overlay-receipt.json')=='410443b0a22d64d1d90485f59a49cd61c2dc486362bdfe743279be32c312ff72'
assert sha(Y/'source-overlay-receipt.json')=='1f2957d1'+sha(Y/'source-overlay-receipt.json')[8:]
h=js(H/'overlay-receipt.json');y=js(Y/'source-overlay-receipt.json')
patch={}
def materialize(k,path):
 old=base.get(k)
 dest=O/k;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():os.link(path,dest)
 assert sha(path)==sha(dest)
 patch[k]={'before':old,'after':sha(dest)}
for row in h['overlay_files']:
 k=row['path']
 assert sha(H/'overlay'/k)==row['sha256']
 if k=='export_presets.cfg':continue
 assert base.get(k)==row['base_sha256']
 if row['base_sha256'] is not None:assert sha(P/k)==row['base_sha256']
 materialize(k,H/'overlay'/k)
for k,v in y['guard_pins'].items():assert base[k]==v and sha(P/k)==v
# Reapply preset insertion to exact R169, never overwrite existing new filters.
k='export_presets.cfg'; assert sha(P/k)==base[k]
s=(P/k).read_text();s2=rep(s,'include_filter="art/native-r145-woven/','include_filter="art/native-r170-helmet/*.bin,art/native-r170-helmet/*.md,art/native-r170-helmet/*.json,art/native-r145-woven/')
assert s2.replace('art/native-r170-helmet/*.bin,art/native-r170-helmet/*.md,art/native-r170-helmet/*.json,','',1)==s
(O/k).write_text(s2);patch[k]={'before':base[k],'after':sha(O/k),'scope':'only prepend exact R170 raw credits/asset filters; preserve all newer R169 filters'}
# R171 exact newer view replay and exact reverse verification.
k='frontier_r51_spacing_view.gd';assert sha(P/k)==base[k]
s=(P/k).read_text();s2=s
hooks=[
 ('var r122_ore=R122Ore.new()','var r122_ore=R122Ore.new()\nconst R171Berry=preload("res://frontier_r171_native_satellite_berry.gd")\nvar r171_berry=R171Berry.new()'),
 ('result["native_original_ore_detail"]=r122_ore.receipt(self)','result["native_original_ore_detail"]=r122_ore.receipt(self)\n\t\tresult["native_current_satellite_berry"]=r171_berry.receipt(self)'),
 ('r122_ore.tick(self)','r122_ore.tick(self)\n\tr171_berry.tick(self)'),
 ('r122_ore.reset()','r122_ore.reset()\n\tr171_berry.reset()')]
for a,b in hooks:s2=rep(s2,a,b)
reversed=s2
for a,b in reversed_hooks if False else hooks[::-1]:reversed=rep(reversed,b,a)
assert reversed==s
(O/k).write_text(s2);patch[k]={'before':base[k],'after':sha(O/k),'scope':'only exact four R171 additive anchors; reverse equality actual R169 source bytes'}
k='frontier_r171_native_satellite_berry.gd';assert base.get(k)==None and sha(Y/k)==y['new_source'][k]
materialize(k,Y/k)
assert len(patch)==13
for k,row in patch.items():
 assert full.get(k)==row['before'] and base.get(k)==row['before'] and sha(O/k)==row['after']
expected={**base,**{k:v['after'] for k,v in patch.items()}}
exfull={**full,**{k:v['after'] for k,v in patch.items()}}
r={'schema':'vc-r175-source-only-helmet-berry-integrated/1','base':str(P.resolve()),'base_actual_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_actual_source_files_sha256':sha(B/'actual-source-files.json'),'base_actual_import_files_sha256':sha(B/'actual-import-files.json'),'base_actual_full_files_sha256':sha(B/'actual-full-files.json'),'r170_overlay_receipt_sha256':sha(H/'overlay-receipt.json'),'r171_source_receipt_sha256':sha(Y/'source-overlay-receipt.json'),'r171_guard_pins_unchanged':y['guard_pins'],'r171_four_additive_hooks_reverse_equality':True,'r170_preset_reverse_equality':True,'source_count_preimport':len(expected),'import_count_preimport':len(imp),'full_count_preimport':len(exfull),'expected_source_files_sha256':emit(Path('expected-source-files.json'),expected),'expected_import_files_sha256':emit(Path('expected-import-files.json'),imp),'expected_pre_import_full_files_sha256':emit(Path('expected-pre-import-full-files.json'),exfull),'changed_source':patch,'allowed_new_uid_after_actual_import':['frontier_r170_native_helmet.gd.uid','frontier_r170_helmet_detail.gdshader.uid','frontier_r171_native_satellite_berry.gd.uid'],'no_other_source_change':True,'actual_materialized':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'public':False,'r174_pending_not_integrated':True}
print('expected',r['source_count_preimport'],r['import_count_preimport'],r['full_count_preimport'])
emit(Path('receipt.json'),r)
