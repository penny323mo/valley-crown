extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Crop="res://frontier_r50_timber_reserved_contacts_candidate.gd"
const CobblePins={"diff":"cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc","normal":"f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b","arm":"933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a"}
const CobbleUniform={"diff":"town_pavers","normal":"town_pavers_normal","arm":"town_pavers_arm"}
var v
var fails:Array[String]=[]
var ev:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:fails.append(label);printerr("FAIL ",label)
 return ok
func finish():
 ev.merge({"schema":"vc-r108-private-native-hd-materials-actual/1","pass":fails.is_empty(),"failures":fails,"actual_native_method_only":true,"actual_raster":false,"phone":false,"public":false,"release_qualified":false})
 print("R108_NATIVE_MATERIALS_PROOF "+JSON.stringify(ev))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if fails.is_empty() else 1)
func state()->Dictionary:
 return {"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"stock_mask":v.sim.map.stock_mask.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(),"cells":v.sim.civic_keep_footprint(v.seat).duplicate(),"tick":v.sim.ticks}
func refresh_still()->bool:
 var before:=state()
 v.refresh(0.)
 return check(state()==before,"art refresh leaves exact native stock/actor/bank/sites/keep/tick unchanged")
func query(m:MeshInstance3D)->Dictionary:
 var cell:Vector2i=v.sim.players[v.seat].keep
 var ground:Vector3=v.where(cell)
 var ray:Vector3=-v.camera.global_transform.basis.z
 return {"hit":v.stronghold_at(cell,ground,ray),"precinct":Precinct.ray_hit(v.keep_views[v.seat],ground,ray),"mesh":m.mesh.get_instance_id(),"node":m.get_instance_id(),"transform":str(m.global_transform),"layers":m.layers,"shadow":int(m.cast_shadow),"cell_count":v.sim.civic_keep_footprint(v.seat).size()}
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual current native 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v),"exact current native scope") or not check(v.r53_refresh_actual_landscape(),"actual current district mount") or not refresh_still():finish();return
 var old:=v.keep_views[v.seat].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not check(old!=null and old.layers==0 and v.r78_detailed_keep_receipt().original_visible_query_body_retained,"actual original native query and mature castle art"):finish();return
 var q0:=query(old)
 var donor:Node3D=v.r78_detailed_keep.donor
 var former:Dictionary={}
 for n:MeshInstance3D in donor.find_children("*","MeshInstance3D",true,false):
  former[n.name]={"node":n,"mesh":n.mesh,"pose":n.global_transform}
 var wall:=v.keep_views[v.seat].get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
 if not check(q0.hit==v.seat and q0.precinct and q0.cell_count==81 and former.size()==8 and wall!=null and wall.mesh==Curtain.merged,"actual original query hit/81 cells/8 donor meshes/exact curtain"):finish();return
 var wmesh:Mesh=wall.mesh
 var wpose:=wall.global_transform
 var wshadow:=wall.cast_shadow
 v.sim.advance_ticks(40)
 var stable:=state()
 for i:int in range(40):
  await process_frame
  if not refresh_still():finish();return
  var env0:Dictionary=v.r82_native_environment_receipt()
  var architecture0:Dictionary=v.r82_native_architecture.receipt(v)
  var c0:Dictionary=v.r106_cobblestone.receipt(v)
  if env0.actual_active_grove_count>=2 and architecture0.current_onscreen_castle_roles.size()==3 and c0.actual_bound and v.r95_lead_roof.receipt(v).actual_bound:break
 var alt:Dictionary=v.r102_private_civic.receipt(v)
 ev["held_alternate"]=alt
 check(not alt.actual_view_active and not alt.normal_match_replacement_allowed and not is_instance_valid(v.r102_private_civic.group) and v.r102_private_civic.new_assets.is_empty() and not v.r102_private_civic.attempted,"rejected hall/tower not mounted or decoded in actual match")
 var castle:Dictionary=v.r78_detailed_keep_receipt()
 ev["actual_castle"]=castle
 check(castle.actual_visible_detail and castle.original_visible_query_body_retained and castle.source_triangles==15600 and castle.old_query_triangles==8570 and castle.native_2k_structural_slots.size()==1 and castle.native_2k_structural_slots[0].diffuse_pixels==2048,"actual mature source keep and original 2K stone")
 var ntri:int=0
 for record:Dictionary in former.values():
  var n:MeshInstance3D=record.node
  check(is_instance_valid(n) and n.mesh==record.mesh and n.global_transform==record.pose and n.layers!=0 and n.is_visible_in_tree(),"same authored current keep mesh and pose, rendered")
  ntri+=int(n.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3)
 check(ntri==15600 and query(old)==q0,"all exact actual castle triangles plus original native query unchanged")
 ev["original_query"]=q0
 check(wall.mesh==wmesh and wall.global_transform==wpose and wall.cast_shadow==wshadow and wall.is_visible_in_tree() and Curtain.triangle_count(wmesh)==2534,"actual original curtain mesh/pose/no-shadow unchanged")
 var wrows:Array=castle.actual_curtain_masonry
 check(wrows.size()==2,"actual two current 2K curtain surfaces "+str(castle.curtain_binding_error))
 for row:Dictionary in wrows:
  var slot:int=row.slot
  var m:=wall.get_active_material(slot) as StandardMaterial3D
  check(row.diffuse_pixels==2048 and row.normal_pixels==1024 and row.arm_pixels==1024 and row.mesh_triangles==2534 and m.albedo_texture==v.r70_native_hd.textures.get("fort_wall_diff") and m.normal_texture==v.r70_native_hd.textures.get("fort_wall_normal") and m.ao_texture==v.r70_native_hd.textures.get("fort_wall_arm") and m.roughness_texture==m.ao_texture and m.albedo_color.is_equal_approx(Color(.78,.81,.80) if slot==0 else Color(.91,.92,.88)),"actual current darker curtain exact texture/tint "+str(slot))
 var architecture:Dictionary=v.r82_native_architecture.receipt(v)
 ev["actual_architecture"]=architecture
 check(architecture.current_onscreen_castle_roles.size()==3,"actual castle dressed and timber roles retained")
 var roof:Dictionary=v.r95_lead_roof.receipt(v)
 ev["actual_roof"]=roof
 check(roof.actual_bound and roof.actual_diffuse_normal_arm_dims==[2048,256,256],"actual original lead role 2K/256 maps retained")
 var paver:Dictionary=v.r106_cobblestone.receipt(v)
 ev["actual_paver"]=paver
 check(paver.actual_bound and paver.same_material_shader_and_legal_masks and paver.actual_rows.size()==3,"actual same native ground 2K cobblestone and exact legal masks")
 for key:String in CobblePins:
  var row:Dictionary=paver.actual_rows.get(key,{})
  check(row.get("actual_pixels")==[2048,2048] and row.get("source_sha256")==CobblePins[key] and row.get("actual_uniform")==CobbleUniform[key],"actual original 2K source paver "+key)
 var court:Dictionary=v.r89_courtyard.receipt(v,true)
 ev["actual_court"]=court
 check(court.actual_current_retired_paving.any(func(r):return r.seat==0 and r.actual_legacy_square_hidden and r.actual_occupied_cells==81 and r.actual_original_query_body_retained and r.actual_existing_gate_stone_pixels==2048),"actual own courtyard remains exact legal 81 cells with current 2K stone")
 var env:Dictionary=v.r82_native_environment_receipt()
 ev["actual_environment"]=env
 check(env.actual_normal_maps_bound and env.normal_source_pixels==[2048,2048] and env.ground_material_profile=="vc-r95-original-photo-relief-2k/1" and env.ground_composition_profile=="vc-r98-coherent-native-landscape/1" and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual continuous legal 2K ground retained")
 check(env.native_authored_forest_pilot_enabled and not env.native_authored_forest_admitted and env.actual_active_grove_count==2 and env.actual_leaf_mip_textures_bound,"actual current mature forest pilot remains active")
 for rec:Dictionary in env.actual_current_groves:
  check(rec.triangles==37114 and rec.surface_count==6 and rec.species==["beech","beech","beech","beech","spruce"] and rec.source_color_grade_alpha_preserved,"actual mature forest geometry retained")
 check(env.actual_leaf_source_dimensions=={"spruce":2048,"beech":2048} and env.actual_hd_bark_mip_textures_bound and env.actual_bark_source_dimensions=={"spruce":[512,2048],"beech":[1024,2048]},"actual current genuine 2K leaves and native source-resolution bark")
 for rec:Dictionary in env.actual_current_groves:
  var groups:Dictionary=rec.actual_2k_surface_texture_groups
  check(groups.actual_all_bound and groups.leaf_groups=={"beech":2,"spruce":1} and groups.bark_groups=={"beech":1,"spruce":2},"all 6 actual currently mounted foliage groups are bound from source")
 check(env.actual_current_groves.any(func(x):return x.id==1) and env.actual_current_groves.any(func(x):return x.id==4),"actual current two own wood stocks 1/4")
 ev["native_state_unchanged_after_tick40"]=state()==stable
 check(ev.native_state_unchanged_after_tick40,"each model state field exact after actual later tick presentation")
 ev["paid_crop_source_sha256"]=FileAccess.get_sha256(Crop)
 check(ev.paid_crop_source_sha256=="cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6","actual exact independently qualified paid crop model source byte pin")
 finish()
