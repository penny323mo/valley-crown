from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project'
B=D.parent/'vc-r107-paid-source-material-audit/frontier_r82_native_architecture.storehouse-hall.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B)=='957c6a0547fb0915c4695f17a324ff2c92b3553e3d5eefc9124db62c82b97a54'
assert (D/'native.exit').read_text().strip()=='0';r=json.loads((D/'actual-source.json').read_text());assert r['pass']
pins={}
wanted={('body_daub',0):('daub',1.),('body_oak',0):('timber',.5),('body_plank',0):('timber',.5),('R94StaticWoodCombined',0):('timber',.5),('body_dressed',0):('dressed',.5),('body_stone',0):('dressed',.5),('body_stone',1):('dressed',.5)}
for m in r['actual_meshes']:
 for q in m['slots']:
  key=(m['node_name'],q['slot'])
  if key not in wanted:continue
  assert m['visible'] and m['layers']!=0 and m['cast_shadow']!=3
  assert q['raw_uv_world_repeats_per_m']>0 and not q['uv_triplanar']
  band,target=wanted[key]
  relative=m['relative_node'].split('/',1)[1]
  pins[relative+'#'+str(q['slot'])]={'node':relative,'slot':q['slot'],'role':q['active_material_name'],'mesh_path':q['mesh_resource_path'],'material_path':q['active_material_path'],'albedo_path':q['albedo']['resource_path'],'old_size':q['albedo']['pixels'][0],'old_arm_path':q['roughness']['resource_path'],'old_arm_size':q['roughness']['pixels'][0],'old_normal_path':q['normal'].get('resource_path',''),'old_normal_size':q['normal'].get('pixels',[0])[0],'triangles':q['triangles'],'repeat':round(q['raw_uv_world_repeats_per_m'],7),'band':band,'target':target}
assert len(pins)==7
s=B.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
rep('const R107StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")','''const R107StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const R109HouseCivic=preload("res://frontier_r102_private_civic_precinct.gd")
const R109_HOUSE_SOURCE="res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn"
const R109_HOUSE_SHA="fc8f0ca643739df53fa870f1ea8c6e630d7a688bf9dc7bfade6603472bb5813e"
# Exact off-tree Godot 4.6.3 actual packed asset node, surface, original
# material and texture subresource identities. Shadow-only proxy excluded.
const R109_HOUSE_ROLES='''+json.dumps(pins,separators=(',',':')))
rep('var model_id:int=0','var model_id:int=0\nvar r109_house_source_state:int=0')
rep('model_id=0;next_probe=0;last_upload_frame=-1','model_id=0;next_probe=0;last_upload_frame=-1;r109_house_source_state=0')
rep('func _r107_pin(band:String,role:String)->Dictionary:\n\treturn R107Stone.PINS["fort_wall_"+role] if band=="stone" else PINS[band+"_"+role]','''func _r109_shared_daub(v)->bool:
	var civic=v.r102_private_civic
	if civic==null:return false
	for role:String in ROLES:
		var key:String="daub_"+role
		if textures.has(key):continue
		var frame:int=Engine.get_process_frames()
		if frame==last_upload_frame:return true
		last_upload_frame=frame
		# Existing exact private civic cache owns the texture. Keep both
		# consumers on the same Texture2D, one upload per process frame.
		if not civic.new_assets.has(key):
			if civic.last_frame==frame:return true
			civic.last_frame=frame
			if not civic._load_one(key):return false
		var tex:Texture2D=civic.new_assets.get(key)
		var pin:Dictionary=R109HouseCivic.PINS[key]
		if tex==null or tex.get_size()!=Vector2(pin.size,pin.size):return false
		textures[key]=tex
		return true
	return true

func _r107_pin(band:String,role:String)->Dictionary:
	if band=="stone":return R107Stone.PINS["fort_wall_"+role]
	if band=="daub":return R109HouseCivic.PINS["daub_"+role]
	return PINS[band+"_"+role]''')
rep('if s.kind not in ["barracks","stable","storehouse"] or not s.done','if s.kind not in ["barracks","stable","storehouse","housing"] or not s.done')
rep('if s.kind=="storehouse":\n\t\t# Only actual current completed own native licensed holder','''if s.kind=="housing":
		# The actual Warden packed scene mount on this route, not the
		# separate historical R040 house or an invented fallback mesh.
		if s.owner!=v.seat or v.sim.players[s.owner].team!=0:return null
		var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
		if body==null or body.scene_file_path!=R109_HOUSE_SOURCE or not body.is_visible_in_tree() or not body.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*.2688):return null
		if r109_house_source_state==0:r109_house_source_state=1 if FileAccess.get_sha256(R109_HOUSE_SOURCE)==R109_HOUSE_SHA else -1
		if r109_house_source_state!=1:return null
	elif s.kind=="storehouse":
		# Only actual current completed own native licensed holder''')
rep('func _candidate(v,i:int,h:Node3D)->Array:\n\tvar kind:String=v.sim.sites[i].kind\n\tif kind=="storehouse":return _r107_storehouse_candidate(h)','''func _r109_house_candidate(h:Node3D)->Array:
	var body:=h.get_node_or_null("StrongholdHouseBody") as Node3D
	if body==null or body.scene_file_path!=R109_HOUSE_SOURCE:return []
	var rows:Array=[]
	for key:String in R109_HOUSE_ROLES:
		var p:Dictionary=R109_HOUSE_ROLES[key]
		var node:=body.get_node_or_null(NodePath(p.node)) as MeshInstance3D
		var slot:int=int(p.slot)
		if node==null or node.layers==0 or node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or not node.is_visible_in_tree() or node.mesh==null or node.mesh.resource_path!=p.mesh_path or slot>=node.mesh.get_surface_count() or _triangles(node.mesh,slot)!=p.triangles:return []
		var old:=node.get_active_material(slot) as StandardMaterial3D
		if old==null or old.resource_path!=p.material_path or old.resource_name!=p.role or old.albedo_texture==null or old.albedo_texture.resource_path!=p.albedo_path or old.albedo_texture.get_size()!=Vector2(p.old_size,p.old_size) or old.roughness_texture==null or old.roughness_texture.resource_path!=p.old_arm_path or old.roughness_texture.get_size()!=Vector2(p.old_arm_size,p.old_arm_size) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE):return []
		if p.old_normal_size==0:
			if old.normal_enabled or old.normal_texture!=null:return []
		elif not old.normal_enabled or old.normal_texture==null or old.normal_texture.resource_path!=p.old_normal_path or old.normal_texture.get_size()!=Vector2(p.old_normal_size,p.old_normal_size):return []
		# Existing native query cache, if already created, must retain this
		# exact original body. Never create/replace a native query here.
		if h.has_meta("town_body_meshes") and node not in h.get_meta("town_body_meshes"):return []
		var repeat:=_r93_uv_repeats(node,slot)
		if absf(repeat-float(p.repeat))>.07:return []
		var scale:float=float(p.target)/repeat
		if not is_finite(scale) or scale<.10 or scale>1.4:return []
		rows.append({"mesh":node,"slot":slot,"role":p.role,"band":p.band,"triangles":p.triangles,"old":old,"old_size":p.old_size,"old_override":node.get_surface_override_material(slot),"old_mesh":node.mesh,"old_transform":node.transform,"r109_house_uv_before":repeat,"r109_house_uv_scale":scale,"r109_house_target":p.target,"r109_house_source_node":p.node})
	return rows if rows.size()==R109_HOUSE_ROLES.size() else []

func _candidate(v,i:int,h:Node3D)->Array:
	var kind:String=v.sim.sites[i].kind
	if kind=="housing":return _r109_house_candidate(h)
	if kind=="storehouse":return _r107_storehouse_candidate(h)''')
rep('if row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)','''if row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)
		if row.has("r109_house_uv_scale"):cache_key+=":warden_house:"+str(row.r109_house_uv_scale)''')
rep('if i>=0 and row.role in ["Stone","Stone_Trim"]:','''if row.has("r109_house_uv_scale"):
				# Exact compatible independent source material photo physical
				# tile: plaster 1m, timber and dressed stone 2m. Keep actual
				# original authored UVs, house transform and query/shadow mesh.
				var scale:float=row.r109_house_uv_scale
				m.uv1_scale=Vector3(scale,scale,1.)
				m.normal_enabled=true
				m.normal_scale=.28 if band=="daub" else .26 if band=="timber" else .30
				m.roughness=1.
			elif i>=0 and row.role in ["Stone","Stone_Trim"]:''')
rep('if not (_r107_shared_stone(v) if band=="stone" else _load_one(band)):errors[i]="exact "+band+" resource unavailable"','if not (_r107_shared_stone(v) if band=="stone" else _r109_shared_daub(v) if band=="daub" else _load_one(band)):errors[i]="exact "+band+" resource unavailable"')
rep('if row.has("r107_uv_scale"):\n\t\t\t\t\tvar expected:float=row.r107_uv_scale','''if row.has("r109_house_uv_scale"):
					var scale:float=row.r109_house_uv_scale
					if scale<=0. or not m.uv1_scale.is_equal_approx(Vector3(scale,scale,1.)) or not m.normal_enabled:
						rows.pop_back();continue
					rows.back()["r109_actual_warden_packed_house_material_role"]=true
					rows.back()["r109_source_node"]=row.r109_house_source_node
					rows.back()["r109_native_original_uv_repeats"]=row.r109_house_uv_before
					rows.back()["r109_native_actual_target_repeats"]=float(row.r109_house_uv_before)*scale
				if row.has("r107_uv_scale"):
					var expected:float=row.r107_uv_scale''')
out=D/'frontier_r82_native_architecture.storehouse-hall-house.gd';out.write_text(s)
receipt={'schema':'vc-r109-exact-native-paid-house-material-source/1','base_expanded_r107_helper_sha256':sha(B),'expanded_helper_sha256':sha(out),'asset_inspection_raw_sha256':sha(D/'native.log'),'asset_inspection_source_receipt_sha256':sha(D/'actual-source.json'),'actual_native_asset_only_pass':True,'actual_runtime':False,'actual_paid_site_binding':False,'actual_raster':False,'new_raw_assets':0,'target_roles':pins,'roof_hold':'Original true thatch and shingle remain 128; no compatible genuine matched 2K thatch in current assets. Never substitute clay or claim full 2K house. Existing shadow-only source mesh remains untouched.'}
(D/'house-overlay-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
