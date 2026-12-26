extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Controller=preload("res://frontier_paid_village_opening.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var paid_facts:Dictionary={}
var market_facts:Dictionary={}
var advanced_facts:Dictionary={}
var native_role_geometry:Array=[]
var actual_armour_stage:Dictionary={}
var opening_latch:Dictionary={}
var actual_close_stages:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String,settle:bool=true)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 if settle:await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a

var stage_rows:Array=[]
var captured:Dictionary={}
var seed_files:Dictionary={}
var scout_orders:Array=[]
var b
var ctl
const KINDS:=["storehouse"]
var warehouse_search:Array=[]
var storehouse_exports:Array=[]
class ObservingController:
 extends "res://frontier_paid_village_opening.gd"
 var observe:Callable
 func _init(model,cb:Callable):
  super(model)
  observe=cb
 func allowed(kind:String,seat:int,center:Vector2i,worker:int)->bool:
  if not super.allowed(kind,seat,center,worker):return false
  if kind=="storehouse" and not g._visible_source_near(seat,center):return false
  if seat==2 and not g.site_footprint(kind,center).all(func(q):return g._visible(0,q)):return false
  return true
 func adv_tick()->bool:
  if not bool(observe.call()):return false
  if not super.adv_tick():return false
  return bool(observe.call())
func state_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes([g.ticks,g.people,g.sites,g.stock,g.players,g.blockers,g._bfs_epoch,g._bfs_seen,g._bfs_target,g._bfs_parent,files()])).sha256_text()
func full_current(g,cells:Array)->bool:
 return not cells.is_empty() and cells.all(func(c):return g._visible(0,c) and v.visible_now(c))

func warehouse_sha(data:PackedByteArray)->String:
 var ctx:=HashingContext.new()
 if ctx.start(HashingContext.HASH_SHA256)!=OK or ctx.update(data)!=OK:return ""
 return ctx.finish().hex_encode()
func warehouse_export(g,packet:Dictionary,id:int,holder:Node3D,role:String)->bool:
 var rows:Array=packet.sites.filter(func(x):return x.id==id and x.kind=="storehouse" and x.done)
 if not ck(rows.size()==1 and id>=0 and id<g.sites.size() and g.sites[id].done and g.sites[id].hp>0. and is_instance_valid(holder) and holder.is_visible_in_tree(),"actual genuine complete current warehouse source identity "+role):return false
 var a:Dictionary=rows[0];var site:Dictionary=g.sites[id];var fp:Array=g.site_footprint(site.kind,site.pos,false)
 if not ck(fp.size()==25 and a.footprint==fp.map(func(c):return [c.x,c.y]) and fp.all(func(c):return g.blockers.has(c) and g._visible(0,c) and v.visible_now(c)) and not site.get("legacy_pad",false) and a.has("yaw") and a.team in [0,1],"actual full 25-cell current warehouse authority "+role):return false
 var origin:=Vector3(float(a.world[0]),float(a.world[1]),float(a.world[2]))
 var yaw:float=float(a.yaw)
 var pose:=Transform3D(Basis.from_euler(Vector3(0.,yaw,0.)),origin)
 var body:MeshInstance3D=holder.get_node_or_null("GranaryBody") as MeshInstance3D
 if not ck(holder.global_position.distance_to(origin)<0.0001 and is_equal_approx(holder.global_rotation.y,yaw) and is_instance_valid(body) and body.is_visible_in_tree() and body.mesh is ArrayMesh and holder.get_child_count()==1 and body.mesh.get_surface_count()==6 and body.scale.is_equal_approx(Vector3.ONE*.55) and (body.layers & v.camera.cull_mask)!=0,"actual native licensed GranaryBody exact six surfaces and source scale "+role):return false
 var mesh:ArrayMesh=body.mesh as ArrayMesh
 var mb:AABB=mesh.get_aabb()
 var expected_local:Vector3=Vector3(-mb.get_center().x,-mb.position.y,-mb.get_center().z)*.55
 if not ck(body.position.distance_to(expected_local)<.00002 and mb.size.x*.55<=2.90 and mb.size.z*.55<=2.90 and mb.size.y>0.,"actual licensed storehouse centered ground contact and bounds"):return false
 var out:String=OS.get_environment("VC_R198_OUT")
 var prefix:String="actual-complete-storehouse-"+role+"-site"+str(id)
 var detached:=Node3D.new();detached.name="ActualPaidStorehouseSource"
 var clone:=MeshInstance3D.new();clone.name="GranaryBody";clone.mesh=body.mesh;detached.add_child(clone);clone.transform=pose.affine_inverse()*body.global_transform
 var material_rows:Array=[];var names:Dictionary={};var total:=0
 var counts:Dictionary={"Stone_Trim":1296,"Timber":596,"Boards":358,"Door_Wood":28,"Tile_Red":62,"Iron":88}
 for k:int in mesh.get_surface_count():
  var arrays:Array=mesh.surface_get_arrays(k);var ix=arrays[Mesh.ARRAY_INDEX];var n:int=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(arrays[Mesh.ARRAY_VERTEX].size()/3)
  var m:StandardMaterial3D=body.get_active_material(k) as StandardMaterial3D
  if not ck(is_instance_valid(m) and counts.has(m.resource_name) and counts[m.resource_name]==n and not names.has(m.resource_name) and mesh.surface_get_primitive_type(k)==Mesh.PRIMITIVE_TRIANGLES and not m.uv1_triplanar and not m.uv2_triplanar and not m.uv1_world_triplanar and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and not m.vertex_color_use_as_albedo,"actual original six licensed material surface semantics "+str(k)):detached.free();return false
  names[m.resource_name]=true
  if m.resource_name=="Tile_Red":
   var tint:Color=Color(.82,.88,.96) if a.team==0 else Color(1.,.92,.83)
   if not ck(m.albedo_color.is_equal_approx(tint),"actual native source team-specific existing roof tint"):detached.free();return false
  var tex:Dictionary={}
  for prop:String in ["albedo_texture","normal_texture","roughness_texture","metallic_texture","ao_texture"]:
   var tx:Texture2D=m.get(prop) as Texture2D
   if tx==null:continue
   var image:Image=tx.get_image()
   if image==null:detached.free();return ck(false,"actual source image unavailable "+prop)
   if image.is_compressed() and image.decompress()!=OK:detached.free();return ck(false,"actual source image decode "+prop)
   var original_format:int=image.get_format();var raw_hash:String=warehouse_sha(image.get_data())
   var rgba:Image=image.duplicate()
   if rgba.has_mipmaps():rgba.clear_mipmaps()
   rgba.convert(Image.FORMAT_RGBA8)
   var tex_name:String=prefix+"-mat"+str(k)+"-"+prop+".png"
   if rgba.save_png(out.path_join(tex_name))!=OK:detached.free();return ck(false,"actual native texture PNG archive")
   tex[prop]={"resource_path":tx.resource_path,"width":rgba.get_width(),"height":rgba.get_height(),"actual_native_image_format":original_format,"actual_native_raw_sha256":raw_hash,"actual_rgba8_sha256":warehouse_sha(rgba.get_data()),"png":tex_name,"png_sha256":FileAccess.get_sha256(out.path_join(tex_name))}
  var geom:Array=[]
  for slot:int in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:
   var data=arrays[slot]
   if data==null:continue
   var raw:PackedByteArray=var_to_bytes(data)
   geom.append({"slot":slot,"bytes":raw.size(),"sha256":warehouse_sha(raw),"variant_b64":Marshalls.raw_to_base64(raw)})
  var c:Color=m.albedo_color;var linear:Color=c.srgb_to_linear()
  material_rows.append({"surface":k,"name":m.resource_name,"triangles":n,"native_color":[c.r,c.g,c.b,c.a],"native_color_linear":[linear.r,linear.g,linear.b,linear.a],"roughness":m.roughness,"metallic":m.metallic,"metallic_specular":m.metallic_specular,"normal_enabled":m.normal_enabled,"normal_scale":m.normal_scale,"ao_enabled":m.ao_enabled,"uv1_scale":stage_v3(m.uv1_scale),"uv1_offset":stage_v3(m.uv1_offset),"cull_mode":int(m.cull_mode),"texture_filter":int(m.texture_filter),"textures":tex,"native_arrays":geom})
  clone.set_surface_override_material(k,m);total+=n
 if not ck(total==2428 and names.size()==6,"actual original 2428-triangle Granary source inventory"):detached.free();return false
 var transform:Dictionary=stage_xf(clone.transform)
 var doc:=GLTFDocument.new();var state:=GLTFState.new();var err:int=doc.append_from_scene(detached,state)
 if not ck(err==OK,"actual current complete storehouse GLTF append"):detached.free();return false
 var glb_path:String=out.path_join(prefix+".glb")
 err=doc.write_to_filesystem(state,glb_path);detached.free()
 if not ck(err==OK and FileAccess.file_exists(glb_path),"actual current complete storehouse local GLTF write"):return false
 var raw_glb:PackedByteArray=FileAccess.get_file_as_bytes(glb_path)
 if not ck(raw_glb.size()>0 and raw_glb.size()<=20000000,"actual bounded genuine native local source bytes"):return false
 var packet_path:String=out.path_join(prefix+"-packet.json")
 var packet_file:=FileAccess.open(packet_path,FileAccess.WRITE)
 if packet_file==null:return ck(false,"actual full current warehouse packet archive")
 var packet_text:String=JSON.stringify(packet);packet_file.store_string(packet_text);packet_file.close()
 var result:Dictionary={"schema":"vc-actual-native-current-completed-storehouse-source/1","actual_site_row":a,"role":role,"actual_tick":packet.tick,"actual_native_packet_file":packet_path.get_file(),"actual_native_packet_sha256":FileAccess.get_sha256(packet_path),"actual_full_occupied_current_cells":25,"actual_native_root_pose":stage_xf(pose),"actual_source_local_transform":transform,"actual_mesh_resource_path":mesh.resource_path,"actual_original_mesh_aabb":stage_aabb(mb),"actual_source_geometry_triangles":total,"actual_source_materials":material_rows,"actual_glb_file":glb_path.get_file(),"actual_glb_bytes":raw_glb.size(),"actual_glb_sha256":warehouse_sha(raw_glb),"actual_original_source_git_blob":"9753559278aa71bc0098d213e830ec17e6633b5b","actual_original_source_sha256":"8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f","actual_native_factory_git_blob":"bccb24e83c8ac74b9c88d2b35b96c2aef9935d96","actual_native_model_geometry_mutated":false,"actual_texture_conversion_render_equivalence":false,"license":"Vinish.dev Granary CC BY 4.0; existing exact ASSET-CREDITS notice retained","public":false}
 var receipt_path:String=out.path_join(prefix+"-source.json")
 var receipt_file:=FileAccess.open(receipt_path,FileAccess.WRITE)
 if receipt_file==null:return ck(false,"actual source receipt")
 receipt_file.store_string(JSON.stringify(result));receipt_file.close()
 storehouse_exports.append({"role":role,"id":id,"team":a.team,"file":receipt_path.get_file(),"sha256":FileAccess.get_sha256(receipt_path),"glb_sha256":result.actual_glb_sha256,"packet_sha256":result.actual_native_packet_sha256})
 return true

func scan()->bool:
 var g=v.sim
 var targets:Array=[]
 for id:int in g.sites.size():
  var site:Dictionary=g.sites[id]
  if not site.kind in KINDS or site.hp<=0. or site.owner not in [0,1,2]:continue
  var fp:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
  var key:String=str(id)+":"+("complete" if site.done else "construction")
  if not captured.has(key) and fp.all(func(c):return g._visible(0,c)):targets.append(id)
 if targets.is_empty():return true
 var before:String=state_guard();v.refresh(0.)
 if not ck(state_guard()==before,"ordinary appearance refresh does not alter exact model/scratch/storage"):return false
 var packet:Dictionary=b.snapshot(true)
 if not ck(state_guard()==before,"actual bridge snapshot read-only at same tick"):return false
 for id:int in targets:
  var site:Dictionary=g.sites[id];var fp:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
  if not full_current(g,fp):continue
  var rows:Array=packet.sites.filter(func(q):return q.id==id)
  var key:String=str(id)+":"+("complete" if site.done else "construction")
  if not ck(rows.size()==1 and rows[0].kind==site.kind and rows[0].owner==site.owner and rows[0].team==g.players[site.owner].team and rows[0].done==site.done and rows[0].footprint==fp.map(func(c):return [c.x,c.y]) and fp.all(func(c):return g.blockers.has(c)) and not site.get("legacy_pad",false),"actual full current occupied site and bridge identity "+key):return false
  if not ck(v.facilities.has(id),"actual native facility view "+key):return false
  var f:Dictionary=v.facilities[id];var foundation:MeshInstance3D=f.foundation as MeshInstance3D
  var role:String="own" if site.owner==0 else "ally" if g.allied(0,site.owner) else "enemy"
  var rec:Dictionary={"id":id,"kind":site.kind,"owner":site.owner,"team":g.players[site.owner].team,"role":role,"tick":g.ticks,"done":site.done,"hp":site.hp,"legacy":false,"actual_full_current":true,"actual_occupied_cells":fp.map(func(c):return [c.x,c.y]),"site_wire":rows[0],"actual_model_profile":g.economy_profile,"actual_stage_enabled":v.enable_construction_stage_art,"actual_stronghold":v.stronghold_dev,"actual_native_factory_diagnostic":true}
  if not site.done:
   if not ck(is_instance_valid(foundation) and foundation.is_visible_in_tree(),"actual native active foundation "+key):return false
   var tree_rows:Array=[];actual_stage_nodes(foundation,foundation,tree_rows)
   var drawn:Array=tree_rows.filter(func(q):return q.get("render_visible_mesh",false))
   if not ck(not drawn.is_empty() and drawn.all(func(q):return q.get("actual_geometry_complete",false)),"actual bounded native visible stage geometry "+key):return false
   rec["actual_mesh_class"]=foundation.mesh.get_class() if foundation.mesh!=null else "null";rec["actual_native_construction_child"]=f.has("construction");rec["actual_visible_geometry_nodes"]=drawn;rec["actual_builder"]=site.builder
  else:
   var model:Node3D=f.get("model") as Node3D
   if not ck(is_instance_valid(model) and model.is_visible_in_tree(),"actual completed native model "+key):return false
   if not warehouse_export(g,packet,id,model,role):return false
   rec["actual_model_class"]=model.get_class();rec["actual_model_name"]=str(model.name);rec["actual_transform"]=stage_xf(model.global_transform);rec["actual_native_model_is_foundation"]=is_same(model,foundation)
  var path:String=OS.get_environment("VC_R198_OUT").path_join("actual-role-"+site.kind+"-"+role+"-"+key.replace(":","-")+".json")
  var file:=FileAccess.open(path,FileAccess.WRITE)
  if not ck(file!=null,"actual diagnostic source archive "+key):return false
  file.store_string(JSON.stringify(rec));file.close();stage_rows.append({"file":path.get_file(),"sha256":FileAccess.get_sha256(path),"kind":site.kind,"role":role,"id":id,"done":site.done,"tick":g.ticks});captured[key]=true
 return ck(state_guard()==before,"actual stage collection did not mutate model/saves")
func scout_enemy_view()->bool:
 var g=v.sim;var ids:Array=g.players[0].troop_ids.duplicate();ids.sort()
 if not ck(ids.size()==2,"ordinary two initial scout troops"):return false
 var goals:Array=[[Vector2i(-64,-9),Vector2i(-60,-7),Vector2i(-62,-10)],[Vector2i(-64,9),Vector2i(-60,7),Vector2i(-62,10)]]
 for i:int in ids.size():
  var id:int=ids[i];var ok:=false
  for goal:Vector2i in goals[i]:
   var bank:Array=g.bank(0).duplicate();var tick:int=g.ticks;var accepted:bool=g.order_move(0,id,goal)
   if not ck(g.bank(0)==bank and g.ticks==tick,"ordinary scout order no charge/tick change"):return false
   scout_orders.append({"id":id,"goal":[goal.x,goal.y],"accepted":accepted,"tick":tick})
   if accepted:ok=true;break
  if not ck(ok,"ordinary scout move toward fixed map sector accepted"):return false
 for i:int in 660:
  if ids.all(func(id):return g.people[id].hp>0. and g.people[id].mode!="move" and g.people[id].pos==g.people[id].goal):break
  if not ctl.adv_tick():return false
 return ck(ids.all(func(id):return g.people[id].hp>0. and g.people[id].mode!="move" and g.people[id].pos==g.people[id].goal),"both ordinary scout actors exact arrived, no visibility injection")
func age_two()->bool:
 var g=v.sim;var fee:Array=[80,60,30]
 if not ctl.wait_fee(fee):return false
 for p:Dictionary in g.players:
  var seat:int=p.seat;var before:Array=g.bank(seat).duplicate();var dep:Array=p.deposited.duplicate();var tick:int=g.ticks
  var ok:bool=g.begin_age2(seat)
  if not ck(ok and g.bank(seat)==[before[0]-80,before[1]-60,before[2]-30] and p.deposited==dep and p.age_ready==tick+180 and g.ticks==tick,"actual ordinary AgeII fee and timer"):return false
 while not g.players.all(func(p):return p.age==2 and p.age_ready==0):
  if not ctl.adv_tick():return false
 return true

# Warehouse-only diagnostic. Each seat uses its own ordinary visible legal
# positive stock route, not the previous common +/-18 mirrored search.
func place_warehouses()->bool:
 var g=v.sim;var fee:Array=[0,65,10]
 if not ctl.wait_fee(fee):return ck(false,"actual warehouse fee waiting failed")
 var paid:Array=[]
 for seat:int in 4:
  var p:Dictionary=g.players[seat];var worker:int=-1
  for id:int in p.worker_ids:
   var a:Dictionary=g.people[id]
   if a.hp>0. and a.cargo==0 and a.mode=="idle":worker=id;break
  if worker<0:
   for id:int in p.worker_ids:
    var a:Dictionary=g.people[id]
    if a.hp>0. and a.cargo==0 and a.mode=="gather" and a.job>=0 and not g.stock[a.job].has("farm_site"):worker=id;break
  if not ck(worker>=0 and p.age==2 and g.storehouse_count(seat)==0,"actual living own no-cargo warehouse builder "+str(seat)):return false
  var sources:Array=[]
  for pile:Dictionary in g.stock:
   if pile.owner==seat and pile.source<0 and pile.left>0 and g._visible(seat,pile.pos):sources.append(pile.pos)
  var source_near:int=0;var legal:Array=[]
  var domain:Array=g.home_survey[seat].keys()
  for c:Vector2i in domain:
   if not g._visible(seat,c) or not g._visible_source_near(seat,c):continue
   source_near+=1
   if ctl.allowed("storehouse",seat,c,worker):legal.append(c)
  legal.sort_custom(func(a,b):
   var da:int=2147483647;var db:int=2147483647
   for source:Vector2i in sources:da=mini(da,g.map.distance(a-source));db=mini(db,g.map.distance(b-source))
   return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
  # Report aggregate candidate counts only; no invisible source positions.
  var diag:Dictionary={"seat":seat,"tick":g.ticks,"actual_owner_visible_positive_sources":sources.size(),"actual_home_domain_cells":domain.size(),"actual_source_near_current_cells":source_near,"actual_full_visible_rule_candidates":legal.size(),"attempts":[]}
  warehouse_search.append(diag)
  var accepted_one:=false
  for i:int in mini(24,legal.size()):
   var c:Vector2i=legal[i];var before:Array=g.bank(seat).duplicate();var dep:Array=p.deposited.duplicate();var tick:int=g.ticks;var count:int=g.sites.size();var blocks:Dictionary=g.blockers.duplicate(true);var actor:Dictionary=g.people[worker].duplicate(true)
   var ok:bool=g.build_open(seat,worker,"storehouse",c)
   var after:Array=g.bank(seat).duplicate()
   diag.attempts.append({"attempt":i,"observer_visible":g._visible(0,c),"accepted":ok,"bank_before":before,"bank_after":after,"tick":tick})
   if not ok:
    if not ck(after==before and g.sites.size()==count and g.blockers==blocks and g.people[worker]==actor and p.deposited==dep and g.ticks==tick,"rejected ordinary warehouse leaves gameplay unchanged"):return false
    continue
   if not ck(after==[before[0],before[1]-65,before[2]-10] and p.deposited==dep and g.ticks==tick and g.sites.size()==count+1,"actual ordinary paid warehouse fee and site"):return false
   var site:Dictionary=g.sites[count]
   if not ck(site.owner==seat and site.kind=="storehouse" and site.pos==c and site.builder==worker and not site.done and g.site_footprint(site.kind,site.pos,false).all(func(q):return g.blockers.has(q)),"actual paid warehouse physical site"):return false
   paid.append(count);ctl.advanced_orders.append({"kind":"storehouse","seat":seat,"site":count,"worker":worker,"cell":[c.x,c.y],"pre_bank":before,"post_bank":after,"tick":tick,"accepted":true})
   accepted_one=true
   if not scan():return false
   break
  if not ck(accepted_one,"bounded real warehouse candidate accepted seat "+str(seat)):return false
 while not paid.all(func(id):return g.sites[id].done and g.sites[id].hp>0.):
  if not ctl.adv_tick():return false
 return scan()

func finish():
 var out:Dictionary={"schema":"vc-actual-native-current-completed-storehouse-source-acquisition/1","actual_completed_storehouse_exports":storehouse_exports,"checks":checks,"failures":failures,"native_only":true,"public":false,"actual_webgpu":false,"actual_original_model_unmodified":true,"stage_rows":stage_rows,"scout_orders":scout_orders,"actual_controlled_orders":ctl.advanced_orders if ctl!=null else [],"actual_controller_failures":ctl.failures if ctl!=null else [],"actual_warehouse_search":warehouse_search,"actual_storage_unchanged":files()==seed_files,"tick":v.sim.ticks if is_instance_valid(v) and v.sim!=null else -1,"actual_native_opening":opening_latch}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:dest.store_string(JSON.stringify(out));dest.close()
 else:failures.append("actual receipt missing")
 if b!=null:b.dispose()
 print("VC_MULTI_NATIVE_STAGE ",JSON.stringify(out));quit(0 if failures.is_empty() else 1)

func run():
 lineage=int(OS.get_environment("VC_R185_LINEAGE"))
 if lineage!=3 or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh readable isolated saves under dedicated XDG"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets4"):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 # Raw final variant tap, no extra four settling frames. The actual
 # product explicitly owns an opening-frame latch with processing off.
 if not await raw(mode,false):finish();return
 var caught:=false
 for i:int in 1200:
  if v.opening_frame_pending:
   caught=true;break
  if ready():break
  await process_frame
 opening_latch={"caught_actual_opening_pending":caught,"tick_at_latch":int(v.sim.ticks) if not v.title_active else -1,"view_processing_at_latch":v.is_processing(),"scene_paused_before":paused}
 if not ck(caught and not v.title_active and v.sim.ticks==0 and not v.is_processing() and not paused,"actual opening-frame latch before first model tick"):finish();return
 # Pause scene processing, not simulation state; the product's two-frame
 # projection coroutine still finishes on process_frame signals. Never
 # change tick/clock/model or call private start/advance to manufacture.
 paused=true
 var settled:bool=await wait_for(ready)
 opening_latch["settled_while_paused"]=settled;opening_latch["tick_after_settle"]=v.sim.ticks;opening_latch["view_processing_after_settle"]=v.is_processing()
 v.set_process(false);paused=false
 if not ck(settled and v.sim.ticks==0 and not v.is_processing(),"genuine ordinary opening settled, no model tick started"):finish();return
 v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 if not ck(g.ticks==0 and g.sites.is_empty(),"pristine same exact ordinary actual Timber product opening"):finish();return

 seed_files=initial
 b=Bridge.new(v,true);b.set("qa_r190_count_art",true);b.set("qa_r198_grand_slots",true);b.set("qa_r229_barracks_preview",true)
 ctl=ObservingController.new(g,scan)
 if not scout_enemy_view():finish();return
 if not ck(g._building_spec("barracks").get("cost",[])==[0,70,0],"actual barracks fee") or not ctl.adv_place("barracks",[0,70,0],Vector2i(-10,8)):ck(false,"bounded real barracks prerequisite failed");finish();return
 if not age_two():finish();return
 if not ck(g._building_spec("storehouse").get("cost",[])==[0,65,10],"actual warehouse fee") or not place_warehouses():ck(false,"bounded actual warehouse-only diagnostic failed");finish();return
 for kind:String in KINDS:
  for role:String in ["own","ally","enemy"]:
   for done:bool in [false,true]:ck(stage_rows.any(func(q):return q.kind==kind and q.role==role and q.done==done),"genuine full current role-phase "+kind+":"+role+":"+str(done))
 ck(storehouse_exports.size()==3 and storehouse_exports.any(func(x):return x.team==1 and x.role=="enemy"),"actual three current completed storehouse source exports both teams")
 ck(files()==seed_files and v._web_render_bridge==null and v.camera.cull_mask==1048575,"default native presentation and isolated storage intact")
 finish()

func stage_v3(vv:Vector3)->Array:return [vv.x,vv.y,vv.z]
func stage_xf(t:Transform3D)->Dictionary:return {'basis':[stage_v3(t.basis.x),stage_v3(t.basis.y),stage_v3(t.basis.z)],'origin':stage_v3(t.origin)}
func stage_aabb(a:AABB)->Dictionary:return {'position':stage_v3(a.position),'size':stage_v3(a.size)}
func stage_value(x:Variant)->Variant:
 if x==null or typeof(x) in [TYPE_BOOL,TYPE_INT,TYPE_FLOAT,TYPE_STRING,TYPE_STRING_NAME]:return x
 if x is Vector2:return [x.x,x.y]
 if x is Vector3:return stage_v3(x)
 if x is Vector4:return [x.x,x.y,x.z,x.w]
 if x is Color:return [x.r,x.g,x.b,x.a]
 if x is Resource:return {'class':x.get_class(),'path':x.resource_path}
 return {'variant':type_string(typeof(x)),'value':str(x)}
func stage_material(m:Material)->Dictionary:
 if m==null:return {'class':'null'}
 var out:Dictionary={'class':m.get_class(),'path':m.resource_path}
 if m is StandardMaterial3D:
  var sm:StandardMaterial3D=m as StandardMaterial3D
  for k:String in ['albedo_color','albedo_texture','roughness','roughness_texture','metallic','metallic_specular','metallic_texture','normal_enabled','normal_texture','normal_scale','ao_enabled','ao_texture','uv1_scale','uv1_offset','uv1_triplanar','uv1_world_triplanar','transparency','shading_mode','cull_mode','vertex_color_use_as_albedo','texture_filter']:
   out[k]=stage_value(sm.get(k))
 elif m is ShaderMaterial:
  var sh:ShaderMaterial=m as ShaderMaterial
  out['shader_path']=sh.shader.resource_path if sh.shader!=null else ''
  if sh.shader!=null:
   out['shader_code_sha256']=sh.shader.code.sha256_text()
   var params:Dictionary={}
   for uniform:Dictionary in sh.shader.get_shader_uniform_list():
    var k:String=str(uniform.name)
    params[k]=stage_value(sh.get_shader_parameter(k))
   out['shader_parameters']=params
 return out
func actual_stage_nodes(anchor:Node,node:Node,rows:Array)->void:
 var row:Dictionary={'path':str(anchor.get_path_to(node)),'name':str(node.name),'class':node.get_class(),'child_count':node.get_child_count(),'render_visible_mesh':false}
 if node is Node3D:
  var n:Node3D=node as Node3D
  row.merge({'local_transform':stage_xf(n.transform),'global_transform':stage_xf(n.global_transform),'visible':n.visible,'visible_in_tree':n.is_visible_in_tree()})
 if node is MeshInstance3D:
  var mi:MeshInstance3D=node as MeshInstance3D
  var m:Mesh=mi.mesh
  row['mesh_class']=m.get_class() if m!=null else 'null'
  row['shadow_casting_setting']=mi.cast_shadow
  row['material_override']=stage_material(mi.material_override)
  if m!=null:
   row['mesh_resource_path']=m.resource_path
   row['local_aabb']=stage_aabb(m.get_aabb())
   row['global_aabb']=stage_aabb(mi.global_transform*m.get_aabb())
   row['surface_count']=m.get_surface_count()
   row['render_visible_mesh']=mi.is_visible_in_tree()
   if mi.is_visible_in_tree():
    var faces:PackedVector3Array=m.get_faces()
    var complete:bool=faces.size()>0 and faces.size()%3==0 and faces.size()<=120000 and m.get_surface_count()>0 and m.get_surface_count()<=64
    row['face_vertex_count']=faces.size()
    row['triangles']=faces.size()/3
    if complete:row['local_face_vertices_variant_base64']=Marshalls.raw_to_base64(var_to_bytes(faces))
    var surfaces:Array=[]
    for i:int in m.get_surface_count():
     var ar:Array=m.surface_get_arrays(i)
     var surface:Dictionary={'surface':i,'material':stage_material(mi.get_active_material(i)),'array_slots':[]}
     if m is ArrayMesh:surface['primitive']=int((m as ArrayMesh).surface_get_primitive_type(i))
     if ar.size()!=Mesh.ARRAY_MAX:complete=false
     else:
      for k:int in ar.size():
       var x:Variant=ar[k]
       if x==null:continue
       var raw:PackedByteArray=var_to_bytes(x)
       if raw.size()>8000000:complete=false;continue
       surface.array_slots.append({'slot':k,'variant':type_string(typeof(x)),'variant_bytes':raw.size(),'variant_base64':Marshalls.raw_to_base64(raw)})
     surfaces.append(surface)
    row['surfaces']=surfaces
    row['actual_geometry_complete']=complete
 rows.append(row)
 for ch:Node in node.get_children():actual_stage_nodes(anchor,ch,rows)
