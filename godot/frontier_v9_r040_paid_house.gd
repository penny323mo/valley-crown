extends RefCounted
## Optional isolated 4/6 Warden paid housing art candidate. Replaces the
## existing overspilling visible body and its cached visible-body AABBs
## only while fully actual known/current completed own physical housing.
## Same TownArt code and true paid footprint; no extra obstacles/hit halo.
const PriorHouse=preload("res://frontier_realm_warden_house_art.gd")
const Town=preload("res://frontier_stronghold_town_art.gd")
const NODE="R040AuthenticPaidHalfTimberedHouse"
const ASSET="res://art/settlement/guarded-half-timbered-house-mobile.glb"
const WORLD_SCALE:=Vector3(.30,.28,.28)
const SOURCE_MIN_Y:=-.000287
static var packed:PackedScene
static func present(view)->void:
 if not view._lab_scope() or not view.lab_wide or view.staff_overview or view.sim.players.size() not in [4,6]:return
 for id:Variant in view.facilities:
  if id<0 or id>=view.sim.sites.size():continue
  var site:Dictionary=view.sim.sites[id]
  if site.kind!="housing" or site.owner!=view.seat or view.sim.players[view.seat].team!=0:continue
  var holder:Node3D=view.facilities[id].model
  if not is_instance_valid(holder):continue
  var prior:=holder.get_node_or_null("StrongholdHouseBody") as Node3D
  if prior==null or prior.scene_file_path!=PriorHouse.ASSET:continue
  var eligible:bool=holder.visible and site.done and site.get("hp",0.)>0. and not site.get("ruined",false)
  if eligible:
   for c:Vector2i in view.sim.site_footprint("housing",site.pos,site.get("legacy_pad",false)):
    if not view.visible_now(c) or not view.sim._visible(view.seat,c):eligible=false;break
  var art:=holder.get_node_or_null(NODE) as Node3D
  if eligible and art==null:
   if not holder.scale.is_equal_approx(Vector3.ONE*.78):continue
   if packed==null:packed=load(ASSET) as PackedScene
   if packed==null:continue
   art=packed.instantiate() as Node3D
   if art==null:continue
   var meshes:Array=[];var triangles:=0;var surfaces:=0
   for m:MeshInstance3D in art.find_children("*","MeshInstance3D",true,false):
    if m.mesh==null:continue
    meshes.append(m);surfaces+=m.mesh.get_surface_count()
    for slot:int in m.mesh.get_surface_count():
     var a:Array=m.mesh.surface_get_arrays(slot)
     var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
     if indices.is_empty():triangles+=int(a[Mesh.ARRAY_VERTEX].size()/3)
     else:triangles+=int(indices.size()/3)
   if triangles!=1779 or surfaces!=8:art.free();continue
   # Before adding candidate, capture exact old visible query and render
   # assets. No TownArt global code change. Active metadata cache always
   # the currently visible body's real actual MeshInstance3D collection.
   var old:Array=Town.meshes(holder).duplicate()
   var render:Array=[]
   for m:MeshInstance3D in old:render.append({"m":m,"layers":m.layers,"shadow":m.cast_shadow})
   holder.set_meta("r040_prior_body",old)
   holder.set_meta("r040_prior_render",render)
   holder.set_meta("r040_new_body",meshes)
   art.name=NODE;art.scale=WORLD_SCALE/holder.scale
   art.position.y=-SOURCE_MIN_Y*WORLD_SCALE.y/holder.scale.y
   art.hide();holder.add_child(art)
  if art==null or art.visible==eligible:continue
  set_enabled(holder,art,eligible)
static func set_enabled(holder:Node3D,art:Node3D,enabled:bool):
 for row:Dictionary in holder.get_meta("r040_prior_render",[]):
  var mesh:MeshInstance3D=row.m
  mesh.layers=0 if enabled else row.layers
  mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if enabled else row.shadow
 art.visible=enabled
 holder.set_meta("town_body_meshes",holder.get_meta("r040_new_body" if enabled else "r040_prior_body",[]))
