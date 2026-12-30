extends SceneTree
## One actual native paid barracks and real lazy material admission only.
## No second hall/training, no fixture grants/fog/spawn, no raster/phone.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Compact=preload("res://frontier_compact_production_architecture.gd")
const HallArt=preload("res://frontier_production_hall_art.gd")
const PINS={"frontier_r51_spacing_view.gd":"20b408f38dc22585a8191395430e80b81c0254f4655e8c13dff3d93de76c5c79","frontier_r184_native_barracks_portal.gd":"ff08df30897f70e8ee02676872222a919210b3f62206250e4eee7a61050003cb","frontier_r82_native_architecture.gd":"b1b81ad2664ae33ffe080dbf31dfb7ce29202d55ff046911257304e3ec045bf5","frontier_r70_native_four_hd.gd":"a2da3b614d214cfe2f166defbd1b50562be42bcb48576b030d73216439829442","frontier_compact_production_architecture.gd":"1b9a6e766660b6ce469df11a6f25bca0d8c32a9226ed6e916dd6138bdd707e22","frontier_production_hall_art.gd":"8341cb8c141fd852b8235dc356d53538b4651986dec440c83e8e70154f247352","frontier_realm_stone_forecourt.gd":"dacbbc2878998a64133ee268c059021964dec3cdfb11490530d87bc40f36511d","frontier_r51_spacing_scope.gd":"8d1a03dff1775f63b88a4b0d78220a637b26af132e41adc753cb41c3aa8b75ec","frontier_team_view.gd":"061edb123de1ce803ae6a8407a4f79d98833a71ed389b158b650c07649ece7af","frontier_team_match.gd":"18b060960b238c6b30c3be3dbd8e2f663dbf620b7ecdfb97ff8148fb99a12874","frontier_r50_timber_reserved_contacts_candidate.gd":"cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6"}
const MAX_BUILD_TICKS=400
var v
var failures:Array[String]=[]
var evidence:Dictionary={"actual_raster":false,"actual_browser":false,"actual_physical_touch":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"fixture_spawn":false,"ordinary_training_exercised":false,"second_hall_exercised":false}
func _initialize():call_deferred("run")
func xy(p:Vector2i)->Array:return [p.x,p.y]
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r189-native-paid-barracks-entry-proof/1","pass":failures.is_empty(),"failures":failures,"phone":false,"public":false})
 print("R189_NATIVE_PAID_BARRACKS_ENTRY_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func delta(a:Array,b:Array)->Array:return [int(b[0])-int(a[0]),int(b[1])-int(a[1]),int(b[2])-int(a[2])]
func state(g)->Dictionary:
 return {"model":g.get_instance_id(),"people":g.people.duplicate(true),"players":g.players.duplicate(true),"stock":g.stock.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"tick":g.ticks,"sight_now":v.sight_now.duplicate(),"sight_then":v.sight_then.duplicate()}
func paid_build(g,worker:int,plot:Vector2i)->Dictionary:
 var before:Array=g.bank(0);var id:int=g.sites.size();var start:int=g.ticks
 var mask:Array=g.site_footprint("barracks",plot)
 if not check(g._building_spec("barracks").cost==[0,70,0] and mask.size()==21 and g.preview_open_barracks(0,worker,plot),"actual original barracks placement/cost preview"):return {}
 if not check(g.build_open(0,worker,"barracks",plot),"one actual native paid build at legal visible plot"):return {}
 var debit:Array=delta(before,g.bank(0))
 if not check(g.sites.size()==id+1 and debit==[0,-70,0],"actual native original 70 wood debit and one foundation"):return {}
 var s:Dictionary=g.sites[id];var remaining:float=s.remaining;var first_work:int=-1;var violations:Array=[]
 var prior:Vector2i=g.people[worker].pos
 for i:int in range(MAX_BUILD_TICKS):
  if s.done:break
  g.advance_ticks(1)
  var a:Dictionary=g.people[worker]
  if s.owner!=0 or s.kind!="barracks" or s.pos!=plot or g.sites.size()!=id+1 or not mask.all(func(c):return g.blockers.has(c)):violations.append("site identity/footprint lost")
  if g.map.distance(a.pos-prior)>1:violations.append("noncontiguous actual builder move")
  if s.remaining<remaining-.00001:
   if first_work<0:first_work=g.ticks
   if a.pos!=s.exit or a.pos not in g.site_contact("barracks",plot) or remaining-s.remaining>g.DT+.00001:violations.append("non-native work contact/pace")
  remaining=s.remaining;prior=a.pos
 if not check(s.done and s.remaining<=.00001 and first_work>start and violations.is_empty(),"actual original paid barracks completed by ordinary native work"):return {}
 return {"site":id,"worker":worker,"plot":xy(plot),"payment_tick":start,"first_work_tick":first_work,"completed_tick":g.ticks,"actual_bank_delta":debit,"actual_footprint_cells":mask.size(),"actual_contact":xy(s.exit)}
func query_samples(h:Node3D,id:int)->Dictionary:
 var center:Vector3=v.where(v.sim.sites[id].pos)
 var ray:Vector3=-v.camera.global_transform.basis.z.normalized()
 var inside:Array=[];var outside:Array=[]
 for c:Vector2i in v.sim.site_footprint("barracks",v.sim.sites[id].pos):
  inside.append(v.facility_at(v.where(c),ray))
 for off:Vector3 in [Vector3(4.,0.,0.),Vector3(-4.,0.,0.),Vector3(0.,0.,4.),Vector3(0.,0.,-4.)]:
  outside.append(v.facility_at(center+off,ray))
 return {"actual_inside":inside,"actual_outside":outside,"actual_hall_center_hit":HallArt.hit(h,center,ray)}
func run():
 for rel:String in PINS:
  if not check(FileAccess.get_sha256("res://"+rel)==PINS[rel],"exact R189 current source "+rel):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual fresh native 4P opening"):finish();return
 v.set_process(false);v.refresh_sight()
 if not check(Scope.active_view(v) and v.session_seed==1,"exact original native 4P seed1"):finish();return
 var g=v.sim
 evidence["opening_bank"]=g.bank(0)
 if not check(g.sites.is_empty() and g.people.has(1) and g.people[1].seat==0 and g.people[1].kind=="worker","original actual seed1 worker/no fixture sites"):finish();return
 var paid:=paid_build(g,1,Vector2i(67,8))
 if paid.is_empty():finish();return
 evidence["actual_paid_barracks"]=paid
 var id:int=paid.site
 v.refresh_sight()
 v.pan(v.where(g.sites[id].pos)-v.focus)
 v.refresh(0.)
 if not check(v.facilities.has(id) and g.sites[id].done and g.sites[id].queue.is_empty(),"one actual completed native hall holder"):finish();return
 var h:Node3D=v.facilities[id].model
 if not check(is_instance_valid(h) and h.is_visible_in_tree() and h.has_meta("compact_architecture_paid_footprint") and h.name==Compact.NODE_NAME,"actual retained original authentic paid compound"):finish();return
 var baseline:=query_samples(h,id)
 evidence["actual_query_at_completed_native_holder"]=baseline
 if not check(baseline.actual_inside.size()==21 and baseline.actual_inside.all(func(x):return x==id) and baseline.actual_outside.all(func(x):return x==-1),"actual original current paid footprint hit/no outside hit"):finish();return
 var stable:=state(g)
 var model_pose:Transform3D=h.global_transform
 var art:Dictionary={}
 var portal:Dictionary={}
 for i:int in range(36):
  await process_frame
  v.refresh(0.)
  if not check(state(g)==stable and v.facilities[id].model==h and h.global_transform==model_pose,"actual native unchanged while real material upload/refresh settles"):finish();return
  art=v.r82_native_architecture.receipt(v);portal=v.r184_portal.receipt(v)
  if not portal.actual_current_barracks_portals.is_empty() or portal.held_current_candidates>0:break
 evidence["actual_native_body_material_receipt"]=art
 evidence["actual_native_portal_receipt"]=portal
 var body_rows:Array=art.current_onscreen_paid_halls.filter(func(row):return row.site==id)
 if not check(body_rows.size()==1 and body_rows[0].same_paid_source_mesh_and_transform and body_rows[0].material_slots.size()==4 and body_rows[0].material_slots.all(func(row):return row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024),"actual original four completed native barracks body 2K PBR semantic slots"):finish();return
 var portal_rows:Array=portal.actual_current_barracks_portals.filter(func(row):return row.site==id)
 if not check(portal_rows.size()==1 and portal_rows[0].actual_same_native_paid_holder and portal_rows[0].actual_total_triangles==2252 and portal_rows[0].actual_entry_roles.size()==6 and portal.actual_shared_existing_native_texture_cache,"actual completed native portal six genuine shared material roles"):finish();return
 var entry:Dictionary=portal_rows[0]
 if not check(entry.actual_entry_roles.all(func(row):return row.actual_same_source_geometry_pose and row.actual_old_pixels==[512,512,512] and row.actual_map_pixels==[2048,1024,1024] and row.actual_world_triplanar),"actual original six entry slots retain exact licensed mesh pose and real high-res maps"):finish();return
 var helper=v.r184_portal
 var seen:Dictionary={}
 for row:Dictionary in helper.bound[id]:
  var n:MeshInstance3D=row.node
  var m:StandardMaterial3D=row.mat
  var band:String=row.band
  var tex:Dictionary=v.r82_native_architecture.textures
  var key:String=String(n.name)+":"+row.role
  var stable_mesh:bool=n.mesh==row.mesh and n.mesh==(Compact.gate_mesh if n.name=="AuthenticStoneGuardPortal" else Compact.pier_mesh)
  if not check(stable_mesh and n.transform==row.pose and n.get_active_material(row.slot)==m and row.old_override==row.old and m.albedo_texture==tex[band+"_diff"] and m.normal_texture==tex[band+"_normal"] and m.roughness_texture==tex[band+"_arm"] and m.ao_texture==m.roughness_texture,"actual original source geometry and shared texture object identities "+key):finish();return
  seen[key]=true
 if not check(seen.size()==6,"actual six distinct front entry role identities"):finish();return
 var after:=query_samples(h,id)
 evidence["actual_query_after_portal_binding"]=after
 check(after==baseline and state(g)==stable and v.facilities[id].model==h,"actual native facility query, model and paid footprint retained")
 evidence["actual_same_native_model_and_query"]=after==baseline and state(g)==stable
 finish()
