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
var t07:Dictionary={}
var t18:Dictionary={}
var b
var ctl
const KINDS:=["housing","barracks","stable","market","storehouse"]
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
func acceptance_damage()->bool:
 var g=v.sim
 if t07.is_empty():
  for id:int in g.sites.size():
   var site:Dictionary=g.sites[id]
   if site.owner!=2 or site.kind!="housing" or site.done or not g.site_footprint(site.kind,site.pos).all(func(c):return g._visible(0,c)):continue
   var ids:Array=g.players[0].troop_ids.duplicate();ids.sort_custom(func(a,b):return g.map.distance(g.people[a].pos-site.pos)<g.map.distance(g.people[b].pos-site.pos))
   for attacker:int in ids:
    var actor:Dictionary=g.people[attacker]
    if actor.hp<=0 or actor.kind=="worker" or not g._visible(0,actor.pos):continue
    var before_tick:int=g.ticks;var bank:Array=g.bank(0).duplicate()
    if not g.attack(0,attacker,"facility",id):continue
    if not ck(g.ticks==before_tick and g.bank(0)==bank and site.hp==g._building_spec("housing").hp and not site.done and site.remaining>0,"T07 exact genuine current paid unfinished site and ordinary attack, no tick/fee injection"):return false
    t07={"site":id,"attacker":attacker,"owner":2,"attack_tick":g.ticks,"hp_initial":site.hp,"remaining_initial":site.remaining,"cell":[site.pos.x,site.pos.y],"hit":false,"complete":false}
    break
   if not t07.is_empty():break
 elif not t07.hit:
  var site:Dictionary=g.sites[t07.site]
  if not ck(not site.done,"T07 genuine enemy damage must precede actual completion"):return false
  if site.hp<t07.hp_initial:
   if not ck(site.hp>0.0 and site.remaining>0 and g._visible(0,site.pos),"T07 living actual damaged unfinished site"):return false
   t07.hit=true;t07.hit_tick=g.ticks;t07.hp_after_hit=site.hp;t07.remaining_after_hit=site.remaining
   var actor:Dictionary=g.people[t07.attacker]
   # End actual attack by genuine current legal MOVE, not direct mode/HP mutation.
   var goal:Vector2i=actor.pos;var bank:Array=g.bank(0).duplicate();var now:int=g.ticks
   if not ck(g.order_move(0,t07.attacker,goal) and actor.attack.is_empty() and actor.mode=="move" and g.bank(0)==bank and g.ticks==now,"T07 ordinary legal MOVE ends prior explicit attack, no second hit or charge"):return false
 elif not t07.complete:
  var site:Dictionary=g.sites[t07.site]
  if not ck(site.hp==t07.hp_after_hit,"T07 damage retained throughout real construction"):return false
  if site.done:
   if not ck(site.remaining<=0.00001 and site.hp<t07.hp_initial,"T07 real completed original paid site retained missing HP"):return false
   t07.complete=true;t07.complete_tick=g.ticks;t07.hp_complete=site.hp;t07.remaining_complete=site.remaining
 return true
func acceptance_move()->bool:
 var g=v.sim
 var chosen:Dictionary={}
 var troop:Array=g.players[0].troop_ids.duplicate();troop.sort()
 var enemies:Array=g.people.keys();enemies.sort()
 for id:int in troop:
  var actor:Dictionary=g.people[id]
  if actor.hp<=0 or actor.kind=="worker" or actor.mode!="idle":continue
  var spec:Dictionary=g.unit_spec(actor.kind)
  for foe_id:int in enemies:
   var foe:Dictionary=g.people[foe_id]
   if foe.hp<=0 or g.allied(0,foe.seat) or foe.mode!="idle" or not g._visible(0,foe.pos):continue
   var goals:Array=g.map.area(actor.pos,7).filter(func(c):return c!=actor.pos and g._free(c) and g._visible(0,c))
   goals.sort_custom(func(a,b):return g.map.distance(a-actor.pos)>g.map.distance(b-actor.pos))
   for goal:Vector2i in goals:
    var path:Dictionary=g._search_reference(actor.pos,[goal])
    if path.is_empty() or path.cells.size()<3:continue
    if not path.cells.slice(0,path.cells.size()-1).any(func(c):return g.map.distance(c-foe.pos)<=int(spec.range)):continue
    if not g.order_move(0,id,goal):continue
    chosen={"id":id,"foe":foe_id,"goal":[goal.x,goal.y],"range":int(spec.range),"foe_hp":foe.hp,"foe_cell":[foe.pos.x,foe.pos.y],"tick":g.ticks,"actual_path":actor.path.map(func(c):return [c.x,c.y])}
    break
   if not chosen.is_empty():break
  if not chosen.is_empty():break
 if not ck(not chosen.is_empty(),"T18 current legal route actually passes visible idle hostile unit in strike range before arrival"):return false
 var observations:Array=[]
 var actor:Dictionary=g.people[chosen.id];var foe:Dictionary=g.people[chosen.foe]
 for i:int in 150:
  if actor.mode!="move":break
  g.advance_ticks(1)
  if not ck(foe.hp==chosen.foe_hp and [foe.pos.x,foe.pos.y]==chosen.foe_cell and actor.attack.is_empty() and actor.mode in ["move","idle"],"T18 actual MOVE no auto-acquire, no damage or hidden order"):return false
  if actor.mode=="move" and g.map.distance(actor.pos-foe.pos)<=chosen.range and g._visible(0,foe.pos):
   observations.append({"tick":g.ticks,"cell":[actor.pos.x,actor.pos.y],"foe_cell":[foe.pos.x,foe.pos.y],"hp":foe.hp,"mode":actor.mode})
 if not ck(not observations.is_empty() and actor.mode=="idle" and [actor.pos.x,actor.pos.y]==chosen.goal,"T18 current in-range while actual MOVE then exact legal arrival"):return false
 t18=chosen.duplicate(true);t18.merge({"actual_current_in_range_move_samples":observations,"arrival_tick":g.ticks,"actual_no_auto_acquisition":true,"actual_target_hp_unchanged":true})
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
func finish():
 var out:Dictionary={"schema":"vc-actual-multi-role-visible-native-construction-diagnostic/1","checks":checks,"failures":failures,"native_only":true,"public":false,"actual_webgpu":false,"actual_original_model_unmodified":true,"stage_rows":stage_rows,"scout_orders":scout_orders,"actual_controlled_orders":ctl.advanced_orders if ctl!=null else [],"actual_storage_unchanged":files()==seed_files,"tick":v.sim.ticks if is_instance_valid(v) and v.sim!=null else -1,"actual_native_opening":opening_latch,"actual_T07":t07,"actual_T18":t18,"actual_controlled_native_only":true,"actual_STOP_DEFEND_not_tested":true}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:dest.store_string(JSON.stringify(out));dest.close()
 else:failures.append("actual receipt missing")
 if b!=null:b.dispose();b=null
 if ctl!=null:ctl.observe=Callable();ctl=null
 if is_instance_valid(h):h.queue_free();await frames(4)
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
 ctl=ObservingController.new(g,acceptance_damage)
 if not scout_enemy_view():finish();return
 var fee:Array=[0,45,0]
 if not ck(g._building_spec("housing").get("cost",[])==fee,"T07 exact paid housing cost") or not ctl.adv_place("housing",fee,Vector2i(-5,-8)):finish();return
 if not acceptance_damage() or not ck(t07.get("hit",false) and t07.get("complete",false),"T07 actual damage before completion and exact missing HP carried"):finish();return
 if not acceptance_move():finish();return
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
