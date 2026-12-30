from pathlib import Path
import json,hashlib,difflib,subprocess,re
W=Path('.'); D=W/'vc-r299-six-woodland-packed-source-auth-prep'; A=W/'vc-r294-integrated-private-source'; P=A/'project'/'frontier_r293_six_woodland.gd'; E=W/'vc-r294-split-native-only-export'; R=W/'vc-r297-six-native-dispatch-browser-proof/receipt.json'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='8745a2014ec5ed7ec18074aff22c46d8ba20ae86745326bf4e2b68782c42f1d7'
assert sha(A/'actual-import-receipt.json')=='97874b234a436e5bd4def83e13eadc613378664ec658cd13fe32acae89bf673f'
assert sha(E/'export-receipt.json')=='f32e5860d9f843c24119e0d7abb6813325a597b610105f56219546f10caa4976'
rbytes=R.read_bytes(); rsha=hashlib.sha256(rbytes).hexdigest();e=json.loads((E/'export-receipt.json').read_text()); r=json.loads(rbytes)
assert r['export_sha256']==sha(E/'export-receipt.json')
actual=r['receipts']['actual_current_six_base_after_terrain_hold']['n']['r293_native_woodland']
assert actual['source_state']=='species' and actual['source_error']=='exact existing beech source held species' and actual['actual_current_groves']==[]
raw='art/native-r96-forest/tevy-european-beech-lod2-standard.glb'; raw_sha=sha(A/'project'/raw)
assert raw_sha=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f'
log=(E/'export.log').read_text(); stored=lambda k: re.search(r'Storing File: res://'+re.escape(k)+r'\x1b',log) is not None
assert not stored(raw)
auth=[]; imports={}
for key,row in sorted(e['audit']['runtime_remaps'].items()):
 if key.startswith(raw.removesuffix('.glb')) and 'beech' in key:
  assert stored(key)
  auth.append({'path':'res://'+key,'sha':row['remap_sha256']})
  for k,v in row['packed_imports'].items():
   assert stored(k) and sha(A/'project'/k)==v
   auth.append({'path':'res://'+k,'sha':v});imports[k]=v
assert len(auth)==10 and len(imports)==5
for q in ['beech-leaf-rgba8-full-mips.bin','beech-bark-high-source-mips.bin','beech-bark-normal-original-mips.bin']:assert stored('art/native-r96-forest/'+q)
old=P.read_text()
insert='''# R299: Godot Web exports imported GLB as an exact PackedScene + remap,
# not an original GLB byte stream. Actual R294 packed audit pins include
# the four original imported material dependencies. Native still requires
# the original authored GLB SHA. No raw alias or new asset.
const R299_WEB_PACKED_AUTH:Array[Dictionary]=[
'''+''.join('\t'+json.dumps(x,separators=(',',':'))+',\n' for x in auth)+''']
var r299_auth_index:int=0
var r299_verified_packed:Dictionary={}
var r299_native_raw_verified:=false

func _r299_auth_source_step()->bool:
	# One authenticated file per staged frame; only exact packed paths.
	if not OS.has_feature("web"):
		r299_native_raw_verified=FileAccess.file_exists(TREES.beech.path) and FileAccess.get_sha256(TREES.beech.path)==TREES.beech.sha
		return r299_native_raw_verified
	if r299_auth_index>=R299_WEB_PACKED_AUTH.size():return false
	var pin:Dictionary=R299_WEB_PACKED_AUTH[r299_auth_index]
	if not FileAccess.file_exists(pin.path) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
	r299_verified_packed[pin.path]=pin.sha
	r299_auth_index+=1
	return true

func _r299_source_authenticated()->bool:
	return r299_verified_packed.size()==R299_WEB_PACKED_AUTH.size() if OS.has_feature("web") else r299_native_raw_verified

'''
marker='func _r293_scope(v)->bool:'; assert old.count(marker)==1
new=old.replace(marker,insert+marker)
new=new.replace('r293_index=0;r293_stage="compressed";r293_ready=false;r293_error="";r293_source_hull.clear()','r293_index=0;r293_stage="compressed";r293_ready=false;r293_error="";r293_source_hull.clear()\n\tr299_auth_index=0;r299_verified_packed.clear();r299_native_raw_verified=false')
oldbranch='''	if r293_stage=="species":
		ok=FileAccess.get_sha256(TREES.beech.path)==TREES.beech.sha and _r113_load_one_species("beech")
		if ok:ok=_r293_prepare_source_hull()
		if ok:r293_ready=true'''
newbranch='''	if r293_stage=="species_auth":
		label="species_auth:"+R299_WEB_PACKED_AUTH[r299_auth_index].path if OS.has_feature("web") and r299_auth_index<R299_WEB_PACKED_AUTH.size() else "species_auth:native_raw"
		ok=_r299_auth_source_step()
		if ok and _r299_source_authenticated():r293_stage="species"
	elif r293_stage=="species":
		ok=_r299_source_authenticated() and _r113_load_one_species("beech")
		if not ok:label="species_material:"+forest_error
		if ok:
			ok=_r293_prepare_source_hull()
			if not ok:label="species_source_hull"
		if ok:r293_ready=true'''
assert new.count(oldbranch)==1; new=new.replace(oldbranch,newbranch)
assert new.count('r293_stage="species" if r293_index==R293_LOAD_ORDER.size() else "compressed"')==1
new=new.replace('r293_stage="species" if r293_index==R293_LOAD_ORDER.size() else "compressed"','r293_stage="species_auth" if r293_index==R293_LOAD_ORDER.size() else "compressed"')
oldfield='"actual_source_mesh_sha256":TREES.beech.sha if r293_ready else "",'
newfield=oldfield+'"r299_source_auth_mode":("packed_import_and_remap_chain" if OS.has_feature("web") else "native_original_glb") if _r299_source_authenticated() else "", "r299_original_authored_glb_sha256":TREES.beech.sha if _r299_source_authenticated() else "", "r299_actual_raw_glb_verified":r299_native_raw_verified,"r299_actual_verified_packed_paths":r299_verified_packed.duplicate(), "r299_web_raw_glb_verified":false,'
assert new.count(oldfield)==1;new=new.replace(oldfield,newfield)
out=D/P.name;out.write_text(new)
for tag,a,b,pre,post in [('forward',old,new,P,out),('inverse',new,old,out,P)]:
 q=D/f'r299-{tag}.patch';q.write_text(''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/rebuild/'+P.name,tofile='b/rebuild/'+P.name)))
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
receipt={'schema':'vc-r299-six-woodland-packed-import-auth-source-only/1','actual_r294_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'actual_r294_export_receipt_sha256':sha(E/'export-receipt.json'),'actual_r294_export_log_sha256':sha(E/'export.log'),'actual_r297_receipt_sha256':rsha,'r297_actual_woodland_hold':actual,'source_path':'rebuild/'+P.name,'before_sha256':sha(P),'after_sha256':sha(out),'forward_sha256':sha(D/'r299-forward.patch'),'inverse_sha256':sha(D/'r299-inverse.patch'),'exact_forward_inverse':True,'original_authored_glb_path':raw,'original_authored_glb_sha256':raw_sha,'actual_raw_glb_packed':False,'actual_packed_remaps_and_imported_dependencies':auth,'actual_original_import_binary_hashes_equal_packed':imports,'actual_raw_mip_archive_paths_packed':True,'actual_native_raw_auth_preserved':True,'actual_runtime_import_auth_not_yet_proven':True,'new_raw_assets':0,'new_imports':0,'export_filter_change':False,'reason':'Actual Web export intentionally remaps imported GLB to PackedScene; raw file SHA check cannot pass. Exact packed scene, remap and all four material dependency files hash-checked, native still raw original SHA; existing authored original leaf/bark/normal raw+mip, material shape and hull checks unchanged. No unsupported original Web raw digest claim.','actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('R299_SOURCE',sha(D/'receipt.json'),sha(P),sha(out),len(auth),rsha)
