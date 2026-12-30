"""Read-only source rebase; generate title/view overlays only, no project copy."""
from pathlib import Path
import json,hashlib,difflib
D=Path(__file__).resolve().parent; W=D.parent
def h(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def exactly(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b,1)
old_direct='\ttitle_new.pressed.connect(request_lab_new.bind(4,true))'
old_modal='''	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null and router.admitted_rows().size()>=2:
		title_new.name="OpenMatchSelector"
		title_new.text="選擇戰場"
		title_art.mode_name.text="單人戰局 · 選擇戰場"
		title_art.mode_meta.text="原生即時戰略 · 電腦對手"
		title_new.pressed.connect(_r122_open_match_selector.bind(title_art,router))
	else:title_new.pressed.connect(request_lab_new.bind(4,true))'''
new_click='\ttitle_new.pressed.connect(title_art.r158_start_selected)'
anchor='\t# Genuine native current material and HUD geometry readback, read-only.'
new_read='''	if title_active and is_instance_valid(r118_title_records):
		var native_title=r118_title_records.get_parent()
		if is_instance_valid(native_title) and native_title.get_script()==R118RecordsTitle:
			result["r158_title_modes"]=native_title.r158_mode_receipt()
'''
def rebase_view(s):
 # Standalone R143/R148 direct callback or prior existing combined modal route.
 assert (s.count(old_direct),s.count(old_modal)) in [(1,0),(0,1)]
 s=exactly(s,old_direct if old_direct in s else old_modal,new_click)
 s=exactly(s,anchor,new_read+anchor)
 return s
def write_overlay(dest,base,view_pin):
 assert h(base)==view_pin
 before=base.read_text();after=rebase_view(before)
 dest.mkdir(exist_ok=True)
 n='frontier_r51_spacing_view.gd'
 (dest/n).write_text(after)
 (dest/(n+'.patch')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+n,tofile='b/'+n)))
 return {'base_view_sha256':h(base),'view_sha256':h(dest/n),'patch_sha256':h(dest/(n+'.patch'))}
def main():
 canon=W/'vc-r143-four-chainmail-ridge-private-source'
 assert h(canon/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
 assert h(canon/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
 base=canon/'project/frontier_r122_cinematic_direct_title.gd'
 assert h(base)=='7160fb94ea24513139b1dc6a22a8594ebcd49758fbc824cdcb0a3273cbe1938c'
 p=W/'vc-r138-combined-web-fresh-postcapture-actual/receipt.json';assert h(p)=='9fa1f54428e6af7e7c3589012e7faf1ae08872d5d4f2182bbd2cd923cd784d20'
 r=json.loads(p.read_text());assert r['verdict']=='PASS' and r['actual_route_opening_pass'] and r['actual_screenshots_pass'] and r['opening_only'] and r['private'] and not r['public']
 r148=W/'vc-r148-private-native-continue-prep/forward-merged'
 assert h(r148/'source-receipt.json')=='e6e1bb7d4334f6bab12f0387a0739bc7c3556471f9d8846f2fff9f0cff06db1a'
 assert h(r148/'frontier_r51_spacing_view.gd')=='5fd58d1314def46ca18467d950d2e752f6147fb3e2e9c5b2393fa045a76890e3'
 variants={}
 variants['r143_standalone']=write_overlay(D/'r143-standalone',canon/'project/frontier_r51_spacing_view.gd','ed1d09b645296535cfeaeca02075d7277c56be7ed3db91160455679816a9154b')
 variants['r148_forward']=write_overlay(D/'r148-forward',r148/'frontier_r51_spacing_view.gd','5fd58d1314def46ca18467d950d2e752f6147fb3e2e9c5b2393fa045a76890e3')
 # Combined route existing selector source: exact previous actual private
 # native route artifact; demonstrate the same replacement without changing
 # router, autoload, admission or any non-title hook. Not full product base.
 combined=W/'vc-r144-six-hd-paid-growth-native-actual/project/frontier_r51_spacing_view.gd'
 variants['r144_combined_modal_compatibility']=write_overlay(D/'r144-combined-modal-compatibility',combined,h(combined))
 changes={'frontier_r122_cinematic_direct_title.gd':{'before':h(base),'after':h(D/'frontier_r122_cinematic_direct_title.gd')},'frontier_r158_native_title_modes.gd':{'before':None,'after':h(D/'frontier_r158_native_title_modes.gd')}}
 n='frontier_r122_cinematic_direct_title.gd'
 (D/(n+'.patch')).write_text(''.join(difflib.unified_diff(base.read_text().splitlines(True),(D/n).read_text().splitlines(True),fromfile='a/'+n,tofile='b/'+n)))
 manifests={}
 for key,source in [('r143_standalone',canon/'actual-source-files.json'),('r148_forward',r148/'expected-pre-import-source-files.json')]:
  files=json.loads(source.read_text());assert files['frontier_r51_spacing_view.gd']==variants[key]['base_view_sha256']
  assert files[n]==changes[n]['before'] and 'frontier_r158_native_title_modes.gd' not in files
  files[n]=changes[n]['after'];files['frontier_r158_native_title_modes.gd']=changes['frontier_r158_native_title_modes.gd']['after'];files['frontier_r51_spacing_view.gd']=variants[key]['view_sha256']
  dest=D/(key+'-expected-pre-import-source-files.json');dest.write_text(json.dumps(files,indent=2,sort_keys=True)+'\n')
  manifests[key]={'source_count':len(files),'sha256':h(dest)}
 rec={'schema':'vc-r158-native-direct-mode-title-source-only/1','source_only':True,'actual_runtime':False,'actual_parser':False,'actual_browser':False,'actual_new_title_admitted':False,'public':False,'public_web_admission_changed':False,'router_source_or_autoload_changed':False,'base_r143_source_receipt_sha256':h(canon/'source-receipt.json'),'base_r143_actual_import_sha256':h(canon/'actual-import-receipt.json'),'prior_r138_actual_private_opening_receipt_sha256':h(p),'prior_r138_opening_only':True,'r148_forward_source_receipt_sha256':h(r148/'source-receipt.json'),'changes':changes,'view_variants':variants,'expected_pre_import_manifests':manifests,'default_count':4,'only_current_router_admitted_alternates':True,'new_mode_ui_has_no_simulation_or_storage_authority':True,'prior_r148_save_and_continue_scripts_untouched':True}
 f=D/'source-receipt.json';f.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(h(f))
if __name__=='__main__':main()
