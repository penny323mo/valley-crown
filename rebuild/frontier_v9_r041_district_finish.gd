extends RefCounted
## Actual authored room/house and smithy: no new site, no route or bank change.
## Optional private advanced district. Full live own footprint only.
const Dwelling=preload("res://frontier_v9_r040_paid_house.gd")
const Town=preload("res://frontier_stronghold_town_art.gd")
const ROOF="res://art/strongholds/castle-keep-lod_slate.jpg"
const ROOF_N="res://art/strongholds/castle-keep-lod_slate_normal.jpg"
const TILE="res://art/settlement/r132b-stable-roof-diff-128.png"
const TILE_N="res://art/settlement/r132b-stable-roof-nor-128.png"
const WORKSHOP_SCALE:=Vector3(.43,.38,.40)
static var palette:Dictionary={}
static func finish(src:StandardMaterial3D,role:String)->StandardMaterial3D:
 if src==null:return null
 var key:Array=[src.get_instance_id(),role]
 if palette.has(key):return palette[key]
 var tag:=src.resource_name.to_lower()
 var m:=src.duplicate() as StandardMaterial3D
 if tag.contains("tile_red"):
  # Original exact mesh UV and tangent frame; use already credited
  # coarse slate / baked muted tile pattern, not flat RGB replacement.
  m.albedo_texture=load(ROOF if role=="housing" else TILE) as Texture2D
  m.normal_texture=load(ROOF_N if role=="housing" else TILE_N) as Texture2D
  if m.albedo_texture==null or m.normal_texture==null:return null
  m.albedo_color=Color(.88,.90,.91) if role=="housing" else Color(.90,.88,.83)
  m.normal_enabled=true;m.normal_scale=.21;m.uv1_scale=Vector3(.50,.50,1.)
  m.roughness=.92;m.metallic_specular=.075
 elif tag.contains("plaster"):
  m.albedo_color=Color(.53,.49,.39);m.normal_scale=.18;m.roughness=.96;m.metallic_specular=.05
 elif tag.contains("stone"):
  m.albedo_color*=Color(.87,.85,.79);m.roughness=.95;m.metallic_specular=.05
 elif tag.contains("timber") or tag.contains("boards") or tag.contains("door_wood"):
  m.albedo_color*=Color(.88,.84,.77);m.roughness=.94;m.metallic_specular=.055
  if m.normal_enabled:m.normal_scale=.23
 else:return src
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 palette[key]=m;return m
static func prepare(body:Node3D,role:String)->bool:
 if body.has_meta("r041_finishes"):return true
 var rows:Array=[];var roof_count:=0
 for mesh:MeshInstance3D in body.find_children("*","MeshInstance3D",true,false):
  if mesh.mesh==null:continue
  for i:int in mesh.mesh.get_surface_count():
   var old:Material=mesh.get_surface_override_material(i)
   var source:Material=old if old!=null else mesh.mesh.surface_get_material(i)
   if not source is StandardMaterial3D:continue
   var made:=finish(source,role)
   if made==null:return false
   if source.resource_name.to_lower().contains("tile_red"):roof_count+=1
   if made!=source:rows.append({"mesh":mesh,"slot":i,"old":old,"new":made})
 if roof_count!=1 or rows.size()<4:return false
 body.set_meta("r041_finishes",rows)
 return true
static func set_enabled(body:Node3D,enabled:bool,role:String)->void:
 for row:Dictionary in body.get_meta("r041_finishes",[]):
  row.mesh.set_surface_override_material(row.slot,row.new if enabled else row.old)
 if role=="siege_workshop":body.scale=WORKSHOP_SCALE if enabled else Vector3.ONE*.36
 body.set_meta("r041_active",enabled)
static func present(view)->void:
 if not view._r040_scope():return
 for id:Variant in view.facilities:
  if id<0 or id>=view.sim.sites.size():continue
  var s:Dictionary=view.sim.sites[id]
  if s.owner!=view.seat or s.kind not in ["housing","siege_workshop"] or view.sim.players[s.owner].team!=0:continue
  var holder:Node3D=view.facilities[id].model
  if not is_instance_valid(holder):continue
  var body:Node3D=holder.get_node_or_null(Dwelling.NODE) if s.kind=="housing" else (holder.get_child(0) as Node3D if holder.get_child_count()>0 else null)
  if body==null:continue
  if s.kind=="siege_workshop" and body.scene_file_path!="res://art/settlement/siege-workshop.glb":continue
  var ok:bool=holder.visible and s.done and s.hp>0.
  if ok:
   for c:Vector2i in view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):
    if not view.visible_now(c) or not view.sim._visible(view.seat,c):ok=false;break
  if s.kind=="housing":ok=ok and body.visible
  if ok and not prepare(body,s.kind):continue
  if body.has_meta("r041_finishes") and bool(body.get_meta("r041_active",false))!=ok:set_enabled(body,ok,s.kind)
