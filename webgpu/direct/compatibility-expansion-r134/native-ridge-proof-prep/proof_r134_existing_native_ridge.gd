extends SceneTree
## External actual native-only fixture. Not production source, no raster claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const MAX_SCOUT_TICKS=360
const GROUND_SHAS=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79","df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={"actual_raster":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"fixture_spawn":false}
func _initialize():call_deferred("run")
func xy(p:Vector2i)->Array:return [p.x,p.y]
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func state(g)->Dictionary:
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"solid":g.map.solid.duplicate(),"static":g.map.static_solid.duplicate(),"ridge":g.map.crossroads_ridges.duplicate(),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks}
func finish():
 evidence.merge({"schema":"vc-r134-actual-native-existing-blocked-ridge-proof/1","pass":failures.is_empty(),"failures":failures})
 print("R134_NATIVE_RIDGE_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func sorted_cells(d:Dictionary)->Array[Vector2i]:
 var cells:Array[Vector2i]=[]
 for c:Vector2i in d:cells.append(c)
 cells.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
 return cells
func visible_cells(g,cells:Array[Vector2i])->Array[Vector2i]:
 var out:Array[Vector2i]=[]
 for c:Vector2i in cells:
  if v.visible_now(c) and g._visible(0,c):out.append(c)
 return out
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native 4P start"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v) and v.session_seed==1,"actual exact R50 private seed1 scope"):finish();return
 var g=v.sim
 var m=g.map
 var mask:Dictionary=m.crossroads_ridges.duplicate()
 var cells:=sorted_cells(mask)
 var protected:Dictionary=m._crossroads_protected()
 var violations:Array=[]
 var packed:Array=[]
 for c:Vector2i in cells:
  packed.append(xy(c))
  if not bool(mask[c]) or m.can_walk(c) or g._free(c) or m.static_solid[m.index(c)]!=1 or protected.has(c) or m.artery_cells.has(c) or int(m.stock_cover.get(m.index(c),0))!=0 or m.district_cells.any(func(d):return d.has(c)) or m.seats.any(func(s):return s.entry==c or s.keep==c):
   violations.append(xy(c))
  for q:Vector2i in [Vector2i(c.x,-c.y),Vector2i(-c.x,c.y),Vector2i(c.y,c.x),Vector2i(-c.y,-c.x)]:
   if not mask.has(q):violations.append(xy(c))
 evidence["actual_selected_ridge_cells"]=packed
 evidence["actual_selected_ridge_row_sha256"]=JSON.stringify(packed).sha256_text()
 evidence["actual_protected_cells"]=protected.size()
 evidence["actual_mask_violations"]=violations
 if not check(cells.size()==1800 and violations.is_empty(),"actual original selected immutable 1800-cell D4 ridge and protected home/stock/artery/entry/flag/pockets"):finish();return
 g.advance_ticks(26);v.refresh(0.)
 var visible:=visible_cells(g,cells)
 evidence["opening_current_visible_ridge_cells"]=visible.size()
 if visible.is_empty():
  # Ordinary initial military scout (real built-in spear/bow; no invented scout unit).
  var actor_id:int=-1
  for id:int in g.players[0].troop_ids:
   var a:Dictionary=g.people.get(id,{})
   if not a.is_empty() and a.seat==0 and a.hp>0. and a.mode=="idle" and a.cargo==0:actor_id=id;break
  if not check(actor_id>=0,"actual own idle opening troop for ordinary scout"):finish();return
  var a:Dictionary=g.people[actor_id]
  var steps:PackedInt32Array=m.distances_from(a.pos)
  var best:=Vector2i.ZERO
  var best_distance:int=2147483647
  for c:Vector2i in cells:
   for dir:Vector2i in m.SQUARE_DIRS:
    var q:Vector2i=c+dir
    if mask.has(q) or not g._free(q):continue
    var d:int=steps[m.index(q)]
    if d<0 or d>=best_distance or q==a.pos:continue
    best=q;best_distance=d
  evidence["ordinary_scout"]={"actor":actor_id,"kind":a.kind,"start":xy(a.pos),"target":xy(best),"actual_map_path_cells":best_distance,"order_accepted":false,"maximum_ticks":MAX_SCOUT_TICKS}
  if not check(best_distance<2147483647 and g.order_move(0,actor_id,best),"single ordinary current own troop legal terrain order accepted"):finish();return
  evidence["ordinary_scout"]["order_accepted"]=true
  var start_tick:int=g.ticks
  while visible.is_empty() and g.ticks-start_tick<MAX_SCOUT_TICKS:
   var before_tick:int=g.ticks
   g.advance_ticks(8);v.refresh(0.);await process_frame
   visible=visible_cells(g,cells)
   if g.ticks==before_tick:break
  evidence["ordinary_scout"]["actual_elapsed_ticks"]=g.ticks-start_tick
  evidence["ordinary_scout"]["actual_actor_end"]=xy(g.people[actor_id].pos)
  evidence["ordinary_scout"]["actual_cells_current_after_real_move"]=visible.size()
 if not check(not visible.is_empty(),"HOLD current actual native ridge not visible from opening/one ordinary scout move"):finish();return
 var target:Vector2i=visible[0]
 var stable:Dictionary=state(g)
 var sight_now:PackedByteArray=v.sight_now.duplicate()
 var sight_then:PackedByteArray=v.sight_then.duplicate()
 v.pan(v.where(target)-v.focus)
 var receipt:Dictionary={}
 for k:int in range(12):
  await process_frame;v.refresh(0.)
  if not check(state(g)==stable and v.sight_now==sight_now and v.sight_then==sight_then,"actual native model/fog unchanged by camera and ridge art"):finish();return
  receipt=v.r134_ridges.receipt(v)
  if receipt.actual_current_ridge_bound or not v.r134_ridges.r134_error.is_empty():break
 evidence["actual_ridge_receipt"]=receipt
 evidence["actual_camera_target"]=xy(target)
 if not check(receipt.get("actual_current_ridge_bound",false) and receipt.get("actual_source_2k_shared",false) and receipt.get("actual_source_sha256",[])==GROUND_SHAS and receipt.get("actual_source_dimensions",[])==[2048,2048],"actual genuine 2K shared material ridge mounted: "+str(receipt.get("reason",""))):finish();return
 var h=v.r134_ridges
 var node:MeshInstance3D=h.node
 var geom:Dictionary=receipt.actual_geometry
 var query:Dictionary=receipt.actual_query_projection
 var arr:Array=node.mesh.surface_get_arrays(0)
 if not check(is_instance_valid(node) and node.is_visible_in_tree() and node.get_parent()==v.world and node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and h.mask==mask and h.layout==m and geom.cells==1800 and geom.triangles==7200 and node.mesh.get_surface_count()==1 and arr[Mesh.ARRAY_INDEX].size()==21600 and query.actual_valid and query.actual_native_projected_triangles==7200 and query.native_affine_max_error_m<=.002,"actual native mesh all projected triangles confined to immutable ridge mask"):finish();return
 var unexpected:int=0
 var actual_visible:int=0
 var mask_bytes:PackedByteArray=h.authority_bytes
 for i:int in range(m.width*m.width):
  var c:Vector2i=m.decode(i)
  var expected:bool=mask.has(c) and v.visible_now(c) and g._visible(0,c)
  if expected:actual_visible+=1
  if (mask_bytes[i]==255)!=expected:unexpected+=1
 evidence["actual_authority"]={"visible_cells":actual_visible,"payload_mismatches":unexpected,"material_uses_exact_authority_texture":h.material.get_shader_parameter("visible_cells")==h.authority}
 if not check(unexpected==0 and actual_visible==receipt.actual_current_cells and actual_visible>0 and h.material.get_shader_parameter("visible_cells")==h.authority,"all actual ridge cells current only by both fog authorities"):finish();return
 var p:Vector3=v.where(target)
 var screen:Vector2=v.camera.unproject_position(p)
 var original_ground:Vector3=v.ground_on_screen(screen)
 evidence["actual_native_projection"]={"world":[p.x,p.y,p.z],"screen":[screen.x,screen.y],"ground_error_m":p.distance_to(original_ground),"actual_cell":xy(v.cell_at(original_ground))}
 if not check(v.get_viewport().get_visible_rect().has_point(screen) and p.distance_to(original_ground)<.002 and v.cell_at(original_ground)==target,"actual native original ground query in current viewport maps to blocked cell"):finish();return
 var troop:int=g.players[0].troop_ids[0]
 var worker:int=g.players[0].worker_ids[0]
 var before_reject:Dictionary=state(g)
 var blocked_move:bool=g.order_move(0,troop,target)
 var blocked_build:bool=g.build_open(0,worker,"housing",target)
 evidence["actual_blocked_order"]={"target":xy(target),"move_accepted":blocked_move,"build_accepted":blocked_build,"state_unchanged":state(g)==before_reject}
 if not check(not blocked_move and not blocked_build and state(g)==before_reject,"existing native direct movement and paid build reject real blocked cell with no payment/mutation"):finish();return
 h.reset()
 if not check(not is_instance_valid(h.node) and not node.visible and state(g)==before_reject and v.sight_now==sight_now and v.sight_then==sight_then and not h.receipt(v).actual_current_ridge_bound,"actual reset retires visual only and preserves native authority/mask/query"):finish();return
 evidence["actual_reset"]=true
 finish()
