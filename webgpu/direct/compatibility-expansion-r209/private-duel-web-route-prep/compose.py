from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent; W=D.parent
B=W/'vc-r204-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def one(t,a,b):
 assert t.count(a)==1,a
 return t.replace(a,b)
R='frontier_r121_native_match_router.gd'
actual_import='a0616314a576d7d46ceb9771904287d5084f08450c3c0f4707f03d4103e1f6ef'
bi=read(B/'actual-import-receipt.json',actual_import)
old=read(B/'actual-full-files.json',bi['full_files_sha256'])
source=read(B/'actual-source-files.json',bi['source_files_sha256'])
imports=read(B/'actual-import-files.json',bi['import_files_sha256'])
assert sha(P/R)==old[R]=='b1663f57f9c48bd73df7baffbfd30ad292ea755d2894d7720b0354b65335eb42'
# Prior native real selector callbacks, prior true Web duel opener, current
# 4P real opening, prior route native legal move/deposit/housing. Not R209 proof.
prior={
 'vc-r165-unified-r163-private-optin-native-actual/actual-native-receipt.json':'5c49ea305f511d42f975fba2af97ae721bcf76ee2f3623c08d70f94b1ed55baa',
 'vc-r138-combined-web-fresh-postcapture-actual/receipt.json':'9fa1f54428e6af7e7c3589012e7faf1b4c3659717d0e77caa0539db2907f568d1',
 'vc-r197-native-high-output-opening-browser-proof/receipt.json':'0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d'
}
prior['vc-r138-combined-web-fresh-postcapture-actual/receipt.json']='9fa1f54428e6af7e7c3589012e7faf1ae08872d5d4f2182bbd2cd923cd784d20'
for rel,h in prior.items():read(W/rel,h)
base=(P/R).read_text()
s=one(base,'const WEB_ADMITTED:Dictionary={4:true}','''# Explicit source-only private opt-in in this distinct candidate PCK only.
# Original public/default R204 source retains WEB_ADMITTED={4:true}.
const WEB_ADMITTED:Dictionary={2:true,4:true}''')
s=one(s,'delete window.ValleyCrownR122SixNativeReadback;', 'delete window.ValleyCrownR122SixNativeReadback;delete window.ValleyCrownR90FourNativeAim;delete window.ValleyCrownR209NativeRoute;')
# Final hub observation should not leave transition=true indefinitely in
# the original R122 native route global after actual teardown.
s=one(s,'\tcurrent_count=4\n\tactual_source_view_id=0\n\nfunc _clear_route_observations','\tcurrent_count=4\n\tactual_source_view_id=0\n\t_publish_route_observation(4,false)\n\nfunc _clear_route_observations')
s+='''
# Private current 2P native route observation only; no input generation or
# JS commands. The existing R51 passive 4P host must detach at scene exit.
# R62 deliberately has no Web command host; ordinary native canvas receives
# all actual physical touches and every real model command remains native.
var r209_sequence:int=0
func _ready():
	if not OS.has_feature("web"):return
	var timer:=Timer.new()
	timer.process_mode=Node.PROCESS_MODE_ALWAYS
	timer.wait_time=.5
	timer.timeout.connect(_r209_readonly)
	add_child(timer)
	timer.start()

func _r209_button(b:Button,action:String,rows:Array,vp:Rect2):
	if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree() or b.disabled:return
	var clip:Rect2=b.get_global_rect().intersection(vp)
	var parent:Node=b.get_parent()
	while parent!=null:
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if not clip.has_area():return
	rows.append({"action":action,"name":String(b.name),"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y],"pressed_connections":b.pressed.get_connections().size()})

func _r209_static_resource_totals(model)->Dictionary:
	# Only authored aggregate starting quantities, never live opposing
	# balances, cargo, remaining stock, coordinates, roads or fog.
	var totals:Array=[]
	var counts:Array=[]
	for row:Dictionary in model.map.seats:
		var sum:Array=[0,0,0]
		for stock:Dictionary in row.resources:sum[int(stock.kind)]+=int(stock.amount)
		totals.append(sum);counts.append(row.resources.size())
	return {"authored_home_totals":totals,"authored_home_count":counts,"authored_equal":totals.size()==2 and totals[0]==totals[1] and counts[0]==counts[1],"native_static_only":true}

func _r209_current_selected(v)->Array:
	var rows:Array=[]
	var model=v.sim
	for id:int in v.picked_units():
		var a:Dictionary=model._actor(v.seat,id,true)
		if a.is_empty() or not v.visible_now(a.pos) or not model._visible(v.seat,a.pos):continue
		var goal:Variant=null
		if v.visible_now(a.goal) and model._visible(v.seat,a.goal):goal=[a.goal.x,a.goal.y]
		rows.append({"id":id,"own":true,"kind":a.kind,"cell":[a.pos.x,a.pos.y],"mode":a.mode,"visible_goal":goal,"cargo":a.cargo})
		if rows.size()>=8:break
	return rows

func _r209_readonly():
	if not OS.has_feature("web"):return
	var v:Node=get_tree().current_scene
	r209_sequence+=1
	var result:Dictionary={"schema":"vc-r209-private-native-duel-route/1","private":true,"public":false,"sequence":r209_sequence,"epoch":r122_route_epoch,"pending":pending,"current_count":current_count,"state":"transition","native_canvas_only":true,"native_duel_command_host":false,"buttons":[],"web_admission":[2,4],"native_observed_ms":Time.get_ticks_msec()}
	if is_instance_valid(v):
		var vp:Rect2=v.get_viewport().get_visible_rect()
		result["viewport"]=[vp.position.x,vp.position.y,vp.size.x,vp.size.y]
		result["scene_instance"]=str(v.get_instance_id())
		result["view_script"]=v.get_script().resource_path if v.get_script()!=null else ""
		if not pending and _current_hub(v):
			# Current R158 inline selector, exact real title controls only.
			result["state"]="hub"
			var t:Node=v.r118_title_records.get_parent() if is_instance_valid(v.r118_title_records) else null
			if is_instance_valid(t) and t.get_script().resource_path=="res://frontier_r118_spacing_records_title.gd" and v.lab_menu.is_ancestor_of(t):
				result["title_modes"]=t.r158_mode_receipt()
				for count:int in [2,4]:
					var b:Button=t.r158_modes.buttons.get(count)
					_r209_button(b,"mode_"+str(count),result.buttons,vp)
				_r209_button(v.title_new,"start_selected",result.buttons,vp)
		elif not pending and current_count==2 and _actual_match(v,MODES[2]) and not v.staff_overview:
			var model=v.sim
			var input_ready:bool=not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and model.winner<0
			result.merge({"state":"duel","model_instance":str(model.get_instance_id()),"model_script":model.get_script().resource_path,"native_identity":model.open_identity,"geometry":model.map.mirror_layout_id,"seats":model.players.size(),"width":model.map.width,"hex":model.map.hex,"human_seat":v.seat,"bot_count":model.players.size()-1,"tick":model.ticks,"keep_nodes":v.keep_views.size(),"fog_size":v.sight_now.size(),"current_fog_nonzero":v.sight_now.size()-v.sight_now.count(0),"explored_fog_nonzero":v.sight_then.size()-v.sight_then.count(0),"paused":v.match_paused,"input_allowed":input_ready,"save_mode":"fresh_only_codec_unqualified","static_resources":_r209_static_resource_totals(model),"own_selected":_r209_current_selected(v),"actual_no_save_button":not is_instance_valid(v.pause_ui.save_button)},true)
			if is_instance_valid(v.pause_ui):
				if v.match_paused:
					if is_instance_valid(v.pause_ui.confirmation) and v.pause_ui.confirmation.is_visible_in_tree():
						if v.pause_ui.pending_action=="title":_r209_button(v.pause_ui.confirmed_button,"confirm_return",result.buttons,vp)
					else:_r209_button(v.pause_ui.find_child("ReturnPocketTitle",true,false) as Button,"return_title",result.buttons,vp)
				else:_r209_button(v.pause_ui.open_button,"pause",result.buttons,vp)
		elif not pending and current_count==4 and _exact_view(v,MODES[4]) and not v.title_active:
			result["state"]="four_native_unchanged"
	JavaScriptBridge.eval("window.ValleyCrownR209NativeRoute=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)
'''
out=D/'overlay'/R;out.write_text(s)
guard_paths=['frontier_r158_native_title_modes.gd','frontier_r118_spacing_records_title.gd','frontier_r122_cinematic_direct_title.gd','frontier_r51_spacing_view.gd','frontier_r51_spacing_render_bridge.gd','frontier_v21_crossroads_webgpu_bridge.gd','frontier_r62_duel_art_view.gd','frontier_r62_duel_art_view.tscn','frontier_r62_duel_art_bridge.gd','frontier_r62_duel_art_scope.gd','frontier_r47_duel_private.gd','frontier_r47_duel_slot_fence.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v19_civic_crossroads_timber_secure_composition_ai.gd','project.godot','export_presets.cfg']
guards={k:old[k] for k in guard_paths}
assert all(sha(P/k)==v for k,v in guards.items())
target=old|{R:sha(out)}
ts=source|{R:sha(out)}
assert {k:v for k,v in target.items() if not k.startswith('.godot/')}==ts
for n,x in [('source',ts),('import',imports),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
receipt={'schema':'vc-r209-private-duel-web-route-source/1','source_only':True,'actual_native':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':actual_import,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_sha256':bi['source_files_sha256'],'base_full_sha256':bi['full_files_sha256'],'base_import_sha256':bi['import_files_sha256'],'prior_actual_receipt_pins':prior,'unchanged_critical_paths':guards,'changed_source':{R:{'before':old[R],'after':sha(out)}},'source_count':len(ts),'import_count':len(imports),'full_count':len(target),'native_admitted':[2,4,6],'base_web_admitted':[4],'private_web_admitted':[2,4],'private_memory_only_route':True,'new_runtime_flags':[],'new_sidecars':[],'expected_source_sha256':sha(D/'expected-source-files.json'),'expected_import_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_sha256':sha(D/'expected-pre-import-full-files.json')}
dump(D/'source-receipt.json',receipt)
print(sha(D/'source-receipt.json'))
