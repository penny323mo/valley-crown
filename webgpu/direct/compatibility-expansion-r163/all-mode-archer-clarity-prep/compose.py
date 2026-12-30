from pathlib import Path
import json,hashlib,shutil
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent;O=D/'overlay';O.mkdir(exist_ok=True)
B=W/'vc-r162-all-mode-integrated-source-prep';C=W/'vc-r161-native-clarity-prep';A=W/'vc-r159-prep/archer-native-wool'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
b=read(B/'receipt.json','3909ef0308430aac079d38f1be935f16802e5fa3bc1f164f89e69be6d712240d')
c=read(C/'source-overlay-receipt.json','d0d7b28609b885d15fc9a353f007cf5b52fdfefd965960cc281d38d2fe68a3a0')
a=read(A/'source-receipt.json','3a92a9ee358222e3ef7d663abf33a3b1259b9aea667bbd2803c49337f53cc298')
source=read(B/'expected-source-files.json',b['expected_source_sha256']);full=read(B/'expected-pre-import-full-files.json',b['expected_pre_import_full_sha256']);imports=read(B/'expected-import-files.json',b['expected_import_sha256'])
for n,h in {**a['exact_source_assets'],**a['raw_2k_hashes']}.items():assert source[n]==h,n
n='frontier_r51_spacing_view.gd';p=B/'overlay'/n
assert sha(p)==source[n]
s=p.read_text()
view_before=s
def sub(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1)
quality=[
('const R126_SSAA_MAX_RENDER_PIXELS:=850000','const R126_SSAA_MAX_RENDER_PIXELS:=850000\nconst R161NativeQuality=preload("res://frontier_r161_native_render_quality.gd")\nvar r161_high_requested:=true'),
('''	if not _r126_quality_enabled() or not SpacingScope.active_view(self) or r126_quality_manual:return
	var backing:=_r126_actual_canvas_backing()
	if backing==Vector2i.ZERO:return''','''	if not _r126_quality_enabled() or not SpacingScope.active_view(self):return
	var backing:=_r126_actual_canvas_backing()
	if backing==Vector2i.ZERO:return
	if R161NativeQuality.enabled():
		r126_quality_receipt=R161NativeQuality.apply(self,backing,r161_high_requested)
		return
	if r126_quality_manual:return'''),
('''func toggle_realm_render_quality():
	var before:float=get_viewport().scaling_3d_scale''','''func toggle_realm_render_quality():
	if R161NativeQuality.enabled() and _r126_quality_enabled():
		if not SpacingScope.active_view(self) or not match_paused or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.quality_button) or sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return
		r161_high_requested=not r161_high_requested;r126_quality_manual=true
		_r126_apply_default_render_quality()
		return
	var before:float=get_viewport().scaling_3d_scale'''),
('r126_quality_manual=false;r126_quality_receipt.clear();realm_high_quality=false','r126_quality_manual=false;r161_high_requested=true;r126_quality_receipt.clear();realm_high_quality=false')]
# Independently reproduce exact R161 on its own prior base before contextual replay.
old=W/'vc-r160-integrated-product-slate-source-prep/overlay'/n;assert sha(old)==c['r160_view_base_sha256']
verify=old.read_text()
for x,y in quality:
 assert verify.count(x)==1;verify=verify.replace(x,y,1)
assert hashlib.sha256(verify.encode()).hexdigest()==c['files'][n]
for x,y in quality:sub(x,y)
hooks=read(A/'view-hooks.json',a['view_hooks_sha256'])
verify=old.read_text()
for x in hooks['hooks']:
 assert verify.count(x['anchor'])==1;verify=verify.replace(x['anchor'],x['replacement'],1)
assert hashlib.sha256(verify.encode()).hexdigest()==hooks['expected_r156_plus_r159_view_sha256']
for x in hooks['hooks']:sub(x['anchor'],x['replacement'])
for x in ['r158_start_selected','r148_request_continue','r147_','result["route_epoch"]','result["r158_title_modes"]']:assert view_before.count(x)==s.count(x)>0,x
(O/n).write_text(s)
rows={n:{'before':source[n],'after':sha(O/n)}}
for n,h in {**a['overlay_files'],'frontier_r161_native_render_quality.gd':c['files']['frontier_r161_native_render_quality.gd']}.items():
 p=A/'overlay'/n if n in a['overlay_files'] else C/n
 assert n not in source and sha(p)==h
 shutil.copyfile(p,O/n);rows[n]={'before':None,'after':h}
assert len(rows)==4
new={**source,**{n:x['after'] for n,x in rows.items()}};newfull={**full,**{n:x['after'] for n,x in rows.items()}}
assert len(new)==2491 and len(newfull)==3366
for n,x in [('expected-source-files.json',new),('expected-pre-import-full-files.json',newfull),('expected-import-files.json',imports)]:save(D/n,x)
shutil.copyfile(C/'r161-canvas-budget.mjs',D/'r161-canvas-budget.mjs');assert sha(D/'r161-canvas-budget.mjs')==c['files']['r161-canvas-budget.mjs']
save(D/'receipt.json',{'schema':'vc-r163-all-mode-private-archer-clarity-source-only/1','base_R162_receipt_sha256':sha(B/'receipt.json'),'R159_receipt_sha256':sha(A/'source-receipt.json'),'R161_receipt_sha256':sha(C/'source-overlay-receipt.json'),'overlay':rows,'expected_source_count':len(new),'expected_source_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_count':len(newfull),'expected_pre_import_full_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_count':len(imports),'expected_import_sha256':sha(D/'expected-import-files.json'),'private_native_admitted':[2,4,6],'web_admitted':[4],'private_flags':['--r126-native-quality-private','--r161-native-clarity-private','--r159-archer-wool-private'],'future_web_runtime_not_part_of_native_source_ledger':{'file':'r161-canvas-budget.mjs','sha256':sha(D/'r161-canvas-budget.mjs'),'contract':c['web_boot_contract']},'actual_runtime':False,'actual_import':False,'actual_browser':False,'public':False})
print('R163',sha(D/'receipt.json'),len(new),len(newfull))
