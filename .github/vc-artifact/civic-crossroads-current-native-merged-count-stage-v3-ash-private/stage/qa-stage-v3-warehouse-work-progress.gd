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
const KINDS:=["barracks","storehouse"]
var v2_samples:Array=[]
var merged_simultaneous:Dictionary={}
var full_packets:Array=[]
var work_history:Dictionary={}
var v1_barracks_count:=0
var v2_rows_count:=0
var warehouse_search:Array=[]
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

# Only sequence and the known local visual animation phase may advance during
# repeated synchronous read-only samples. All native authority fields stay exact.
func comparable(packet:Dictionary,strip_art:bool)->Dictionary:
 var p:Dictionary=packet.duplicate(true)
 p.erase("sequence")
 for a:Dictionary in p.actors:
  if a.has("visual"):a.visual.erase("phase")
 if strip_art:
  for site:Dictionary in p.sites:
   site.erase("construction_stage");site.erase("construction_art_pose")
 return p
func current_pose_row(q:Dictionary,site:Dictionary,role:String,id:int,fp:Array,foundation:MeshInstance3D,drawn:Array)->bool:
 var own:bool=role=="own"
 var expected:Array=[4*fp.size(),288,72] if own else [12]
 var identity:Dictionary=stage_xf(foundation.global_transform)
 var row_triangles:Array=drawn.map(func(n):return int(n.triangles))
 if not ck(q.get("schema","")=="vc-current-native-site-construction-presentation/2" and q.actual_kind==site.kind and q.actual_owner==site.owner and q.actual_team==v.sim.players[site.owner].team and q.site_id==id and q.legacy_pad==false and q.source_factory_git_blob=="e33037c8eeeb2a118b55edbd38b82c8418884d0d" and q.origin==identity.origin and q.basis==identity.basis and q.native_footprint_cells==fp.size() and q.native_layer_triangles==expected and row_triangles==expected and not q.has("layers") and not q.has("status") and JSON.stringify(q).to_utf8_buffer().size()<=1024,"actual compact current role identity, transform and geometry counts "+str(id)):return false
 if own:
  return ck(q.form=="own_native_stage" and q.native_mesh_class=="null" and q.native_halted==false and foundation.mesh==null and drawn[0].surfaces[0].material.shader_parameters.halted==false,"actual native owned three-layer active recipe "+str(id))
 var m:Dictionary=drawn[0].surfaces[0].material
 return ck(q.form=="visible_native_box" and q.native_mesh_class=="BoxMesh" and q.native_halted==null and foundation.mesh is BoxMesh and Vector3(q.native_box_size[0],q.native_box_size[1],q.native_box_size[2]).is_equal_approx((foundation.mesh as BoxMesh).size) and q.native_box_shadow==true and drawn[0].shadow_casting_setting==GeometryInstance3D.SHADOW_CASTING_SETTING_ON and q.native_box_texture==false and (m.albedo_texture==null or str(m.albedo_texture)=="<Object#null>") and m.albedo_color==q.native_box_srgb and is_equal_approx(m.roughness,q.native_box_roughness) and is_equal_approx(m.metallic,q.native_box_metallic) and is_equal_approx(m.metallic_specular,q.native_box_metallic_specular),"actual visible non-own native form and exact material context "+str(id))

# Independent model-work witness. Paid HP is already full; not a work proxy.
func measured_work(g,s:Dictionary)->Dictionary:
 var total:float=float(g._building_spec(s.kind).get("seconds",0.0))
 var left:float=float(s.get("remaining",-1.0))
 var required:int=roundi(total*10.0)
 var remaining:int=roundi(left*10.0)
 var done:int=required-remaining
 var phase:int=4 if s.done else (0 if done*100<18*required else (1 if done*100<42*required else (2 if done*100<72*required else 3)))
 return {"total":required,"remaining":remaining,"worked":done,"phase":phase,"raw_remaining":left,"hp":float(s.hp)}
func observe_work(g)->bool:
 for id:int in g.sites.size():
  var s:Dictionary=g.sites[id]
  if not s.kind in KINDS:continue
  var w:Dictionary=measured_work(g,s)
  if not ck(w.total>0 and w.remaining>=0 and w.remaining<=w.total and absf(w.raw_remaining-float(w.remaining)/10.0)<0.00001 and s.done==(w.remaining==0),"actual model finite quantized build work "+str(id)):return false
  var previous:Dictionary=work_history.get(id,{})
  if previous.is_empty():
   if not ck(w.remaining==w.total and not s.done and is_equal_approx(float(s.hp),float(g._building_spec(s.kind).hp)),"actual paid starts full HP and zero earned work "+str(id)):return false
   previous={"id":id,"kind":s.kind,"owner":s.owner,"paid_tick":g.ticks,"last_tick":g.ticks,"last_remaining":w.remaining,"total":w.total,"work_ticks":0,"wait_ticks":0,"complete_tick":-1,"phase_ticks":{0:g.ticks}}
   work_history[id]=previous
  else:
   var dt:int=g.ticks-int(previous.last_tick)
   var earned:int=int(previous.last_remaining)-int(w.remaining)
   if not ck(dt in [0,1] and earned>=0 and earned<=dt,"actual work advances only one genuine model tick/nonregression "+str(id)):return false
   if earned==1:
    var builder:Dictionary=g.people.get(s.builder,{})
    if not ck(not builder.is_empty() and builder.hp>0. and builder.cargo==0 and builder.pos==s.exit and (s.done or (builder.mode=="build" and builder.job==id)),"actual earned work only by real arrived unloaded builder "+str(id)):return false
    previous.work_ticks+=1
   elif dt==1 and not s.done:previous.wait_ticks+=1
   if not previous.phase_ticks.has(w.phase):previous.phase_ticks[w.phase]=g.ticks
   if s.done and previous.complete_tick<0:previous.complete_tick=g.ticks
   previous.last_tick=g.ticks;previous.last_remaining=w.remaining
 return true
func without_progress(p:Dictionary)->Dictionary:
 var q:Dictionary=comparable(p,false)
 for site:Dictionary in q.sites:
  if site.has("construction_art_pose"):site.construction_art_pose.erase("construction_progress")
 return q
func archive_work_packet(packet:Dictionary,site:Dictionary,id:int,phase:int,anchor:Node3D)->bool:
 if full_packets.any(func(mark):return mark.kind==site.kind and mark.phase==phase):return true
 var packet_name:String="actual-full-current-"+site.kind+"-phase"+str(phase)+".json"
 var packet_path:String=OS.get_environment("VC_R198_OUT").path_join(packet_name)
 var packet_file:=FileAccess.open(packet_path,FileAccess.WRITE)
 if not ck(packet_file!=null,"actual complete current native progress packet archive"):return false
 var packet_text:String=JSON.stringify(packet)
 var packet_bytes:PackedByteArray=packet_text.to_utf8_buffer()
 packet_file.store_buffer(packet_bytes);packet_file.close()
 var point:Vector2=v.camera.unproject_position(anchor.global_position)
 var vp:Rect2=v.camera.get_viewport().get_visible_rect()
 var center_visible:bool=v.camera.is_position_in_frustum(anchor.global_position) and vp.has_point(point)
 if not ck(packet.tick==v.sim.ticks and packet_bytes.size()==FileAccess.get_file_as_bytes(packet_path).size() and packet_bytes.size()<=2097152 and FileAccess.get_sha256(packet_path)==packet_text.sha256_text(),"exact full native current progress packet bytes"):return false
 full_packets.append({"file":packet_name,"sha256":FileAccess.get_sha256(packet_path),"bytes":packet_bytes.size(),"kind":site.kind,"id":id,"phase":phase,"tick":packet.tick,"sequence":packet.sequence,"session":packet.session,"actual_native_camera_center_in_view":center_visible,"actual_native_camera_projected_center":[point.x,point.y],"actual_native_camera_viewport":[vp.position.x,vp.position.y,vp.size.x,vp.size.y],"actual_native_camera_unchanged":true})
 return true

func scan()->bool:
 var g=v.sim
 if not observe_work(g):return false
 var targets:Array=[]
 for id:int in g.sites.size():
  var site:Dictionary=g.sites[id]
  if not site.kind in KINDS or site.hp<=0. or site.owner not in [0,1,2]:continue
  var fp:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
  var phase:int=int(measured_work(g,site).phase)
  var key:String=str(id)+":phase"+str(phase)
  if not captured.has(key) and fp.all(func(c):return g._visible(0,c)):targets.append(id)
 if targets.is_empty():return true
 var before:String=state_guard();v.refresh(0.)
 if not ck(state_guard()==before,"ordinary appearance refresh does not alter exact model/scratch/storage"):return false
 if not ck(not b.get("qa_construction_source_art_v2") and not b._construction_source_art_v2_enabled(),"v1 default-off at actual sample"):return false
 var old:Dictionary=b.snapshot(true)
 b.set("qa_construction_source_art_v2",true)
 if not ck(b._construction_source_art_v2_enabled(),"actual explicit v2 native opt-in"):return false
 if not ck(not b._construction_progress_art_v3_enabled(),"V2 default progress opt-out"):return false
 var original_v2:Dictionary=b.snapshot(true)
 b.set("qa_construction_progress_art_v3",true)
 if not ck(b._construction_progress_art_v3_enabled(),"explicit native V3 progress opt-in"):return false
 var packet:Dictionary=b.snapshot(true)
 if not ck(not old.has("ash_settlement_authority") and not original_v2.has("ash_settlement_authority") and not packet.has("ash_settlement_authority"),"actual merged Ash default absent across V1/V2/V3"):return false
 b.set("qa_r280_ash_settlement_art",true)
 var ash_on:Dictionary=b.snapshot(true)
 b.set("qa_r280_ash_settlement_art",false)
 var ash_restored:Dictionary=b.snapshot(true)
 var ash_field:Dictionary=ash_on.get("ash_settlement_authority",{})
 var ash_stripped:Dictionary=ash_on.duplicate(true);ash_stripped.erase("ash_settlement_authority")
 if not ck(ash_field.get("eligible",false) and ash_field.get("actual_full_current_only",false) and not ash_restored.has("ash_settlement_authority") and comparable(packet,false)==comparable(ash_stripped,false) and comparable(packet,false)==comparable(ash_restored,false),"actual simultaneous Ash opt-in changes only independent current source field, V3 progress and all other authority exact"):return false
 var ash_rows:Array=ash_field.rows
 for ash_row:Dictionary in ash_rows:
  if not ck(ash_row.team==1 and ash_row.complete and ash_row.cells.all(func(c):return g._visible(0,Vector2i(c[0],c[1])) and v.visible_now(Vector2i(c[0],c[1]))),"actual simultaneous source current complete only"):return false
 if merged_simultaneous.is_empty() and not ash_rows.is_empty() and packet.sites.any(func(row):return not row.done and row.has("construction_art_pose") and row.construction_art_pose.has("construction_progress")):
  var root_:String=OS.get_environment("VC_R198_OUT")
  for item:Array in [["off",packet],["on",ash_on],["restored",ash_restored]]:
   var orth_path:String=root_.path_join("actual-orthogonal-v3-ash-"+item[0]+".json")
   var orth_file:=FileAccess.open(orth_path,FileAccess.WRITE)
   if not ck(orth_file!=null,"actual simultaneous V3 and current Ash raw packet archive"):return false
   orth_file.store_string(JSON.stringify(item[1]));orth_file.close();merged_simultaneous[item[0]]=FileAccess.get_sha256(orth_path)
  merged_simultaneous["tick"]=g.ticks;merged_simultaneous["ash_rows"]=ash_rows.size()
 b.set("qa_construction_progress_art_v3",false)
 var restored_v2:Dictionary=b.snapshot(true)
 if not ck(not b._construction_progress_art_v3_enabled() and comparable(original_v2,false)==comparable(restored_v2,false) and comparable(original_v2,false)==without_progress(packet),"exact V2 restored and unchanged V3 source fields except new graphical milestone"):return false
 for prior:Dictionary in original_v2.sites:
  if prior.has("construction_art_pose") and not ck(not prior.construction_art_pose.has("construction_progress"),"V2 has no V3 progress field"):return false
 b.set("qa_construction_source_art_v2",false)
 var restored:Dictionary=b.snapshot(true)
 if not ck(state_guard()==before,"actual bridge v1/v2/v1 snapshots read-only at same tick"):return false
 var base:Dictionary=comparable(old,false)
 var back:Dictionary=comparable(restored,false)
 var old_authority:Dictionary=comparable(old,true)
 var new_authority:Dictionary=comparable(packet,true)
 if not ck(base==back and old_authority==new_authority and not b._construction_source_art_v2_enabled(),"exact same-state v1 restore and v2 remaining authority identical"):return false
 var old_bytes:int=JSON.stringify(old).to_utf8_buffer().size()
 var new_bytes:int=JSON.stringify(packet).to_utf8_buffer().size()
 if not ck(old_bytes<=2097152 and new_bytes<=2097152 and old_bytes>0 and new_bytes>0,"actual serialized bridge packet within unchanged 2MiB transport cap"):return false
 for prior:Dictionary in old.sites:
  if not ck(not prior.has("construction_art_pose"),"default V1 no v2 compact row"):return false
 for current:Dictionary in packet.sites:
  if not ck(not current.has("construction_stage"),"explicit V2 suppresses only legacy stage geometry"):return false
  if not current.has("construction_art_pose"):continue
  var current_id:int=current.id
  var real:Dictionary=g.sites[current_id]
  var real_fp:Array=g.site_footprint(real.kind,real.pos,false)
  if not ck(not real.done and real.hp>0. and real.kind in KINDS and not real.get("legacy_pad",false) and full_current(g,real_fp) and real_fp.all(func(c):return g.blockers.has(c)),"no hidden/completed/noneligible compact art row"):return false
 v2_samples.append({"native_v2_before_sha256":JSON.stringify(comparable(original_v2,false)).sha256_text(),"native_v2_after_sha256":JSON.stringify(comparable(restored_v2,false)).sha256_text(),"native_v3_without_progress_sha256":JSON.stringify(without_progress(packet)).sha256_text(),"actual_v3_bytes":new_bytes,"tick":g.ticks,"old_bytes":old_bytes,"v2_bytes":new_bytes,"native_v1_before_sha256":JSON.stringify(base).sha256_text(),"native_v1_after_sha256":JSON.stringify(back).sha256_text(),"native_v1_authority_sha256":JSON.stringify(old_authority).sha256_text(),"native_v2_authority_sha256":JSON.stringify(new_authority).sha256_text(),"native_v1_v2_v1_read_only":true,"actual_merged_ash_v3_orthogonal":true,"ash_rows":ash_rows.size(),"actual_v3_ash_off_sha256":JSON.stringify(comparable(packet,false)).sha256_text(),"actual_v3_ash_on_stripped_sha256":JSON.stringify(comparable(ash_stripped,false)).sha256_text(),"actual_v3_ash_restored_sha256":JSON.stringify(comparable(ash_restored,false)).sha256_text()})
 for id:int in targets:
  var site:Dictionary=g.sites[id];var fp:Array=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
  if not full_current(g,fp):continue
  var rows:Array=packet.sites.filter(func(q):return q.id==id)
  var phase:int=int(measured_work(g,site).phase)
  var key:String=str(id)+":phase"+str(phase)
  if not ck(rows.size()==1 and rows[0].kind==site.kind and rows[0].owner==site.owner and rows[0].team==g.players[site.owner].team and rows[0].done==site.done and rows[0].footprint==fp.map(func(c):return [c.x,c.y]) and fp.all(func(c):return g.blockers.has(c)) and not site.get("legacy_pad",false),"actual full current occupied site and bridge identity "+key):return false
  if not ck(v.facilities.has(id),"actual native facility view "+key):return false
  var f:Dictionary=v.facilities[id];var foundation:MeshInstance3D=f.foundation as MeshInstance3D
  var role:String="own" if site.owner==0 else "ally" if g.allied(0,site.owner) else "enemy"
  var rec:Dictionary={"phase":phase,"actual_native_model_work":measured_work(g,site),"id":id,"kind":site.kind,"owner":site.owner,"team":g.players[site.owner].team,"role":role,"tick":g.ticks,"done":site.done,"hp":site.hp,"legacy":false,"actual_full_current":true,"actual_occupied_cells":fp.map(func(c):return [c.x,c.y]),"site_wire":rows[0],"actual_model_profile":g.economy_profile,"actual_stage_enabled":v.enable_construction_stage_art,"actual_stronghold":v.stronghold_dev,"actual_native_factory_diagnostic":true}
  if not site.done:
   if not ck(is_instance_valid(foundation) and foundation.is_visible_in_tree(),"actual native active foundation "+key):return false
   var tree_rows:Array=[];actual_stage_nodes(foundation,foundation,tree_rows)
   var drawn:Array=tree_rows.filter(func(q):return q.get("render_visible_mesh",false))
   if not ck(not drawn.is_empty() and drawn.all(func(q):return q.get("actual_geometry_complete",false)),"actual bounded native visible stage geometry "+key):return false
   var q:Dictionary=rows[0].get("construction_art_pose",{})
   if not ck(not q.is_empty(),"actual v2 compact pose present for visible unfinished "+key):return false
   if not current_pose_row(q,site,role,id,fp,foundation,drawn):return false
   var progress:Dictionary=q.get("construction_progress",{})
   if not ck(progress=={"schema":"vc-current-native-construction-progress/1","basis":"actual_paid_work_milestone","phase":phase,"phase_count":4},"actual V3 graphic milestone exact, no hidden raw progress/HP/builder fields"):return false
   v2_rows_count+=1
   if role=="own" and not archive_work_packet(packet,site,id,phase,foundation):return false
   var v1rows:Array=old.sites.filter(func(row):return row.id==id)
   if not ck(v1rows.size()==1,"actual original v1 site row present"):return false
   if role=="own" and site.kind=="barracks":
    if not ck(v1rows[0].get("construction_stage",{}).get("layers",[]).size()==3,"default v1 actual own barracks three raw layers preserved"):return false
    v1_barracks_count+=1
   rec["actual_mesh_class"]=foundation.mesh.get_class() if foundation.mesh!=null else "null";rec["actual_native_construction_child"]=f.has("construction");rec["actual_visible_geometry_nodes"]=drawn;rec["actual_builder"]=site.builder
  else:
   if not ck(not rows[0].has("construction_art_pose"),"actual completed site emits no v2 construction row"):return false
   var model:Node3D=f.get("model") as Node3D
   if not ck(is_instance_valid(model) and model.is_visible_in_tree(),"actual completed native model "+key):return false
   if role=="own" and not archive_work_packet(packet,site,id,phase,model):return false
   rec["actual_model_class"]=model.get_class();rec["actual_model_name"]=str(model.name);rec["actual_transform"]=stage_xf(model.global_transform);rec["actual_native_model_is_foundation"]=is_same(model,foundation)
  var path:String=OS.get_environment("VC_R198_OUT").path_join("actual-role-"+site.kind+"-"+role+"-"+key.replace(":","-")+".json")
  var file:=FileAccess.open(path,FileAccess.WRITE)
  if not ck(file!=null,"actual diagnostic source archive "+key):return false
  file.store_string(JSON.stringify(rec));file.close();stage_rows.append({"file":path.get_file(),"sha256":FileAccess.get_sha256(path),"kind":site.kind,"role":role,"id":id,"done":site.done,"phase":phase,"tick":g.ticks});captured[key]=true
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
 var out:Dictionary={"schema":"vc-actual-native-v3-current-work-milestones-warehouse/1","actual_native_work_histories":work_history.values(),"actual_full_current_packets":full_packets,"actual_v2_wire_samples":v2_samples,"actual_positive_v2_rows":v2_rows_count,"actual_default_v1_barracks_rows":v1_barracks_count,"actual_bridge_source_sha256":FileAccess.get_sha256("res://frontier_v21_crossroads_webgpu_bridge.gd"),"actual_merged_simultaneous":merged_simultaneous,"checks":checks,"failures":failures,"native_only":true,"public":false,"actual_webgpu":false,"actual_original_model_unmodified":true,"stage_rows":stage_rows,"scout_orders":scout_orders,"actual_controlled_orders":ctl.advanced_orders if ctl!=null else [],"actual_controller_failures":ctl.failures if ctl!=null else [],"actual_warehouse_search":warehouse_search,"actual_storage_unchanged":files()==seed_files,"tick":v.sim.ticks if is_instance_valid(v) and v.sim!=null else -1,"actual_native_opening":opening_latch}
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
 if not ck(b.get_script().source_code.sha256_text()=="84d58081b9a1119ec6098853e47e4710d9b919dbeb3abf1dfecd8a83ca597394" and not b._construction_source_art_v2_enabled(),"exact mounted candidate bridge source and default false"):finish();return
 ctl=ObservingController.new(g,scan)
 if not scout_enemy_view():finish();return
 if not ck(g._building_spec("barracks").get("cost",[])==[0,70,0],"actual barracks fee") or not ctl.adv_place("barracks",[0,70,0],Vector2i(-10,8)):ck(false,"bounded real barracks prerequisite failed");finish();return
 if not age_two():finish();return
 if not ck(g._building_spec("storehouse").get("cost",[])==[0,65,10],"actual warehouse fee") or not place_warehouses():ck(false,"bounded actual warehouse-only diagnostic failed");finish();return
 for kind:String in KINDS:
  for role:String in ["own","ally","enemy"]:
   for phase:int in range(5):ck(stage_rows.any(func(q):return q.kind==kind and q.role==role and q.phase==phase),"genuine full current role-progress phase "+kind+":"+role+":"+str(phase))
 ck(v2_rows_count==4*3*KINDS.size() and v1_barracks_count==4 and not v2_samples.is_empty(),"all six actual unfinished compact barracks and warehouse role rows and V1 barracks captured")
 ck(full_packets.size()==5*KINDS.size() and full_packets.all(func(r):return r.bytes>0 and r.bytes<=2097152),"actual full current packet per genuine own paid kind")
 for w:Dictionary in work_history.values():ck(w.work_ticks==w.total and w.wait_ticks>=0 and w.complete_tick==w.paid_tick+w.total+w.wait_ticks and w.phase_ticks.size()==5,"actual worker travel/earned ticks and completion accounting each paid site")
 ck(work_history.size()==4*KINDS.size() and work_history.values().any(func(w):return w.wait_ticks>0),"actual four genuine paid sites each kind and genuine travel wait observed")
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
