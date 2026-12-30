from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'vc-r189-integrated-portal-forestry-private-source/project'
OUT=ROOT/'overlay'
def sha(b):return hashlib.sha256(b).hexdigest()
patches={}
def edit(name,fn):
 p=BASE/name; old=p.read_text(); new=fn(old)
 assert new!=old,name
 (OUT/name).write_text(new); patches[name]={'before':sha(p.read_bytes()),'after':sha((OUT/name).read_bytes())}
def one(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
G='frontier_v15_civic_crossroads_geometry.gd'
def geom(s):
 s=one(s,'var crossroads_ridges:Dictionary={}','''const R192_RIVER_ID="v192_civic_ring_river_4p_geometry_v1"
var r192_river_ready=false
var r192_river_receipt:Dictionary={}
var crossroads_ridges:Dictionary={}''')
 s=one(s,'mirror_layout_id==OPENLANDS_IDS[4] and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0 and landscape_profile=="plain"','(mirror_layout_id==OPENLANDS_IDS[4] and landscape_profile=="plain" or r192_river_ready and mirror_layout_id==R192_RIVER_ID and landscape_profile=="river") and profile_id=="stronghold" and resource_profile=="belt" and resource_pattern==0')
 s=one(s,'mirror_layout_id=requested_layout_identity','r192_river_ready=false;r192_river_receipt.clear()\n\tmirror_layout_id=requested_layout_identity')
 return s+'''
# Private fresh map only. D4 orbit eligibility and full dry reachability are
# measured against the actual allocated map, never simulated decoration.
func r192_apply_native_river(extra_protected:Dictionary)->bool:
	if hex or player_count!=4 or width!=257 or inner_ring!=20 or mirror_layout_id!=OPENLANDS_IDS[4] or landscape_profile!="plain" or not pond_cells.is_empty():return false
	var protected:Dictionary=extra_protected.duplicate()
	for c:Vector2i in artery_cells:protected[c]=true
	for home:Dictionary in district_cells:
		for c:Vector2i in home:protected[c]=true
	for footprint:Array in stock_mask.values():
		for c:Vector2i in footprint:protected[c]=true
	for footprint:Array in civic_keep_cells:
		for c:Vector2i in footprint:protected[c]=true
	for flag:Vector2i in neutral:
		for c:Vector2i in area(flag,3):protected[c]=true
	var before:=distances_from(seats[0].entry)
	var water:Dictionary={}
	var fresh:Dictionary={}
	for y:int in range(-23,24):
		for x:int in range(-23,24):
			var c:=Vector2i(x,y)
			var radial:=distance(c)
			var gate:=mini(absi(x),absi(y))
			if absi(radial-inner_ring)<=2 and gate>central_gate_half_width:
				if protected.has(c) or static_solid[index(c)]!=1 or solid[index(c)]!=1:return false
				water[c]=true
			elif absi(radial-inner_ring)==3 and gate>central_gate_half_width+1:
				var orbit:Dictionary={}
				for p:Vector2i in [c,Vector2i(c.y,c.x)]:
					for t:int in range(4):orbit[rotate(p,t)]=true
				var valid=true
				for q:Vector2i in orbit:
					if protected.has(q) or not can_walk(q) or static_solid[index(q)]!=0 or before[index(q)]<0:valid=false;break
				if valid:
					for q:Vector2i in orbit:fresh[q]=true
	if fresh.size()<64:return false
	for c:Vector2i in fresh:
		water[c]=true
		solid[index(c)]=1;static_solid[index(c)]=1
	for c:Vector2i in water:pond_cells[c]=-1
	var valid:=_index_river_components() and pond_centers.size()==4
	var after:=distances_from(seats[0].entry)
	var before_count:=0
	var after_count:=0
	for i:int in before.size():
		if before[i]>=0:before_count+=1
		if after[i]>=0:after_count+=1
		if before[i]>=0 and after[i]<0 and not fresh.has(decode(i)):valid=false
	if after_count!=before_count-fresh.size():valid=false
	for c:Vector2i in artery_cells:
		if not can_walk(c) or after[index(c)]<0:valid=false
	for c:Vector2i in water:
		for t:int in range(4):
			if not water.has(rotate(c,t)) or not water.has(rotate(Vector2i(c.y,c.x),t)):valid=false
	var report:=describe_teams()
	if not report.get("valid",false) or report.near_landmark_counts[0]!=report.near_landmark_counts[1]:valid=false
	for landmark:Dictionary in report.get("landmarks",[]):
		if landmark.steps_by_seat.any(func(n):return n<0):valid=false
		var opposite:int=landmark.opposed_landmark
		if opposite<0 or landmark.advantage_steps!=-report.landmarks[opposite].advantage_steps:valid=false
	if not valid:
		for c:Vector2i in fresh:solid[index(c)]=0;static_solid[index(c)]=0
		pond_cells.clear();pond_centers.clear();return false
	landscape_profile="river";mirror_layout_id=R192_RIVER_ID;r192_river_ready=true
	r192_river_receipt={"schema":"vc-r192-native-ring-river/1","water":water.size(),"new_blocked":fresh.size(),"components":pond_centers.size(),"dry_before":before_count,"dry_after":after_count,"protected":protected.size(),"normal_routes":report,"all_prior_dry_except_new_water_connected":true,"d4_exact":true}
	return true
'''
edit(G,geom)
M='frontier_r50_timber_reserved_contacts_candidate.gd'
def model(s):
 a='func setup_candidate()->bool:\n'
 s=one(s,a,a+'\tr192_river_requested=false\n')
 a='\t# The ordinary old API remains dormant, including R49 traffic policy.'
 s=one(s,a,'\tr192_river_requested=false\n'+a)
 return s+'''
const R192_NATIVE_ARG="--r192-native-river-private"
const R192_OPEN_ID="v192_civic_ring_river_4p_model_v1"
var r192_river_requested=false
static func r192_native_river_requested()->bool:
	return not OS.has_feature("web") and R192_NATIVE_ARG in OS.get_cmdline_user_args()
func setup_r192_river_candidate()->bool:
	if not r192_native_river_requested() or not setup_candidate() or ticks!=0:return false
	var protected:Dictionary={}
	for row:Dictionary in stock:
		for c:Vector2i in map.area(row.pos,3):protected[c]=true
	for a:Dictionary in people.values():
		protected[a.pos]=true;protected[a.goal]=true
		for c:Vector2i in a.get("path",[]):protected[c]=true
	if not map.r192_apply_native_river(protected):
		open_ready=false;throughput_requested=false;traffic_requested=false;return false
	r192_river_requested=true
	open_identity=R192_OPEN_ID;roster_identity=R192_OPEN_ID
	satellite_layout_identity=R192_OPEN_ID+"-fields"
	team_report=map.describe_teams()
	return r192_river_identity() and roster_enabled() and satellite_enabled() and throughput_scope()
func r192_river_identity()->bool:
	return r192_river_requested and r192_native_river_requested() and open_ready and open_identity==R192_OPEN_ID and players.size()==4 and map.get_script()==OpenMap and map.r192_river_ready and map.mirror_layout_id==OpenMap.R192_RIVER_ID and map.landscape_profile=="river" and map.team_symmetry_layout() and development_profile==OPEN_MODEL_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()
func openlands_enabled()->bool:
	return r192_river_identity() if r192_river_requested else super.openlands_enabled()
func traffic_scope()->bool:
	return (traffic_requested and r192_river_identity() and roster_enabled()) if r192_river_requested else super.traffic_scope()
'''
edit(M,model)
S='frontier_r51_spacing_scope.gd'
def scope(s):
 s=one(s,'and controller(v.sim,v.bots) and','and playable_controller(v.sim,v.bots) and')
 return s+'''
# Keep historical codec identity exact; these are live fresh-play gates only.
static func river_model(g)->bool:
	return g!=null and g.get_script()==Model and g.r192_river_identity() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()
static func playable_model(g)->bool:return model(g) or river_model(g)
static func playable_controller(g,bot)->bool:
	if controller(g,bot):return true
	return river_model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
'''
edit(S,scope)
edit('frontier_r51_spacing_ai.gd',lambda s:one(s,'and g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] and','and (g.open_identity==SpacingModel.OPEN_MODEL_IDS[4] or g.r192_river_identity()) and'))
edit('frontier_r51_spacing_entry.gd',lambda s:s+'''
static func start_r192_native_river(count:int,seed:int)->Dictionary:
	if not Scope.Model.r192_native_river_requested() or count!=4 or seed!=1:return {"ok":false,"error":"r192_native_only"}
	var g=Scope.Model.new()
	if not g.setup_r192_river_candidate() or not Scope.river_model(g):return {"ok":false,"error":"r192_native_river_geometry"}
	g.enable_home_food_handoff(0)
	var bot=Scope.AI.new(g,0,seed)
	if not Scope.playable_controller(g,bot):return {"ok":false,"error":"r192_native_river_controller"}
	for s:int in range(1,4):
		if not bot._selected(s):return {"ok":false,"error":"r192_native_river_ai"}
	return {"ok":true,"preset":"r192_ring_river_private","model":g,"bot":bot,"seed":seed}
''')
V='frontier_r51_spacing_view.gd'
def view(s):
 s=s.replace('SpacingScope.model(sim)','SpacingScope.playable_model(sim)').replace('SpacingScope.controller(','SpacingScope.playable_controller(')
 s=one(s,'func r148_continue_enabled()->bool:\n\treturn SpacingScope.scene(self)','func r192_native_river_requested()->bool:return SpacingScope.Model.r192_native_river_requested()\n\nfunc r148_continue_enabled()->bool:\n\treturn not r192_native_river_requested() and SpacingScope.scene(self)')
 s=one(s,'var r:=SpacingEntry.start(SpacingScope.PRESET,count,session_seed)','var r:=SpacingEntry.start_r192_native_river(count,session_seed) if r192_native_river_requested() else SpacingEntry.start(SpacingScope.PRESET,count,session_seed)')
 s=one(s,'\tif not ok:\n\t\t_show_lab_menu();lab_status.text="未能重建四人戰場";return false','\tif not ok or (SpacingScope.river_model(sim) and not is_instance_valid(world.get_node_or_null("R192NativeRingRiver"))):\n\t\t_show_lab_menu();lab_status.text="未能重建四人戰場";return false')
 s=one(s,'pause_ui=R118Pause.new()','pause_ui=SpacingPause.new() if SpacingScope.river_model(sim) else R118Pause.new()')
 s=one(s,'\tpause_ui.manual_save_requested.connect(r118_request_manual_save)','\tif pause_ui is R118Pause:pause_ui.manual_save_requested.connect(r118_request_manual_save)')
 s=one(s,'if save_busy or not SpacingScope.active_view(self) or not match_paused or not pause_ui is R118Pause:return','if save_busy or not SpacingScope.model(sim) or not SpacingScope.active_view(self) or not match_paused or not pause_ui is R118Pause:return')
 s=one(s,'if SpacingScope.active_view(self) and match_paused and sim.get_instance_id()==model_id and sim.ticks==tick and pause_ui is R118Pause:','if SpacingScope.model(sim) and SpacingScope.active_view(self) and match_paused and sim.get_instance_id()==model_id and sim.ticks==tick and pause_ui is R118Pause:')
 s=one(s,'\tr82_environment.bind_ground(self)','\tr82_environment.bind_ground(self)\n\tif SpacingScope.river_model(sim):\n\t\tvar river:=PondArt.build(sim.map,sight_texture)\n\t\tif is_instance_valid(river):river.name="R192NativeRingRiver";world.add_child(river)')
 s=one(s,'if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="手動新增存檔｜可從已核驗紀錄恢復" if r148_continue_enabled() else "手動新增存檔｜暫未開放續玩"','if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="環河渡口｜本戰局不儲存" if SpacingScope.river_model(sim) else ("手動新增存檔｜可從已核驗紀錄恢復" if r148_continue_enabled() else "手動新增存檔｜暫未開放續玩")')
 return s
edit(V,view)
for n in ['frontier_r70_native_four_hd.gd','frontier_r82_native_environment.gd','frontier_r66_spacing_squad_formation.gd']:
 edit(n,lambda s:s.replace('Scope.model(','Scope.playable_model('))
edit('frontier_r118_spacing_records_title.gd',lambda s:one(one(s,'var area:=_safe_logical()\n\tvar gap:float','if owner_view.r192_native_river_requested():\n\t\trecords_button.hide();return\n\tvar area:=_safe_logical()\n\tvar gap:float'),'func _open_records():\n','func _open_records():\n\tif is_instance_valid(owner_view) and owner_view.r192_native_river_requested():return\n'))
edit('frontier_r158_native_title_modes.gd',lambda s:one(s,'\tif rows.size()<2:return\n\tvar label:String=EXPECTED[chosen].label','\tif chosen==4 and t.owner_view.r192_native_river_requested():\n\t\tt.title_new.text="環河渡口 · 私人試玩";t.mode_name.text="環河渡口";t.mode_meta.text="257 格 · 3 名電腦 · 不儲存"\n\t\treturn\n\tif rows.size()<2:return\n\tvar label:String=EXPECTED[chosen].label'))
receipt={'schema':'vc-r192-native-river-map-source/1','base_source':'1513cc912d06a4b4ba95d7b83b5bc3bccc1fcefa2b6fcb9cdb8904c67b0a7121','base_import':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b','source_only':True,'runtime':False,'public':False,'patches':patches}
(ROOT/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
