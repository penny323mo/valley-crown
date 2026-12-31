extends RefCounted
## Opt-in presentation-only bridge for exact R164 Crossroads Standard v2 /
## Timber v3. The Godot model, AI, saves and raw native context rules remain
## authoritative. No renderer replacement or backend performance claim.
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const PROTOCOL="vc-crossroads-render/1"
const TevySettlement=preload("res://frontier_v22_tevy_settlement_authority.gd")
const CurrentTerrain=preload("res://frontier_v22_current_terrain_authority.gd")
const CurrentStockArt=preload("res://frontier_v22_current_stock_art_authority.gd")
const NonwoodStockArt=preload("res://frontier_v23_nonwood_stock_art_authority.gd")
const AshSettlementArt=preload("res://frontier_v25_current_ash_settlement_authority.gd")
const OutpostStockPresentation=preload("res://frontier_v26_current_outpost_stock_presentation.gd")
const NativeDrawBudget=preload("res://frontier_v24_external_battle_draw_budget.gd")
const HOST="ValleyCrownRenderBridge"
const PRODUCT="res://frontier_v15_civic_crossroads_product_landscape_view.gd"
const MAX_REQUEST=4096
const MAX_SNAPSHOT_BYTES=2*1024*1024
var owner:WeakRef
var host
var request_callback
var last_model_id:=0
var epoch:=0
var seq:=0
var last_publish_ms:=-10000
var last_request_id:=0
var busy:=false
var applying:=false
var disposed:=false
var qa_native:=false
var draw_budget=NativeDrawBudget.new()
var draw_budget_last:Dictionary={}
var qa_r222_draw_budget:=false
var qa_r229_barracks_preview:=false
var qa_construction_source_art_v2:=false
var qa_construction_count_two_paid_v3:=false
var qa_construction_count_six_paid_v3:=false
var qa_construction_progress_art_v3:=false
var qa_r186_art:=false
var qa_r188_stock_art:=false
var qa_r190_count_art:=false
# Explicitly independent nonwood scope; old packet/default unchanged.
var qa_r216_nonwood_art:=false
# Separate exact Timber four-player current Ash completed visual authority.
var qa_r280_ash_settlement_art:=false
var qa_r281_outpost_stock_presentation:=false
# Explicit independent current native DonorPolearm source identity only.
var qa_actual_current_armour_source:=false
# Separate default-off actual current procedural mounted source and impact event.
var qa_mounted_visual_current_source:=false
var mounted_current_model:WeakRef
var mounted_current_session:=0
var mounted_current_events:Dictionary={}
var qa_r281_outpost_support_cpu_cache:=false
var _outpost_support_cpu_cache=OutpostStockPresentation.NativeSurfaceCache.new()
# Explicitly opt-in exact actual native contextual-slot bridge. Existing routes unchanged.
var qa_r198_grand_slots:=false
# Explicit current price display transport only. No payment or input change.
var qa_r273_command_prices:=false
# Private read-only selected-worker logistics witness, default absent.
var qa_r272_logistics_probe:=false
var logistics_model:WeakRef
var logistics_session:=0
var logistics_serial:=0
var logistics_events:Array=[]
# Opt-in presentation transport only; legacy /1 (including R186 art) is unchanged.
var art_cache_key:Array=[]
var art_cache_payload:Dictionary={}
var art_cache_digest:=""
var art_gate_cache_blocked:=false
var art_cache_hits:=0
var art_cache_misses:=0
var qa_r188_art_cache:=false
var core_fog_map_id:=0
var core_fog_current:PackedByteArray
var core_fog_explored:PackedByteArray
var core_fog_packet:Dictionary={}
var core_fog_hits:=0
var core_fog_misses:=0

func _init(v=null,native_qa:bool=false):
	if is_instance_valid(v):owner=weakref(v)
	qa_native=native_qa
func v():
	return owner.get_ref() if owner!=null else null
func scope()->bool:
	var g=v()
	if disposed or not is_instance_valid(g) or g.get_script()==null or g.get_script().resource_path!=PRODUCT:return false
	if not g._lab_scope() or g.staff_overview or g.title_active or g.transition_pending or not g.lab_wide or g.seat!=0:return false
	if not is_instance_valid(g.camera) or g.sim==null or g.bots==null:return false
	var version:=Versions.version(g.bots)
	return version in [Versions.NEW,Versions.TIMBER] and Versions.map_scope(g.sim) and Versions.controller(g.sim,g.bots)
func input_allowed()->bool:
	var g=v()
	return scope() and not g.orientation_suspended and not g.match_paused and g.debrief==null and not g.match_menu_open() and not g.expanded_map_open() and not is_instance_valid(g.realm_lobby.layer) and g.sim.winner<0 and g.sim._live(g.seat) and g.touch.positions.is_empty()
func session()->int:
	var g=v()
	if not scope():return 0
	var id:int=g.sim.get_instance_id()
	if id!=last_model_id:
		last_model_id=id;epoch+=1;last_request_id=0;seq=0
		_invalidate_art_cache();_invalidate_core_fog_cache()
		art_gate_cache_blocked=false
	return epoch
func _vec2(q:Vector2)->Array:
	return [q.x,q.y]
func _cell(q:Vector2i)->Array:
	return [q.x,q.y]
func _vec3(q:Vector3)->Array:
	return [q.x,q.y,q.z]
func _visible(g,p:Vector2i)->bool:
	# Conservative intersection of actual human view and model authorization;
	# never export enemy entries outside current sight or staff overview.
	return g.visible_now(p) and g.sim._visible(g.seat,p)
# Independent current native mounted procedural art readout. No enemy mode,
# target, path, HP, cooldown or model/save field enters this wire.
func _mounted_current_source_enabled(g)->bool:
	return scope() and g.seat==0 and Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size()==4 and g.sim.map.radius==128 and not g.sim.map.hex and ((qa_mounted_visual_current_source and qa_native) or (host!=null and str(host.mounted_visual_source_profile)=="vc-current-native-mounted-procedural-pose-v1"))
func _mounted_current_actor(g,id:int)->bool:
	if not _mounted_current_source_enabled(g) or not g.sim.people.has(id) or not g.units.has(id):return false
	var a:Dictionary=g.sim.people[id];var n:Node3D=g.units[id]
	return a.kind=="horse" and a.hp>0.0 and _visible(g,a.pos) and is_instance_valid(n) and n.is_visible_in_tree() and not n.has_meta("rig_anim") and n.has_meta("mount_body") and n.has_meta("mount_rider") and n.has_meta("mount_lance") and n.has_meta("mount_legs") and n.has_meta("mount_arm") and n.has_meta("mount_forearm") and n.has_meta("mount_grip") and n.has_meta("mount_shoulder")
func _mounted_local_matrix(n:Node3D)->Array:
	var t:Transform3D=n.transform
	var out:Array=[]
	for c:Vector3 in [t.basis.x,t.basis.y,t.basis.z,t.origin]:
		if not c.is_finite() or maxf(maxf(absf(c.x),absf(c.y)),absf(c.z))>16.:return []
		out.append([c.x,c.y,c.z])
	if not is_finite(t.basis.determinant()) or absf(t.basis.determinant())<0.0000001:return []
	return out
func _mounted_current_pose(g,id:int,model:Node3D)->Dictionary:
	if not _mounted_current_actor(g,id) or not is_same(g.units[id],model):return {}
	var body:Node3D=model.get_meta("mount_body",null) as Node3D
	var rider:Node3D=model.get_meta("mount_rider",null) as Node3D
	var lance:Node3D=model.get_meta("mount_lance",null) as Node3D
	if not is_instance_valid(body) or not is_instance_valid(rider) or not is_instance_valid(lance):return {}
	var grip:Node3D=model.get_meta("mount_grip",null) as Node3D
	var arm:MeshInstance3D=model.get_meta("mount_arm",null) as MeshInstance3D
	var forearm:MeshInstance3D=model.get_meta("mount_forearm",null) as MeshInstance3D
	var shoulder:Variant=model.get_meta("mount_shoulder",null)
	if not is_instance_valid(grip) or not is_instance_valid(arm) or not is_instance_valid(forearm) or not shoulder is Vector3 or not shoulder.is_equal_approx(Vector3(.139,.291,-.006)) or not model.is_ancestor_of(body) or not body.is_ancestor_of(rider) or grip.get_parent()!=rider or arm.get_parent()!=rider or forearm.get_parent()!=rider or lance.get_parent()!=grip:return {}
	# Exact native frontier_mount.gd reposition: center (a+b)/2, basis.z length |a-b|/2+.028.
	# Validate actual visible source arm geometry; never expose model cooldown or attack target.
	var bend:Vector3=arm.transform.origin*2.-shoulder
	var end:Vector3=grip.position
	var a_vec:Vector3=bend-shoulder;var f_vec:Vector3=end-bend
	if a_vec.length()<=.001 or f_vec.length()<=.001 or forearm.transform.origin.distance_to((bend+end)*.5)>.0001:return {}
	if absf(arm.transform.basis.z.length()-(a_vec.length()*.5+.028))>.0001 or absf(forearm.transform.basis.z.length()-(f_vec.length()*.5+.028))>.0001:return {}
	if arm.transform.basis.z.normalized().distance_to(a_vec.normalized())>.0001 or forearm.transform.basis.z.normalized().distance_to(f_vec.normalized())>.0001 or absf(arm.transform.basis.x.length()-.047)>.0001 or absf(forearm.transform.basis.x.length()-.039)>.0001:return {}
	var legs:Variant=model.get_meta("mount_legs",null)
	if not legs is Array or legs.size()!=4:return {}
	for leg:Variant in legs:
		if not leg is Dictionary:return {}
		for k:String in ["upper","lower","hoof"]:
			var part:Node3D=leg.get(k,null) as Node3D
			if not is_instance_valid(part) or not body.is_ancestor_of(part):return {}
	var rows:Dictionary={}
	for k:String in ["body","rider","grip","lance","arm","forearm"]:
		var n:Node3D=body if k=="body" else rider if k=="rider" else grip if k=="grip" else lance if k=="lance" else arm if k=="arm" else forearm
		var m:Array=_mounted_local_matrix(n)
		if m.size()!=4:return {}
		rows[k]=m
	var a:Dictionary=g.sim.people[id]
	return {"schema":"vc-current-native-mounted-procedural-pose-v1","id":id,"team":int(g.sim.players[a.seat].team),"source_tick":int(g.sim.ticks),"source":"original-native-procedural-mount","body":rows.body,"rider":rows.rider,"grip":rows.grip,"lance":rows.lance,"shoulder":_vec3(shoulder),"arm":rows.arm,"forearm":rows.forearm}
func _release_mounted_current_observer():
	var model:Variant=mounted_current_model.get_ref() if mounted_current_model!=null else null
	var cb:=Callable(self,"_on_mounted_current_committed")
	if is_instance_valid(model) and model.is_connected("mounted_visual_action_committed",cb):model.disconnect("mounted_visual_action_committed",cb)
	mounted_current_model=null;mounted_current_session=0;mounted_current_events.clear()
func _sync_mounted_current_observer(g,sid:int):
	if sid<=0 or not _mounted_current_source_enabled(g):_release_mounted_current_observer();return
	var model:Variant=mounted_current_model.get_ref() if mounted_current_model!=null else null
	if mounted_current_session==sid and is_instance_valid(model) and is_same(model,g.sim):return
	_release_mounted_current_observer()
	var cb:=Callable(self,"_on_mounted_current_committed")
	if not g.sim.has_signal("mounted_visual_action_committed") or g.sim.connect("mounted_visual_action_committed",cb)!=OK:return
	mounted_current_model=weakref(g.sim);mounted_current_session=sid
func _on_mounted_current_committed(id:int,source_tick:int):
	var g=v()
	if mounted_current_session<=0 or not _mounted_current_source_enabled(g):return
	var model:Variant=mounted_current_model.get_ref() if mounted_current_model!=null else null
	if not is_instance_valid(model) or not is_same(model,g.sim) or int(g.sim.ticks)!=source_tick:return
	if _mounted_current_actor(g,id):mounted_current_events[id]=source_tick
func _prune_mounted_current_events(g):
	for id:int in mounted_current_events.keys():
		var e:int=mounted_current_events[id]
		if e>g.sim.ticks or g.sim.ticks-e>12 or not _mounted_current_actor(g,id):mounted_current_events.erase(id)
func _invalidate_core_fog_cache():
	core_fog_map_id=0;core_fog_current=PackedByteArray();core_fog_explored=PackedByteArray();core_fog_packet={}
func _terrain_cached(g)->Dictionary:
	# Exact actual source arrays, not tick-only memoization: current and
	# explored sight can mutate during native raw actions or camera refresh.
	var id:int=g.sim.map.get_instance_id()
	var cur:PackedByteArray=g.sight_now
	var seen:PackedByteArray=g.sight_then
	if id!=core_fog_map_id or core_fog_packet.is_empty():
		_invalidate_core_fog_cache()
		core_fog_map_id=id
		core_fog_packet=_terrain(g)
		core_fog_current=cur.duplicate()
		core_fog_explored=seen.duplicate()
		core_fog_misses+=1
		return core_fog_packet
	if seen!=core_fog_explored:
		# Exact native original generator; cannot substitute static hidden map
		# grid or assume explored never decreases on a restored/new state.
		core_fog_packet=_terrain(g)
		core_fog_current=cur.duplicate()
		core_fog_explored=seen.duplicate()
		core_fog_misses+=1
	elif cur!=core_fog_current:
		core_fog_packet=core_fog_packet.duplicate(false)
		core_fog_packet["current_b64"]=Marshalls.raw_to_base64(cur)
		core_fog_current=cur.duplicate()
		core_fog_misses+=1
	else:core_fog_hits+=1
	return core_fog_packet
func _terrain(g)->Dictionary:
	var width:int=g.sim.map.width
	assert(g.sight_now.size()==width*width and g.sight_then.size()==width*width)
	var data:=PackedByteArray()
	data.resize(width*width);data.fill(0)
	for i:int in data.size():
		var q:Vector2i=g.sim.map.decode(i)
		if g.sim.map.distance(q)>=g.sim.map.radius:
			data[i]=255
		elif g.sight_then[i]>0:
			data[i]=2 if g.sim.map.pond_cells.has(q) else (3 if g.sim.map.highland_cells.has(q) else 1)
	return {"width":width,"radius":g.sim.map.radius,"hex":g.sim.map.hex,"cell_m":g.CELL,"current_b64":Marshalls.raw_to_base64(g.sight_now),"explored_b64":Marshalls.raw_to_base64(g.sight_then),"known_terrain_b64":Marshalls.raw_to_base64(data),"terrain_codes":{"unknown":0,"grass":1,"water":2,"highland":3,"off_map":255}}
func _clipped_control_rect(g,c:Control)->Rect2:
	var r:Rect2=c.get_global_rect().intersection(g.get_viewport().get_visible_rect())
	var p:Node=c.get_parent()
	while is_instance_valid(p):
		if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
		p=p.get_parent()
	return r
func _world_input_exclusions()->Array:
	var g=v();var out:Array=[]
	if not scope():return out
	for node:Node in g.find_children("*","Control",true,false):
		var c:=node as Control
		if c==null or not c.is_visible_in_tree():continue
		# Exactly actual visible controls that STOP mouse propagation, plus all
		# real Button rectangles (including disabled); native GUI remains final.
		if c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button:continue
		var r:=_clipped_control_rect(g,c)
		if r.size.x>0. and r.size.y>0.:out.append([r.position.x,r.position.y,r.size.x,r.size.y])
	return out
func _world_point(g,p:Vector2)->bool:
	if not _inside(g,p):return false
	for a:Array in _world_input_exclusions():
		if Rect2(a[0],a[1],a[2],a[3]).has_point(p):return false
	return true
func lifecycle_state()->String:
	var g=v()
	if not scope():return "inactive"
	if g.orientation_suspended:return "orientation"
	if g.pocket_busy:return "saving"
	if g.debrief!=null:return "debrief"
	if g.match_menu_open():return "match_menu"
	if g.expanded_map_open():return "map"
	if g.match_paused:
		if is_instance_valid(g.pause_ui) and is_instance_valid(g.pause_ui.confirmation) and g.pause_ui.confirmation.is_visible_in_tree():return "confirm"
		return "paused"
	return "battle"
func _lifecycle_add(g,out:Dictionary,button,action:String):
	if not is_instance_valid(button) or not button is Button or button.disabled or not button.is_visible_in_tree():return
	var r:=_clipped_control_rect(g,button)
	if r.size.x<1. or r.size.y<1. or button.pressed.get_connections().is_empty():return
	out["lifecycle:"+str(button.get_instance_id())]={"button":button,"action":action,"rect":r}
func _lifecycle_buttons()->Dictionary:
	var g=v();var rows:Dictionary={};var state:=lifecycle_state()
	if state in ["inactive","orientation","saving"] or not g.touch.positions.is_empty() or is_instance_valid(g.realm_lobby.layer):return rows
	var pause=g.pause_ui
	if state=="battle":
		if is_instance_valid(pause):_lifecycle_add(g,rows,pause.open_button,"pause")
		_lifecycle_add(g,rows,g.find_child("RealmMatchMenu",true,false),"open_match_menu")
		_lifecycle_add(g,rows,g.map_expand_button,"open_map")
	elif state=="paused" and is_instance_valid(pause):
		if not g.external_viewport_recovery_active():_lifecycle_add(g,rows,pause.resume_button,"resume")
		elif g.external_viewport_resume_ready():
			_lifecycle_add(g,rows,pause.resume_button,"resume_external_renderer")
			# Bind visible authority token to this hold challenge, not just
			# the long-lived native Button instance shared by later holds.
			var token:="lifecycle:"+str(pause.resume_button.get_instance_id())
			if rows.has(token):
				rows[token+":generation:"+str(g.external_viewport_recovery_snapshot().generation)]=rows[token]
				rows.erase(token)
		_lifecycle_add(g,rows,pause.save_button,"request_save")
		_lifecycle_add(g,rows,pause.find_child("ReturnPocketTitle",true,false),"request_title")
	elif state=="confirm" and is_instance_valid(pause):
		# Only the top actual confirmation controls, never underlying modal.
		if pause.pending_action in ["save","title"]:
			_lifecycle_add(g,rows,pause.cancel_button,"cancel_"+pause.pending_action)
			_lifecycle_add(g,rows,pause.confirmed_button,"confirm_"+pause.pending_action)
	elif state=="match_menu":
		_lifecycle_add(g,rows,g.find_child("RealmCloseMatchMenu",true,false),"close_match_menu")
	elif state=="map":
		_lifecycle_add(g,rows,g.find_child("ExpandedMapReturn",true,false),"close_map")
		_lifecycle_add(g,rows,g.find_child("ExpandedMapPause",true,false),"pause")
	elif state=="debrief":
		for node:Node in g.find_children("*","Button",true,false):
			for cn:Dictionary in node.pressed.get_connections():
				var c:Callable=cn.get("callable",Callable())
				if c.is_valid() and is_same(c.get_object(),g) and String(c.get_method())=="command" and c.get_bound_arguments()==["debrief_title"]:_lifecycle_add(g,rows,node,"return_finished_title")
	return rows
func _lifecycle_rows()->Array:
	var out:Array=[];var rows:=_lifecycle_buttons();var keys:Array=rows.keys();keys.sort()
	for token:String in keys:
		var a:Dictionary=rows[token]
		out.append({"token":token,"action":a.action,"label":a.button.text,"rect":[a.rect.position.x,a.rect.position.y,a.rect.size.x,a.rect.size.y]})
	return out
func _lifecycle_label()->String:
	var g=v()
	if not scope() or not is_instance_valid(g.pause_ui):return ""
	var p=g.pause_ui
	if lifecycle_state()=="confirm" and is_instance_valid(p.confirm_text):return p.confirm_text.text
	return p.mode_label.text if is_instance_valid(p.mode_label) and lifecycle_state() in ["paused","saving"] else ""
func _visual_animation(model:Node3D)->Dictionary:
	# Read only visible visual pose already rendered; never infer private
	# path/attack target/destination. Original gameplay animation stays owner.
	if not model.has_meta("rig_anim"):return {}
	var p=model.get_meta("rig_anim",null)
	if not is_instance_valid(p) or not p is AnimationPlayer:return {}
	var clip:String=String(p.current_animation)
	if clip.is_empty() or not p.has_animation(clip):return {}
	return {"clip":clip,"phase":float(p.current_animation_position),"speed":float(p.speed_scale),"playing":p.is_playing(),"native_farmer":model.has_meta("licensed_farmer"),"faction":String(model.get_meta("visual_faction",""))}
func _actual_current_armour_scope(g)->bool:
	# Exact first private typed Timber4; no broader route, staff, reveal or model change.
	return (qa_native and qa_actual_current_armour_source or host!=null and str(host.current_armour_source_profile)=="vc-current-donor-polearm-source-v1") and scope() and Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size()==4 and g.sim.map.radius==128 and not g.sim.map.hex and g.sim.armory_enabled()
func _actual_current_armour_source(g,a:Dictionary,model:Node3D,visual:Dictionary)->Dictionary:
	# Existing actor row only; both native sight authorities required EVEN for allied.
	if not _actual_current_armour_scope(g) or a.kind!="armour" or a.hp<=0.0 or not _visible(g,a.pos) or not model.is_visible_in_tree() or model.get_meta("donor_polearm",false)!=true:return {}
	var rig:Node3D=model.get_meta("rig_mesh",null) as Node3D
	var mesh:MeshInstance3D=model.get_meta("donor_mesh",null) as MeshInstance3D
	var anim:AnimationPlayer=model.get_meta("rig_anim",null) as AnimationPlayer
	if not is_instance_valid(rig) or not is_instance_valid(mesh) or not is_instance_valid(anim) or not model.is_ancestor_of(rig) or not rig.is_ancestor_of(mesh) or not rig.is_ancestor_of(anim):return {}
	if rig.scene_file_path!="res://art/frontier_donor/man-at-arms.glb" or not rig.scale.is_equal_approx(Vector3.ONE*.78) or mesh.mesh==null or not mesh.mesh is ArrayMesh or mesh.skin==null:return {}
	if mesh.mesh.get_surface_count()!=1 or mesh.skin.get_bind_count()!=17:return {}
	var source_mesh:ArrayMesh=mesh.mesh as ArrayMesh
	var arrays:Array=source_mesh.surface_get_arrays(0)
	var index:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	if source_mesh.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES or index.size()!=18597:return {}
	var skeleton:Skeleton3D=mesh.get_node_or_null(mesh.skeleton) as Skeleton3D
	if not is_instance_valid(skeleton) or not rig.is_ancestor_of(skeleton) or skeleton.get_bone_count()<17:return {}
	var base:StandardMaterial3D=mesh.mesh.surface_get_material(0) as StandardMaterial3D
	var applied:StandardMaterial3D=mesh.get_surface_override_material(0) as StandardMaterial3D
	if base==null or applied==null or base.albedo_texture==null or applied.albedo_texture==null or not is_equal_approx(applied.metallic,.48) or not is_equal_approx(applied.roughness,base.roughness) or applied.albedo_color!=base.albedo_color or applied.normal_texture!=base.normal_texture or applied.roughness_texture!=base.roughness_texture or applied.metallic_texture!=base.metallic_texture:return {}
	var team:int=g.sim.players[a.seat].team
	var texture_variant:String=""
	if team==0 and applied.albedo_texture.resource_path=="res://art/frontier_donor/warden-atlas.png":texture_variant="warden-atlas"
	elif team==1 and is_same(applied.albedo_texture,base.albedo_texture):texture_variant="original-atlas"
	else:return {}
	var clips:Array=Array(anim.get_animation_list())
	clips.sort()
	if clips!=["Attack","Idle","Run","Walk"]:return {}
	var current_clip:String=String(visual.get("clip",""))
	if current_clip not in clips or not anim.has_animation(current_clip):return {}
	var current:Animation=anim.get_animation(current_clip)
	var phase:float=float(visual.get("phase",-1.0))
	if current==null or not is_finite(phase) or phase<0.0 or phase>current.length+0.00001 or String(anim.current_animation)!=current_clip:return {}
	var loop_expected:int=Animation.LOOP_NONE if current_clip=="Attack" else Animation.LOOP_LINEAR
	if current.loop_mode!=loop_expected:return {}
	return {"schema":"vc-current-donor-polearm-source-v1","actual_source_path":rig.scene_file_path,"id":int(a.id),"team":team,"texture_variant":texture_variant,"root_scale":rig.scale.x,"triangles":int(index.size()/3),"skin_binds":mesh.skin.get_bind_count(),"native_skeleton_bones":skeleton.get_bone_count(),"clip":current_clip,"loop_mode":int(current.loop_mode),"duration":current.length,"metallic":applied.metallic}
func _grand_slot_enabled()->bool:
	return (qa_native and qa_r198_grand_slots) or (host!=null and str(host.grand_slot_commands)=="r198-current-grand-v1")
func _grand_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
	if not _grand_slot_enabled() or not c.is_valid() or String(c.get_method())!="_invoke":return {}
	var controls:Variant=g.get("grand_controls")
	if not is_instance_valid(controls) or not is_same(c.get_object(),controls) or not is_same(controls.view,g):return {}
	var script:Script=controls.get_script()
	if script==null or script.resource_path!="res://frontier_grand_controls.gd":return {}
	var args:Array=c.get_bound_arguments()
	if args.size()!=1 or not args[0] is int:return {}
	var slot:int=args[0]
	if slot<0 or slot>=controls.buttons.size() or slot>=controls.actions.size() or not is_same(controls.buttons[slot],b):return {}
	if b.name!="GrandAction%d"%slot or not controls._actions_open() or not b.is_visible_in_tree() or b.disabled:return {}
	var action:String=String(controls.actions[slot])
	# Scope only exact live action, never expose inactive/cancelled slot or
	# lifecycle controls through this path. Actual original callback owns cost.
	if action.is_empty() or action in ["grand_noop","grand_charter_done","grand_charter_wait","grand_market_wait","open_match_menu","close_match_menu","home","two","four","six","rematch","debrief_title","grand_toggle","grand_forestry_toggle"]:return {}
	var picked:Array=g.picked_units().duplicate()
	picked.sort()
	# Dynamic native slots are reused for different commands and for arm/cancel.
	# Bind token to exact current session, callback slot, action and visible
	# selection/pending/label so a stale browser card cannot execute a new action.
	var context:Array=[session(),slot,action,picked,int(g.selected_facility),String(g.pending),b.text]
	var fingerprint:String=JSON.stringify(context).sha256_text()
	var token:String="button:"+str(b.get_instance_id())+":grand:"+fingerprint
	return {"token":token,"button":b,"action":action,"method":"grand_slot","rect":box}
# Exact same presentation-only controls already owned by the active native
# view. Never expose a folded/paged hidden gameplay button.
func _presentation_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
	if not _grand_slot_enabled() or not c.is_valid() or not is_same(c.get_object(),g) or not b.is_visible_in_tree() or b.disabled:return {}
	if not g.pending.is_empty() or g.rally_mode or g.construction_retreat_actor>=0:return {}
	var method:String=String(c.get_method())
	var args:Array=c.get_bound_arguments()
	if args.size()!=1:return {}
	var action:String=""
	if method=="compact_grid_manual" and args[0] is bool and g.compact_grid_retract_enabled():
		if bool(args[0]) and b.name=="CompactGridReopen" and is_same(b,g.compact_grid_reopen) and not g.compact_grid_want_open:action="deck_open"
		elif not bool(args[0]) and b.name=="CompactGridClose" and is_same(b,g.compact_grid_close) and g.compact_grid_want_open:action="deck_close"
	elif method=="change_console_page" and args[0] is int and g.console_active and is_instance_valid(g.compact_action_grid) and g.compact_action_grid.is_visible_in_tree():
		if int(args[0])==1 and b.name=="NextCommandPage" and is_same(b,g.console_next):action="deck_next"
		elif int(args[0])==-1 and b.name=="PreviousCommandPage" and is_same(b,g.console_prev):action="deck_prev"
	if action.is_empty():return {}
	var picked:Array=g.picked_units().duplicate()
	picked.sort()
	var context:Array=[session(),action,method,args,picked,int(g.selected_facility),String(g.pending),String(g.deck_category),bool(g.compact_grid_want_open),int(g.console_page),b.text,[box.position.x,box.position.y,box.size.x,box.size.y]]
	var token:String="button:"+str(b.get_instance_id())+":presentation:"+JSON.stringify(context).sha256_text()
	return {"token":token,"button":b,"action":action,"method":"presentation_control","rect":box}
func _authorized_buttons()->Dictionary:
	var g=v()
	var out:Dictionary={}
	if not input_allowed():return out
	# Only the existing currently enabled & visible button with its live
	# pressed signal. Never call model mutation methods or fabricate commands.
	var rect:Rect2=g.get_viewport().get_visible_rect()
	for node:Node in g.find_children("*","Button",true,false):
		var b:=node as Button
		if b==null or b.disabled or not b.is_visible_in_tree():continue
		var box:Rect2=b.get_global_rect()
		if box.size.x<1.0 or box.size.y<1.0 or not rect.encloses(box):continue
		for connection:Dictionary in b.pressed.get_connections():
			var c:Callable=connection.get("callable",Callable())
			if not c.is_valid():continue
			if not is_same(c.get_object(),g):
				var slot_row:=_grand_slot_row(g,b,c,box)
				if not slot_row.is_empty():
					out[slot_row.token]=slot_row
					break
				continue
			var presentation_row:=_presentation_slot_row(g,b,c,box)
			if not presentation_row.is_empty():
				out[presentation_row.token]=presentation_row
				break
			var method:String=String(c.get_method())
			if method not in ["command","set_deck_category"]:continue
			var args:Array=c.get_bound_arguments()
			if args.size()!=1 or not args[0] is String:continue
			var action:String=args[0]
			# Exclude title, transitions, save, rematch and app settings.
			if action in ["open_match_menu","close_match_menu","home","two","four","six","rematch","debrief_title","grand_toggle","grand_forestry_toggle"]:continue
			var token:String="button:"+str(b.get_instance_id())
			out[token]={"button":b,"action":action,"method":method,"rect":box}
			break
	return out
# Actual UI child label & effective payment table must agree. Do not infer
# cost from action string on browser or expose disabled/invisible/cancel rows.
func _actual_grand_build_display_cost(g,b:Button,action:String,method:String)->Array:
	if not ((qa_native and qa_r273_command_prices) or (host!=null and str(host.current_command_price_profile)=="r273-authorized-native-build-cost-v1")):return []
	if method!="command" or action not in ["barracks","stable"] or g.pending==action or b.disabled or not b.is_visible_in_tree():return []
	if not g.command_prices.has(action):return []
	var entry:Dictionary=g.command_prices[action]
	var row:Control=entry.get("row") as Control
	if not is_instance_valid(row) or row.get_parent()!=b or row.name!="CommandPrice" or not row.is_visible_in_tree():return []
	var items:Variant=entry.get("items")
	if not items is Array or items.is_empty():return []
	var cost:Array=[0,0,0]
	var seen:Dictionary={}
	for item:Variant in items:
		if not item is Dictionary:return []
		var index:Variant=item.get("index")
		var amount:Variant=item.get("cost")
		var label:Label=item.get("label") as Label
		var node:Control=item.get("node") as Control
		if not index is int or index<0 or index>=3 or seen.has(index) or not amount is int or amount<=0:return []
		if not is_instance_valid(label) or not is_instance_valid(node) or node.get_parent()!=row or label.get_parent()!=node or not label.is_visible_in_tree() or label.text!=str(amount):return []
		seen[index]=true
		cost[index]=amount
	var spec:Dictionary=g.sim._building_spec(action)
	if not spec.has("cost") or not spec.cost is Array or spec.cost!=cost:return []
	return cost

func _button_rows()->Array:
	var rows:Array=[]
	var buttons:=_authorized_buttons()
	var keys:Array=buttons.keys();keys.sort()
	for token:String in keys:
		var a:Dictionary=buttons[token]
		var b:Button=a.button
		var row:Dictionary={"token":token,"action":a.action,"label":b.text,"method":a.method,"rect":[a.rect.position.x,a.rect.position.y,a.rect.size.x,a.rect.size.y]}
		var display_cost:Array=_actual_grand_build_display_cost(v(),b,a.action,a.method)
		if not display_cost.is_empty():row["display_cost"]=display_cost
		rows.append(row)
	return rows
func _projection(g)->Dictionary:
	var c:Camera3D=g.camera
	var rect:Rect2=g.get_viewport().get_visible_rect()
	var basis:=c.global_transform.basis
	return {"logical_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"position":_vec3(c.global_position),"basis":[_vec3(basis.x),_vec3(basis.y),_vec3(basis.z)],"focus":_vec3(g.focus),"orthographic_size":c.size,"keep_aspect":int(c.keep_aspect),"near":c.near,"far":c.far}
var qa_exact_cpu_terrain_backing:=false
func _exact_cpu_terrain_backing_enabled(g)->bool:
	return g.sim.players.size()==4 and ((qa_native and qa_exact_cpu_terrain_backing) or (host!=null and str(host.exact_cpu_terrain_backing_profile)=="vc-current-native-cpu-terrain-backing/1"))
func _art_delta_enabled()->bool:
	return (qa_native and qa_r188_art_cache) or (host!=null and str(host.art_delta)=="r188-sha256-v1")
func _invalidate_art_cache():
	art_cache_key=[];art_cache_payload={};art_cache_digest=""
static func _gate_revision_is_initial(revision:Variant)->bool:
	return revision is int and revision==1
func _terrain_art_key(g)->Array:
	# Revisions are the actual source upload counters of the exact current
	# Timber visual helper. The static civic textures are mount-time only;
	# dynamic paid/gate sources increment these counters on every upload.
	var art=g.product_landscape
	# Initial actual gate revision is the only measured scope. Any later
	# gate bake (including current sight loss) is NOT admitted for the
	# transport cache: empty key forces original full current-only art
	# generator and clears prior digest; the JS host receives no ref.
	if art_gate_cache_blocked:return []
	if not is_instance_valid(art) or art.get_script().resource_path!="res://frontier_v19_timber_gate_forecourt.gd" or not art.apron_initialized or not _gate_revision_is_initial(art.apron_uploads):
		art_gate_cache_blocked=true
		return []
	var mat:ShaderMaterial=art.material as ShaderMaterial
	if mat==null or mat.shader==null or mat.shader.code.sha256_text()!=CurrentTerrain.SOURCE_SHA:return []
	var crop:=CurrentTerrain._crop(g)
	if crop.is_empty():return []
	var origin:Vector2i=crop.origin;var size:Vector2i=crop.size
	var key:Array=[g.sim.get_instance_id(),art.get_instance_id(),mat.get_instance_id(),mat.shader.get_instance_id(),origin,size,art.uploads,art.authority_uploads,art.apron_uploads]
	for k:String in ["civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_authority","paid_court_atlas","timber_gate_authority","timber_gate_mask"]:
		var tex:Variant=mat.get_shader_parameter(k)
		if not tex is Texture2D:return []
		key.append(tex.get_instance_id())
	# Do not key only from sight_now: require exact view+model current
	# intersection for every crop cell and actual reserved artery membership.
	var mask:=PackedByteArray();mask.resize(size.x*size.y);mask.fill(0)
	var model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
	for z:int in size.y:
		for x:int in size.x:
			var p:=origin+Vector2i(x,z)
			if not g.visible_now(p) or not model_visible.has(p):continue
			mask[z*size.x+x]=2 if g.sim.map.artery_cells.has(p) else 1
	key.append(mask)
	return key
func _terrain_art_cached(g,requested_count:int=4)->Dictionary:
	var key:=_terrain_art_key(g)
	if key.is_empty():
		_invalidate_art_cache()
		return CurrentTerrain.snapshot(g,requested_count,_exact_cpu_terrain_backing_enabled(g))
	if key==art_cache_key and not art_cache_payload.is_empty():
		art_cache_hits+=1
		return art_cache_payload
	var data:=CurrentTerrain.snapshot(g,requested_count,_exact_cpu_terrain_backing_enabled(g))
	art_cache_misses+=1
	if not bool(data.get("eligible",false)):
		_invalidate_art_cache()
		return data
	art_cache_key=key
	art_cache_payload=data
	art_cache_digest=JSON.stringify(data).sha256_text()
	return data
func _set_terrain_art(packet:Dictionary,g,force_art:bool,requested_count:int=4):
	if not _art_delta_enabled():
		packet["terrain_art_current"]=CurrentTerrain.snapshot(g,requested_count,_exact_cpu_terrain_backing_enabled(g))
		return
	var data:=_terrain_art_cached(g,requested_count)
	if bool(data.get("eligible",false)) and not art_cache_digest.is_empty():
		# The authoritative native producer may emit a compact reference only
		# after this same live JS host ACKs the exact session+digest accepted
		# from a real full packet. Failed/missing ACK => resend full; no stale
		# previously visible content is substituted.
		packet["terrain_art_digest"]=art_cache_digest
		if not force_art and host!=null and str(host.art_cache_digest)==art_cache_digest and int(host.art_cache_session)==int(packet.session):
			packet["terrain_art_ref"]=art_cache_digest
			return
	packet["terrain_art_current"]=data
# Narrow presentation-only native draw lease. Default absent host is unchanged.
func _native_draw_opted()->bool:
	return host!=null and host.enabled==true and str(host.native_draw_profile)==NativeDrawBudget.PROFILE
# Provisional draw is not native gameplay authorization. Only this exact
# current explicit startup profile can reserve a fresh typed battle camera.
func _pre_camera_host()->bool:
	return host!=null and host.enabled==true and str(host.protocol)==PROTOCOL and str(host.native_draw_profile)==NativeDrawBudget.PROFILE and str(host.native_draw_state)=="preload" and str(host.native_draw_startup_profile)=="r229-before-camera-tree-v1"

func _pre_camera_route(g)->bool:
	return is_instance_valid(g) and g.get_script()!=null and g.get_script().resource_path==PRODUCT and g._lab_scope() and not g.title_active and g.lab_wide and not g.staff_overview and not g.orientation_suspended and g.debrief==null and g.seat==0 and g.sim!=null and g.sim.get_script()==Versions.TimberModel and g.sim.players.size()==4 and Versions.map_scope(g.sim) and is_instance_valid(g.camera)

func _sync_native_draw_budget():
	var g=v()
	if not _native_draw_opted():
		if draw_budget.saved_mask>=0:draw_budget.reset("native_host_opted_out")
		return
	var sid:=session()
	var ok:bool=sid>0 and is_instance_valid(g) and not g.orientation_suspended and g.debrief==null
	var c:Camera3D=g.camera if is_instance_valid(g) and is_instance_valid(g.camera) else null
	var hs=host.native_draw_session
	var hb=host.native_draw_heartbeat
	var state:String=str(host.native_draw_state)
	if draw_budget.provisional_model_id!=0:
		var now:=Time.get_ticks_msec()
		var same_model:bool=_pre_camera_route(g) and g.sim.get_instance_id()==draw_budget.provisional_model_id
		var hsid:int=int(hs) if _integer(hs) else -1
		var startup_ok:bool=same_model and _pre_camera_host() and hsid in [0,sid]
		var controller_ok:bool=same_model and g.bots!=null and Versions.version(g.bots) in [Versions.NEW,Versions.TIMBER] and Versions.controller(g.sim,g.bots)
		var opening_pending:bool=same_model and g.sim.ticks==0 and ((g.bots==null and not g.enable_bots and not g.transition_pending) or (controller_ok and (not g.transition_pending or g.opening_frame_pending)))
		if startup_ok and sid>0 and ok and controller_ok and Engine.get_process_frames()>draw_budget.provisional_frame and not g.opening_frame_pending:
			var model_id:int=g.sim.get_instance_id()
			if draw_budget.adopt_pre_camera(c,model_id,sid,now):
				print("VC_NATIVE_PRE_CAMERA_HANDOFF ",JSON.stringify({"actual_session":sid,"actual_model_identity":str(model_id),"actual_camera_identity":str(c.get_instance_id()),"actual_original_mask":draw_budget.saved_mask,"actual_current_mask":c.cull_mask,"actual_controller_authorized":true,"actual_camera_in_tree":c.is_inside_tree(),"actual_model_mutated":false,"actual_ms":now}))
		elif startup_ok and opening_pending and draw_budget.retain_pre_camera(c,g.sim.get_instance_id(),now):
			draw_budget_last=draw_budget.receipt(c,0)
			return
		else:draw_budget.reset("native_pre_camera_scope_or_host_lost")
	# The ordinary held session and heartbeat gate remains the sole ongoing draw lease.
	draw_budget_last=draw_budget.reconcile(c,sid,ok,true,state,int(hs) if _integer(hs) else -1,int(hb) if _integer(hb) else -1,Time.get_ticks_msec())
	draw_budget_last["actual_native_renderer_frame_draw_calls"]=int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	draw_budget_last["actual_native_renderer_frame_primitives"]=int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	draw_budget_last["native_frame_monitor_scope"]="native renderer total previous frame, includes native UI; not Three GPU or iPhone FPS"
# Native deterministic QA only. No production/browser command dispatch.
func qa_native_draw_reconcile(state:String,host_sid:int,hb:int,now_ms:int)->Dictionary:
	if not qa_native or not qa_r222_draw_budget:return {}
	var g=v()
	var sid:=session()
	var ok:bool=sid>0 and is_instance_valid(g) and not g.orientation_suspended and g.debrief==null
	var c:Camera3D=g.camera if is_instance_valid(g) and is_instance_valid(g.camera) else null
	draw_budget_last=draw_budget.reconcile(c,sid,ok,true,state,host_sid,hb,now_ms)
	return draw_budget_last
func _stage_hash(raw:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256);h.update(raw)
	return h.finish().hex_encode()
func _stage_slot(a:Variant,slot:int)->Dictionary:
	var tag:int=36 if slot in [0,1] else 32 if slot==2 else 35 if slot==4 else 30
	var arity:int=3 if slot in [0,1] else 2 if slot==4 else 1
	if a==null:return {}
	var raw:PackedByteArray=var_to_bytes(a)
	if raw.size()<8 or raw.decode_u32(0)!=tag:return {}
	var count:int=raw.decode_u32(4)
	if count<=0 or count>20000 or raw.size()!=8+count*arity*4:return {}
	var data:PackedByteArray=raw.slice(8)
	return {"slot":slot,"arity":arity,"count":count,"encoding":"u32le" if slot==12 else "f32le","bytes":data.size(),"sha256":_stage_hash(data),"b64":Marshalls.raw_to_base64(data)}
func _stage_layer(n:MeshInstance3D,label:String,halted:bool)->Dictionary:
	if not is_instance_valid(n) or not n.is_visible_in_tree() or not n.mesh is ArrayMesh or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or n.get_child_count()!=0:return {}
	var m:ArrayMesh=n.mesh as ArrayMesh
	if m.get_surface_count()!=1 or m.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES or n.global_transform.basis!=Basis.IDENTITY:return {}
	var active:Material=n.get_active_material(0)
	var material:Dictionary={}
	if label=="WeatheredOccupiedEarth":
		if not active is ShaderMaterial:return {}
		var sh:ShaderMaterial=active as ShaderMaterial
		if sh.shader==null or sh.shader.resource_path!="res://frontier_realm_construction_soil.gdshader" or sh.shader.code.sha256_text()!="fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb" or sh.get_shader_parameter("halted")!=halted:return {}
		var tex:Texture2D=sh.get_shader_parameter("earth_albedo") as Texture2D
		if tex==null or tex.resource_path!="res://art/civic/civic_earth.png":return {}
		material={"family":"soil","source_texture":tex.resource_path,"shader_sha256":sh.shader.code.sha256_text(),"halted":halted}
	else:
		if not active is StandardMaterial3D:return {}
		var sm:StandardMaterial3D=active as StandardMaterial3D
		var tex_path:String="res://art/settlement/barracks_boards.jpg" if label=="StakesAndCarpentry" else "res://art/settlement/barracks_ashlar.jpg" if label=="DressedStoneStock" else ""
		if tex_path!="" and (sm.albedo_texture==null or sm.albedo_texture.resource_path!=tex_path):return {}
		if tex_path=="" and sm.albedo_texture!=null:return {}
		if sm.cull_mode!=BaseMaterial3D.CULL_BACK or sm.metallic!=0.0 or sm.normal_enabled or sm.ao_enabled or sm.uv1_triplanar or sm.uv1_world_triplanar or sm.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or sm.vertex_color_use_as_albedo:return {}
		var c:Color=sm.albedo_color
		material={"family":"notice" if label=="PausedWorkNotice" else "boards" if label=="StakesAndCarpentry" else "ashlar","source_texture":tex_path,"srgb":[c.r,c.g,c.b,c.a],"roughness":sm.roughness,"metallic_specular":sm.metallic_specular}
	var ar:Array=m.surface_get_arrays(0)
	if ar.size()!=Mesh.ARRAY_MAX:return {}
	var slots:Array=[]
	for k:int in [0,1,2,4]:
		var q:Dictionary=_stage_slot(ar[k],k)
		if q.is_empty():return {}
		slots.append(q)
	var vertices:int=slots[0].count
	if slots[1].count!=vertices or slots[2].count!=vertices*4 or slots[3].count!=vertices:return {}
	var triangle_indices:int=vertices
	if ar[Mesh.ARRAY_INDEX]!=null:
		var idx:Dictionary=_stage_slot(ar[Mesh.ARRAY_INDEX],12)
		if idx.is_empty():return {}
		slots.append(idx);triangle_indices=idx.count
	var expected:int=84 if label=="WeatheredOccupiedEarth" else 288 if label=="StakesAndCarpentry" else 72 if label=="DressedStoneStock" else 12
	if triangle_indices!=expected*3:return {}
	return {"name":label,"origin":_vec3(n.global_position),"basis":[_vec3(n.global_transform.basis.x),_vec3(n.global_transform.basis.y),_vec3(n.global_transform.basis.z)],"triangles":expected,"shadow":false,"material":material,"slots":slots}
func _construction_stage(g,id:int)->Dictionary:
	var f:MeshInstance3D=g.facilities[id].get("foundation") as MeshInstance3D
	var n:Node3D=g.facilities[id].get("construction") as Node3D
	if not is_instance_valid(f) or not f.is_visible_in_tree() or f.mesh!=null or not is_instance_valid(n) or n.get_parent()!=f or n.name!="PaidConstructionScene" or not n.is_visible_in_tree() or n.global_transform.basis!=Basis.IDENTITY or n.get_child_count()!=4:return {}
	var floor:MeshInstance3D=n.get_node_or_null("WeatheredOccupiedEarth") as MeshInstance3D
	var notice:MeshInstance3D=n.get_node_or_null("PausedWorkNotice") as MeshInstance3D
	if not is_instance_valid(floor) or not floor.material_override is ShaderMaterial or not is_instance_valid(notice):return {}
	var halted_value:Variant=(floor.material_override as ShaderMaterial).get_shader_parameter("halted")
	if typeof(halted_value)!=TYPE_BOOL:return {}
	var halted:bool=halted_value
	if notice.is_visible_in_tree()!=halted:return {}
	if halted:return {"schema":"vc-current-native-barracks-stage/1","source_factory_git_blob":"e33037c8eeeb2a118b55edbd38b82c8418884d0d","halted":true,"status":"HOLD_NATIVE_HALTED_NOTICE_UNQUALIFIED"}
	var names:Array=["WeatheredOccupiedEarth","StakesAndCarpentry","DressedStoneStock"]
	var layers:Array=[];var words:PackedStringArray=[]
	for label:String in names:
		var child:MeshInstance3D=n.get_node_or_null(label) as MeshInstance3D
		var layer:Dictionary=_stage_layer(child,label,halted)
		if layer.is_empty():return {}
		layers.append(layer)
		for slot:Dictionary in layer.slots:words.append(label+":"+str(slot.slot)+":"+slot.sha256)
	return {"schema":"vc-current-native-barracks-stage/1","source_factory_git_blob":"e33037c8eeeb2a118b55edbd38b82c8418884d0d","stage_origin":_vec3(n.global_position),"halted":halted,"geometry_sha256":("|".join(words)).sha256_text(),"layers":layers}


# Explicit source-art profile: current native site metadata only. V1 packets remain exact when absent.
func _construction_source_art_v2_enabled()->bool:
	return (qa_native and qa_construction_source_art_v2) or (host!=null and str(host.construction_source_art_profile)=="vc-native-construction-source-art-v2")

# V3 only changes explicitly requested current graphical presentation.
# No raw remaining/worker/HP data goes over the wire, including enemy sites.
func _construction_progress_art_v3_enabled()->bool:
	return _construction_source_art_v2_enabled() and ((qa_native and qa_construction_progress_art_v3) or (host!=null and str(host.construction_progress_art_profile)=="vc-native-construction-progress-art-v3"))
func _construction_progress_art(g,s:Dictionary)->Dictionary:
	if not _construction_progress_art_v3_enabled() or s.done or s.hp<=0.0 or s.get("legacy_pad",false):return {}
	var seconds:Dictionary={"housing":12.0,"barracks":19.0,"stable":23.0,"market":22.0,"storehouse":18.0}
	if not seconds.has(s.kind):return {}
	var spec:Dictionary=g.sim._building_spec(s.kind)
	var duration:float=float(spec.get("seconds",0.0))
	var left:float=float(s.get("remaining",-1.0))
	if not is_finite(duration) or not is_finite(left) or not is_equal_approx(duration,seconds[s.kind]) or left<=0.0 or left>duration+0.00001:return {}
	# Native model DT=.1; remaining is actual earned work, not wall time.
	var total_ticks:int=roundi(duration*10.0)
	var left_ticks:int=roundi(left*10.0)
	if left_ticks<1 or left_ticks>total_ticks or absf(left-float(left_ticks)/10.0)>0.00001:return {}
	var work_ticks:int=total_ticks-left_ticks
	var phase:int=0 if work_ticks*100<18*total_ticks else (1 if work_ticks*100<42*total_ticks else (2 if work_ticks*100<72*total_ticks else 3))
	return {"schema":"vc-current-native-construction-progress/1","basis":"actual_paid_work_milestone","phase":phase,"phase_count":4}

# Narrow candidate: only true square two-seat paid own barracks V3.
# Existing four-seat source remains unchanged; no six-seat/square alias.
func _construction_count_two_paid_v3_enabled(g)->bool:
	if g==null or g.sim==null or g.sim.players.size()!=2 or g.sim.map.hex or g.sim.map.radius!=98 or g.sim.map.width!=197:return false
	if not _construction_progress_art_v3_enabled():return false
	return (qa_native and qa_construction_count_two_paid_v3) or (host!=null and str(host.construction_count_paid_profile)=="vc-native-construction-square-two-paid-barracks-v3" and str(host.native_viewport_3d_profile)=="r274-viewport-safe-count-two-six-v1")

# Separate genuine native axial hex six-seat own paid barracks scope.
# Never admit the square prototype or non-current occupied hex cells.
func _construction_count_six_paid_v3_enabled(g)->bool:
	if g==null or g.sim==null or g.sim.players.size()!=6 or not g.sim.map.hex or g.sim.map.radius!=168 or g.sim.map.width!=337:return false
	if not _construction_progress_art_v3_enabled():return false
	return (qa_native and qa_construction_count_six_paid_v3) or (host!=null and str(host.construction_count_hex_paid_profile)=="vc-native-construction-hex-six-paid-barracks-v3" and str(host.native_viewport_3d_profile)=="r274-viewport-safe-count-two-six-v1")

func _construction_source_art_pose(g,id:int)->Dictionary:
	var count_two:bool=_construction_count_two_paid_v3_enabled(g)
	var count_six:bool=_construction_count_six_paid_v3_enabled(g)
	var square_four:bool=g.sim.players.size()==4 and not g.sim.map.hex and g.sim.map.radius==128 and g.sim.map.width==257
	if not _construction_source_art_v2_enabled() or g.seat!=0 or Versions.version(g.bots)!=Versions.TIMBER or not (square_four or count_two or count_six) or g.sim.economy_profile!="grand_estates_realm" or not g._lab_scope() or g.staff_overview or id<0 or id>=g.sim.sites.size() or not g.facilities.has(id):return {}
	var s:Dictionary=g.sim.sites[id]
	if s.done or s.hp<=0.0 or s.get("legacy_pad",false) or s.kind not in ["housing","barracks","stable","market","storehouse"]:return {}
	var owner:int=s.owner
	if count_two or count_six:
		if owner!=0 or s.kind!="barracks":return {}
	elif owner<0 or owner>=4:return {}
	var team:int=g.sim.players[owner].team
	if count_two or count_six:
		if team!=0:return {}
	elif team!=(0 if owner<2 else 1):return {}
	var fp:Array=g.sim.site_footprint(s.kind,s.pos,false)
	var expected_cells:int=19 if count_six else (9 if s.kind=="housing" else (25 if s.kind=="storehouse" else 21))
	if fp.size()!=expected_cells or not fp.all(func(c):return _visible(g,c) and g.sim.blockers.has(c)):return {}
	var f:MeshInstance3D=g.facilities[id].get("foundation") as MeshInstance3D
	if not is_instance_valid(f) or not f.is_visible_in_tree() or f.global_transform.basis!=Basis.IDENTITY or f.global_position.distance_to(g.where(s.pos)+Vector3.UP*0.095)>0.00002:return {}
	var row:Dictionary={"schema":"vc-current-native-site-construction-presentation/2","actual_kind":s.kind,"actual_owner":owner,"actual_team":team,"site_id":id,"legacy_pad":false,"source_factory_git_blob":"e33037c8eeeb2a118b55edbd38b82c8418884d0d","origin":_vec3(f.global_position),"basis":[_vec3(f.global_transform.basis.x),_vec3(f.global_transform.basis.y),_vec3(f.global_transform.basis.z)],"native_footprint_cells":fp.size()}
	if _construction_progress_art_v3_enabled():
		var progress:Dictionary=_construction_progress_art(g,s)
		if progress.is_empty():return {}
		row["construction_progress"]=progress
	if owner==g.seat:
		var n:Node3D=g.facilities[id].get("construction") as Node3D
		if f.mesh!=null or not is_instance_valid(n) or n.get_parent()!=f or n.name!="PaidConstructionScene" or not n.is_visible_in_tree() or n.global_transform.basis!=Basis.IDENTITY or n.global_position.distance_to(f.global_position)>0.00002 or n.get_child_count()!=4:return {}
		var floor:MeshInstance3D=n.get_node_or_null("WeatheredOccupiedEarth") as MeshInstance3D
		var notice:MeshInstance3D=n.get_node_or_null("PausedWorkNotice") as MeshInstance3D
		if not is_instance_valid(floor) or not floor.material_override is ShaderMaterial or not is_instance_valid(notice):return {}
		var halted_value:Variant=(floor.material_override as ShaderMaterial).get_shader_parameter("halted")
		if typeof(halted_value)!=TYPE_BOOL or notice.is_visible_in_tree()!=bool(halted_value):return {}
		row.merge({"form":"own_native_stage","native_halted":halted_value,"native_mesh_class":"null","native_layer_triangles":[]})
		if halted_value:
			row["status"]="HOLD_NATIVE_HALTED_NOTICE_UNQUALIFIED"
			return row
		var names:Array=["WeatheredOccupiedEarth","StakesAndCarpentry","DressedStoneStock"]
		var triangles:Array=[(6 if count_six else 4)*expected_cells,288,72]
		var vertices:Array=[(18 if count_six else 12)*expected_cells,576,144]
		for i:int in names.size():
			var child:MeshInstance3D=n.get_node_or_null(names[i]) as MeshInstance3D
			if not is_instance_valid(child) or not child.is_visible_in_tree() or not child.mesh is ArrayMesh or child.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or child.get_child_count()!=0 or child.global_transform.basis!=Basis.IDENTITY or child.global_position.distance_to(f.global_position)>0.00002:return {}
			var mesh:ArrayMesh=child.mesh as ArrayMesh
			if mesh.get_surface_count()!=1 or mesh.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES or mesh.surface_get_array_len(0)!=vertices[i]:return {}
			var il:int=mesh.surface_get_array_index_len(0)
			if (il if il>0 else vertices[i])!=3*triangles[i]:return {}
			var mat:Material=child.get_active_material(0)
			if i==0:
				if not mat is ShaderMaterial:return {}
				var sh:ShaderMaterial=mat as ShaderMaterial
				if sh.shader==null or sh.shader.resource_path!="res://frontier_realm_construction_soil.gdshader" or sh.shader.code.sha256_text()!="fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb" or sh.get_shader_parameter("halted")!=false:return {}
				var tex:Texture2D=sh.get_shader_parameter("earth_albedo") as Texture2D
				if tex==null or tex.resource_path!="res://art/civic/civic_earth.png":return {}
			else:
				if not mat is StandardMaterial3D:return {}
				var m:StandardMaterial3D=mat as StandardMaterial3D
				var texture_path:String="res://art/settlement/barracks_boards.jpg" if i==1 else "res://art/settlement/barracks_ashlar.jpg"
				var tint:Color=Color("#a99a80") if i==1 else Color("#c5bba6")
				if m.albedo_texture==null or m.albedo_texture.resource_path!=texture_path or not m.albedo_color.is_equal_approx(tint) or not is_equal_approx(m.roughness,0.96) or not is_equal_approx(m.metallic_specular,0.04) or m.metallic!=0.0 or m.normal_enabled or m.ao_enabled or m.uv1_triplanar or m.uv1_world_triplanar or m.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or m.vertex_color_use_as_albedo or m.cull_mode!=BaseMaterial3D.CULL_BACK:return {}
		row["native_layer_triangles"]=triangles
		return row
	# Non-own actual source is a normal visible untextured BoxMesh. It is
	# validated terrain/site context only; v2 deliberately renders new source art.
	if not f.mesh is BoxMesh or f.mesh.get_surface_count()!=1 or f.get_child_count()!=0 or f.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:return {}
	var box:BoxMesh=f.mesh as BoxMesh
	var sizes:Dictionary={"housing":Vector3(2.2,.19,1.8),"barracks":Vector3(3.08,.19,1.84),"stable":Vector3(3.68,.19,2.42),"market":Vector3(2.7,.19,2.0),"storehouse":Vector3(2.9,.19,2.9)}
	if not box.size.is_equal_approx(sizes[s.kind]) or box.get_faces().size()!=36:return {}
	var active:Material=f.get_active_material(0)
	if not active is StandardMaterial3D:return {}
	var sm:StandardMaterial3D=active as StandardMaterial3D
	if sm.albedo_texture!=null or not sm.albedo_color.is_equal_approx(Color("#927955")) or not is_equal_approx(sm.roughness,.93) or sm.metallic!=0.0 or not is_equal_approx(sm.metallic_specular,.5) or sm.normal_enabled or sm.ao_enabled or sm.uv1_triplanar or sm.uv1_world_triplanar or sm.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or sm.vertex_color_use_as_albedo or sm.cull_mode!=BaseMaterial3D.CULL_BACK:return {}
	var rgb:Color=sm.albedo_color
	row.merge({"form":"visible_native_box","native_halted":null,"native_mesh_class":"BoxMesh","native_layer_triangles":[12],"native_box_size":_vec3(box.size),"native_box_shadow":true,"native_box_texture":false,"native_box_srgb":[rgb.r,rgb.g,rgb.b,rgb.a],"native_box_roughness":sm.roughness,"native_box_metallic":sm.metallic,"native_box_metallic_specular":sm.metallic_specular})
	return row

func snapshot(force_art:bool=false)->Dictionary:
	var sid:=session()
	seq+=1
	var g=v()
	if sid==0:
		_release_mounted_current_observer()
		_detach_logistics_probe()
		_invalidate_art_cache();_invalidate_core_fog_cache()
		return {"schema":PROTOCOL,"session":0,"sequence":seq,"active":false}
	_sync_logistics_probe(g,sid)
	_sync_mounted_current_observer(g,sid)
	if mounted_current_session==sid:_prune_mounted_current_events(g)
	var people:Array=[]
	var ids:Array=g.sim.people.keys();ids.sort()
	var selected_safe:Array=[]
	for id:int in ids:
		var a:Dictionary=g.sim.people[id]
		if a.hp<=0.0 or not g.units.has(id):continue
		var allied:bool=g.sim.allied(g.seat,a.seat)
		if not allied and not _visible(g,a.pos):continue
		var model:Node3D=g.units[id]
		if not is_instance_valid(model) or not model.visible:continue
		var own:bool=a.seat==g.seat
		var selected:bool=own and id in g.picked_units()
		if selected:selected_safe.append(id)
		# Current visual transform + exact current sim cell, never hidden goal/path.
		var row:Dictionary={"id":id,"kind":a.kind,"seat":a.seat,"team":g.sim.players[a.seat].team,"cell":_cell(a.pos),"world":_vec3(model.global_position),"yaw":model.rotation.y,"selected":selected,"has_cargo":a.cargo>0,"cargo_material":a.material if a.cargo>0 else -1}
		var visual:=_visual_animation(model)
		if not visual.is_empty():row["visual"]=visual
		if a.kind=="armour":
			var armour_source:Dictionary=_actual_current_armour_source(g,a,model,visual)
			if not armour_source.is_empty():row["actual_armour_source"]=armour_source
		if a.kind=="horse" and _mounted_current_source_enabled(g):
			var mounted_pose:Dictionary=_mounted_current_pose(g,id,model)
			if not mounted_pose.is_empty():
				row["mounted_visual_pose"]=mounted_pose
				if mounted_current_session==sid and mounted_current_events.has(id):row["mounted_visual_event"]={"kind":"committed","tick":int(mounted_current_events[id])}
		if allied:row.merge({"hp":float(a.hp),"mode":String(a.mode),"cargo_amount":int(a.cargo)})
		people.append(row)
	var sites:Array=[]
	for id:int in g.sim.sites.size():
		var s:Dictionary=g.sim.sites[id]
		if float(s.get("hp",1.0))<=0.0:continue
		var allied:bool=g.sim.allied(g.seat,s.owner)
		if not allied and not _visible(g,s.pos):continue
		# All current site footprint locations are from the actual typed model.
		var footprint:Array=[]
		for q:Vector2i in g.sim.site_footprint(s.kind,s.pos):footprint.append(_cell(q))
		var sr:Dictionary={"id":id,"kind":s.kind,"owner":s.owner,"team":g.sim.players[s.owner].team,"cell":_cell(s.pos),"world":_vec3(g.where(s.pos)),"done":bool(s.done),"footprint":footprint,"selected":id==g.selected_facility and s.owner==g.seat}
		if g.facilities.has(id) and is_instance_valid(g.facilities[id].model) and g.facilities[id].model.is_visible_in_tree():sr["yaw"]=float(g.facilities[id].model.global_rotation.y)
		elif not _construction_source_art_v2_enabled() and not s.done and s.kind=="barracks" and s.owner==g.seat and not s.get("legacy_pad",false) and g.seat==0 and Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size()==4 and g.sim.map.radius==128 and not g.sim.map.hex and ((qa_native and qa_r229_barracks_preview) or (host!=null and str(host.placement_preview_profile)=="r229-current-barracks-preview-v1")) and g.facilities.has(id) and footprint.size()==21 and g.sim.site_footprint(s.kind,s.pos,false).all(func(q):return _visible(g,q)):
			var stage:Dictionary=_construction_stage(g,id)
			if not stage.is_empty():sr["construction_stage"]=stage
		if not s.done and _construction_source_art_v2_enabled():
			var source_art_pose:Dictionary=_construction_source_art_pose(g,id)
			if not source_art_pose.is_empty():sr["construction_art_pose"]=source_art_pose
		sites.append(sr)
	var stocks:Array=[]
	for s:Dictionary in g.sim.stock:
		if not _visible(g,s.pos) or int(s.left)<=0:continue
		stocks.append({"id":int(s.id),"kind":int(s.kind),"owner":int(s.owner),"cell":_cell(s.pos),"world":_vec3(g.where(s.pos)),"left":int(s.left)})
	var keeps:Array=[]
	for p:Dictionary in g.sim.players:
		if not g.sim.allied(g.seat,p.seat) and not _visible(g,p.keep):continue
		var kr:Dictionary={"id":p.seat,"team":p.team,"cell":_cell(p.keep),"world":_vec3(g.where(p.keep)),"alive":p.hp>0.0}
		if g.keep_views.has(p.seat) and is_instance_valid(g.keep_views[p.seat]) and g.keep_views[p.seat].is_visible_in_tree():kr["yaw"]=float(g.keep_views[p.seat].global_rotation.y)
		keeps.append(kr)
	var flags:Array=[]
	for id:int in g.sim.outposts.size():
		var flag:Dictionary=g.sim.outposts[id]
		if not _visible(g,flag.pos):continue
		# Owner discovery information is not recomputed outside sight.
		if not g.seen_flags.has(id):continue
		var fo:int=int(g.seen_flags[id])
		var fr:Dictionary={"id":id,"owner":fo,"owner_team":g.sim.players[fo].team if fo>=0 else -1,"marker_shape":"central" if id==0 else "outer","cell":_cell(flag.pos),"world":_vec3(g.where(flag.pos))}
		if g.flags.has(id) and is_instance_valid(g.flags[id]) and g.flags[id].is_visible_in_tree():fr["yaw"]=float(g.flags[id].global_rotation.y)
		flags.append(fr)
	var facility_safe:int=-1
	for s:Dictionary in sites:
		if s.selected:facility_safe=s.id
	var packet:Dictionary={"schema":PROTOCOL,"session":sid,"sequence":seq,"active":true,"lineage":Versions.version(g.bots),"tick":int(g.sim.ticks),"seat":g.seat,"paused":bool(g.match_paused),"input_allowed":input_allowed(),"winner":int(g.sim.winner),"view":_projection(g),"terrain":(_terrain_cached(g) if _art_delta_enabled() else _terrain(g)),"actors":people,"sites":sites,"stocks":stocks,"keeps":keeps,"flags":flags,"hud":{"bank":g.sim.bank(g.seat),"age":int(g.sim.players[g.seat].age),"selected":selected_safe,"facility":facility_safe,"pending":String(g.pending),"rally":bool(g.rally_mode),"status":String(g.status),"commands":_button_rows(),"lifecycle_state":lifecycle_state(),"lifecycle_label":_lifecycle_label(),"lifecycle_commands":_lifecycle_rows(),"world_input_exclusions":_world_input_exclusions()}}
	# Explicit private art-research host or native QA opt-in only. Baseline
	# /1 packet remains byte-identical when absent; no model/input mutation.
	if (qa_native and (qa_r186_art or qa_r188_stock_art)) or (host!=null and str(host.art_profile) in ["r186-current-tevy","r188-current-stock"]):
		if Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size()==4 and not g.sim.map.hex:
			packet["settlement_authority"]=TevySettlement.capture(g)
			_set_terrain_art(packet,g,force_art)
			if (qa_native and qa_r188_stock_art) or (host!=null and str(host.art_profile)=="r188-current-stock"):
				packet["stock_art_current"]=CurrentStockArt.capture(g,stocks)
	# Separate explicit profile for 2P square / 6P true axial. The R186
	# and R188 route above is still 4P exactly, even with this helper present.
	if (qa_native and qa_r190_count_art) or (host!=null and str(host.art_profile)=="r190-current-map-art"):
		var count:int=g.sim.players.size()
		if Versions.version(g.bots)==Versions.TIMBER and count in [2,4,6] and CurrentTerrain.exact_map_scope(g,count):
			packet["settlement_authority"]=TevySettlement.capture(g,count)
			_set_terrain_art(packet,g,force_art,count)
			packet["stock_art_current"]=CurrentStockArt.capture(g,stocks,count)
			# Add exact current finite nonwood geometry only when both the actual
			# count art profile and explicit separate opt-in apply.
			if (qa_native and qa_r216_nonwood_art) or (host!=null and str(host.nonwood_stock_art)=="r211b-current-nonwood-v1"):
				packet["nonwood_stock_art_current"]=NonwoodStockArt.capture(g,stocks)
			if count==4 and ((qa_native and qa_r281_outpost_stock_presentation) or (host!=null and str(host.outpost_stock_presentation)=="r281-current-outpost-stock-v1")):
				var cache_enabled:bool=(qa_native and qa_r281_outpost_support_cpu_cache) or (host!=null and str(host.outpost_support_cpu_geometry_cache)=="vc-current-native-outpost-support-cpu-cache/1")
				if not cache_enabled and _outpost_support_cpu_cache.scope_view!=null:_outpost_support_cpu_cache.reset()
				packet["outpost_stock_presentation"]=OutpostStockPresentation.capture(g,stocks,_outpost_support_cpu_cache if cache_enabled else null)
			if count==4 and ((qa_native and qa_r280_ash_settlement_art) or (host!=null and str(host.ash_settlement_art)=="r280-current-ash-settlement-v1")):
				var ash_current:Dictionary=AshSettlementArt.capture(g)
				if bool(ash_current.get("eligible",false)):packet["ash_settlement_authority"]=ash_current
	if _logistics_probe_enabled(g):packet["own_logistics_current"]=_logistics_packet(g,sid,selected_safe)
	if _native_draw_opted() or (qa_native and qa_r222_draw_budget):packet["native_draw_budget"]=draw_budget_last.duplicate(true)
	var recovery:Dictionary=g.external_viewport_recovery_snapshot()
	if not recovery.is_empty():packet["native_viewport_recovery"]=recovery
	if _current_ridge_opted(g):packet["native_ridge_art_current"]=_current_ridge_packet(g,packet)
	return packet
func _number(x)->bool:
	return (x is int or x is float) and is_finite(float(x))
func _xy(x)->bool:
	return x is Array and x.size()==2 and _number(x[0]) and _number(x[1])
func _integer(x)->bool:
	return _number(x) and absf(float(x))<9007199254740991.0 and float(x)==floorf(float(x))
func _inside(g,p:Vector2)->bool:
	return g.get_viewport().get_visible_rect().has_point(p)
# Use the actual viewport raw touch dispatch; it applies the same GUI
# occlusion, selection thresholds, context priority and native gesture
# classifier. Coordinates are Godot logical viewport pixels, not CSS px.
func _touch(g,p:Vector2,pressed:bool):
	var e:=InputEventScreenTouch.new()
	e.index=0;e.position=p;e.pressed=pressed
	g.get_viewport().push_input(e,true)
func _drag(g,a:Vector2,b:Vector2):
	var e:=InputEventScreenDrag.new()
	e.index=0;e.position=b;e.relative=b-a
	g.get_viewport().push_input(e,true)
func _reply(ok:bool,reason:String,id:int=0)->Dictionary:
	return {"schema":PROTOCOL,"session":session(),"request_id":id,"accepted":ok,"reason":reason,"snapshot":snapshot(true)}
func dispatch(raw:String)->Dictionary:
	# No gameplay authority or hidden/current model packet before actual controller handoff.
	if draw_budget.provisional_model_id!=0:return {"schema":PROTOCOL,"session":0,"request_id":0,"accepted":false,"reason":"native_camera_preload_pending","snapshot":{"schema":PROTOCOL,"session":0,"sequence":0,"active":false}}
	if disposed or busy or applying or raw.length()>MAX_REQUEST:return _reply(false,"busy_or_bad_size")
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema","")!=PROTOCOL:return _reply(false,"bad_schema")
	if q.get("type","")=="snapshot":return _reply(true,"snapshot")
	var requested_type:String=String(q.get("type",""))
	if requested_type!="lifecycle" and not input_allowed():return _reply(false,"not_live_input")
	if requested_type=="lifecycle" and not scope():return _reply(false,"not_live_lifecycle")
	var sid:=session()
	if not _integer(q.get("session")) or int(q.session)!=sid or not _integer(q.get("request_id")):return _reply(false,"stale_session_or_sequence")
	var request_id:int=int(q.request_id)
	if request_id<=last_request_id:return _reply(false,"stale_request",request_id)
	last_request_id=request_id
	var g=v()
	var t:String=String(q.get("type",""))
	if t=="placement_preview":
		if not ((qa_native and qa_r229_barracks_preview) or (host!=null and str(host.placement_preview_profile)=="r229-current-barracks-preview-v1")):return _reply(false,"unknown_action",request_id)
		if Versions.version(g.bots)!=Versions.TIMBER or g.sim.players.size()!=4 or g.sim.map.hex or str(g.pending)!="barracks" or not g.placement_ui_active() or not _xy(q.get("at")):return _reply(false,"preview_scope",request_id)
		var at:=Vector2(q.at[0],q.at[1])
		if not _inside(g,at) or not _world_point(g,at):return _reply(false,"native_control_exclusion",request_id)
		var workers:Array=g.picked_units()
		if workers.size()!=1:return _reply(false,"preview_worker_scope",request_id)
		var worker:int=int(workers[0])
		var cell:Vector2i=g.cell_at(g.ground_on_screen(at))
		var footprint:Array=g.sim.site_footprint("barracks",cell)
		# No hidden footprint, route or resource disclosure.
		for c:Vector2i in footprint:
			if not g.visible_now(c):return _reply(false,"preview_not_current",request_id)
		var legal:bool=g.sim.preview_open_barracks(g.seat,worker,cell)
		var cells:Array=[]
		for c:Vector2i in footprint:cells.append(_cell(c))
		var reply:=_reply(true,"read_only_current_barracks_preview",request_id)
		reply["placement_preview"]={"schema":"vc-current-barracks-preview/1","kind":"barracks","session":sid,"tick":int(g.sim.ticks),"worker":worker,"cell":_cell(cell),"footprint":cells,"legal":legal,"model_mutated":false,"payment":false}
		return reply
	if t=="lifecycle":
		var lt=q.get("token","")
		if not lt is String:return _reply(false,"bad_lifecycle_button",request_id)
		var permitted:=_lifecycle_buttons()
		if not permitted.has(lt):return _reply(false,"lifecycle_button_not_visible_enabled",request_id)
		var live_button:Button=permitted[lt].button
		if permitted[lt].action=="resume_external_renderer":
			applying=true
			var resumed:bool=g.external_viewport_resume_from_bridge()
			applying=false
			return _reply(resumed,"same_native_renderer_resume" if resumed else "native_renderer_resume_rejected",request_id)
		applying=true
		live_button.pressed.emit()
	elif t in ["tap_px","world_tap_px"]:
		if not _xy(q.get("at")):return _reply(false,"bad_point",request_id)
		var p:=Vector2(q.at[0],q.at[1])
		if not _inside(g,p):return _reply(false,"outside_viewport",request_id)
		if t=="world_tap_px" and not _world_point(g,p):return _reply(false,"native_control_exclusion",request_id)
		applying=true
		_touch(g,p,true);_touch(g,p,false)
	elif t in ["box_px","world_box_px"]:
		if not _xy(q.get("a")) or not _xy(q.get("b")) or not g.pending.is_empty():return _reply(false,"bad_box_or_pending",request_id)
		var a:=Vector2(q.a[0],q.a[1]);var b:=Vector2(q.b[0],q.b[1])
		if not _inside(g,a) or not _inside(g,b):return _reply(false,"outside_viewport",request_id)
		if t=="world_box_px" and (not _world_point(g,a) or not _world_point(g,b)):return _reply(false,"native_control_exclusion",request_id)
		applying=true
		_touch(g,a,true);_drag(g,a,b);_touch(g,b,false)
	elif t=="camera":
		if not _xy(q.get("pan")) or not _number(q.get("zoom")):return _reply(false,"bad_camera",request_id)
		var d:=Vector2(q.pan[0],q.pan[1]);var zoom:float=float(q.zoom)
		var size:Vector2=g.get_viewport().get_visible_rect().size
		if absf(d.x)>size.x or absf(d.y)>size.y or zoom<.5 or zoom>2.:return _reply(false,"camera_bounds",request_id)
		applying=true
		g.camera.size=clampf(g.camera.size*zoom,12.0,145.0)
		g.pan_pixels(d)
	elif t=="command":
		var token=q.get("token","")
		if not token is String:return _reply(false,"bad_button",request_id)
		var buttons:=_authorized_buttons()
		if not buttons.has(token):return _reply(false,"button_not_visible_enabled",request_id)
		var b:Button=buttons[token].button
		applying=true
		b.pressed.emit()
	else:return _reply(false,"unknown_action",request_id)
	# Do not call advance_one, save, create actor, AI or mutate sim directly.
	# Explicitly refresh presentation after routed input only; native
	# authoritative charge/order status remains the source of truth.
	if scope() and not g.pocket_busy:g.refresh(0.0)
	applying=false
	return _reply(true,"routed_native_input",request_id)
func _on_request(args:Array):
	if busy or disposed or args.size()!=1 or not args[0] is String:return
	var g=v()
	if is_instance_valid(g) and g.has_method("external_count_restore_publication_held") and g.external_count_restore_publication_held():return
	var payload:=dispatch(args[0])
	_send(payload)
func _send(payload:Dictionary):
	if host==null or disposed:return
	var encoded:=JSON.stringify(payload)
	if encoded.to_utf8_buffer().size()>MAX_SNAPSHOT_BYTES:return
	busy=true
	host.receive(encoded)
	busy=false
func mount_web(pre_camera:bool=false)->bool:
	if disposed or not OS.has_feature("web"):return false
	# Missing/disabled optional feature hosts are normal in native opt-out and title-only modes.
	var host_enabled:Variant=JavaScriptBridge.eval("(function(){try{var h=window["+JSON.stringify(HOST)+"];return !!h&&h.enabled===true&&h.protocol==="+JSON.stringify(PROTOCOL)+"?'enabled':'absent';}catch(e){return 'absent';}})()",true)
	if str(host_enabled)!="enabled":return false
	host=JavaScriptBridge.get_interface(HOST)
	if host==null or str(host.protocol)!=PROTOCOL or host.enabled!=true:
		host=null
		return false
	request_callback=JavaScriptBridge.create_callback(_on_request)
	host.attach(request_callback)
	if pre_camera and _pre_camera_host():
		var g=v()
		if _pre_camera_route(g) and g.sim.ticks==0 and not g.transition_pending and g.bots==null and not g.enable_bots and not g.camera.is_inside_tree() and _integer(host.native_draw_session) and int(host.native_draw_session)==0:
			draw_budget.reserve_pre_camera(g.camera,g.sim.get_instance_id(),Time.get_ticks_msec(),Engine.get_process_frames())
	_sync_native_draw_budget()
	v().get_tree().process_frame.connect(publish)
	return true
func publish():
	if host==null or disposed:return
	var g=v()
	if is_instance_valid(g) and g.has_method("external_count_restore_publication_held") and g.external_count_restore_publication_held():return
	_sync_native_draw_budget()
	if draw_budget.provisional_model_id!=0:return
	if busy or applying:return
	var now:=Time.get_ticks_msec()
	if now-last_publish_ms<100:return
	last_publish_ms=now
	_send({"schema":PROTOCOL,"type":"snapshot","snapshot":snapshot()})
func dispose():
	if disposed:return
	draw_budget.reset("native_bridge_disposed")
	_release_mounted_current_observer()
	_detach_logistics_probe()
	_outpost_support_cpu_cache.reset()
	disposed=true
	_invalidate_art_cache();_invalidate_core_fog_cache()
	if host!=null:
		var g=v()
		if is_instance_valid(g) and g.is_inside_tree() and g.get_tree().process_frame.is_connected(publish):g.get_tree().process_frame.disconnect(publish)
		host.detach()
	host=null;request_callback=null;owner=null

# Independent exact opt-in observation of selected own worker only. Never
# use this to schedule orders, change model, expose path/goal or another
# player's data. Actual model still owns all economy and event emission.
func _logistics_probe_enabled(g)->bool:
	return scope() and g.seat==0 and Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size()==4 and g.sim.map.radius==128 and not g.sim.map.hex and ((qa_native and qa_r272_logistics_probe) or (host!=null and str(host.native_logistics_probe)=="r272-current-own-iron-logistics-v1"))
func _detach_logistics_probe():
	var old:Variant=logistics_model.get_ref() if logistics_model!=null else null
	if is_instance_valid(old) and old.resource_deposited.is_connected(_on_logistics_deposit):old.resource_deposited.disconnect(_on_logistics_deposit)
	logistics_model=null;logistics_session=0;logistics_serial=0;logistics_events.clear()
func _sync_logistics_probe(g,sid:int):
	if not _logistics_probe_enabled(g):
		if logistics_model!=null:_detach_logistics_probe()
		return
	var prior:Variant=logistics_model.get_ref() if logistics_model!=null else null
	if is_same(prior,g.sim) and logistics_session==sid:return
	_detach_logistics_probe()
	logistics_model=weakref(g.sim);logistics_session=sid
	g.sim.resource_deposited.connect(_on_logistics_deposit)
func _selected_current_iron_stock(g,a:Dictionary)->Dictionary:
	var job:int=a.get("job",-1)
	if a.seat!=g.seat or a.kind!="worker" or a.mode!="gather" or job<0 or job>=g.sim.stock.size():return {}
	var pile:Dictionary=g.sim.stock[job]
	if pile.kind!=2 or pile.owner!=g.seat or pile.source>=0 or not _visible(g,pile.pos):return {}
	return pile
func _on_logistics_deposit(seat_:int,worker_:int,kind_:int,amount_:int,crop_:int):
	var g=v()
	if not _logistics_probe_enabled(g) or logistics_model==null or not is_same(logistics_model.get_ref(),g.sim) or logistics_session<=0 or seat_!=g.seat or kind_!=2 or amount_<=0 or crop_!=-1 or worker_ not in g.picked_units():return
	var actor:Dictionary=g.sim.people.get(worker_,{})
	if actor.is_empty() or not _visible(g,actor.pos) or actor.pos!=g.sim.players[g.seat].entry or actor.cargo!=0 or actor.material!=-1:return
	var stock:Dictionary=_selected_current_iron_stock(g,actor)
	if stock.is_empty():return
	logistics_serial+=1
	logistics_events.append({"id":logistics_serial,"session":logistics_session,"tick":int(g.sim.ticks),"worker":worker_,"kind":kind_,"amount":amount_,"crop_origin":crop_,"stock":int(stock.id),"stock_cell":_cell(stock.pos),"entry":_cell(actor.pos),"bank_after":g.sim.bank(g.seat).duplicate(),"iron_deposited_after":int(g.sim.players[g.seat].deposited[2])})
	if logistics_events.size()>16:logistics_events.pop_front()
func _logistics_packet(g,sid:int,selected:Array)->Dictionary:
	var rows:Array=[];var events:Array=[]
	var entry:Vector2i=g.sim.players[g.seat].entry
	for id:int in selected:
		var actor:Dictionary=g.sim.people.get(id,{})
		if actor.is_empty() or actor.kind!="worker" or actor.seat!=g.seat or actor.hp<=0. or not _visible(g,actor.pos) or not _visible(g,entry):continue
		var stock:Dictionary=_selected_current_iron_stock(g,actor)
		rows.append({"worker":id,"phase":String(actor.phase),"entry":_cell(entry),"stock":int(stock.id) if not stock.is_empty() else -1,"stock_cell":_cell(stock.pos) if not stock.is_empty() else [],"cargo":int(actor.cargo),"material":int(actor.material),"iron_deposited":int(g.sim.players[g.seat].deposited[2])})
	for event:Dictionary in logistics_events:
		var ec:Vector2i=Vector2i(event.stock_cell[0],event.stock_cell[1])
		if event.session==sid and rows.any(func(r):return r.worker==event.worker) and _visible(g,ec) and _visible(g,entry):events.append(event.duplicate(true))
	return {"schema":"vc-r272-current-own-iron-logistics/1","session":sid,"tick":int(g.sim.ticks),"workers":rows,"events":events}

# Source-only true current native ridge export. Existing original CrossRidge mesh owns shape and material.
var qa_current_ridge_art:=false
var ridge_mesh_id:=0
var ridge_positions:Dictionary={}
const RIDGE_PROFILE:="r279-current-native-civic-ridge-v1"
const RIDGE_MAX_CURRENT_CELLS:=768

func _current_ridge_opted(g)->bool:
	return scope() and g.seat==0 and Versions.version(g.bots)==Versions.TIMBER and g.sim.players.size() in [2,4,6] and CurrentTerrain.exact_map_scope(g,g.sim.players.size()) and ((qa_native and qa_current_ridge_art) or (host!=null and str(host.native_ridge_art)==RIDGE_PROFILE))

func _ridge_hold(reason:String)->Dictionary:
	return {"schema":"vc-current-native-civic-ridge/1","eligible":false,"reason":reason}

func _ridge_cell(g,uv:Vector2)->Vector2i:
	var w:=float(g.sim.map.width);var off:=float(g.sim.map.radius)+.5
	return Vector2i(roundi(uv.x*w-off),roundi(uv.y*w-off))

func _ridge_decode_source(g,mesh:ArrayMesh)->bool:
	ridge_positions.clear();ridge_mesh_id=0
	if mesh.get_surface_count()!=1 or mesh.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES:return false
	var a:Array=mesh.surface_get_arrays(0)
	if a.size()!=Mesh.ARRAY_MAX:return false
	if not a[Mesh.ARRAY_VERTEX] is PackedVector3Array or not a[Mesh.ARRAY_NORMAL] is PackedVector3Array or not a[Mesh.ARRAY_COLOR] is PackedColorArray or not a[Mesh.ARRAY_TEX_UV2] is PackedVector2Array or not a[Mesh.ARRAY_INDEX] is PackedInt32Array:return false
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var colors:PackedColorArray=a[Mesh.ARRAY_COLOR];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var map=g.sim.map
	var corners:int=6 if map.hex else 4
	if p.size()!=n.size() or p.size()!=colors.size() or p.size()!=uv.size() or indices.size()!=map.crossroads_ridges.size()*corners*3:return false
	var actual_cells:Dictionary={}
	for i:int in range(0,indices.size(),3):
		var ids:Array[int]=[indices[i],indices[i+1],indices[i+2]]
		if ids.any(func(j):return j<0 or j>=p.size()):return false
		var cell:Vector2i=_ridge_cell(g,uv[ids[0]])
		if not map.crossroads_ridges.has(cell) or map.can_walk(cell) or map.static_solid[map.index(cell)]!=1 or map.artery_cells.has(cell) or int(map.stock_cover.get(map.index(cell),0))>0:return false
		if ids.any(func(j):return _ridge_cell(g,uv[j])!=cell):return false
		var index:int=map.index(cell)
		if not actual_cells.has(index):actual_cells[index]={"ids":{},"faces":0,"triangles":[]}
		var row:Dictionary=actual_cells[index]
		row.faces+=1;row.triangles.append(ids)
		for j:int in ids:row.ids[j]=true
	if actual_cells.size()!=map.crossroads_ridges.size():return false
	var offsets:Array[Vector2i]=g.crossroads_ridge.key_offsets()
	if offsets.size()!=corners:return false
	for index:int in actual_cells:
		var row:Dictionary=actual_cells[index]
		if row.faces!=corners or row.ids.size()!=corners+1:return false
		var c:Vector2i=map.decode(index)
		var center:Vector2i=Vector2i(2*c.x+c.y,3*c.y) if map.hex else c*2
		var keys:Array[Vector2i]=[center]
		for off:Vector2i in offsets:keys.append(center+off)
		var vals:=PackedFloat32Array();var picked_ids:Array[int]=[]
		for k:Vector2i in keys:
			var x:float=float(k.x)*g.CELL*.5;var z:float=float(k.y)*g.CELL*(.5/sqrt(3.) if map.hex else .5)
			var picked:=-1
			for j:int in row.ids:
				if absf(p[j].x-x)<.00005 and absf(p[j].z-z)<.00005:
					if picked>=0:return false
					picked=j
			if picked<0:return false
			picked_ids.append(picked)
			var pos:Vector3=p[picked];var norm:Vector3=n[picked];var color:Color=colors[picked]
			if not pos.is_finite() or not norm.is_finite() or absf(norm.length()-1.)>.02 or norm.y<=0. or pos.y<.017 or pos.y>4.1 or color.r<0. or color.r>1. or color.g<0. or color.g>1.:return false
			vals.append_array(PackedFloat32Array([pos.x,pos.y,pos.z,norm.x,norm.y,norm.z,color.r,color.g]))
		for i:int in corners:
			var required:Array[int]=[picked_ids[0],picked_ids[1+i],picked_ids[1+posmod(i+1,corners)]]
			if row.triangles.filter(func(f):return f.has(required[0]) and f.has(required[1]) and f.has(required[2])).size()!=1:return false
		ridge_positions[index]=vals.to_byte_array()
	ridge_mesh_id=mesh.get_instance_id()
	return true

func _ridge_bytes_sha(b:PackedByteArray)->String:
	if b.is_empty():return "".sha256_text()
	var ctx:=HashingContext.new()
	if ctx.start(HashingContext.HASH_SHA256)!=OK or ctx.update(b)!=OK:return ""
	return ctx.finish().hex_encode()

func _current_ridge_packet(g,packet:Dictionary)->Dictionary:
	var ridge=g.crossroads_ridge
	if not is_instance_valid(ridge) or not ridge.eligible(g) or not is_instance_valid(ridge.node) or ridge.layout!=g.sim.map or ridge.mask!=g.sim.map.crossroads_ridges:return _ridge_hold("exact mounted original source")
	var mesh:ArrayMesh=ridge.node.mesh as ArrayMesh
	if mesh==null:return _ridge_hold("exact actual indexed source mesh")
	if ridge_mesh_id!=mesh.get_instance_id() and not _ridge_decode_source(g,mesh):return _ridge_hold("exact actual source triangle streams")
	var crop:Dictionary=CurrentTerrain._crop(g)
	if crop.is_empty():return _ridge_hold("existing actual terrain camera crop")
	var origin:Vector2i=crop.origin;var size:Vector2i=crop.size;var map=g.sim.map
	var current:PackedByteArray=g.sight_now
	var visible:Dictionary=g.sim._repair_visible_cells(g.seat)
	var rows:=PackedByteArray();var count:=0
	for dz:int in size.y:
		for dx:int in size.x:
			var c:=origin+Vector2i(dx,dz)
			if not map.crossroads_ridges.has(c) or not visible.has(c) or not g.visible_now(c):continue
			var idx:int=map.index(c)
			if current[idx]<=0 or not g.sim._visible(g.seat,c) or not ridge_positions.has(idx):return _ridge_hold("actual current authorization")
			var head:=PackedByteArray();head.resize(4);head.encode_u32(0,idx);rows.append_array(head);rows.append_array(ridge_positions[idx]);count+=1
			if count>RIDGE_MAX_CURRENT_CELLS:return _ridge_hold("current ridge row cap")
	var stride:int=4+(7 if map.hex else 5)*32
	if rows.size()!=count*stride:return _ridge_hold("actual exact vertex row count")
	var result:Dictionary={"schema":"vc-current-native-civic-ridge/1","eligible":true,"map_count":g.sim.players.size(),"native_hex":map.hex,"origin":[origin.x,origin.y],"size":[size.x,size.y],"current_cells":count,"stride":stride,"data_b64":("" if rows.is_empty() else Marshalls.raw_to_base64(rows)),"row_sha256":_ridge_bytes_sha(rows),"source_current_only":true,"native_cast_shadow":false}
	var preflight:Dictionary=packet.duplicate(false);preflight["native_ridge_art_current"]=result
	if JSON.stringify(preflight).to_utf8_buffer().size()>MAX_SNAPSHOT_BYTES-4096:return _ridge_hold("current native packet budget")
	return result
