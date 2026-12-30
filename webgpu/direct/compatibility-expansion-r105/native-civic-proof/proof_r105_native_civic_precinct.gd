extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
# Independently pinned genuine decoded GLB source geometry roles.
const HALL={"body_dark":56,"body_daub":1168,"body_dressed":2048,"body_ember":144,"body_glow":156,"body_iron":2016,"body_oak":7932,"body_plank":4028,"body_sack":392,"body_shingle":1012,"body_stone":1244,"body_wood":1628,"door_iron":372,"door_wood":20}
const TOWER={"body_dark":700,"body_dressed":3840,"body_glow":56,"body_iron":812,"body_slate":1106,"body_stone":2588,"body_wood":96,"door_L_iron":372,"door_L_wood":44,"door_R_iron":372,"door_R_wood":44}
const ROLE_MAP={"hall/body_daub":"daub","hall/body_dressed":"dressed","hall/body_oak":"timber","hall/body_plank":"timber","hall/body_shingle":"shingle","hall/body_stone":"stone","hall/body_wood":"timber","hall/door_wood":"timber","tower/body_dressed":"dressed","tower/body_slate":"roof","tower/body_stone":"stone","tower/body_wood":"timber","tower/door_L_wood":"timber","tower/door_R_wood":"timber"}
const DIFF_PINS={"daub":"194545715b5c03e8715cbedf2f3ae9de164789ad7eb6c7a74a640f6483b0a89d","dressed":"63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","timber":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","shingle":"fc1b571ae1f0a09bc10432f2bca1db954330162aaedcbffe4a63a6fefb687d29","stone":"de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041","roof":"5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4"}
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 if is_instance_valid(v) and Scope.active_view(v):
  evidence["helper_final_receipt"]=v.r102_private_civic.receipt(v)
  evidence["helper_reason"]=v.r102_private_civic.reason
  evidence["helper_attempted"]=v.r102_private_civic.attempted
  evidence["helper_exact_source_texture_keys"]=v.r102_private_civic.new_assets.keys()
  evidence["prior_castle_architecture_receipt"]=v.r82_native_architecture.receipt(v)
  evidence["native_model_tick"]=v.sim.ticks
 evidence.merge({"schema":"vc-r105-private-native-civic-actual/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_raster":false,"phone":false,"public":false,"release_qualified":false})
 print("R105_PRIVATE_NATIVE_CIVIC_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func state()->Dictionary:
 return {"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"stock_mask":v.sim.map.stock_mask.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(),"cells":v.sim.civic_keep_footprint(v.seat).duplicate(),"tick":v.sim.ticks}
func refresh_still()->bool:
 var before:=state()
 v.refresh(0.)
 return check(state()==before,"art refresh leaves native stock/actors/bank/sites/occupied cells/tick exact")
func query(m:MeshInstance3D)->Dictionary:
 var cell:Vector2i=v.sim.players[v.seat].keep
 var ground:Vector3=v.where(cell)
 var ray:Vector3=-v.camera.global_transform.basis.z
 return {"hit":v.stronghold_at(cell,ground,ray),"precinct":Precinct.ray_hit(v.keep_views[v.seat],ground,ray),"mesh":m.mesh.get_instance_id(),"node":m.get_instance_id(),"transform":str(m.global_transform),"layers":m.layers,"shadow":int(m.cast_shadow),"cell_count":v.sim.civic_keep_footprint(v.seat).size()}
func _check_geometry(group:Node3D)->bool:
 var total:int=0
 var actual:Array=[]
 for kind:String in ["hall","tower"]:
  var tree:=group.get_node_or_null("CivicHall" if kind=="hall" else "CivicTower") as Node3D
  var expect:Dictionary=HALL if kind=="hall" else TOWER
  if not check(tree!=null,"actual authored subtree "+kind):return false
  var seen:Dictionary={}
  if not check(tree.find_child("sign",true,false)==null,"no tavern commerce sign subtree"):return false
  for n:MeshInstance3D in tree.find_children("*","MeshInstance3D",true,false):
   var key:=String(n.name)
   if not check(expect.has(key) and not seen.has(key) and n.layers!=0 and n.is_visible_in_tree() and n.mesh!=null and n.mesh.get_surface_count()==1,"visible exact authored mesh "+kind+"/"+key):return false
   var arrays:Array=n.mesh.surface_get_arrays(0)
   if not check(arrays[Mesh.ARRAY_INDEX]!=null and arrays[Mesh.ARRAY_INDEX].size()==int(expect[key])*3,"actual indexed geometry "+kind+"/"+key):return false
   seen[key]=true;total+=int(expect[key])
   actual.append({"kind":kind,"node":key,"triangles":expect[key],"layers":n.layers})
  if not check(seen.size()==expect.size(),"all unique actual source role meshes "+kind):return false
 evidence["actual_meshes"]=actual
 return check(actual.size()==25 and total==32246,"actual 25 authored 32246 triangles")
func _check_materials(h)->bool:
 var found:Dictionary={}
 var actual:Array=[]
 for row:Dictionary in h.rows:
  var key:String=row.kind+"/"+row.name
  if not check(ROLE_MAP.has(key) and not found.has(key) and row.band==ROLE_MAP[key],"actual named semantic material role "+key):return false
  var n:MeshInstance3D=row.mesh
  var m:=n.get_active_material(0) as StandardMaterial3D
  if not check(m!=null and m==row.material and n.layers!=0 and m.albedo_texture==row.diff and m.albedo_texture.get_width()==2048 and m.albedo_texture.get_height()==2048 and m.albedo_texture.resource_name.contains(String(DIFF_PINS[row.band])),"actual exact 2K source binding "+key):return false
  if row.band=="shingle":
   if not check(not m.normal_enabled and m.normal_texture==null and not m.ao_enabled and m.ao_texture==null and m.roughness_texture==null,"cedar actual diffuse only, matching aux honestly held"):return false
  else:
   if not check(m.normal_enabled and m.normal_texture==row.normal and m.normal_texture.get_width()==1024 and m.normal_texture.get_height()==1024 and m.ao_enabled and m.ao_texture==row.arm and m.roughness_texture==row.arm and m.ao_texture.get_width()==1024 and m.ao_texture.get_height()==1024 and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED,"actual matching 1K normal and ARM "+key):return false
  if not check(m.uv1_scale.x>0. and is_equal_approx(m.uv1_scale.x,row.uv_scale) and is_equal_approx(m.uv1_scale.y,row.uv_scale) and row.uv_before>0.,"actual measured UV scale "+key):return false
  found[key]=true
  actual.append({"role":key,"band":row.band,"diffuse":m.albedo_texture.resource_name,"normal":m.normal_texture.get_width() if m.normal_texture!=null else 0,"arm":m.ao_texture.get_width() if m.ao_texture!=null else 0,"uv_before":row.uv_before,"uv_scale":row.uv_scale})
 evidence["actual_materials"]=actual
 return check(found.size()==ROLE_MAP.size(),"all 14 exact named source texture roles")
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v),"exact current native scope"):finish();return
 if not check(v.r53_refresh_actual_landscape(),"actual native current district mount"):finish();return
 if not refresh_still():finish();return
 var old:=v.keep_views[v.seat].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not check(old!=null and old.layers==0 and v.r78_detailed_keep_receipt().original_visible_query_body_retained,"actual admitted native query and prior castle art"):finish();return
 var q0:=query(old)
 var donor:Node3D=v.r78_detailed_keep.donor
 var original_art:Dictionary={}
 for n:MeshInstance3D in donor.find_children("*","MeshInstance3D",true,false):
  original_art[n.name]={"node":n,"mesh":n.mesh,"pose":n.global_transform}
 if not check(q0.hit==v.seat and q0.precinct and q0.cell_count==81 and original_art.size()==8,"actual original query hit/81 cells/prior donor"):finish();return
 # Advance ordinary real simulation only once. Presentation checks occur
 # at a fixed later tick, not fabricated bank/people or forced helper bind.
 v.sim.advance_ticks(40)
 var stable:=state()
 var h=v.r102_private_civic
 var frames:=0
 for i:int in range(40):
  await process_frame
  frames+=1
  if not refresh_still():finish();return
  if h.attempted:break
 evidence["bounded_refresh_frames"]=frames
 var readback:Dictionary=h.receipt(v)
 evidence["actual_private_compound"]=readback
 if not check(readback.actual_view_active and readback.native_query_retained and readback.old_castle_art_hidden_only and not readback.release_qualified,"actual private compound binding: "+str(readback.reason)):finish();return
 if not _check_geometry(h.group) or not _check_materials(h):finish();return
 for record:Dictionary in original_art.values():
  var n:MeshInstance3D=record.node
  check(is_instance_valid(n) and n.mesh==record.mesh and n.global_transform==record.pose and n.layers==0 and n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,"prior castle geometry retained, hidden rendering only")
 check(query(old)==q0 and h.query==old and h.query_mesh==old.mesh and h.query_pose==old.global_transform,"original native query node mesh pose layer ray and cell count exact")
 evidence["original_query"]=q0
 var court:Dictionary=v.r89_courtyard.receipt(v,true)
 evidence["actual_court"]=court
 check(court.actual_current_retired_paving.any(func(r):return r.seat==0 and r.actual_legacy_square_hidden and r.actual_occupied_cells==81 and r.actual_original_query_body_retained),"actual native courtyard and retired square retained")
 var env:Dictionary=v.r82_native_environment_receipt()
 evidence["actual_environment"]=env
 check(env.actual_normal_maps_bound and env.normal_source_pixels==[2048,2048] and env.ground_material_profile=="vc-r95-original-photo-relief-2k/1" and env.ground_composition_profile=="vc-r98-coherent-native-landscape/1" and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual continuous 2K ground retained")
 check(env.native_authored_forest_pilot_enabled and not env.native_authored_forest_admitted and env.actual_active_grove_count>=1 and env.actual_active_grove_count<=2 and env.actual_leaf_mip_textures_bound,"actual mature forest pilot remains active")
 for rec:Dictionary in env.actual_current_groves:
  check(rec.triangles==37114 and rec.surface_count==6 and rec.species==["beech","beech","beech","beech","spruce"] and rec.source_color_grade_alpha_preserved,"actual mature forest geometry retained")
 check(state()==stable,"every model state field exact after presentation, at actual fixed later tick")
 evidence["native_state_unchanged_after_tick40"]=state()==stable
 finish()
