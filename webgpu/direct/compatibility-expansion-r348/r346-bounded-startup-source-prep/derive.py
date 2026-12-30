#!/usr/bin/env python3
"""Read exact R346 and produce source-only separate native startup timing + honest boot progress overlay; no engine or network."""
from pathlib import Path
import hashlib,json,re,difflib,subprocess,sys,importlib.util
D=Path(__file__).resolve().parent;W=D.parent;S=W/'vc-r346-integrated-private-source';PREP=W/'vc-r346-split-private-six-web-prep';R342=W/'vc-r342-six-house-roof-browser-proof/receipt.json';ADOPT=W/'vc-r237-split-private-output-prep/known_r179_patch.py'
IMPORT='7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415';RECEIPT342='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9';BOOT='f8ab3d3455fae97b362d7f7ef4e5e2c73ba2bcc01fd59a94a1e53a35869cd78e';PINS={'frontier_r46_parallel_fronts_view.gd':'f398a46fcc10f9769dd1224ed5b993cff49051afb07604ce5c6987b0f3bedd96','frontier_r121_native_match_router.gd':'9cd453e73142756c2faa635d518a0b8ac492f7e3ed97f08a2df63d339e3835ea'}
def need(v,msg):
 if not v:raise RuntimeError('HOLD '+msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_text())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),'fresh source output');p.write_text(b if isinstance(b,str) else json.dumps(b,sort_keys=True,indent=2)+'\n')
def rep(s,a,b):need(s.count(a)==1,'exact unique anchor '+a[:100]);return s.replace(a,b,1)
def metrics():
 need(sha(R342)==RECEIPT342,'exact raw R342 browser receipt');j=get(R342);rr=j['receipts'];start=rr['start_six_events']['events'][-1];need(start['type']=='pointerup' and start['trusted'] and start['domHit'],'actual native trusted start event')
 hub=rr['actual_native_hub_default_four'];active=rr['actual_six_native_active'];raster=rr['actual_immediate_six_opening_raster_bracket'];later=rr['actual_later_art_before'];start_ms=start['at'];need(hub['boot']['booted'] and hub['boot']['actualPackAdoption']['actualSameBackingBuffer'] and not hub['boot']['actualPackAdoption']['actualHeapOrRSSMeasured'] and active['r']['actual_route_release']['actual_input_released'] and raster['r']['tick']>=active['r']['tick'],'actual route and adoption identity')
 return {'actual_full_harness_elapsed_seconds':j['elapsed_seconds'],'actual_first_observed_native_ready_hub_browser_ms':hub['now'],'actual_trusted_six_start_pointerup_browser_ms':start_ms,'actual_first_observed_six_ready_browser_ms':active['now'],'actual_start_up_to_first_observed_ready_ms':active['now']-start_ms,'actual_opening_raster_bracket_browser_ms':raster['now'],'actual_start_up_to_raster_bracket_ms':raster['now']-start_ms,'actual_later_art_browser_ms':later['now'],'actual_post_boot_six_route_time_not_pack_download':True,'actual_boot_pack_phase_time_unmeasured':True,'actual_engine_scheduling_attribution_unmeasured':True,'actual_communication_response_rows':len(j['responses']),'actual_wasm_response_count':sum(x['url'].endswith('.wasm') for x in j['responses']),'actual_pck_response_count':sum(x['url'].endswith('.pck') for x in j['responses']),'actual_full_pack_adopted_bytes':hub['boot']['actualPackAdoption']['actualBytes'],'actual_pack_same_buffer':True,'actual_heap_or_rss_measured':False,'actual_phone':False}
def boot():
 src=PREP/'native-only-boot.template.mjs';need(sha(src)==BOOT and sha(ADOPT)=='9156af9782c3eb0ecbfae46fa71c526bcf7ff650aaa07d45ba272ac20b51450f','exact R346 forthcoming original and verified adoption transformations');spec=importlib.util.spec_from_file_location('known_r179_patch',ADOPT);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);s=m.patch_boot(src.read_text());s=rep(s,'m.native_only_private===true&&JSON.stringify(m.private_user_args)',"m.native_only_private===true&&m.transport_variant==='r179-exclusive-verified-mainpack-adoption'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'&&JSON.stringify(m.private_user_args)");baseline=s
 # Same exact prior R179 boot adaptation; candidate only derives AFTER adoption, not an alteration to frozen actual stage.
 helper=(D/'boot-progress.source.mjs').read_text();s=rep(s,'const summarize=s=>',helper+'\nconst summarize=s=>')
 for a,b in [
 ('  const raw=await bytes(',"  phase('manifest_begin','正在核對遊戲版本');\n  const raw=await bytes("),
 ('  for(const key of [',"  phase('runtime_metadata_begin','正在核對遊戲控制模組');\n  for(const key of ["),
 ('  await verifyWasm();',"  phase('wasm_fetch_verify_begin','正在讀取及核對遊戲引擎');\n  await verifyWasm();timing('wasm_hash_verified',{expectedBytes:m.wasm.bytes});"),
 ('  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);',"  phase('engine_init_begin','正在初始化 3D 引擎');\n  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);timing('engine_init_complete');"),
 ('  let pack=await bytes(p.path,p);',"  let pack=await exactPackWithProgress(p.path,p);\n  phase('pack_adopt_begin','正在安裝已核對遊戲資料');"),
 ('  pack=null; // no external owner; only actual engine MEMFS owns backing data',"  pack=null; // no external owner; only actual engine MEMFS owns backing data\n  timing('pack_adopt_complete',{actualBytes:adopted.actualBytes,actualSameBackingBuffer:adopted.actualSameBackingBuffer});"),
 ('  await e.start({args:',"  phase('native_start_begin','正在啟動遊戲主畫面');\n  await e.start({args:"),
 ('onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}','onProgress:(cur,total)=>{ /* Native engine progress is not a trustworthy full boot percentage; remain indeterminate. */ }'),
 ("  if(status)status.remove();booted=true;state='native-ready';", "  timing('native_start_complete');if(status)status.remove();booted=true;state='native-ready';"),
 (" }catch(error){budget?.dispose();state=", " }catch(error){timing('startup_hold');if(startupLabel)startupLabel.remove();budget?.dispose();state=")]:s=rep(s,a,b)
 need(s.count('const digest=await sha(pack)')==1 and s.count('e.copyToFS(p.path,pack,')==1 and 'let pack=await bytes(p.path,p)' not in s and s.count('new ArrayBuffer(p.bytes)')==1 and 'await e.preloadFile(pack,p.path)' not in s,'exact one explicit pack buffer and same authoritative direct adoption')
 return baseline,s
def router(s):
 s=rep(s,'var r122_route_epoch:=0\n','''var r122_route_epoch:=0
# R348: six private route startup timestamps only; do not alter scheduling gates.
var r348_route_startup:Dictionary={}
func _r348_route_mark(key:String)->void:
	if r348_route_startup.is_empty():return
	var marks:Dictionary=r348_route_startup["marks_usec"]
	if not marks.has(key):marks[key]=Time.get_ticks_usec()-int(r348_route_startup["begin_usec"])
''')
 s=rep(s,'\tactual_source_view_id=from_view.get_instance_id()\n','''	actual_source_view_id=from_view.get_instance_id()
	r348_route_startup={}
	if OS.has_feature("web") and count==6 and r272_private_six_requested():
		r348_route_startup={"schema":"vc-r348-six-startup-route-observation/1","begin_usec":Time.get_ticks_usec(),"marks_usec":{},"actual_authority_unchanged":true}
		_r348_route_mark("accepted_mode_callback")
''')
 # Anchor specifically the first route open not return-hub.
 s=rep(s,'\tawait tree.process_frame # native button release/mouse-emulation boundary','\tawait tree.process_frame # native button release/mouse-emulation boundary\n\t_r348_route_mark("button_release_boundary")')
 s=rep(s,'\tvar err:=tree.change_scene_to_file(row.scene)','\t_r348_route_mark("change_scene_begin")\n\tvar err:=tree.change_scene_to_file(row.scene)\n\t_r348_route_mark("change_scene_call_return")')
 s=rep(s,'\tawait tree.scene_changed\n\t_clear_route_observations(count)','\tawait tree.scene_changed\n\t_r348_route_mark("exact_scene_changed")\n\t_clear_route_observations(count)')
 s=rep(s,'\tv.request_lab_new(count,true)\n\tfor frame:int in range(120):','\t_r348_route_mark("request_lab_new_begin")\n\tv.request_lab_new(count,true)\n\t_r348_route_mark("request_lab_new_return")\n\tfor frame:int in range(120):')
 s=rep(s,'\t\tif _actual_match(v,row):\n\t\t\tcurrent_count=count','\t\tif _actual_match(v,row):\n\t\t\t_r348_route_mark("actual_match_gate_passed")\n\t\t\tcurrent_count=count')
 s=rep(s,'\t\t\t_publish_route_observation(count,true)\n\t\t\treturn','\t\t\t_r348_route_mark("native_input_release_confirmed")\n\t\t\t_publish_route_observation(count,true)\n\t\t\treturn')
 # Existing route identity publication remains sole channel; only add bounded relative clock data once exact active six is present.
 s=rep(s,'\tif six_live:\n\t\tresult["r328_current_route_observation"]=', '''	if six_live:
		if not r348_route_startup.is_empty() and r348_route_startup["marks_usec"].has("native_input_release_confirmed"):
			result["r348_startup_route"]={"schema":r348_route_startup["schema"],"actual_relative_usec":r348_route_startup["marks_usec"].duplicate(),"actual_model_instance":str(v.sim.get_instance_id()),"actual_route_epoch":r122_route_epoch,"actual_authority_unchanged":true}
		result["r328_current_route_observation"]=''')
 return s
def view(s):
 # Stage timings live in current six scene readback's existing `last_start` metadata. Each actual call boundary exactly once.
 s=rep(s,'\tvar r:=ParallelEntry.start(','''\tvar r348_begin:int=Time.get_ticks_usec() if routed_web else -1
	var r348_marks:Dictionary={}
	var r:=ParallelEntry.start(''')
 s=rep(s,'\tlast_start={"entry":r.get("ok",false),','\tif r348_begin>=0:r348_marks["actual_model_and_ai_ready_return"]=Time.get_ticks_usec()-r348_begin\n\tlast_start={"entry":r.get("ok",false),')
 s=rep(s,'\tif not last_start.entry or not last_start.controller','\tif r348_begin>=0:r348_marks["required_art_and_controller_checks_return"]=Time.get_ticks_usec()-r348_begin\n\tif not last_start.entry or not last_start.controller')
 s=rep(s,'\tvar ok:=rebuild_map_view("grand_estates_realm","stronghold")\n\tlast_start["rebuild"]=ok','\tif r348_begin>=0:r348_marks["world_rebuild_begin"]=Time.get_ticks_usec()-r348_begin\n\tvar ok:=rebuild_map_view("grand_estates_realm","stronghold")\n\tif r348_begin>=0:r348_marks["world_rebuild_return"]=Time.get_ticks_usec()-r348_begin\n\tlast_start["rebuild"]=ok')
 s=rep(s,'\t# Reuse existing native field-console hierarchy only after six route','\tif r348_begin>=0:r348_marks["pause_and_controller_checks_return"]=Time.get_ticks_usec()-r348_begin\n\t# Reuse existing native field-console hierarchy only after six route')
 s=rep(s,'\t# Apply one actual native camera plan before first process tick.','\tif r348_begin>=0:r348_marks["native_hud_mount_return"]=Time.get_ticks_usec()-r348_begin\n\t# Apply one actual native camera plan before first process tick.')
 s=rep(s,'\tr142_ground.bind(self)\n\tr142_keep.bind(self)\n\t_r142_light_apply_lighting()\n\tif routed_web:', '''	if r348_begin>=0:r348_marks["native_camera_apply_return"]=Time.get_ticks_usec()-r348_begin
	r142_ground.bind(self)
	if r348_begin>=0:r348_marks["native_ground_bind_return"]=Time.get_ticks_usec()-r348_begin
	r142_keep.bind(self)
	if r348_begin>=0:r348_marks["native_keep_bind_return"]=Time.get_ticks_usec()-r348_begin
	_r142_light_apply_lighting()
	if r348_begin>=0:r348_marks["native_lighting_apply_return"]=Time.get_ticks_usec()-r348_begin
	if routed_web:''')
 s=rep(s,'\t\t\t_show_lab_menu();lab_status.text="六人戰場輸入保護未能建立";return false\n\t\treturn true','''			_show_lab_menu();lab_status.text="六人戰場輸入保護未能建立";return false
		if r348_begin>=0:
			r348_marks["exact_web_hold_ready_return"]=Time.get_ticks_usec()-r348_begin
			last_start["r348_startup_view"]={"schema":"vc-r348-native-six-view-startup/1","actual_relative_usec":r348_marks,"actual_model_instance":str(sim.get_instance_id()),"actual_authority_unchanged":true}
		return true''')
 return s
def main():
 need(sha(S/'actual-import-receipt.json')==IMPORT,'exact R346 actual import');j=get(S/'actual-import-receipt.json');need(j['actual_import_exit']==0 and j['public'] is False,'exact current clean private import');metric=metrics();put(D/'actual-r342-timing-analysis.json',metric)
 changed={};patches=[]
 for key,fn in [('frontier_r46_parallel_fronts_view.gd',view),('frontier_r121_native_match_router.gd',router)]:
  p=S/'project'/key;need(sha(p)==PINS[key],'exact actual R346 source script '+key);old=p.read_text();new=fn(old);q=D/'candidate-native'/key;put(q,new);changed[key]={'before':sha(p),'candidate':sha(q)};patches+=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+key,tofile='b/'+key))
 put(D/'candidate-native.patch',''.join(patches));old,new=boot();q=D/'candidate-native-only-boot.adopted.template.mjs';put(q,new);put(D/'candidate-adopted-boot.patch',''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/verified-r346-adopted-boot-template.mjs',tofile='b/candidate-r348-r346-adopted-boot-template.mjs')))
 need(subprocess.run(['node','--check',str(q)],capture_output=True).returncode==0,'JS syntax only');r={'schema':'vc-r348-r346-bounded-startup-progress-phase-observer-source-only/1','base_actual_r346_import_sha256':IMPORT,'base_actual_r342_browser_sha256':RECEIPT342,'base_r346_original_boot_sha256':BOOT,'expected_r346_adopted_boot_unsealed_sha256':hashlib.sha256(old.encode()).hexdigest(),'source_changes':changed,'candidate_boot_sha256':sha(q),'exact_phase_metrics_sha256':sha(D/'actual-r342-timing-analysis.json'),'current_pack_same_buffer_adoption_preserved':True,'candidate_one_explicit_pack_allocation':True,'actual_pack_hash_deadline_candidate_ms':660000,'actual_native_gameplay_gate_changes':False,'actual_native_parser_check':False,'actual_js_syntax_check_pass':True,'actual_browser':False,'actual_runtime':False,'actual_phone':False,'actual_heap_or_rss_measurement':False,'actual_public':False,'source_files':{p.relative_to(D).as_posix():sha(p) for p in D.rglob('*') if p.is_file() and p.name!='receipt.json'}};put(D/'receipt.json',r);print(sha(D/'receipt.json'))
if __name__=='__main__':main()
