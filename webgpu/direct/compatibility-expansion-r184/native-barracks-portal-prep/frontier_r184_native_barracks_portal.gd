extends RefCounted
## Exact existing completed own native barracks entry compound. Genuine
## original licensed fort wall/trim geometry and paid footprint unchanged.
## Shared already-loaded 2K diffuse / matched1K PBR, no duplicate upload.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Compact=preload("res://frontier_compact_production_architecture.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const PROFILE="vc-r184-native-barracks-entry-ashlar-private/1"
const MAX_ACTIVE=2
const ROLES={"AuthenticStoneGuardPortal":[384,984],"AuthenticGuardPortalPierLeft":[128,314],"AuthenticGuardPortalPierRight":[128,314]}
const MATERIAL_ROLES=["modular_fort_01_wall_1","modular_fort_01_trim_1"]
const BANDS=["stone","dressed"]
const WALL_REPEAT=.75
const DRESSED_REPEAT=.67
var model_id:int=0
var last_frame:int=-1
var bound:Dictionary={}
var cache:Dictionary={}
var held:Dictionary={}

func _restore(id:int)->void:
 for row:Dictionary in bound[id]:
  var n:MeshInstance3D=row.node
  if is_instance_valid(n) and n.mesh==row.mesh and n.get_active_material(row.slot)==row.mat:n.set_surface_override_material(row.slot,row.old_override)
 bound.erase(id)
func reset()->void:
 for id:int in bound.keys():_restore(id)
 bound.clear();cache.clear();held.clear();model_id=0;last_frame=-1
func _holder(v,id:int)->Node3D:
 if id<0 or id>=v.sim.sites.size():return null
 var s:Dictionary=v.sim.sites[id]
 if s.kind!="barracks" or s.owner!=v.seat:return null
 var h:Node3D=v.r82_native_architecture._eligible(v,id,true)
 if h==null or h.name!=Compact.NODE_NAME or not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!="barracks" or not h.get_meta("compact_architecture_refined",false):return null
 # Current authored paid footprint/visibility and actual native holder
 # verified by the exact existing R82 eligibility, not a sample building.
 return h
func _maps(v)->bool:
 var architecture=v.r82_native_architecture
 for band:String in BANDS:
  for role:String in ["diff","normal","arm"]:
   var expected:Dictionary=architecture._r107_pin(band,role)
   var t:Texture2D=architecture.textures.get(band+"_"+role)
   if t==null or t.get_width()!=int(expected.size) or t.get_height()!=int(expected.size) or not t.resource_name.contains(String(expected.sha)):return false
 return true
func _old_exact(n:MeshInstance3D,slot:int,src:StandardMaterial3D)->bool:
 var old:=n.get_active_material(slot) as StandardMaterial3D
 if old==null or old.resource_name!=src.resource_name or not old.uv1_triplanar or not old.uv1_world_triplanar or not old.normal_enabled or not old.ao_enabled:return false
 if old.albedo_texture==null or old.normal_texture==null or old.roughness_texture==null or old.ao_texture==null:return false
 if old.albedo_texture.resource_path!=Stone.WALL_DIFF or old.normal_texture.resource_path!=Stone.WALL_NORMAL or old.ao_texture.resource_path!=Stone.WALL_ARM or old.roughness_texture!=old.ao_texture:return false
 for t:Texture2D in [old.albedo_texture,old.normal_texture,old.ao_texture]:
  if t.get_size()!=Vector2(512,512):return false
 return true
func _candidate(v,h:Node3D)->Array:
 var rows:Array=[]
 for tag:String in ROLES:
  var n:=h.get_node_or_null(tag) as MeshInstance3D
  if n==null or n.get_parent()!=h or not n.is_visible_in_tree() or not n.mesh is ArrayMesh or n.mesh.get_surface_count()!=2:return []
  if (tag=="AuthenticStoneGuardPortal" and n.mesh!=Compact.gate_mesh) or (tag!="AuthenticStoneGuardPortal" and n.mesh!=Compact.pier_mesh):return []
  var seen:Dictionary={}
  for slot:int in range(2):
   var src:=n.mesh.surface_get_material(slot) as StandardMaterial3D
   if src==null:return []
   var role_index:int=MATERIAL_ROLES.find(src.resource_name)
   if role_index<0 or seen.has(role_index):return []
   seen[role_index]=true
   var tris:int=int((n.mesh as ArrayMesh).surface_get_array_index_len(slot)/3)
   if tris!=ROLES[tag][role_index] or not _old_exact(n,slot,src):return []
   rows.append({"node":n,"slot":slot,"role":src.resource_name,"band":BANDS[role_index],"triangles":tris,"mesh":n.mesh,"pose":n.transform,"old_override":n.get_surface_override_material(slot),"old":n.get_active_material(slot)})
  if seen.size()!=2:return []
 return rows if rows.size()==6 else []
func _material(v,row:Dictionary)->StandardMaterial3D:
 var old:StandardMaterial3D=row.old
 var band:String=row.band
 var key:String=str(old.get_instance_id())+":"+band
 if cache.has(key):return cache[key]
 var source=v.r82_native_architecture.textures
 var m:=old.duplicate() as StandardMaterial3D
 if m==null:return null
 m.albedo_texture=source[band+"_diff"]
 m.normal_texture=source[band+"_normal"];m.normal_enabled=true
 m.roughness_texture=source[band+"_arm"];m.ao_texture=source[band+"_arm"]
 m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
 m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true
 m.metallic=0.;m.metallic_texture=null;m.roughness=1.
 # Physical world triplanar tile for the compressed native 0.96m entry,
 # retaining original geometry and team material tint. Distinct structural
 # fort wall vs fitted dressed ashlar trim, not a blanket hue replacement.
 m.uv1_scale=Vector3.ONE*(WALL_REPEAT if band=="stone" else DRESSED_REPEAT)
 m.uv1_triplanar_sharpness=5.
 m.normal_scale=.48 if band=="stone" else .34
 m.ao_light_affect=.35;m.metallic_specular=.08
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 if cache.size()>=12:cache.clear()
 cache[key]=m
 return m
func _bind(v,id:int,h:Node3D)->bool:
 var rows:=_candidate(v,h)
 if rows.is_empty():return false
 for row:Dictionary in rows:
  var m:=_material(v,row)
  if m==null:return false
  row["mat"]=m
 for row:Dictionary in rows:row.node.set_surface_override_material(row.slot,row.mat)
 for row:Dictionary in rows:
  var n:MeshInstance3D=row.node
  if n.mesh!=row.mesh or n.transform!=row.pose or n.get_active_material(row.slot)!=row.mat:
   for old:Dictionary in rows:old.node.set_surface_override_material(old.slot,old.old_override)
   return false
 bound[id]=rows
 return true
func tick(v)->void:
 if not Scope.active_view(v):
  if not bound.is_empty():reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 for id:int in bound.keys():
  var h:=_holder(v,id)
  var same:bool=h!=null
  if same:
   for row:Dictionary in bound[id]:
    var n:MeshInstance3D=row.node
    if not is_instance_valid(n) or n.get_parent()!=h or n.mesh!=row.mesh or n.transform!=row.pose or n.get_active_material(row.slot)!=row.mat:same=false;break
  if not same:_restore(id)
 if bound.size()>=MAX_ACTIVE or not _maps(v):return
 var frame:int=Engine.get_process_frames()
 if frame==last_frame:return
 var center:Vector2=v.get_viewport().get_visible_rect().get_center()
 var candidates:Array=[]
 for key:Variant in v.facilities:
  var id:int=int(key)
  if bound.has(id) or held.has(id) or not v.r82_native_architecture.bound.has(id):continue
  var h:=_holder(v,id)
  if h!=null:candidates.append({"id":id,"holder":h,"rank":v.camera.unproject_position(h.global_position).distance_squared_to(center)})
 if candidates.is_empty():return
 candidates.sort_custom(func(a,b):return a.rank<b.rank)
 last_frame=frame
 var first:Dictionary=candidates[0]
 if not _bind(v,first.id,first.holder):held[first.id]="exact original portal material/geometry closure held"
func receipt(v)->Dictionary:
 var actual:Array=[]
 if Scope.active_view(v) and model_id==v.sim.get_instance_id() and _maps(v):
  for id:int in bound:
   var h:=_holder(v,id)
   if h==null:continue
   var roles:Array=[]
   for row:Dictionary in bound[id]:
    var n:MeshInstance3D=row.node;var m:StandardMaterial3D=row.mat
    var band:String=row.band;var source=v.r82_native_architecture.textures
    if not is_instance_valid(n) or n.get_parent()!=h or n.mesh!=row.mesh or n.transform!=row.pose or n.get_active_material(row.slot)!=m or m.albedo_texture!=source[band+"_diff"] or m.normal_texture!=source[band+"_normal"] or m.roughness_texture!=source[band+"_arm"] or m.ao_texture!=m.roughness_texture:continue
    roles.append({"node":str(n.name),"role":row.role,"actual_same_source_geometry_pose":true,"triangles":row.triangles,"actual_old_pixels":[512,512,512],"actual_map_pixels":[m.albedo_texture.get_width(),m.normal_texture.get_width(),m.ao_texture.get_width()],"actual_world_triplanar":m.uv1_triplanar and m.uv1_world_triplanar,"actual_repeats_per_native_m":m.uv1_scale.x,"actual_diffuse_sha256":v.r82_native_architecture._r107_pin(band,"diff").sha})
   if roles.size()==6:actual.append({"site":id,"actual_same_native_paid_holder":true,"actual_entry_roles":roles,"actual_total_triangles":2252})
 return {"schema":PROFILE,"actual_current_barracks_portals":actual,"max_current":MAX_ACTIVE,"actual_shared_existing_native_texture_cache":not actual.is_empty(),"new_geometry_or_query":false,"actual_raster_verified":false,"phone_verified":false,"held_current_candidates":held.size()}
