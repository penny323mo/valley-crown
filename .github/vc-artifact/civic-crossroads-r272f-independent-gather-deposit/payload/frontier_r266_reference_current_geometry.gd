extends RefCounted
## Reference capture ONLY: actual current source geometry and transform
## extraction. Never public, never transfers complete raw geometry to JS.
const Picker=preload("res://frontier_r266_cpu_current_hit.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Hall=preload("res://frontier_production_hall_art.gd")
const Terrain=preload("res://frontier_v22_current_terrain_authority.gd")

static func _mesh_record(m:MeshInstance3D,triangles:bool)->Dictionary:
 if not is_instance_valid(m) or m.mesh==null:return {}
 var faces:PackedVector3Array=Hall.mesh_faces(m) if triangles else PackedVector3Array()
 if triangles and (faces.is_empty() or faces.size()%3!=0):return {}
 return {"visible":m.visible,"visible_in_tree":m.is_visible_in_tree(),"bounds":m.mesh.get_aabb(),"inverse":m.global_transform.affine_inverse(),"faces":faces,"source_transform":m.global_transform}

func capture(v):
 if not Terrain.exact_map_scope(v,4) or not v.stronghold_dev or v.sim.production_halls_enabled() or not v.sim.valley_compact_hall_combat_enabled():return null
 var pick=Picker.new()
 for p:Dictionary in v.sim.players:
  if p.hp<=0. or not v.civic_full(p.seat):continue
  if not v.sim._visible(v.seat,p.keep) or not v.keep_views.has(p.seat):return null
  var holder:Node3D=v.keep_views[p.seat]
  var m:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
  var row:=_mesh_record(m,true)
  if row.is_empty():return null
  pick.keep_rows.append({"id":p.seat,"visible":holder.visible,"mesh":row})
 for i:int in v.sim.sites.size():
  var site:Dictionary=v.sim.sites[i]
  if site.owner!=v.seat or not site.done or not v.visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
  if not v.sim._visible(v.seat,site.pos) or site.kind not in ["barracks","stable"] or not v.facilities.has(i):return null
  # Exact full source authorization before extracting native source mesh.
  for c:Vector2i in v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)):
   if not v.visible_now(c) or not v.sim._visible(v.seat,c):return null
  var holder:Node3D=v.facilities[i].model
  if not is_instance_valid(holder):return null
  var rows:Array=[]
  for m:MeshInstance3D in Hall.meshes(holder):
   var row:=_mesh_record(m,true)
   if row.is_empty():return null
   rows.append(row)
  if rows.is_empty():return null
  pick.hall_rows.append({"id":i,"visible":holder.visible,"mesh_rows":rows})
 for a:Dictionary in v.sim.people.values():
  if not v.units.has(a.id):continue
  var m:Node3D=v.units[a.id]
  if m.visible and not v.sim.allied(v.seat,a.seat) and (not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos)):return null
  # Existing original selector filters visible/dead, no export of hidden
  # enemies. Hidden/dead actor cannot influence any CPU query.
  if not v.sim.allied(v.seat,a.seat) and (not m.visible or a.hp<=0.):continue
  pick.actor_rows.append({"id":a.id,"seat":a.seat,"alive":a.hp>0.,"visible":m.visible,"position":m.position})
 pick.eligible=true
 return pick

static func _projected_bounds(v,row:Dictionary)->Rect2:
 var b:AABB=row.bounds;var t:Transform3D=row.source_transform
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 for x:float in [b.position.x,b.end.x]:
  for y:float in [b.position.y,b.end.y]:
   for z:float in [b.position.z,b.end.z]:
    var q:Vector2=v.camera.unproject_position(t*Vector3(x,y,z))
    lo=lo.min(q);hi=hi.max(q)
 return Rect2(lo,hi-lo)

func compare(v)->Dictionary:
 var pick=capture(v)
 if pick==null:return {"pass":false,"reason":"unsupported/hidden source, not a synthetic fallback"}
 var area:Rect2=v.get_viewport().get_visible_rect()
 var points:Dictionary={}
 # Coarse actual screen plus dense genuine current source projected bounds.
 for y:int in range(0,int(area.size.y),24):
  for x:int in range(0,int(area.size.x),24):points[Vector2(area.position+Vector2(x,y))]=true
 var regions:Array=[]
 for row:Dictionary in pick.keep_rows:regions.append(_projected_bounds(v,row.mesh))
 for body:Dictionary in pick.hall_rows:
  for row:Dictionary in body.mesh_rows:regions.append(_projected_bounds(v,row))
 for box:Rect2 in regions:
  var r:=box.grow(6.).intersection(area)
  for y:int in range(floori(r.position.y),ceili(r.end.y),4):
   for x:int in range(floori(r.position.x),ceili(r.end.x),4):points[Vector2(x,y)]=true
 for actor:Dictionary in pick.actor_rows:
  if not actor.visible or not actor.alive:continue
  var p:Vector2=v.camera.unproject_position(actor.position+Vector3.UP*.52)
  if area.has_point(p):
   for off:Vector2 in [Vector2.ZERO,Vector2(3,0),Vector2(-3,0),Vector2(0,3),Vector2(0,-3),Vector2(8,0),Vector2(-8,0)]:points[p+off]=true
 var stats:Dictionary={"keep_hit":0,"keep_miss":0,"hall_hit":0,"hall_miss":0,"direct_hit":0,"direct_miss":0,"keep_occluded":0,"keep_clear":0,"hall_occluded":0,"hall_clear":0}
 var mismatches:Array=[];var n:=0
 var ray:Vector3=-v.camera.global_transform.basis.z
 for p:Vector2 in points:
  if not area.has_point(p):continue
  n+=1
  var ground:Vector3=v.ground_on_screen(p);var cell:Vector2i=v.cell_at(ground)
  var keep:int=v.stronghold_at(cell,ground,ray);var keep_cpu:int=pick.stronghold_at(v,cell,ground,ray)
  var site:int=v.facility_at(ground,ray);var site_cpu:int=pick.facility_at(v,ground,ray)
  var actor:int=v.preview_worker_tap_direct_id(p);var actor_cpu:int=pick.direct_actor(v,p)
  stats["keep_hit" if keep>=0 else "keep_miss"]+=1
  stats["hall_hit" if site>=0 else "hall_miss"]+=1
  stats["direct_hit" if actor>=0 else "direct_miss"]+=1
  if keep!=keep_cpu or site!=site_cpu or actor!=actor_cpu:mismatches.append({"screen":[p.x,p.y],"native":[keep,site,actor],"cpu":[keep_cpu,site_cpu,actor_cpu]})
  for k:Dictionary in pick.keep_rows:
   var native_box:=Precinct.ray_hit(v.keep_views[k.id],ground,ray)
   if native_box!=pick.keep_box_hit(k.id,ground,ray):mismatches.append({"source_keep_historical_box":k.id,"screen":[p.x,p.y]})
   var m:MeshInstance3D=v.keep_views[k.id].get_node("LicensedCompleteCastle") as MeshInstance3D
   var native_distance:float=v.triangle_hit(m,ground-ray*10.,ground)
   var cpu_distance:float=pick.keep_triangle_distance(k.id,ground-ray*10.,ground)
   if native_distance!=cpu_distance:mismatches.append({"source_keep_current_triangle":k.id,"screen":[p.x,p.y],"native":native_distance,"cpu":cpu_distance})
  for h:Dictionary in pick.hall_rows:
   var native:=Hall.hit(v.facilities[h.id].model,ground,ray)
   if native!=pick.hall_hit(h.id,ground,ray):mismatches.append({"source_hall":h.id,"screen":[p.x,p.y]})
 for a:Dictionary in pick.actor_rows:
  if a.seat!=v.seat or not a.alive or not a.visible:continue
  var at:Vector3=a.position+Vector3.UP*.52
  for k:Dictionary in pick.keep_rows:
   var m:MeshInstance3D=v.keep_views[k.id].get_node("LicensedCompleteCastle") as MeshInstance3D
   var native:bool=v.triangle_hit(m,at-ray*10.,at)<INF
   stats["keep_occluded" if native else "keep_clear"]+=1
   if native!=pick.keep_occludes(k.id,at,ray):mismatches.append({"keep_occlusion":k.id,"actor":a.id})
  for h:Dictionary in pick.hall_rows:
   var native:=Hall.occludes(v.facilities[h.id].model,at,ray)
   stats["hall_occluded" if native else "hall_clear"]+=1
   if native!=pick.hall_occludes(h.id,at,ray):mismatches.append({"hall_occlusion":h.id,"actor":a.id})
 # The actual native rectangle method applies UI selection only. Compare
 # same CPU pose rows and original gesture classifier, no physical raw
 # gesture claim. Actual model guard is checked by outer fixture.
 var rects:Array=[area,Rect2(area.position,area.size*.42),Rect2(area.end-Vector2(3,3),Vector2(2,2))]
 for a:Dictionary in pick.actor_rows:
  if a.seat!=v.seat or not a.alive or not a.visible:continue
  var p:Vector2=v.camera.unproject_position(a.position+Vector3.UP*.52)
  if area.has_point(p):rects.append(Rect2(p-Vector2(2,2),Vector2(4,4)))
 var rect_matches:=0
 for r:Rect2 in rects:
  var ids:Array=pick.rectangle(v,r)
  v.select_rectangle(r)
  if ids==v.picked_units():rect_matches+=1
  else:mismatches.append({"rectangle":[r.position.x,r.position.y,r.size.x,r.size.y],"native":v.picked_units().duplicate(),"cpu":ids})
 # Receipt only actual counts/hash, not raw source geometry.
 var keep_triangles:=0
 for k:Dictionary in pick.keep_rows:keep_triangles+=int(k.mesh.faces.size()/3)
 var hall_triangles:=0
 for h:Dictionary in pick.hall_rows:
  for m:Dictionary in h.mesh_rows:hall_triangles+=m.faces.size()/3
 return {"pass":mismatches.is_empty() and n>0 and stats.keep_hit>0 and stats.keep_miss>0 and stats.direct_hit>0 and stats.direct_miss>0 and (pick.hall_rows.is_empty() or (stats.hall_hit>0 and stats.hall_miss>0)),"actual_query_count":n,"actual_current_keeps":pick.keep_rows.size(),"actual_current_halls":pick.hall_rows.size(),"actual_cpu_keep_triangles":keep_triangles,"actual_cpu_hall_triangles":hall_triangles,"actual_current_actor_rows":pick.actor_rows.size(),"stats":stats,"actual_rectangle_method_samples":rects.size(),"actual_rectangle_exact":rect_matches,"mismatches":mismatches,"actual_reference_geometry_required":true,"full_context_input_claim":false,"public":false}
