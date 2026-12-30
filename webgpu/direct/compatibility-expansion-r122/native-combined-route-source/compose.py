from pathlib import Path
import hashlib,json,re,shutil
S=Path('/workspace/scratch/539b1a9434de')
D=Path(__file__).parent;O=D/'overlay'
A=S/'vc-r120-four-fixed-worker-native-scope-private-source/project'
B=S/'vc-r94-duel-ground-relief-web-source'
C=S/'vc-r102-fair-six-native-proof/project'
R=Path('/tmp/vc-r121-prep/native-multi-match-product')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=json.loads((R/'static-route-audit.json').read_text())
assert sha(R/'static-route-audit.json')=='60e36e1aaeecc0148b1666a714e3166b69f8bd175022deea31dfa4d4562534cb'
source_orig={}
def put(p:Path,n:str=None):
 n=n or p.name
 dest=O/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,dest)
 source_orig[n]={'source':str(p.relative_to(S)) if p.is_relative_to(S) else str(p.relative_to(R)),'sha256':sha(p)}
 return dest
def edit(n,a,b):
 p=O/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b,1))
for key,root in [('two',B),('six',C)]:
 for n,h in audit['comparison_against_frozen_four'][key]['route_unique_files'].items():
  assert sha(root/n)==h and not (A/n).exists(),n
  put(root/n,n)
# Shared authoritative and 4P files remain exact R120. Each old 2P landscape
# shader has different semantics; namespace exact bytes and its initial
# terrain producer so current R120 extra uniforms never get passed into
# the old duel district material and trigger mismatch.
shader_names=['frontier_v14_civic_product_ground.gdshader','frontier_v14_civic_product_district_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader']
mapped={
 shader_names[0]:'frontier_r122_duel_base_ground.gdshader',
 shader_names[1]:'frontier_r122_duel_district_ground.gdshader',
 shader_names[2]:'frontier_r122_duel_forecourt_ground.gdshader'
}
for old,n in mapped.items():
 assert not (A/n).exists()
 put(B/old,n)
put(B/'frontier_v15_civic_crossroads_product_terrain.gd','frontier_r122_duel_product_terrain.gd')
edit('frontier_r122_duel_product_terrain.gd','res://'+shader_names[0],'res://'+mapped[shader_names[0]])
edit('frontier_r62_duel_art_view.gd','res://frontier_v15_civic_crossroads_product_terrain.gd','res://frontier_r122_duel_product_terrain.gd')
edit('frontier_r62_duel_district_contact.gd','res://'+shader_names[1],'res://'+mapped[shader_names[1]])
edit('frontier_r62_duel_gate_forecourt.gd','res://'+shader_names[2],'res://'+mapped[shader_names[2]])
assert sha(O/mapped[shader_names[2]])=='9587b1a3e817fedb4e0620794a950ed9bd70180b27c6e15b2c562a7b18b78930'
# Deduplicate entire prior duel material set without changing source bytes.
# Current R120 exact includes these raw paths; native 2P role pin checks
# stay byte/sha/dimension strict. No extra raw binary included.
bins={}
for p in A.glob('art/**/*.bin'):bins.setdefault(p.stat().st_size,[]).append(p)
aliases={}
for p in sorted((B/'art/duel-r67-hd').glob('*.bin')):
 hits=[q for q in bins.get(p.stat().st_size,[]) if sha(q)==sha(p)]
 assert len(hits)==1,(p,hits)
 aliases[p.name]={'path':'res://'+str(hits[0].relative_to(A)),'sha256':sha(p),'bytes':p.stat().st_size}
assert len(aliases)==10
alias_literal=json.dumps({k:v['path'] for k,v in aliases.items()},separators=(',',':'))
edit('frontier_r67_duel_product_materials.gd','const FOLDER="res://art/duel-r67-hd/"','const R122_SHARED_SOURCE_PATHS='+alias_literal)
edit('frontier_r67_duel_product_materials.gd','var path:String=FOLDER+pin.name+".bin"','var path:String=R122_SHARED_SOURCE_PATHS.get(pin.name+".bin","")\n\tif path.is_empty():return null')
for p in (B/'art/duel-r67-hd').glob('*.json'):put(p,'art/duel-r67-hd/'+p.name)
alias_info={'schema':'vc-r122-duel-exact-shared-raw-materials/1','aliases':aliases,'same_bytes_sha_dimensions_and_decode':True,'new_raw_bytes':0}
p=O/'art/duel-r67-hd/R122-RAW-ALIAS-RECEIPT.json';p.write_text(json.dumps(alias_info,indent=2,sort_keys=True)+'\n')
for n in ['art/native-r76-title/tevy-castle-keep-lod1-standard.glb','art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin','art/native-r82-architecture/medieval_blocks_03_nor_gl_r82_1k.jpg.bin','art/native-r82-architecture/medieval_blocks_03_arm_r82_1k.jpg.bin']:
 assert sha(A/n)==sha(B/n),n
# Preserve invariant actual R102 geometry source and exact dynamic manifest.
put(C/'candidate-layout-balanced-r102.json')
# Native-only new six route: no prior semantic/Three bridge auto mount.
# Keep historical bridge source untouched and unused; current actual native
# canvas remains sole renderer/input owner. Add readback for current geometry.
edit('frontier_r46_parallel_fronts_view.gd','''	if six_render_bridge==null:
		var candidate=ParallelBridge.new(self)
		if candidate.mount_web():six_render_bridge=candidate
		else:candidate.dispose()
''','''	# Combined native-only route: do not mount old optional Three transport.
	# The original native world and physical controls remain authoritative.
	if not OS.has_feature("web"):return
''')
edit('frontier_r46_parallel_fronts_view.gd','var web_readback_timer:Timer','var web_readback_timer:Timer\nvar r122_native_readback_seq:int=0')
edit('frontier_r46_parallel_fronts_view.gd','''	JavaScriptBridge.eval("window.ValleyCrownParallelFrontsReadback="+JSON.stringify(result),true)''','''	r122_native_readback_seq+=1
	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	result.merge({"schema":"vc-r122-six-native-readback/1","profile":ParallelScope.PROFILE,"geometry":ParallelScope.Geometry.CANDIDATE_ID,"model":ParallelScope.Model.PARALLEL_MODEL_ID,"sequence":r122_native_readback_seq,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"input_allowed":input_ready,"native_observed_ms":Time.get_ticks_msec()},true)
	if active:
		result.merge(_r122_observe_current_native_input(input_ready),true)
	JavaScriptBridge.eval("window.ValleyCrownR122SixNativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)''')
# Router/selector inactive admission gates are exact prior source plus
# explicit exit key cleanup and failure recovery described separately.
for n in ['frontier_r121_native_match_router.gd','frontier_r121_native_match_selector.gd']:put(R/n)
# Conditional return only after each native prior gate, no other path.
for n,prefix,scope in [('frontier_r62_duel_art_view.gd','duel','DuelScope'),('frontier_r46_parallel_fronts_view.gd','parallel','ParallelScope')]:
 edit(n,'\t\t_show_lab_menu()\n\n'+('# Distinct exact 2P' if prefix=='duel' else 'func _publish_web_readback'), '\t\tif not _r122_return_to_shared_title():_show_lab_menu()\n\n'+('# Distinct exact 2P' if prefix=='duel' else 'func _publish_web_readback'))
 edit(n,'\tif _lab_scope() and sim.winner>=0:_show_lab_menu()', '\tif _lab_scope() and sim.winner>=0 and not _r122_return_to_shared_title():_show_lab_menu()')
 with (O/n).open('a') as f:f.write('''\n# Only called after the foregoing existing native pause confirmation/winner.
func _r122_return_to_shared_title()->bool:
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router!=null and router.return_from_confirmed_match(self)
''')
# R120 remains canonical. Overlay changes only the common title selection
# connection when router has >=2 actual immutable admissions. Current
# unchanged default admission 4 means original exact direct button.
n='frontier_r51_spacing_view.gd';put(A/n,n)
edit(n,'const R118RecordsTitle=preload("res://frontier_r118_spacing_records_title.gd")','const R118RecordsTitle=preload("res://frontier_r118_spacing_records_title.gd")\nconst R122MatchSelector=preload("res://frontier_r121_native_match_selector.gd")')
edit(n,'\ttitle_new.pressed.connect(request_lab_new.bind(4,true))','''	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null and router.admitted_rows().size()>=2:
		title_new.name="OpenMatchSelector"
		title_new.text="選擇戰場"
		title_new.pressed.connect(_r122_open_match_selector.bind(title_art,router))
	else:title_new.pressed.connect(request_lab_new.bind(4,true))''')
with (O/n).open('a') as f:f.write('''\nfunc _r122_open_match_selector(title_art,router:Node):
	if not title_active or transition_pending or lab_new_pending or not is_instance_valid(lab_menu) or lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)!=null or lab_menu.find_child("R121ActualModeSelector",true,false)!=null:return
	var selector=R122MatchSelector.new()
	if not selector.mount(title_art,self,router):selector.free()
''')
put(A/'project.godot');edit('project.godot','[display]','[autoload]\nR121NativeMatchRouter="*res://frontier_r121_native_match_router.gd"\n[display]')
put(A/'export_presets.cfg')
p=O/'export_presets.cfg';s=p.read_text();m=re.search(r'^include_filter="([^"]*)"$',s,re.M);assert m
new='candidate-layout-balanced-r102.json,art/duel-r67-hd/*.json'
assert new not in m.group(1)
p.write_text(s[:m.start(1)]+m.group(1)+','+new+s[m.end(1):])
# 17 same path mismatches remain base. No alternate native model,
# no shared source replacement except the explicitly separate title.
with (O/'frontier_r46_parallel_fronts_view.gd').open('a') as f:f.write('''
# Current native observational input data only. No synthetic input, no
# external authority, and no hidden enemy/stock export.
func _r122_observe_current_native_input(input_ready:bool)->Dictionary:
	var vp:Rect2=get_viewport().get_visible_rect()
	var exclusions:Array=[]
	if input_ready:
		for node:Node in find_children("*","Control",true,false):
			var ui:=node as Control
			if not is_instance_valid(ui) or not ui.is_visible_in_tree() or (ui.mouse_filter!=Control.MOUSE_FILTER_STOP and not ui is Button):continue
			var r:Rect2=ui.get_global_rect().intersection(vp)
			if r.has_area():exclusions.append([r.position.x,r.position.y,r.size.x,r.size.y])
	var rows:Array=[]
	if input_ready:
		for id:int in sim.players[seat].worker_ids:
			var a:Dictionary=sim._actor(seat,id,true)
			if a.is_empty() or not units.has(id) or not is_instance_valid(units[id]) or not units[id].is_visible_in_tree() or not visible_now(a.pos) or not sim._visible(seat,a.pos):continue
			var w:Vector3=units[id].position+Vector3.UP*.52
			if camera.is_position_behind(w):continue
			var at:Vector2=camera.unproject_position(w)
			if not vp.has_point(at) or exclusions.any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):continue
			if preview_worker_tap_direct_id(at)!=id or not preview_worker_tap_clear_ground(at):continue
			rows.append({"id":id,"cell":[a.pos.x,a.pos.y],"point":[at.x,at.y],"mode":a.mode,"cargo":a.cargo,"native_classifier_direct_id":id,"actual_model_tick":sim.ticks})
	# Exact current native axial projection, not square substitution.
	var center:Vector2i=cell_at(ground_on_screen(vp.get_center()))
	var origin:Vector2=camera.unproject_position(where(center))
	var q:Vector2=camera.unproject_position(where(center+Vector2i.RIGHT))-origin
	var r:Vector2=camera.unproject_position(where(center+Vector2i.DOWN))-origin
	var picked:Array=picked_units()
	return {"width":sim.map.width,"radius":sim.map.radius,"hex":sim.map.hex,"current_b64":Marshalls.raw_to_base64(sight_now),"world_input_exclusions":exclusions,"own_current_worker_points":rows,"picked":picked,"pending":pending,"bank":sim.bank(seat),"ground":{"origin_cell":[center.x,center.y],"origin_point":[origin.x,origin.y],"q_axis":[q.x,q.y],"r_axis":[r.x,r.y]}}
''')
# Clear previous route observational globals only on new combined scene
# switches, after old scene teardown. Do not expose a command JS API.
n='frontier_r121_native_match_router.gd'
edit(n,'var actual_source_view_id:=0','var actual_source_view_id:=0\nvar r122_route_epoch:=0')
edit(n,'\tawait tree.scene_changed\n\tvar v:Node=tree.current_scene\n\tif not pending','\tawait tree.scene_changed\n\t_clear_route_observations(count)\n\tvar v:Node=tree.current_scene\n\tif not pending')
edit(n,'\t\t\tactual_source_view_id=0\n\t\t\treturn','\t\t\tactual_source_view_id=0\n\t\t\t_publish_route_observation(count,true)\n\t\t\treturn')
edit(n,'\tawait tree.scene_changed\n\tvar v:Node=tree.current_scene\n\tif _exact_view','\tawait tree.scene_changed\n\t_clear_route_observations(4)\n\tvar v:Node=tree.current_scene\n\tif _exact_view')
with (O/n).open('a') as f:f.write('''
func _clear_route_observations(expected_count:int):
	r122_route_epoch+=1
	if not OS.has_feature("web"):return
	JavaScriptBridge.eval("delete window.ValleyCrownSpacingReadback;delete window.ValleyCrownR87NativeReadback;delete window.ValleyCrownParallelFrontsReadback;delete window.ValleyCrownR122SixNativeReadback;",true)
	_publish_route_observation(expected_count,false)

func _publish_route_observation(expected_count:int,actual_bound:bool):
	if not OS.has_feature("web"):return
	var row:Dictionary={"schema":"vc-r122-native-route-observation/1","epoch":r122_route_epoch,"expected_count":expected_count,"actual_native_bound":actual_bound,"transition":pending}
	JavaScriptBridge.eval("window.ValleyCrownR122RouteState=Object.assign("+JSON.stringify(row)+",{published_browser_ms:performance.now()})",true)
''')
# Current route epoch joins native observations with exact router state.
# No command input API or actual admission derived from JS.
edit('frontier_r46_parallel_fronts_view.gd','\tif active:\n\t\tresult.merge(_r122_observe_current_native_input(input_ready),true)','\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null:result["route_epoch"]=router.r122_route_epoch\n\tif active:\n\t\tresult.merge(_r122_observe_current_native_input(input_ready),true)')
edit('frontier_r62_duel_art_view.gd','\tJavaScriptBridge.eval("window.ValleyCrownR87NativeReadback=Object.assign(','\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null:result["route_epoch"]=router.r122_route_epoch\n\tJavaScriptBridge.eval("window.ValleyCrownR87NativeReadback=Object.assign(')
edit('frontier_r51_spacing_view.gd','\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)','\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null and router.admitted_rows().size()>=2:result["route_epoch"]=router.r122_route_epoch\n\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)')

# Static base mismatches and full overlay file ledger.
shared={}
for n,v in audit['comparison_against_frozen_four']['two']['common_mismatch'].items():
 assert n in audit['comparison_against_frozen_four']['six']['common_mismatch']
 assert not (O/n).exists(),n
 shared[n]={'base_r120_sha256':sha(A/n),'duel_donor_sha256':sha(B/n),'six_donor_sha256':sha(C/n),'resolution':'keep_r120_namespaced_duel_shader' if n in mapped else ('keep_r120_observational_sha_profile' if n=='frontier_v22_current_terrain_authority.gd' else 'keep_r120_shared_current')}
rows={}
for p in sorted(O.rglob('*')):
 if not p.is_file():continue
 n=str(p.relative_to(O));base=A/n
 rows[n]={'old_sha256':sha(base) if base.exists() else None,'new_sha256':sha(p),'new_bytes':p.stat().st_size,'source':source_orig.get(n)}
# Verify literal references of all route-exclusive code no unexpected
# missing concrete resources; dynamic template prefixes separately logged.
unresolved={}
for p in O.glob('*.gd'):
 for ref in re.findall(r'res://[^"\x27\s]+',p.read_text()):
  n=ref[6:]
  if n.startswith('./') or not n:continue
  if not (O/n).is_file() and not (A/n).is_file():unresolved.setdefault(p.name,[]).append(n)
receipt={'schema':'vc-r122-native-combined-route-overlay/1','base':'vc-r120-four-fixed-worker-native-scope-private-source/project','actual_runtime':False,'public':False,'currently_admitted_modes':[4],'shared_mismatches_resolved':shared,'files':rows,'exact_shared_raw_aliases':aliases,'avoided_duplicate_raw_bytes':sum(v['bytes'] for v in aliases.values()),'new_binary_bytes':0,'new_source_overlay_bytes':sum(v['new_bytes'] for v in rows.values()),'literal_unresolved_or_dynamic':unresolved,'no_old_optional_renderer_mount_two_six':True,'four_shared_base_17_unchanged':True,'four_title_modification_and_conditional_observation_only':True,'two_six_fresh_only':True,'source_audit_sha256':sha(R/'static-route-audit.json')}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(len(rows),receipt['new_source_overlay_bytes'],receipt['avoided_duplicate_raw_bytes'],sha(D/'source-receipt.json'))
print('unresolved',json.dumps(unresolved))
