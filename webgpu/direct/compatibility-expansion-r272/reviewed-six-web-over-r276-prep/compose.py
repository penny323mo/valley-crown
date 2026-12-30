#!/usr/bin/env python3
"""Source-only exact R276 composition. No import/export/runtime/deploy."""
import hashlib,json,difflib,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent;R=W/'vc-r272-private-balanced-six-web-prep';B=W/'vc-r276-integrated-private-source';P=B/'project';Q=W/'vc-r276-integrated-horse-web-understory-prep'
def chk(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 chk(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def rep(x,a,b):
 chk(x.count(a)==1,'unique source edit '+a[:100]);return x.replace(a,b)
r272=load(R/'source-receipt.json','00bd051fc65f834b8b7d56be324393313c113ed6022b1e68f705e422cafa9b2e');r276=load(Q/'source-receipt.json','47e8377f781aeffdacb444bd5a6e472a61fb3435fd81cfd935c8f56fca0b1c90')
a276=load(B/'actual-import-receipt.json','d0d20b0481164890a7f1a91ac210a8dcdde55635eaf937e8b85ffc55eb46b953');s276=load(B/'source-receipt.json','c115a834f776ff2f4c2448fd7348422d8c5e2f70895f3a49a7d9699931fbb353')
chk(a276['actual_import_exit']==0 and a276['changed_imports']=={} and a276['shared_mutable_inode_count']==0 and a276['candidate_overlay_receipt_sha256']==sha(Q/'source-receipt.json') and a276['source_receipt_sha256']==sha(B/'source-receipt.json'),'R276 actual closure')
src=load(B/'actual-source-files.json',a276['source_files_sha256']);imp=load(B/'actual-import-files.json',a276['import_files_sha256']);full=load(B/'actual-full-files.json',a276['full_files_sha256'])
chk(len(src)==2626 and len(imp)==806 and len(full)==3522 and src=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imp=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'R276 exact ledgers')
chk(src==load(Q/'expected-source-files.json',r276['expected_source_files_sha256']) and imp==load(Q/'expected-import-files.json',r276['expected_import_files_sha256']),'actual R276 expected source/import exact')
manifest='candidate-layout-balanced-r218.json';chk(src[manifest]==sha(P/manifest)=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf','R218 actual original raw exact')
patches={}
for k,v in r272['exact_source_changes'].items():
 chk(src[k]==v['before']==sha(P/k) and v['after']==sha(R/k),'R272 same actual R276 source '+k)
 patches[k]=(R/k).read_text()
# Crucial export omission: R276 all_resources cannot be relied on to pack raw JSON.
k='export_presets.cfg';s=(P/k).read_text();chk(src[k]==sha(P/k) and 'candidate-layout-balanced-r218.json' not in s,'actual export missing raw R218');patches[k]=rep(s,'candidate-layout-balanced-r102.json,','candidate-layout-balanced-r102.json,candidate-layout-balanced-r218.json,')
# Bind a completed release to the current router epoch and all actual release booleans.
k='frontier_r46_parallel_fronts_view.gd';s=patches[k]
s=rep(s,'\treturn r272_hold_model==0 and r272_route_release.get("actual_model_instance","")==str(sim.get_instance_id()) and r272_route_release.get("actual_tick_zero_at_router_release",false)', '\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\treturn is_instance_valid(router) and router.r272_private_six_requested() and not router.pending and router.current_count==6 and r272_hold_model==0 and r272_route_release.get("actual_model_instance","")==str(sim.get_instance_id()) and r272_route_release.get("actual_router_epoch",-1)==router.r122_route_epoch and r272_route_release.get("actual_tick_zero_at_router_release",false) and r272_route_release.get("actual_process_off_before_release",false) and r272_route_release.get("actual_gui_held_before_release",false) and r272_route_release.get("actual_unhandled_input_held_before_release",false) and r272_route_release.get("actual_process_running",false) and r272_route_release.get("actual_input_released",false)')
# For a return rejection, no dead standalone six title on private Web. Keep existing real pause/debrief; user can retry.
s=rep(s,'\t\tif not _r122_return_to_shared_title():_show_lab_menu()', '\t\tif not _r122_return_to_shared_title():\n\t\t\tif OS.has_feature("web") and ParallelScope.Model.r272_web_requested():\n\t\t\t\tif is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="返回主選單未能核對｜仍在暫停"\n\t\t\telse:_show_lab_menu()')
s=rep(s,'\tif _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():_show_lab_menu()', '\tif _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():\n\t\t# Web direct six restarts are intentionally prohibited. Preserve the\n\t\t# genuine end-state rather than dropping into an unusable standalone title.\n\t\tif not (OS.has_feature("web") and ParallelScope.Model.r272_web_requested()):_show_lab_menu()')
patches[k]=s
# Actual scene-change errors: report on the existing active pause UI if any and do not pretend return happened.
k='frontier_r121_native_match_router.gd';s=patches[k]
s=rep(s,'\t\tif is_instance_valid(v) and is_instance_valid(v.lab_status):v.lab_status.text="返回主選單失敗"','\t\tif is_instance_valid(v) and is_instance_valid(v.lab_status):v.lab_status.text="返回主選單失敗"\n\t\tif r272_private_six_requested() and current_count==6 and _exact_view(v,R272_BALANCED_WEB_ROW) and is_instance_valid(v.pause_ui) and is_instance_valid(v.pause_ui.mode_label):v.pause_ui.mode_label.text="返回主選單失敗｜請重試"')
patches[k]=s
# Receipt includes exact current bytes and reversible patch. Only intended paths.
changes={}
for k,s in patches.items():
 old=P/k;new=D/k;new.write_text(s)
 patch=D/(k+'.patch');patch.write_text(''.join(difflib.unified_diff(old.read_text().splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
 for args,path,expected in [([],old,new),(['-R'],new,old)]:
  actual=subprocess.run(['patch','--batch','--fuzz=0','--silent',*args,'--output','-','--input',str(patch),str(path)],capture_output=True,check=True).stdout
  chk(actual==expected.read_bytes(),'exact patch and inverse '+k)
 changes[k]={'before':sha(old),'after':sha(new),'from':str(new.relative_to(W)),'bytes':new.stat().st_size,'patch_sha256':sha(patch),'exact_forward_inverse_restores_actual_r276':True}
newsrc=src|{k:v['after'] for k,v in changes.items()};newfull=full|{k:v['after'] for k,v in changes.items()}
for name,d in [('source',newsrc),('import',imp),('pre-import-full',newfull)]:dump(D/('expected-'+name+'-files.json'),d)
chk(len(changes)==7 and len(newsrc)==2626 and len(imp)==806 and len(newfull)==3522,'exact expected scope')
dump(D/'source-receipt.json',{'schema':'vc-r272-reviewed-balanced-six-web-r276-source-only/1','source_only':True,'public':False,'actual_runtime':False,'actual_import':False,'actual_export':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':sha(B/'actual-source-files.json'),'base_import_files_sha256':sha(B/'actual-import-files.json'),'base_full_files_sha256':sha(B/'actual-full-files.json'),'component_receipt_pins':{str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',Q/'source-receipt.json']},'changed_source':changes,'new_immutable_raw':{},'new_sidecars':[],'new_imports':[],'expected_source_count':2626,'expected_import_count':806,'expected_full_count':3522,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'default_private_web_admitted':[2,4],'default_native_admitted':[2,4,6],'six_web_only_argument':'--r272-private-six-balanced-web','exact_r218_raw_manifest':{manifest:sha(P/manifest)},'source_review_findings':['Missing R218 raw JSON in original Web export include_filter would reject route before title admission; add exact manifest only.','Confirm mounted native six model, five bots, six keeps and real fog at tick0 before processing, GUI and unhandled release. Inheritance reviewed: synchronous build, no _input/_physics_process/_shortcut_input route in exact six superclass chain; native background pause can hold gameplay safely.','Completed gate now checks current route epoch and all recorded actual release booleans; Web return failure retains actual paused/end match rather than standalone blocked direct-six title.','Normal Web 2/4 remains; no change to rule, costs, 2/4 geometry, AI, save policy, horse/understory source or imported image assets.']})
print('R272_REVIEWED_R276_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(newsrc),len(imp),len(newfull))
