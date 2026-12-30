extends SceneTree
## One real ordinary stable and horse from seeded four-seat native economy.
## No spawned actor, grant, fake pose/fog, or geometry replacement by fixture.
## Native source binding witness only; no GPU, mobile, or public claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Horse=preload("res://frontier_r219_native_horse_detail.gd")
const PINS={"frontier_r51_spacing_view.gd":"a2d6e6567927dfcec06954436962c4df3a877a3f5947e393742f5439ec13b4a6","frontier_r51_spacing_view.tscn":"06745a4de39f4798a15f04a6189870632375ffe904bf6a8915c24719ee605fab","frontier_r51_spacing_scope.gd":"8d1a03dff1775f63b88a4b0d78220a637b26af132e41adc753cb41c3aa8b75ec","frontier_r219_native_horse_detail.gd":"9a22a2f08abdd0ae4233f385f0d67aeb92f449981b596c803aeb667ce540aeaa","frontier_team_match.gd":"6bec547938fafc9765d2bd3593e901fce97705789f6b7abce6a0f624deaa5500","frontier_team_view.gd":"9a2d7da589c2bcd9126bb4facf21d3dbb333d2aee3976e15a17c71bbf440147c","frontier_mount.gd":"b67cee7b1581b8c610448e770109f111f52cdcbe6ea969328cf47154ede1410d","frontier_horse_sculpt.gd":"c37bafd042c592e167c852cd325d810f4c477e16655a075af9b792cff74d1d87","frontier_units.gd":"01cc4ca2651fcfb1eb7d8d6500cbcf980ca4440b2012a59e78d166bc7792082c","frontier_realm_unit_role_art.gd":"b765665982ff4baaf754640d97b1244a1bff078ece4dad9173e88c116fe5abf8","art/native-r219-mounted/original-author-horse-lod1.glb":"50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70","frontier_r259_native_tack_pbr.gd":"593cd7f78d666e6b9c5fa5dae31ef14d737ff1639565d109f52cd08619fd7616","frontier_r259_native_tack_pbr.gdshader":"ab1518440d1b67ec80742db341cfc02c6024f7e94d251e75f42b7cdf46475245","art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb":"8b0e3077831790eb904939470d34ca46e138172e6ee3eb07295f345bb7c22310"}
const TEXTURE_PINS={"art/native-r219-mounted/original-author-horse-lod1_authored-coat-normal.png":"de653298e8adc7d4e5cb7e2ad7280d8762ef0c152e6152686c030464c0143475","art/native-r219-mounted/original-author-horse-lod1_authored-coat-basecolor.png":"a21a240903f2a25ed1b8be174e8aa1085d47ea89ccb063c4734b188454f384e6","art/native-r219-mounted/original-author-horse-lod1_authored-coat-rough-metal.png":"1fc78c678f88e57479b71f75f080d00fe07e9d12852998f756954c75409f7e06"}
var v
var errors:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r267-native-real-paid-horse-tack-art/1","actual_browser":false,"actual_raster":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"fixture_spawn":false,"uses_fixed_native_ticks":true,"bots_advanced":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:errors.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence["pass"]=errors.is_empty();evidence["failures"]=errors
 print("R267_NATIVE_REAL_PAID_HORSE_TACK_ART "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if errors.is_empty() else 1)
func xy(p:Vector2i)->Array:return [p.x,p.y]
func delta(a:Array,b:Array)->Array:return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]
func funds(g,cost:Array,ticks:int)->bool:
 for i:int in range(ticks+1):
  var b:Array=g.bank(0)
  if range(3).all(func(j):return b[j]>=cost[j]):return true
  if i<ticks:g.advance_ticks(1)
 return false
func query(a:Node3D)->int:
 return v.preview_worker_tap_direct_id(v.camera.unproject_position(a.position+Vector3.UP*.52))
func current(g,id:int)->bool:
 if not g.people.has(id) or not v.units.has(id):return false
 var a:Dictionary=g.people[id]
 return a.kind=="horse" and a.seat==0 and a.hp>0. and g._visible(0,a.pos) and v.visible_now(a.pos) and v.units[id].is_visible_in_tree()
func legal_plot(g,worker:int,center:Vector2i)->bool:
 var a:Dictionary=g.people[worker]
 var mask:Array=g.site_footprint("stable",center)
 if not mask.all(func(c):return g._visible(0,c) and g._free(c) and not g.live_flag_stock_at(c) and not g.map.artery_cells.has(c)):return false
 if g.people.values().any(func(p):return p.hp>0. and p.pos in mask):return false
 for p:Dictionary in g.players:
  if g.map.distance(center-p.entry)<=g.map.yard_radius+1 and (p.seat!=0 or not g._clears_home_drive(p,mask)):return false
 for f:Dictionary in g.outposts:
  if g.map.distance(center-f.pos)<=g.map.yard_radius+2:return false
 var extra:Dictionary={}
 for c:Vector2i in mask:extra[c]=true
 var start:Vector2i=a.pos if a.cargo==0 else g._deposit_target(a)
 if a.cargo>0 and not g._preview_barracks_path_exists(a.pos,[start],extra):return false
 return g._preview_barracks_path_exists(start,g.site_contact("stable",center),extra) and g._preview_barracks_routes_survive(g.players[0].entry,0,extra)
func snapshot(g)->Dictionary:
 return {"people":g.people.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"stock":g.stock.duplicate(true),"blockers":g.blockers.duplicate(true),"ticks":g.ticks}
func run():
 for file:String in PINS:
  if not check(FileAccess.get_sha256("res://"+file)==PINS[file],"exact R262/R267 source "+file):finish();return
 for file:String in TEXTURE_PINS:
  if not check(FileAccess.get_sha256("res://"+file)==TEXTURE_PINS[file],"actual importer-extracted exact original PNG "+file):finish();return
 if not check(Horse.SOURCE_SHA=="50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70" and ["--r219-native-authored-horse-pilot","--r259-native-horse-tack-pilot","--r193-worker-wool-pilot","--r224-worker-leather-2k-pilot"].all(func(x):return x in OS.get_cmdline_user_args()),"explicit private original horse + exact tack + existing worker material caches"):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native four-seat opening"):finish();return
 v.set_process(false);v.refresh(0.)
 var g=v.sim
 if not check(Scope.active_view(v) and v.seat==0 and v.session_seed==1 and g.people.has(1) and g.people[1].seat==0 and g.people[1].kind=="worker","actual original native seat0 seed1 worker1"):finish();return
 evidence["opening_bank"]=g.bank(0)
 # Natural near-home workers only, ordinary native ticks/refresh. No direct
 # texture-provider loading, worker injection, grants, or material assignment.
 var helper=v.r219_horse_detail
 var owner=v.r83_worker_detail
 for i:int in range(180):
  if owner.model_id==g.get_instance_id() and helper.tack.providers_ready(owner):break
  g.advance_ticks(1);await process_frame;v.refresh(0.)
 if not check(owner.model_id==g.get_instance_id() and helper.tack.providers_ready(owner),"actual current native workers naturally loaded both exact existing 2K source caches"):finish();return
 var shared:Array=[]
 for p in [owner.r193_worker_wool,owner.r224_worker_leather]:
  for role:String in ["color","normal","rough"]:shared.append(p.textures[role])
 evidence["actual_natural_worker_cache_ready_tick"]=g.ticks
 var stable_cost:Array=g._building_spec("stable").cost
 var horse_cost:Array=g.unit_spec("horse").cost
 if not check(stable_cost==[0,84,0] and horse_cost==[43,12,15] and funds(g,stable_cost,600),"actual ordinary existing stable/cavalry fee and earned bank"):finish();return
 # Prefer prior real R103 open-ground location; use a current read-only
 # stable-specific native route/footprint preflight before exactly ONE pay call.
 var points:Array=[Vector2i(67,8)]
 var entry:Vector2i=g.players[0].entry
 var local:Array=g.map.area(entry,18)
 local.sort_custom(func(a:Vector2i,b:Vector2i):return g.map.distance(a-Vector2i(67,8))<g.map.distance(b-Vector2i(67,8)) if g.map.distance(a-Vector2i(67,8))!=g.map.distance(b-Vector2i(67,8)) else (a.x<b.x if a.x!=b.x else a.y<b.y))
 points.append_array(local)
 var plot:Vector2i
 var found:=false
 var examined:=0
 for c:Vector2i in points:
  examined+=1
  if examined>400:break
  if not legal_plot(g,1,c):continue
  plot=c;found=true;break
 evidence["plot_preflight_examined"]=examined
 if not check(found,"one actual current visible open stable footprint/path candidate"):finish();return
 var count:int=g.sites.size()
 var before:Array=g.bank(0)
 var accepted:bool=g.build_open(0,1,"stable",plot)
 evidence["stable_payment"]={"plot":xy(plot),"before":before,"after":g.bank(0),"fee":delta(before,g.bank(0)),"accepted":accepted,"count_before":count,"count_after":g.sites.size(),"tick":g.ticks}
 if not check(accepted and g.sites.size()==count+1 and delta(before,g.bank(0))==stable_cost,"one actual paid stable exact debit; no retry"):finish();return
 var site:Dictionary=g.sites[count]
 var footprint:Array=g.site_footprint("stable",plot)
 if not check(not site.done and site.owner==0 and site.kind=="stable" and site.builder==1 and site.pos==plot and footprint.all(func(c):return g.blockers.has(c)),"actual paid stable same native blocked footprint/worker"):finish();return
 var start:int=g.ticks
 for i:int in range(500):
  if site.done:break
  g.advance_ticks(1)
 evidence["stable_completed"]={"tick":g.ticks,"ticks":g.ticks-start,"done":site.done,"footprint_cells":footprint.size(),"remaining":site.remaining}
 if not check(site.done and site.remaining<=.00001 and site.owner==0 and site.pos==plot,"actual same paid stable completed by original native builder"):finish();return
 if not check(funds(g,horse_cost,800),"native earned bank affords horse, no grant"):finish();return
 var old:Array=g.people.keys()
 before=g.bank(0)
 var seconds:float=g.training_seconds(0,"horse")
 var queued:int=site.queue.size()
 accepted=g.train(0,count,"horse")
 evidence["horse_payment"]={"before":before,"after":g.bank(0),"fee":delta(before,g.bank(0)),"accepted":accepted,"tick":g.ticks,"native_seconds":seconds}
 if not check(accepted and delta(before,g.bank(0))==horse_cost and site.queue.size()==queued+1 and site.queue.back().kind=="horse" and is_equal_approx(site.queue.back().left,seconds),"actual single paid native stable queue, fee and duration unchanged"):finish();return
 start=g.ticks
 var new_ids:Array=[]
 for i:int in range(500):
  new_ids=g.people.keys().filter(func(id):return id not in old and g.people[id].kind=="horse" and g.people[id].seat==0 and g.people[id].hp>0.)
  if not new_ids.is_empty():break
  g.advance_ticks(1)
 evidence["actual_training"]={"tick":g.ticks,"ticks":g.ticks-start,"native_new_owned_horse_ids":new_ids,"queue":site.queue.duplicate(true)}
 if not check(new_ids.size()==1 and site.queue.is_empty(),"actual normal owned horse spawn and completed paid queue"):finish();return
 var id:int=new_ids[0]
 var actual:Dictionary=g.people[id]
 # Ordinary native camera only; current actor metadata created by real view.
 v.pan(v.where(actual.pos)-v.focus)
 v.refresh(0.)
 if not check(current(g,id),"actual current visible paid owned horse"):finish();return
 var actor:Node3D=v.units[id]
 var original:Dictionary=helper._current(v,id)
 evidence["source_before_mount"]={"eligible":not original.is_empty(),"helper":helper.receipt(v),"native_query":query(actor)}
 if not check(not original.is_empty() and query(actor)==id and not helper.bound.has(id),"actual original horse eligible and original direct native actor query before mount"):finish();return
 var body:Node3D=original.body
 var rider:Node3D=original.rider
 var selection:MeshInstance3D=original.selection
 var grip:Node3D=original.grip
 var lance:Node3D=original.lance
 var old_parts:Array=original.parts
 var positions:Array=old_parts.map(func(n):return n.visible)
 var old_mesh:Mesh=selection.mesh
 var stable_state:=snapshot(g)
 for i:int in range(8):
  await process_frame;v.refresh(0.)
  if not helper.error.is_empty() or helper.bound.has(id):break
 evidence["actual_bind_readback"]=helper.receipt(v)
 if not check(snapshot(g)==stable_state and helper.error.is_empty() and helper.bound.has(id),"source current mount no native state mutation: "+helper.error):finish();return
 var row:Dictionary=helper.bound[id]
 var m:MeshInstance3D=row.mesh
 var coat:StandardMaterial3D=row.coat
 var rig:Skeleton3D=row.sk
 var anim:AnimationPlayer=row.anim
 var material_resources:Array=[]
 for role:String in ["basecolor","normal","rough-metal"]:
  var tex:Texture2D=coat.albedo_texture if role=="basecolor" else (coat.normal_texture if role=="normal" else coat.roughness_texture)
  var path:String="res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-"+role+".png"
  material_resources.append({"role":role,"actual_path":tex.resource_path,"width":tex.get_width(),"height":tex.get_height(),"source_resource_exact":ResourceLoader.load(path)==tex})
 if not check(material_resources.all(func(x):return x.source_resource_exact and x.width==2048 and x.height==2048) and coat.metallic_texture==coat.roughness_texture,"actual three importer-bound 2048 original textures, same material objects"):finish();return
 var read:Dictionary=helper.receipt(v)
 if not check(read.has("native_tack_r267_private") and read.native_tack_r267_private.tack_pack_active_exact_raw and read.native_tack_r267_private.current_bound_rows.size()==1 and read.native_tack_r267_private.current_bound_rows[0].id==id and helper.tack.current(row,owner),"actual current candidate chart bound to exact shared materials"):finish();return
 var cache_index:=0
 for p in [owner.r193_worker_wool,owner.r224_worker_leather]:
  for role:String in ["color","normal","rough"]:
   if not check(p.textures[role]==shared[cache_index],"exact same original live worker texture object "+role):finish();return
   cache_index+=1
 evidence["actual_compact_tack"]=read.native_tack_r267_private
 if not check(read.actual_native_raw_source_verified and read.actual_current_rows.size()==1 and read.actual_current_rows[0].id==id and m.skin.get_bind_count()==56 and rig.get_bone_count()==56 and m.mesh.get_surface_count()==5 and Horse.ROLES.keys().all(func(role):return helper._tris(m.mesh,row.role_slots[role])==Horse.ROLES[role]),"actual same source 10444 tris/56 bind/current actual role"):finish();return
 if not check(row.actor==actor and row.body==body and row.rider==rider and row.grip==grip and row.lance==lance and row.selection==selection and selection.mesh==old_mesh and query(actor)==id and row.root.is_visible_in_tree() and old_parts.all(func(n):return not n.visible),"actual unchanged native selection, actor and rider/grip/lance, old visual hidden only"):finish();return
 evidence["actual_materials"]=material_resources
 # Actual move target: current visible legal free cell and path, not a fixture pose.
 var to:Vector2i=actual.pos
 var target_found:=false
 for c:Vector2i in g.map.area(actual.pos,5):
  if g.map.distance(c-actual.pos)<3 or not g._visible(0,c) or not g._free(c):continue
  var path:Dictionary=g._search(actual.pos,[c])
  if path.is_empty() or path.cells.any(func(p):return not g._visible(0,p) or g._owned_traffic_cells(actual,true).has(p)):continue
  to=c;target_found=true;break
 var from:Vector2i=actual.pos
 if not check(target_found and g.order_move(0,id,to),"actual ordinary current owned horse movement order"):finish();return
 var observed:Dictionary={}
 for i:int in range(32):
  g.advance_ticks(1);v.refresh(0.)
  if not helper.bound.has(id):break
  var w:Dictionary=helper.receipt(v)
  if actual.pos!=from and w.actual_current_rows.any(func(x):return x.id==id and x.actual_source_clip=="Walk" and x.actual_observed_native_motion):
   observed={"from":xy(from),"actual":xy(actual.pos),"goal":xy(to),"native_tick":g.ticks,"current_rows":w.actual_current_rows};break
  await process_frame
 evidence["actual_native_move_clip"]=observed
 if not check(not observed.is_empty() and helper.bound.has(id) and query(actor)==id and helper.bound[id].rider==rider and helper.bound[id].anim==anim and helper.tack.current(helper.bound[id],owner),"actual paid horse naturally moved; same selection/rider, current tack and real source Walk clip"):finish();return
 # Source reset restores original exact native visual and not the native actor/state.
 stable_state=snapshot(g);helper.reset()
 if not check(snapshot(g)==stable_state and old_parts.map(func(n):return n.visible)==positions and v.units[id]==actor and query(actor)==id and actor.get_meta("mount_rider")==rider and selection.mesh==old_mesh,"actual fallback restores old native geometry only"):finish();return
 evidence["original_visual_restored"]=true
 finish()
