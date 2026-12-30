extends SceneTree
## One bounded actual native paid market. No direct grants, state/position
## injection, fake site or renderer screenshot; source-only until run.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const TownArt=preload("res://frontier_stronghold_town_art.gd")
const PIN={"awning_stall_0":{"tri":4546,"sha":"b57853d577b3cef1a48f156a9587b6a55520136fd1c04114bf64a49abe6c02f1"},"cloth_stall_0":{"tri":4584,"sha":"57cfbc763c3215f3fbaebc9f45f338aa42b590970d9aab490a22d4289ab7f942"}}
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
 e.merge({"schema":"vc-r114-native-paid-market/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"physical_phone":false,"hd_quality_ready":false,"public":false})
 print("R114_NATIVE_PAID_MARKET_PROOF "+JSON.stringify(e))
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
 print("R114_MARKET_PAYMENT_OBSERVED "+JSON.stringify(e.market_payment))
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
 # Exact reset closes the visual layer only; preserve old actual query and
 # original visible render state. Do not call refresh after this, which
 # would legitimately re-mount the candidate.
 v.r114_authored_market.reset()
 if not check(old.layers==old_layer and old.cast_shadow==old_shadow and old.mesh==old_mesh and roof.mesh==roof_mesh and TownArt.meshes(h)==original_query and state(g)==stable,"actual exact old visual reset and original model/query unchanged"):finish();return
 e["actual_visual_reset"]=true
 finish()
