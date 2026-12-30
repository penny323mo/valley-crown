extends SceneTree
## Distinct R116 material phase after the same one real R114 paid market.
## No direct grants, state/position
## injection, fake site or renderer screenshot; source-only until run.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const TownArt=preload("res://frontier_stronghold_town_art.gd")
const PIN={"awning_stall_0":{"tri":4546,"sha":"b57853d577b3cef1a48f156a9587b6a55520136fd1c04114bf64a49abe6c02f1"},"cloth_stall_0":{"tri":4584,"sha":"57cfbc763c3215f3fbaebc9f45f338aa42b590970d9aab490a22d4289ab7f942"}}
const HD_PIN={"62e7a54a897d0133d9691620f52a412a192a095051aa7c6554e9024a174a17a2":{"old":"b57853d577b3cef1a48f156a9587b6a55520136fd1c04114bf64a49abe6c02f1","roles":{"R115_retained_bread_basket_sack":[3608,"retained"],"R115_wood_frame_counter":[234,"wood"],"R115_striped_awning":[704,"fabric"]}},"560285e13f0abc1c40ec19442092ff9e13f90888851a291edfe09bb91d92324a":{"old":"57cfbc763c3215f3fbaebc9f45f338aa42b590970d9aab490a22d4289ab7f942","roles":{"R115_retained_rail_degenerate_original_uv":[40,"retained"],"R115_wood_frame_counter":[212,"wood"],"R115_dyed_merchant_fabric":[4332,"fabric"]}}}
const MAPS={"wood_diff":["90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413",Vector2i(2048,2048)],"wood_normal":["2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99",Vector2i(1024,1024)],"wood_arm":["24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095",Vector2i(1024,1024)],"linen_diff":["7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682",Vector2i(2048,2052)],"linen_normal":["90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661",Vector2i(1024,1026)]}
const SHADER_SHA="18254c7ad5b255bbf32baba9091f51e87847ae8c3a834d506beb462f38776055"
var v
var failures:Array[String]=[]
var e:Dictionary={"fixture_bank":false,"fixture_positions":false,"fixture_site":false,"fixture_age":false,"model_ticks_only":true}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func xy(p:Vector2i)->Array:return [p.x,p.y]
func xyz(p:Vector3)->Array:return [p.x,p.y,p.z]
func delta(a:Array,b:Array)->Array:return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]
func bump(d:Dictionary,k:String):d[k]=int(d.get(k,0))+1
func state(g)->Dictionary:
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"ticks":g.ticks}
func finish():
 if is_instance_valid(v) and Scope.active_view(v):
  e["final_market_visual"]=v.r114_authored_market_receipt()
  e["final_market_semantic_hd"]=v.r116_market_hd_receipt()
 e.merge({"schema":"vc-r116-native-paid-market-semantic-hd/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"physical_phone":false,"hd_quality_ready":false,"public":false})
 print("R116_NATIVE_PAID_MARKET_HD_PROOF "+JSON.stringify(e))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func wait_bank(g,cost:Array,max_ticks:int)->bool:
 for i in range(max_ticks):
  var b:Array=g.bank(0)
  if range(3).all(func(k):return b[k]>=cost[k]):return true
  g.advance_ticks(1)
 return false
func candidate(g,a:Dictionary,center:Vector2i,diag:Dictionary)->Dictionary:
 var mask:Array=g.site_footprint("market",center)
 if mask.size()!=21 or not mask.all(func(c):return g._visible(0,c)):
  bump(diag,"full_current_footprint");return {}
 if mask.any(func(c):return not g._free(c) or g.live_flag_stock_at(c) or g.map.artery_cells.has(c)):
  bump(diag,"solid_stock_artery");return {}
 if g.people.values().any(func(b):return b.hp>0. and b.pos in mask):
  bump(diag,"current_occupants");return {}
 for player:Dictionary in g.players:
  if g.map.distance(center-player.entry)<=g.map.yard_radius+1 and (player.seat!=0 or not g._clears_home_drive(player,mask)):
   bump(diag,"home_drive");return {}
 for flag:Dictionary in g.outposts:
  if g.map.distance(center-flag.pos)<=g.map.yard_radius+2:
   bump(diag,"flag_collar");return {}
 var contacts:Array=g.site_contact("market",center)
 var allowed:Array=contacts.filter(func(c):return g._visible(0,c) and g._free(c))
 if allowed.is_empty():
  bump(diag,"no_current_contact");return {}
 var path:Dictionary=g._search(a.pos,contacts)
 if path.is_empty() or path.goal not in allowed or path.cells.any(func(c):return c in mask or not g._visible(0,c)):
  bump(diag,"native_contact_or_path");return {}
 var extra:Dictionary={}
 for c:Vector2i in mask:extra[c]=true
 if not g._preview_barracks_routes_survive(g.players[0].entry,0,extra) or not g._preview_barracks_path_exists(a.pos,[path.goal],extra):
  bump(diag,"native_connectivity");return {}
 return {"plot":center,"mask":mask,"goal":path.goal,"contacts":contacts,"path":path.cells}
func query_flyover(h:Node3D,id:int,center:Vector2i)->Array:
 var origin:Vector3=v.where(center)
 var roof:=h.get_node("WeatheredRoof") as MeshInstance3D
 var roof_center:Vector3=roof.mesh.get_aabb().get_center()
 var answer:Array=[]
 # Real native camera pan calls; no camera matrix/selection/model injection.
 for offset:Vector3 in [Vector3.ZERO,Vector3(2.4,0.,-2.4),Vector3(-2.4,0.,2.4)]:
  v.pan(origin+offset-v.focus)
  var ray:Vector3=-v.camera.global_transform.basis.z
  var targets:Array=[origin,roof.to_global(roof_center),roof.to_global(roof_center+Vector3(.50,0.,0.)),roof.to_global(roof_center-Vector3(.50,0.,0.))]
  var queries:Array=[]
  for target:Vector3 in targets:
   var screen:Vector2=v.camera.unproject_position(target)
   var ground:Vector3=v.ground_on_screen(screen)
   queries.append({"target":xyz(target),"ground":xyz(ground),"native_query_hit":TownArt.hit(h,ground,ray),"native_facility":v.facility_at(ground,ray),"screen":[screen.x,screen.y]})
  answer.append({"camera":xyz(v.camera.position),"focus":xyz(v.focus),"queries":queries})
 v.pan(origin-v.focus)
 return answer
func same_queries(a:Array,b:Array,id:int)->bool:
 if a.size()!=3 or b.size()!=3:return false
 for i:int in range(3):
  if a[i].queries.size()!=4 or b[i].queries.size()!=4:return false
  for j:int in range(4):
   var before:Dictionary=a[i].queries[j];var after:Dictionary=b[i].queries[j]
   if before.native_query_hit!=after.native_query_hit or before.native_facility!=after.native_facility:return false
   if j==0 and before.native_facility!=id:return false
   if j==1 and (not before.native_query_hit or before.native_facility!=id):return false
   for k:int in range(3):
    if absf(float(before.ground[k])-float(after.ground[k]))>.001:return false
 return true
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"real precise native 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v) and v.sim.market_enabled(),"real 4P native scope and market economy"):finish();return
 var g=v.sim
 const WORKER:=1
 var deposits:Array=[]
 g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,origin:int):
  if seat==0:deposits.append({"worker":id,"kind":kind,"amount":amount,"origin":origin,"tick":g.ticks}))
 e["opening"]={"bank":g.bank(0),"age":g.players[0].age,"tick":g.ticks}
 if not check(g.people.has(WORKER) and g.people[WORKER].kind=="worker" and g.people[WORKER].seat==0 and g.players[0].age==1,"original own living worker and AgeI"):finish();return
 var before:Array=g.bank(0)
 if not check(g.preview_open_barracks(0,WORKER,Vector2i(67,8)) and g.build_open(0,WORKER,"barracks",Vector2i(67,8)) and delta(before,g.bank(0))==g._building_spec("barracks").cost,"one genuine prior paid barracks from original bank"):finish();return
 for t:int in range(400):
  if g.sites[0].done:break
  g.advance_ticks(1)
 if not check(g.sites[0].done,"real barracks completed by ordinary ticks"):finish();return
 if not check(wait_bank(g,g.AGE2_COST,1000),"ordinary native economy affords AgeII"):finish();return
 before=g.bank(0)
 if not check(g.begin_age2(0) and delta(before,g.bank(0))==g.AGE2_COST,"genuine exact paid AgeII"):finish();return
 e["age2_payment"]={"before":before,"after":g.bank(0),"cost":g.AGE2_COST,"tick":g.ticks}
 g.advance_ticks(g.AGE2_TICKS-1)
 if not check(g.players[0].age==1,"not prematurely granted AgeII"):finish();return
 g.advance_ticks(1)
 if not check(g.players[0].age==2,"genuine fixed native AgeII timer completed"):finish();return
 var fee:Array=g._building_spec("market").cost
 if not check(fee==[0,90,25] and wait_bank(g,fee,1000),"ordinary natural bank affords actual market 90W25I"):finish();return
 e["income_before_market"]=deposits.duplicate(true)
 var a:Dictionary=g.people[WORKER]
 if not check(a.hp>0. and a.mode=="idle" and a.cargo==0 and g.market_count(0)==0,"genuine worker free and no prior market"):finish();return
 var centers:Array=g.map.area(g.players[0].entry,22)
 centers.sort_custom(func(x:Vector2i,y:Vector2i):return g.map.distance(x-a.pos)<g.map.distance(y-a.pos) if g.map.distance(x-a.pos)!=g.map.distance(y-a.pos) else (x.x<y.x if x.x!=y.x else x.y<y.y))
 var diag:Dictionary={};var chosen:Dictionary={};var scanned:=0
 for center:Vector2i in centers:
  if g.map.distance(center-g.players[0].entry)<8:continue
  scanned+=1
  chosen=candidate(g,a,center,diag)
  if not chosen.is_empty():break
 e["preflight"]={"tested":scanned,"rejections":diag}
 if not check(not chosen.is_empty(),"one actual dynamic legal/current native market candidate"):finish();return
 var center:Vector2i=chosen.plot
 var count:int=g.sites.size()
 before=g.bank(0)
 var accepted:bool=g.build_open(0,WORKER,"market",center)
 e["market_payment"]={"accepted":accepted,"before":before,"after":g.bank(0),"delta":delta(before,g.bank(0)),"fee":fee,"sites_before":count,"sites_after":g.sites.size(),"plot":xy(center),"expected_native_contact":xy(chosen.goal),"cells":chosen.mask.map(xy),"tick":g.ticks}
 print("R116_MARKET_PAYMENT_OBSERVED "+JSON.stringify(e.market_payment))
 if not check(accepted and g.sites.size()==count+1 and delta(before,g.bank(0))==fee,"single genuine market exact native debit"):
  if not accepted:check(g.sites.size()==count and g.bank(0)==before,"native refusal no charge or site")
  finish();return
 var site:Dictionary=g.sites[count]
 var native_id:int=count
 var start:int=g.ticks
 var prev:Vector2i=a.pos
 var remaining:float=site.remaining
 var bank:Array=g.bank(0)
 var violations:Array[String]=[]
 for t:int in range(450):
  if site.done:break
  g.advance_ticks(1)
  if g.map.distance(a.pos-prev)>1:violations.append("noncontiguous builder")
  if site.remaining<remaining-.00001 and (a.pos!=site.exit or a.pos not in chosen.contacts or remaining-site.remaining>g.DT+.00001):violations.append("work remote or abnormal rate")
  if site.owner!=0 or site.pos!=center or site.builder!=WORKER or g.sites.size()!=count+1:violations.append("site identity")
  var next:Array=g.bank(0)
  if range(3).any(func(k):return next[k]<bank[k]):violations.append("duplicate native debit")
  bank=next;prev=a.pos;remaining=site.remaining
 e["construction"]={"done":site.done,"remaining":site.remaining,"ticks":g.ticks-start,"violations":violations,"bank":bank,"hp":site.hp,"exit":xy(site.exit)}
 if not check(violations.is_empty() and site.done and site.remaining<=.00001 and site.hp>0. and g.market_count(0)==1 and g.site_footprint("market",center)==chosen.mask,"same real paid market completed with exact 21 cells and no duplicate debit"):finish();return
 var stable:=state(g)
 v.pan(v.where(center)-v.focus)
 # First actual presentation refresh creates the existing native paid
 # market; R114 lazy helper may prepare one source only this frame.
 v.refresh(0.)
 if not check(state(g)==stable and v.facilities.has(native_id),"actual existing native completed market view, state unchanged"):finish();return
 var h:Node3D=v.facilities[native_id].model
 if not check(is_instance_valid(h) and h.name=="GrandPaidMarket" and h.is_visible_in_tree(),"real old paid-market root current visible"):finish();return
 var old:=h.get_node_or_null("MasonryAndOpenMarket") as MeshInstance3D
 var roof:=h.get_node_or_null("WeatheredRoof") as MeshInstance3D
 if not check(is_instance_valid(old) and is_instance_valid(roof) and old.layers!=0 and old.visible and roof.is_visible_in_tree(),"old native market front and roof baseline rendered before candidate"):finish();return
 var old_mesh:=old.mesh;var roof_mesh:=roof.mesh;var old_transform:=old.transform;var roof_transform:=roof.transform
 var original_query:=TownArt.meshes(h).duplicate()
 var old_layer:int=old.layers;var old_shadow:int=old.cast_shadow
 var before_fly:=query_flyover(h,native_id,center)
 e["flyover_before"]=before_fly
 var after_art:Dictionary={}
 for k:int in range(12):
  await process_frame
  v.refresh(0.)
  if not check(state(g)==stable,"native model unchanged during distinct presentation frame"):finish();return
  after_art=v.r114_authored_market_receipt()
  if after_art.actual_merchant_geometry or not after_art.reason.is_empty():break
 e["actual_art_before_reset"]=after_art
 if not check(after_art.get("actual_merchant_geometry",false) and not after_art.get("hd_quality_ready",true),"real current authored market visual with explicit unqualified 1K material status: "+str(after_art.get("reason",""))):finish();return
 var actual:Array=after_art.actual_markets.filter(func(row):return row.site==native_id)
 if not check(actual.size()==1 and actual[0].actual_native_cells==21 and actual[0].actual_query_mesh_preserved and actual[0].actual_merchant_rows.size()==2,"real actual paid market exactly two authored source meshes and 21 native cells"):finish();return
 var seen:Dictionary={}
 for row:Dictionary in actual[0].actual_merchant_rows:
  if not check(PIN.has(row.role) and PIN[row.role].tri==row.triangles and PIN[row.role].sha==row.converted_source_sha256 and row.diffuse_pixels==[1024,1024] and row.normal_pixels==[512,512] and row.orm_pixels==[256,256],"actual current matching original atlas and geometry "+str(row.role)):finish();return
  seen[row.role]=true
 if not check(seen.size()==2 and old.mesh==old_mesh and old.transform==old_transform and old.visible and old.layers==0 and roof.mesh==roof_mesh and roof.transform==roof_transform and roof.is_visible_in_tree() and TownArt.meshes(h)==original_query,"actual same old query mesh/roof/pose with old front render retired"):finish();return
 var after_fly:=query_flyover(h,native_id,center)
 e["flyover_after"]=after_fly
 if not check(same_queries(before_fly,after_fly,native_id) and state(g)==stable,"native fixed-camera pan flyover query and facility selection unchanged"):finish();return
 # Distinct semantic-material phase on the SAME actual completed market.
 # Capture original actual R114 atlas objects, meshes and local visible
 # geometry before the candidate has loaded or changed the prior visual.
 var baseline:Dictionary=v.r114_authored_market.rows.get(h.get_instance_id(),{})
 if not check(not baseline.is_empty() and baseline.stalls.size()==2,"exact actual R114 current merchant source baseline"):finish();return
 var prior:Dictionary={}
 for p:Dictionary in baseline.stalls:
  var pm:=p.node.get_active_material(0) as BaseMaterial3D
  if not check(is_instance_valid(p.node) and p.node.is_visible_in_tree() and pm!=null and pm.albedo_texture==p.diffuse and pm.normal_texture==p.normal,"prior exact current merchant atlas baseline"):finish();return
  prior[p.source_sha]={"node":p.node,"mesh":p.node.mesh,"material":pm,"diff":p.diffuse,"normal":p.normal,"arm":p.orm,"pose":p.node.global_transform,"bounds":p.bounds}
 e["r114_native_material_baseline"]=[]
 for key:String in prior:
  var old_row:Dictionary=prior[key]
  e.r114_native_material_baseline.append({"source_sha256":key,"material_id":str(old_row.material.get_instance_id()),"atlas_ids":[str(old_row.diff.get_instance_id()),str(old_row.normal.get_instance_id()),str(old_row.arm.get_instance_id())]})
 var hd:Dictionary={}
 var progress:Array=[]
 var last_progress:=""
 for k:int in range(40):
  await process_frame
  v.refresh(0.)
  if not check(state(g)==stable,"native model unchanged during separate semantic asset/material frame"):finish();return
  hd=v.r116_market_hd_receipt()
  var now_progress:=JSON.stringify({"packs":hd.loaded_packs,"maps":hd.loaded_shared_maps,"hold":hd.source_hold,"market_holds":hd.market_holds,"actual":hd.actual_merchant_geometry})
  if now_progress!=last_progress:
   progress.append({"frame":k+1,"state":now_progress})
   print("R116_MARKET_HD_STAGE "+now_progress)
   last_progress=now_progress
  if hd.actual_merchant_geometry or not hd.source_hold.is_empty() or not hd.market_holds.is_empty():break
 e["semantic_load_progress"]=progress;e["actual_semantic_hd_before_reset"]=hd
 if not check(hd.get("actual_merchant_geometry",false) and hd.get("actual_structural_wood_2k_bound",false) and hd.get("actual_fabric_2k_weave_detail_bound",false) and not hd.get("hd_quality_ready",true),"actual current distinct semantic material binding; no raster/full2K claim: "+str(hd.get("source_hold",""))+" "+str(hd.get("market_holds",{}))):
  # HOLD must leave the actual original R114 market visible, no partial
  # shader or source replacement on current playable paid market.
  check(v.r114_authored_market_receipt().actual_merchant_geometry and state(g)==stable,"held semantic source retains whole real R114 market fallback")
  finish();return
 var hd_rows:Array=hd.actual_markets.filter(func(row):return row.site==native_id)
 if not check(hd_rows.size()==1 and hd_rows[0].actual_native_cells==21 and hd_rows[0].actual_original_query_and_roof_preserved and hd_rows[0].actual_stalls.size()==2,"actual current semantic stalls on exact original native 21-cell market"):finish();return
 var active:Dictionary=v.r116_market_hd.rows.get(h.get_instance_id(),{})
 if not check(not active.is_empty() and is_instance_valid(active.group) and active.group.is_visible_in_tree() and active.stalls.size()==2,"actual live semantic node group"):finish();return
 var textures:Dictionary=v.r116_market_hd.textures
 for key:String in MAPS:
  var tex:Texture2D=textures.get(key)
  var expected:Dictionary={"wood_diff":v.r82_native_architecture.textures.get("timber_diff"),"wood_normal":v.r82_native_architecture.textures.get("timber_normal"),"wood_arm":v.r82_native_architecture.textures.get("timber_arm"),"linen_diff":v.r83_worker_detail.cloth_textures.get("diff"),"linen_normal":v.r83_worker_detail.cloth_textures.get("normal")}
  if not check(tex!=null and tex==expected[key] and Vector2i(tex.get_width(),tex.get_height())==MAPS[key][1] and tex.resource_name.contains(MAPS[key][0]),"actual exact shared original source texture "+key):finish();return
 var totals:Dictionary={"wood":0,"fabric":0,"retained":0}
 var roles_readback:Array=[]
 var donor_seen:Dictionary={}
 for p:Dictionary in active.stalls:
  if not check(HD_PIN.has(p.source_sha) and not donor_seen.has(p.source_sha),"exact distinct original semantic donor source identity"):finish();return
  donor_seen[p.source_sha]=true
  var pin:Dictionary=HD_PIN[p.source_sha]
  var original:Dictionary=prior.get(pin.old,{})
  var m:=p.node as MeshInstance3D
  if not check(not original.is_empty() and is_instance_valid(m) and m.is_visible_in_tree() and m.mesh.get_surface_count()==3 and p.prior_node==original.node and not original.node.visible and original.node.mesh==original.mesh and m.global_transform.is_equal_approx(original.pose) and p.bounds.position.distance_to(original.bounds.position)<.004 and p.bounds.end.distance_to(original.bounds.end)<.004,"actual exact old/new merchant shape pose and original donor only visually retired"):finish();return
  var seen_surface:Dictionary={}
  for row:Dictionary in p.surfaces:
   if not check(pin.roles.has(row.role) and not seen_surface.has(row.role) and row.kind==pin.roles[row.role][1],"actual semantic material role "+str(row.role)):finish();return
   seen_surface[row.role]=true
   var slot:int=row.slot
   var tri:int=int(m.mesh.surface_get_array_index_len(slot)/3)
   var mat:=m.get_active_material(slot)
   if not check(tri==pin.roles[row.role][0] and tri==row.triangles and m.mesh.surface_get_material(slot).resource_name==row.role and mat==row.material,"actual exact semantic source triangle role "+str(row.role)):finish();return
   totals[row.kind]+=tri
   var uv2_error:Variant=null
   if row.kind=="retained":
    var old_mat:=mat as BaseMaterial3D
    if not check(old_mat!=null and old_mat==original.material and old_mat.albedo_texture==original.diff and old_mat.normal_texture==original.normal and row.arm==original.arm,"actual original unmodified goods/rail material identity"):finish();return
   else:
    var sm:=mat as ShaderMaterial
    var mode:int=0 if row.kind=="wood" else 1
    var dk:="wood_diff" if row.kind=="wood" else "linen_diff"
    var nk:="wood_normal" if row.kind=="wood" else "linen_normal"
    if not check(sm!=null and sm.shader!=null and sm.shader.code.sha256_text()==SHADER_SHA and sm.get_shader_parameter("material_mode")==mode and sm.get_shader_parameter("original_colour")==original.diff and sm.get_shader_parameter("original_normal")==original.normal and sm.get_shader_parameter("original_arm")==original.arm and sm.get_shader_parameter("actual_detail_colour")==textures[dk] and sm.get_shader_parameter("actual_detail_normal")==textures[nk] and sm.get_shader_parameter("actual_wood_arm")==textures.wood_arm,"actual bound source shader exact current material and original stripe/dye pattern textures"):finish();return
    var arr:Array=m.mesh.surface_get_arrays(slot)
    var uv0=arr[Mesh.ARRAY_TEX_UV];var uv2=arr[Mesh.ARRAY_TEX_UV2]
    if not check(uv0!=null and uv2!=null and uv0.size()>0 and uv0.size()==uv2.size() and arr[Mesh.ARRAY_COLOR]!=null and arr[Mesh.ARRAY_COLOR].size()==uv0.size(),"actual original UV0 / vertex dyes and exact new UV2 array"):finish();return
    var max_error:=0.
    for i:int in range(uv0.size()):max_error=maxf(max_error,uv2[i].distance_to(uv0[i]*(1024./700.)))
    if not check(max_error<=.0015,"actual exact positive isotropic new UV2 source relation"):finish();return
    uv2_error=max_error
   roles_readback.append({"source_sha256":p.source_sha,"role":row.role,"kind":row.kind,"triangles":tri,"material_id":str(mat.get_instance_id()),"old_material_id":str(original.material.get_instance_id()),"actual_exact_old_material":mat==original.material,"actual_uv2_max_delta":uv2_error})
  if not check(seen_surface.size()==3,"actual exact all three semantic roles"):finish();return
 e["actual_semantic_direct_roles"]=roles_readback;e["semantic_totals"]=totals
 if not check(totals=={"wood":446,"fabric":5036,"retained":3648} and donor_seen.size()==2 and old.mesh==old_mesh and old.transform==old_transform and old.visible and old.layers==0 and roof.mesh==roof_mesh and roof.transform==roof_transform and TownArt.meshes(h)==original_query and state(g)==stable,"actual 446 wood,5036 fabric,3608 goods+40 rail, original market query/roof/model exact"):finish();return
 var hd_fly:=query_flyover(h,native_id,center)
 e["flyover_semantic_hd"]=hd_fly
 if not check(same_queries(before_fly,hd_fly,native_id) and state(g)==stable,"actual same native query and facility hit through three camera flyovers"):finish();return
 # Reset new visual only, prove the EXACT prior original R114 donor shows
 # and restores original active material objects; then reset R114 normally.
 v.r116_market_hd.reset()
 for key:String in prior:
  var original:Dictionary=prior[key]
  if not check(is_instance_valid(original.node) and original.node.is_visible_in_tree() and original.node.mesh==original.mesh and original.node.get_active_material(0)==original.material,"semantic reset restores exact previous actual R114 merchant material"):finish();return
 if not check(v.r114_authored_market_receipt().actual_merchant_geometry and not v.r116_market_hd_receipt().actual_merchant_geometry and old.mesh==old_mesh and roof.mesh==roof_mesh and TownArt.meshes(h)==original_query and state(g)==stable,"actual semantic reset retains whole original real paid market and model"):finish();return
 e["actual_semantic_reset"]=true
 # Exact reset closes the visual layer only; preserve old actual query and
 # original visible render state. Do not call refresh after this, which
 # would legitimately re-mount the candidate.
 v.r114_authored_market.reset()
 if not check(old.layers==old_layer and old.cast_shadow==old_shadow and old.mesh==old_mesh and roof.mesh==roof_mesh and TownArt.meshes(h)==original_query and state(g)==stable,"actual exact old visual reset and original model/query unchanged"):finish();return
 e["actual_visual_reset"]=true
 finish()
