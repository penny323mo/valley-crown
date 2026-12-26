extends SceneTree
## QA only: real ordinary raw Timber launch, optional private QA same-model
## Nonzero seat private QA viewpoint, rebuild legitimate current sight.
## Real legal paid model construction; no public player switch or saved slots.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const NewScope=preload("res://frontier_v19_civic_crossroads_timber_product_save_scope.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Session=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const Warden=preload("res://frontier_v16_crossroads_warden_gatecourt.gd")
const Ash=preload("res://frontier_v14_civic_tall_ash.gd")
const FIXED_TICK:=10
var arm:=OS.get_environment("VC_ARM")
var outdir:=OS.get_environment("VC_FRAME_DIR")
var n:=int(OS.get_environment("VC_N"))
var w:=int(OS.get_environment("VC_W"))
var dim:Vector2i
var h
var v
var g
var checks:=0
var ash_seat:=-1
var qa_seat:=int(OS.get_environment("VC_SEAT"))
var failures:Array=[]
var raws:Array=[]
var receipts:Array=[]
var facts:Dictionary={}
var initial:Dictionary={}
func _initialize()->void:run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R164_TIMBER_GARRISON ","PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(nf:int=4):
 for i:int in nf:await process_frame
func wait_for(p:Callable,nf:int=1200)->bool:
 for i:int in nf:
  if p.call():return true
  await process_frame
 return false
func sha(b:PackedByteArray)->String:
 var c:=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(b);return c.finish().hex_encode()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d!=null:
  for f:String in d.get_files():
   if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"real enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 if not ck(minf(r.size.x,r.size.y)>=43.9 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"unmodified real 44px control "+name_):return false
 raws.append({"button":name_,"point":str(r.get_center()),"rect":str(r)})
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7)
 id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func session_sha()->String:
 var r:Dictionary=Session.new()._save_session(g,v.bots,1,null)
 if not ck(r.get("ok",false),"strict actual Timber V3 session encoding (read only)"):return ""
 return str(r.text).sha256_text()
func camera_state()->Dictionary:
 var b:Basis=v.camera.global_transform.basis
 return {"size":v.camera.size,"focus":str(v.focus),"position":str(v.camera.global_position),"basis":[str(b.x),str(b.y),str(b.z)]}
const Hall=preload("res://frontier_production_hall_art.gd")
const Occ=preload("res://frontier_team_role_occupancy.gd")
var site_id:=-1
var meshes_receipt:Array=[]
func switch_viewpoint()->bool:
 if qa_seat==0:return true
 v.seat=qa_seat
 v.seen_flags.clear();v.seen_stocks.clear();v.seen_sites.clear();v.seen_keeps.clear();v.sight_sources.clear()
 v.dirty_sight.reset(g.map.width*g.map.width);v.sight_now=v.dirty_sight.now;v.sight_then=v.dirty_sight.explored
 v.realm_map_terrain.fill(0)
 for marker:Node3D in v.own_keep_markers.values():marker.free()
 v.own_keep_markers.clear()
 for yard:Node3D in v.yard_nodes:yard.free()
 v.yard_nodes.clear()
 for cell:Vector2i in g.map.seats[qa_seat].yards:v.yard_nodes.append(v.draw_yard_hint(v.where(cell)))
 v.match_camera_offset=v.default_match_camera_offset(qa_seat)
 v.focus=v.where(g.players[qa_seat].entry);v.camera.size=29.;v.pan(Vector3.ZERO);v.refresh(0.)
 return true

func paid_site()->int:
 var cost:Array=g._building_spec("barracks").cost
 var centers:Array=g.map.seats[qa_seat].yards.duplicate()
 for c:Vector2i in g.map.area(g.players[qa_seat].keep,17):
  if c not in centers:centers.append(c)
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint("barracks",c)
  if not mask.all(func(q):return g._visible(qa_seat,q) and g._free(q)):continue
  if g.people.values().any(func(a):return a.pos in mask and a.hp>0.):continue
  for worker:int in g.players[qa_seat].worker_ids:
   var bank:Array=g.bank(qa_seat).duplicate()
   var idx:int=g.sites.size()
   if not g.build_open(qa_seat,worker,"barracks",c):continue
   if not ck(g.bank(qa_seat)==[bank[0]-cost[0],bank[1]-cost[1],bank[2]-cost[2]],"exact single actual legal paid barracks"):return -1
   facts.paid={"bank_before":bank,"bank_after":g.bank(qa_seat).duplicate(),"cost":cost,"id":idx,"pos":str(c),"footprint":str(mask)}
   for step:int in 900:
    if g.sites[idx].done:break
    v.advance_one()
   if not ck(g.sites[idx].done and g.sites[idx].owner==qa_seat and g.sites[idx].hp>0. and g.sites[idx].kind=="barracks","actual matching paid barracks completed"):return -1
   return idx
 return -1

func actual_polygon(h:Node3D,site:Dictionary,mesh:MeshInstance3D)->bool:
 # Independent implementation, no candidate fit method. Test all nearby
 # unoccupied cell polygons vs projected actual source triangles.
 var occupied:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
 var outside:Array=[]
 var tile:=Occ.vertices(g.map)
 for c:Vector2i in g.map.area(site.pos,5):
  if c in occupied:continue
  var world:Vector3=v.where(c);var poly:Array[Vector2]=[]
  for corner:Vector2 in tile:poly.append(corner+Vector2(world.x,world.z))
  var rect:=Rect2(poly[0],Vector2.ZERO)
  for corner:Vector2 in poly:rect=rect.expand(corner)
  outside.append([poly,rect])
 var face:PackedVector3Array=mesh.mesh.get_faces()
 for i:int in range(0,face.size(),3):
  var tri:Array[Vector2]=[]
  for j:int in 3:
   var p:Vector3=mesh.to_global(face[i+j])
   if not v.cell_at(Vector3(p.x,0.,p.z)) in occupied:return false
   tri.append(Vector2(p.x,p.z))
  var r:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2]).grow(.0001)
  for row:Array in outside:
   if r.intersects(row[1],true) and Occ.convex_overlap(tri,row[0]):return false
 return true

# Independent actual source triangle junction witness in world coords.
# No candidate helper call, no AABB-only acceptance.
func actual_joint(a:MeshInstance3D,b:MeshInstance3D)->bool:
 var xbound:=a.global_transform*a.mesh.get_aabb()
 var ybound:=b.global_transform*b.mesh.get_aabb()
 if not xbound.intersects(ybound):return false
 var overlap:=xbound.intersection(ybound).grow(.0005)
 var aa:Array=[];var bb:Array=[]
 for m:MeshInstance3D in [a,b]:
  var faces:=m.mesh.get_faces()
  var tris:Array=[]
  for i:int in range(0,faces.size(),3):
   var p:=m.to_global(faces[i]);var q:=m.to_global(faces[i+1]);var r:=m.to_global(faces[i+2])
   var box:=AABB(p,Vector3.ZERO).expand(q).expand(r).grow(.0005)
   if box.intersects(overlap) and box.end.y>.05:tris.append([p,q,r,box])
  if m==a:aa=tris
  else:bb=tris
 for x:Array in aa:
  for y:Array in bb:
   if not x[3].intersects(y[3]):continue
   for i:int in 3:
    var hit:Variant=Geometry3D.segment_intersects_triangle(x[i],x[(i+1)%3],y[0],y[1],y[2])
    if hit is Vector3 and hit.y>.05:return true
    hit=Geometry3D.segment_intersects_triangle(y[i],y[(i+1)%3],x[0],x[1],x[2])
    if hit is Vector3 and hit.y>.05:return true
 return false
func art_receipt()->bool:
 var site:Dictionary=g.sites[site_id]
 var h:Node3D=v.facilities[site_id].model
 if not ck(is_instance_valid(h) and h.has_meta("compact_architecture_paid_footprint") and h.visible,"actual authored paid holder"):return false
 var helper=v.civic_guard_tower
 if not ck(helper.records.has(site_id) and helper.records[site_id].active,"actual prior authentic licensed guard tower mounted"):return false
 var record:Dictionary=helper.records[site_id]
 if arm=="new":
  if not ck(helper.get_script().resource_path.ends_with("frontier_v20_timber_garrison_compound.gd") and record.has("compound"),"actual complete new layout, not baseline fallback"):return false
  facts.compound=record.compound_facts
  var hall:=h.get_node("AuthenticStoneDrillHall") as MeshInstance3D
  var gate:=h.get_node("AuthenticStoneGuardPortal") as MeshInstance3D
  var left:=h.get_node("AuthenticGuardPortalPierLeft") as MeshInstance3D
  var right:=h.get_node("AuthenticGuardPortalPierRight") as MeshInstance3D
  var tower:MeshInstance3D=record.node
  for pair:Array in [[hall,tower,"hall_tower"],[tower,left,"tower_left_return"],[left,gate,"left_return_gate"],[gate,right,"gate_right_return"],[right,hall,"right_return_hall"]]:
   if not ck(record.compound_facts.real_joint_witnesses.has(pair[2]) and actual_joint(pair[0],pair[1]),"independent genuine connected masonry joint "+str(pair[2])):return false
  # Existing real facade materials must retain physical world texture
  # tiling after the longer side return, not stretched atlas pixels.
  for j:int in right.mesh.get_surface_count():
   var mat:=right.get_surface_override_material(j) as StandardMaterial3D
   if not ck(mat!=null and mat.uv1_triplanar and mat.uv1_world_triplanar,"actual right return world-scaled stone material"):return false
 else:
  if not ck(helper.get_script().resource_path.ends_with("frontier_v15_civic_crossroads_barracks_guard_tower.gd") and not record.has("compound"),"exact old paid hall and tower"):return false
 var ray:Vector3=-v.camera.global_transform.basis.z
 var count:=0;var tested:=0;var draws:=0;var visible_nodes:=0
 var rect:=Rect2();var first:=true;var projected:Dictionary={}
 for node:Node in h.find_children("*","MeshInstance3D",true,false):
  var m:=node as MeshInstance3D
  if m.mesh==null or not m.is_visible_in_tree():continue
  if not ck(actual_polygon(h,site,m),"all actual visible source triangles within paid cell union "+str(m.name)):return false
  var faces:PackedVector3Array=m.mesh.get_faces()
  var geometry:Array=[]
  for j:int in m.mesh.get_surface_count():
   var a:Array=m.mesh.surface_get_arrays(j)
   if a.is_empty():return false
   geometry.append({"vertices":a[Mesh.ARRAY_VERTEX],"indices":a[Mesh.ARRAY_INDEX],"normals":a[Mesh.ARRAY_NORMAL],"uv":a[Mesh.ARRAY_TEX_UV]})
  var bounds:=m.global_transform*m.mesh.get_aabb()
  meshes_receipt.append({"path":str(h.get_path_to(m)),"geometry_sha":sha(var_to_bytes(geometry)),"local_mesh_bounds":str(m.mesh.get_aabb()),"world_bounds":str(bounds),"source_triangles":int(faces.size()/3),"draw_surfaces":m.mesh.get_surface_count(),"transform":str(m.transform)})
  count+=int(faces.size()/3);draws+=m.mesh.get_surface_count();visible_nodes+=1
  for j:int in range(0,faces.size(),3):
   var points:Array[Vector2]=[]
   for q:int in 3:
    var p:Vector2=root.get_stretch_transform()*v.camera.unproject_position(m.to_global(faces[j+q]))
    points.append(p)
    if first:rect=Rect2(p,Vector2.ZERO);first=false
    else:rect=rect.expand(p)
   # Count union of the actual projected geometry, not just its bounding
   # rectangle or HUD. Pixel centers, real normal camera transform.
   var tri_rect:=Rect2(points[0],Vector2.ZERO).expand(points[1]).expand(points[2])
   var area:float=(points[1]-points[0]).cross(points[2]-points[0])
   if absf(area)>.0001:
    for py:int in range(maxi(0,floori(tri_rect.position.y)),mini(dim.y,ceili(tri_rect.end.y))):
     for px:int in range(maxi(0,floori(tri_rect.position.x)),mini(dim.x,ceili(tri_rect.end.x))):
      var q:=Vector2(px+.5,py+.5)
      var u:float=(points[1]-points[0]).cross(q-points[0])/area
      var z:float=(points[2]-points[1]).cross(q-points[1])/area
      var t:float=(points[0]-points[2]).cross(q-points[2])/area
      if minf(u,minf(z,t))>=0.:projected[py*dim.x+px]=true
   if tested<50 and absf(area)>=3.:
    var point:Vector3=m.to_global((faces[j]+faces[j+1]+faces[j+2])/3.)
    var screen:Vector2=v.camera.unproject_position(point)
    var ground:Vector3=v.ground_on_screen(screen)
    # Current actual facility picker must select actual paid site via
    # legal footprint or actual transformed visible mesh.
    if v.facility_at(ground,ray)==site_id:tested+=1
 if not ck(tested>=30 and count>1000 and draws>0,"actual transformed visible source picking and mesh budget"):return false
 facts.meshes=meshes_receipt;facts.visible_nodes=visible_nodes;facts.triangles=count;facts.draw_surfaces=draws;facts.screen_rect=[rect.position.x,rect.position.y,rect.end.x,rect.end.y];facts.picked_triangle_samples=tested;facts.projected_union_pixels=projected.size()
 facts.hp=site.hp;facts.site_pos=str(site.pos);facts.mask=str(g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)))
 facts.solid_sha=sha(g.map.solid);facts.static_solid_sha=sha(g.map.static_solid);facts.artery_sha=sha(var_to_bytes(g.map.artery_paths));facts.model_sha=session_sha()
 # The current art must use inherited exact paid grounding source, with
 # transformed actual mesh parts. Do not enlarge paid authority.
 var land=v.product_landscape
 var cached:Dictionary=land.sparse_cache.get("paid:"+str(site_id),{})
 if not ck(not cached.is_empty() and cached.item.cells==g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)),"actual occupied contact atlas exact paid mask"):return false
 var ground_count:=0;var size:int=g.map.width*3
 for at:int in cached.sparse.bytes:
  if cached.sparse.bytes[at]<=0:continue
  var pixel:int=int(at/4);var y:int=int(pixel/size);var x:int=pixel%size
  var point:Vector2=land._world(Vector2(x+.5,y+.5)/3-Vector2.ONE*(g.map.radius+.5))
  if not ck(land._cell(point) in cached.item.cells,"actual original ground sample within authorized paid polygon"):return false
  ground_count+=1
 if not ck(ground_count>0,"actual existing ground response no fake extra yard"):return false
 facts.ground_samples=ground_count
 if arm=="new":
  if not ck(cached.item.get("garrison_court",false) and int(cached.sparse.get("garrison_courtyard_samples",0))>=6,"actual independent current paid courtyard paving coverage"):return false
  facts.courtyard_samples=cached.sparse.garrison_courtyard_samples
 return true

func capture(label:String)->bool:
 var before:=session_sha();var cam:=camera_state()
 var current:=sha(v.sight_now);var explored:=sha(v.sight_then);var tick:int=g.ticks
 await frames(2);await RenderingServer.frame_post_draw
 var shot:=root.get_texture().get_image()
 if not ck(shot!=null and shot.get_size()==dim,"actual framebuffer "+label):return false
 if not ck(session_sha()==before and camera_state()==cam and sha(v.sight_now)==current and sha(v.sight_then)==explored and g.ticks==tick,"unchanged true scene through capture "+label):return false
 var path:=outdir.path_join(label+".png")
 if not ck(not FileAccess.file_exists(path) and shot.save_png(path)==OK,"real untouched PNG "+label):return false
 var h:Node3D=v.facilities[site_id].model;var roi:=Rect2();var first:=true
 for node:Node in h.find_children("*","MeshInstance3D",true,false):
  var m:=node as MeshInstance3D
  if not m.is_visible_in_tree() or m.mesh==null:continue
  for q:Vector3 in m.mesh.get_faces():
   var screen:Vector2=root.get_stretch_transform()*v.camera.unproject_position(m.to_global(q))
   if first:roi=Rect2(screen,Vector2.ZERO);first=false
   else:roi=roi.expand(screen)
 receipts.append({"label":label,"file":path,"sha256":FileAccess.get_sha256(path),"tick":tick,"seed":1,"session_sha":before,"camera":cam,"current_sight":current,"explored_sight":explored,"viewport":[dim.x,dim.y],"paid_projected_rect":[roi.position.x,roi.position.y,roi.end.x,roi.end.y]})
 return true

func finish():
 if is_instance_valid(h):h.queue_free();await frames()
 ck(files()==initial and not NewRoute.ordinary_active() and not OldRoute.ordinary_active(),"isolated no user save or altered prior title")
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:
  f.store_string(JSON.stringify({"scope":"actual paid garrison, private other-seat QA if seat nonzero","arm":arm,"n":n,"seat":qa_seat,"viewport":[dim.x,dim.y],"checks":checks,"failures":failures,"facts":facts,"raw":raws,"captures":receipts},"  "));f.close()
 else:failures.append("receipt missing")
 quit(0 if failures.is_empty() else 1)

func run():
 if arm not in ["old","new"] or n not in [2,4,6] or w not in [568,844] or qa_seat<0 or qa_seat>=n or outdir.is_empty() or DisplayServer.get_name()=="headless" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 dim=Vector2i(w,320 if w==568 else 390);root.size=dim
 await frames(3);initial=files()
 if not ck(initial.is_empty() and DirAccess.dir_exists_absolute(outdir),"isolated actual no-save profile"):await finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets"+str(n)) or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"real Timber picker ready"):await finish();return
 v.set_process(false);g=v.sim
 if not ck(g.ticks<=FIXED_TICK and Versions.controller(g,v.bots) and g.get_script()==Versions.TimberModel,"exact Timber match"):await finish();return
 while g.ticks<FIXED_TICK:v.advance_one()
 if not switch_viewpoint():await finish();return
 site_id=paid_site()
 if not ck(site_id>=0,"real paid site available"):await finish();return
 v.refresh(0.)
 # A steady ordinary scale with the paid settlement centred in the
 # battlefield, same camera both arms. For nonzero seats private QA only.
 v.camera.size=29.;v.pan(v.where(g.sites[site_id].pos)-v.focus);v.refresh(0.)
 if not art_receipt() or not await capture("normal"):await finish();return
 var script:Script=load(OS.get_environment("VC_SHARED_EXPORT_SCRIPT"))
 if not ck(script!=null,"actual renderer shared export source loaded"):await finish();return
 var exporter=script.new()
 var exported:bool=await exporter.run(self,v,g,site_id,outdir,dim)
 exporter.cleanup()
 await frames(4)
 if not ck(exported,"actual common GLB and normalized Godot home/stress renders"):await finish();return
 if not ck(g.ticks==receipts[0].tick and session_sha()==receipts[0].session_sha and sha(v.sight_now)==receipts[0].current_sight,"actual original model/fog untouched by common scene export"):await finish();return
 v.camera.size=12.;v.pan(Vector3.ZERO);v.refresh(0.)
 if not await capture("close"):await finish();return
 await finish()
