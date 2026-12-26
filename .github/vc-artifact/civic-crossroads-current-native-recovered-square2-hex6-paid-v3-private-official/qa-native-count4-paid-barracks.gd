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
var opening_latch:Dictionary={}
var phases:Array=[]
var paid:Dictionary={}
var train_proof:Dictionary={}
var seed_files:Dictionary={}
var bridge
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("COUNT2_PAID_NATIVE ", "PASS " if ok else "HOLD ",msg)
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

func run():
 lineage=3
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
 if not ck(g.players.size()==4 and g.map.radius==128 and g.map.width==257 and not g.map.hex and g.players[0].team==0 and g.players[1].team==0 and g.economy_profile=="grand_estates_realm","actual exact ordinary square four-player authority"):finish();return
 var ctl=Controller.new(g)
 var worker:int=-1
 for id:int in g.players[0].worker_ids:
  var actor:Dictionary=g.people[id]
  if actor.hp>0.0 and actor.cargo==0 and actor.mode!="build":worker=id;break
 if not ck(worker>=0,"actual own available worker"):finish();return
 var choices:Array[Vector2i]=[]
 for dy:int in range(-18,19):
  for dx:int in range(-18,19):choices.append(Vector2i(dx,dy))
 choices.sort_custom(func(a,b):
  var da:int=g.map.distance(a-Vector2i(-10,8));var db:int=g.map.distance(b-Vector2i(-10,8))
  return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 var center:=Vector2i.ZERO;var found:=false
 for q:Vector2i in choices:
  var c:Vector2i=g.players[0].keep+g.map.seat_local(q,0)
  if ctl.allowed("barracks",0,c,worker):
   center=c;found=true;break
 if not ck(found,"actual legal current footprint candidates; no invented placement"):finish();return
 var fee:Array=g._building_spec("barracks").cost
 var bank:Array=g.bank(0).duplicate();var dep:Array=g.players[0].deposited.duplicate();var id:int=g.sites.size();var tick:int=g.ticks
 if not ck(fee==[0,70,0] and g.build_open(0,worker,"barracks",center),"genuine actual normal model paid barracks build"):finish();return
 if not ck(g.bank(0)==[bank[0],bank[1]-70,bank[2]] and g.players[0].deposited==dep and g.ticks==tick and g.sites.size()==id+1,"exact 70W one payment/no simulated time"):finish();return
 paid={"owner":0,"worker":worker,"site":id,"cell":[center.x,center.y],"tick":tick,"before":bank,"after":g.bank(0).duplicate(),"actual_model_API_not_physical_browser":true}
 var fp:Array=g.site_footprint("barracks",center,false)
 if not ck(fp.size()==21 and fp.all(func(c):return g._visible(0,c) and g.blockers.has(c)),"actual square2 21 blocked current occupied cells"):finish();return
 bridge=Bridge.new(v,true);bridge.set("qa_r190_count_art",true);bridge.set("qa_r198_grand_slots",true)
 bridge.set("qa_construction_source_art_v2",true);bridge.set("qa_construction_progress_art_v3",true)
 var candidate_count_flag:bool=bridge.has_method("_construction_count_two_paid_v3_enabled")
 if not ck(not candidate_count_flag or not bridge.call("_construction_count_two_paid_v3_enabled",v),"count2 profile cannot select four-player world"):finish();return
 for i:int in 650:
  var site:Dictionary=g.sites[id]
  var left:float=float(site.remaining);var total:int=roundi(float(g._building_spec("barracks").seconds)*10.0);var remaining:int=roundi(left*10.0);var worked:int=total-remaining
  var phase:int=4 if site.done else (0 if worked*100<18*total else (1 if worked*100<42*total else (2 if worked*100<72*total else 3)))
  if not phases.any(func(q):return q.phase==phase):
   v.refresh(0.)
   var before:=state_guard(g)
   if candidate_count_flag:bridge.set("qa_construction_count_two_paid_v3",false)
   var off:Dictionary=bridge.snapshot(true)
   if candidate_count_flag:bridge.set("qa_construction_count_two_paid_v3",true)
   var on:Dictionary=bridge.snapshot(true)
   if candidate_count_flag:bridge.set("qa_construction_count_two_paid_v3",false)
   var back:Dictionary=bridge.snapshot(true)
   if not ck(before==state_guard(g) and comparable(off)==comparable(back) and comparable(off)==comparable(on),"actual same-state opt-in/out only presentation, no model/saves"):finish();return
   var rows:Array=on.sites.filter(func(x):return x.id==id)
   if not ck(rows.size()==1 and rows[0].owner==0 and rows[0].kind=="barracks" and rows[0].footprint==fp.map(func(c):return [c.x,c.y]) and rows[0].done==site.done,"actual native own site stable identity"):finish();return
   var q:Dictionary=rows[0].get("construction_art_pose",{})
   if phase<4:
    if not ck(q.get("schema","")=="vc-current-native-site-construction-presentation/2" and q.get("native_footprint_cells",0)==21 and q.get("native_layer_triangles",[])==[84,288,72] and q.get("source_factory_git_blob","")=="e33037c8eeeb2a118b55edbd38b82c8418884d0d" and q.get("form","")=="own_native_stage" and q.get("native_halted",true)==false and q.get("construction_progress",{})=={"schema":"vc-current-native-construction-progress/1","basis":"actual_paid_work_milestone","phase":phase,"phase_count":4},"actual count2 V3 same paid native real construction mesh/progress phase "+str(phase)):finish();return
   elif not ck(q.is_empty() and v.facilities.has(id) and v.facilities[id].model.is_visible_in_tree(),"actual completed barracks native model, stage absent"):finish();return
   phases.append({"phase":phase,"tick":g.ticks,"worked":worked,"remaining":remaining,"total":total,"native_row":rows[0]})
   var out:=OS.get_environment("VC_COUNT2_PAID_OUT")
   if phase==0:
    var foundation:MeshInstance3D=v.facilities[id].foundation
    var tree_rows:Array=[];actual_stage_nodes(foundation,foundation,tree_rows)
    var meshes:Array=tree_rows.filter(func(x):return x.get("render_visible_mesh",false))
    if not ck(meshes.size()==3 and meshes.map(func(x):return int(x.triangles))==[84,288,72] and meshes.all(func(x):return x.actual_geometry_complete),"genuine full native square2 stage surfaces and raw CPU arrays"):finish();return
    var gf:=FileAccess.open(out.path_join("actual-count2-paid-barracks-geometry.json"),FileAccess.WRITE)
    if not ck(gf!=null,"actual native geometry archive"):finish();return
    gf.store_string(JSON.stringify({"schema":"vc-square2-native-paid-barracks-geometry/1","site_wire":rows[0],"actual_occupied_cells":fp.map(func(c):return [c.x,c.y]),"actual_visible_geometry_nodes":meshes,"actual_full_current":true,"actual_mesh_class":"null","actual_native_construction_child":true,"kind":"barracks","role":"own"}));gf.close()
   var file:=FileAccess.open(out.path_join("actual-count2-phase-"+str(phase)+".json"),FileAccess.WRITE)
   if not ck(file!=null,"actual complete source packet file"):finish();return
   file.store_string(JSON.stringify(on));file.close()
  if site.done:break
  var t:int=g.ticks;g.advance_ticks(1)
  if not ck(g.ticks==t+1,"real model earned tick"):finish();return
 if not ck(phases.size()==5 and phases.map(func(q):return q.phase)==[0,1,2,3,4],"all actual paid milestones and completion"):finish();return
 var cost:Array=g.unit_spec("spear").cost
 for i:int in 650:
  if range(3).all(func(k):return g.bank(0)[k]>=cost[k]):break
  g.advance_ticks(1)
 var pre:Array=g.bank(0).duplicate();var troops:int=g.players[0].troop_ids.size()
 if not ck(g.train(0,id,"spear") and g.bank(0)==[pre[0]-cost[0],pre[1]-cost[1],pre[2]-cost[2]],"actual paid native spear training from completed own barracks"):finish();return
 for i:int in 650:
  if g.players[0].troop_ids.size()==troops+1:break
  g.advance_ticks(1)
 if not ck(g.players[0].troop_ids.size()==troops+1 and g.people[g.players[0].troop_ids.back()].kind=="spear","genuine trained spear actor"):finish();return
 train_proof={"site":id,"fee":cost,"before":pre,"actor":g.players[0].troop_ids.back(),"tick":g.ticks}
 ck(files()==seed_files and v._web_render_bridge==null,"actual native QA isolated storage unchanged; no public/cold/browser claim")
 finish()

func state_guard(g)->String:
 return Marshalls.raw_to_base64(var_to_bytes([g.ticks,g.people,g.sites,g.stock,g.players,g.blockers,files()])).sha256_text()

func comparable(packet:Dictionary,strip:bool=false)->Dictionary:
 var p:Dictionary=packet.duplicate(true)
 p.erase("sequence")
 for a:Dictionary in p.actors:
  if a.has("visual"):a.visual.erase("phase")
 if strip:
  for site:Dictionary in p.sites:site.erase("construction_art_pose")
 return p

func finish():
 var out:=OS.get_environment("VC_COUNT2_PAID_OUT")
 if not out.is_empty():
  var f:=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
  if f!=null:
   f.store_string(JSON.stringify({"schema":"vc-square4-native-paid-v3-parity-probe/1","checks":checks,"failures":failures,"phases":phases,"paid":paid,"training":train_proof,"actual_native_only":true,"actual_browser":false,"actual_cold":false,"public":false}));f.close()
 if bridge!=null:bridge.dispose()
 quit(0 if failures.is_empty() else 1)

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
