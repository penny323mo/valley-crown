extends SceneTree
## Exact R125 independent ground-only diagnostic; invokes actual entry
## mount used by ordinary Web native-only observer, no gameplay replay.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const BASE="4d39cb111700ebec276c1e2b43507572f0cfe843548fa5410e1ca0ec14d853f9"
const FINAL="0c0bad0630f282aa9590ddc8fe1b913f5d198da714cee7e10fcfc6769e2f06c9"
const DIFF=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79"]
const NORMAL=["df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func chk(ok:bool,label:String):
 if not ok:failures.append(label);printerr("FAIL ",label)
func finish():
 evidence.merge({"schema":"vc-r126-native-ground-diagnostic/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"phone":false,"public":false})
 print("R126_NATIVE_GROUND_DIAGNOSTIC "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func native_state()->Dictionary:
 var g=v.sim
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks,"sight_now":v.sight_now.duplicate(),"sight_then":v.sight_then.duplicate()}
func tex(t:Variant)->Dictionary:
 if not t is Texture2D:return {"null":t==null,"type":type_string(typeof(t))}
 return {"w":t.get_width(),"h":t.get_height(),"name":t.resource_name,"path":t.resource_path}
func snapshot()->Dictionary:
 var r:Dictionary=v.r70_native_hd_receipt()
 var env:Dictionary=v.r82_native_environment_receipt()
 var n:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 var land=v.product_landscape
 var valid:=is_instance_valid(land)
 var out={"scope":Scope.active_view(v),"path":v.get_script().resource_path,"seat":v.seat,"staff":v.staff_overview,"count":v.sim.players.size(),"hex":v.sim.map.hex,"width":v.sim.map.width,"tick":v.sim.ticks,"land_valid":valid,"land_attempted":v.r53_landscape_attempted,"ground_valid":n!=null,"ground_receipt":r,"normal_bound":env.actual_normal_maps_bound,"normal_pixels":env.normal_source_pixels,"normal_sha":env.normal_source_sha256,"normal_error":env.ground_error,"photo_profile":env.ground_photo_response_profile,"boundary_profile":env.ground_boundary_profile}
 if n==null or not n.material_override is ShaderMaterial:return out
 var m:=n.material_override as ShaderMaterial
 out["shader_sha"]=m.shader.code.sha256_text() if m.shader!=null else ""
 out["booleans"]={}
 for k:String in ["water","decor","district_contact_enabled","district_landscape","realm_meadow_photo","r82_native_detail","r98_natural_landscape"]:
  out.booleans[k]=m.get_shader_parameter(k)
 out["textures"]={}
 for k:String in ["meadow_photo","track_photo","r82_leaf_normal","r82_track_normal","town_pavers","sight_cells","paid_court_atlas","paid_court_authority","timber_gate_mask","timber_gate_authority"]:
  out.textures[k]=tex(m.get_shader_parameter(k))
 out["identities"]={"sight":m.get_shader_parameter("sight_cells")==v.sight_texture,"meadow":m.get_shader_parameter("meadow_photo")==v.r70_native_hd.textures.get("meadow_diff"),"track":m.get_shader_parameter("track_photo")==v.r70_native_hd.textures.get("earth_diff"),"normal_meadow":m.get_shader_parameter("r82_leaf_normal")==v.r82_environment.normals.get("r82_leaf_normal"),"normal_track":m.get_shader_parameter("r82_track_normal")==v.r82_environment.normals.get("r82_track_normal")}
 if valid:
  out["land_state"]={"same_material":land.material==m,"same_layout":land.layout==v.sim.map,"has_signature":land.has_signature,"apron_initialized":land.apron_initialized,"uploads":land.uploads,"authority_uploads":land.authority_uploads,"apron_uploads":land.apron_uploads,"failure":land.failure}
  out.identities.merge({"paid_atlas":m.get_shader_parameter("paid_court_atlas")==land.texture,"paid_authority":m.get_shader_parameter("paid_court_authority")==land.authority,"timber_atlas":m.get_shader_parameter("timber_gate_mask")==land.apron_texture,"timber_authority":m.get_shader_parameter("timber_gate_authority")==land.apron_authority})
 out["strict_r89_gate"]=not v.r89_courtyard._ground(v,Scope.active_view(v)).is_empty()
 return out
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not v.start_lab(4,true):chk(false,"actual native 4P opening");finish();return
 v.set_process(false)
 if not Scope.active_view(v):chk(false,"actual exact native route");finish();return
 v.sim.advance_ticks(26);v.refresh(0.)
 var stable:=native_state()
 var before:=snapshot()
 evidence["before"]=before
 print("R126_GROUND_PRE "+JSON.stringify(before))
 chk(before.shader_sha==BASE,"actual prior base shader")
 chk(not before.land_valid and not before.land_attempted,"actual absent prior Web-observer forecourt mount")
 chk(before.ground_receipt.native_ground_actual_bound and before.ground_receipt.ground_source_pixels==[2048,2048] and before.ground_receipt.ground_source_sha256==DIFF,"actual pre-mount exact 2K original ground diffuse")
 chk(before.normal_bound and before.normal_pixels==[2048,2048] and before.normal_sha==NORMAL,"actual pre-mount exact 2K normal source")
 var mounted:bool=v.r53_refresh_actual_landscape()
 var after:=snapshot()
 evidence["actual_mount_returned"]=mounted
 evidence["after"]=after
 print("R126_GROUND_POST "+JSON.stringify(after))
 chk(mounted,"actual ordinary native observer ground mount")
 chk(after.get("strict_r89_gate",false),"actual strict unmodified R89 current ground gate")
 chk(after.get("shader_sha","")==FINAL,"actual final exact R125 photo-forward shader")
 chk(after.ground_receipt.native_ground_actual_bound and after.ground_receipt.ground_source_pixels==[2048,2048] and after.ground_receipt.ground_source_sha256==DIFF,"actual final original 2K diffuse")
 chk(after.normal_bound and after.normal_pixels==[2048,2048] and after.normal_sha==NORMAL,"actual final original 2K normal")
 chk(after.photo_profile=="vc-r125-original-photo-forward/1" and after.boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual photo-forward and legal-decor source profiles")
 for k:String in ["sight","meadow","track","normal_meadow","normal_track","paid_atlas","paid_authority","timber_atlas","timber_authority"]:chk(after.get("identities",{}).get(k,false)==true,"actual final exact current identity "+k)
 for k:String in ["same_material","same_layout","has_signature","apron_initialized"]:chk(after.get("land_state",{}).get(k,false)==true,"actual final landscape "+k)
 for k:String in ["uploads","authority_uploads","apron_uploads"]:chk(after.get("land_state",{}).get(k,0)>=1,"actual final landscape "+k)
 chk(native_state()==stable,"actual model, occupied stock masks and fog unchanged")
 finish()
