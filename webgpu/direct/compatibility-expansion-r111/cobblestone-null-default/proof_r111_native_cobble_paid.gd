extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PIN={"diff":"cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc","normal":"f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b","arm":"933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a"}
const UNIFORM={"diff":"town_pavers","normal":"town_pavers_normal","arm":"town_pavers_arm"}
const SHADER_A="e7601c459af25c83cb813ef71f360ab641a4db5c18aef99c504bb8e97407f09d"
const SHADER_B="d7de2efd0233b43754741c7c28cde36613cac5831e4e9b6caaef9e65d91416e0"
var v
var failures:Array[String]=[]
var e:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func default_false(raw:Variant)->bool:
 return raw==null or (typeof(raw)==TYPE_BOOL and raw==false)
func same_variant_value(a:Variant,b:Variant)->bool:
 return typeof(a)==typeof(b) and a==b
func state()->Dictionary:
 return {"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"stock_mask":v.sim.map.stock_mask.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat).duplicate(),"cells":v.sim.civic_keep_footprint(v.seat).duplicate(),"tick":v.sim.ticks}
func finish():
 if is_instance_valid(v) and Scope.active_view(v):
  e["final_helper"]=v.r106_cobblestone.receipt(v)
 e.merge({"schema":"vc-r111-native-cobble-paid-route-proof/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_raster":false,"physical_phone":false,"public":false})
 print("R111_NATIVE_COBBLE_PAID_PROOF "+JSON.stringify(e))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 var bind_only:= "--paver-bind-only" in OS.get_cmdline_user_args()
 e["proof_scope"]="A binding only" if bind_only else "A plus B authorized shader enabled"
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v) and v.r53_refresh_actual_landscape(),"actual native district mount"):finish();return
 var initial:Dictionary=v.r89_courtyard._ground(v,true)
 if not check(not initial.is_empty(),"actual existing legal current foreground"):finish();return
 var m:ShaderMaterial=initial.material
 var id:=m.get_instance_id()
 var orig:Variant=m.get_shader_parameter("town_pavers")
 var n:Variant=m.get_shader_parameter("town_pavers_normal")
 var a:Variant=m.get_shader_parameter("town_pavers_arm")
 var prior_flag:Variant=null
 if not bind_only:prior_flag=m.get_shader_parameter("r109_cobble_full_pbr")
 var actual_shader:String=m.shader.code.sha256_text()
 var prior_town:Variant=m.get_shader_parameter("realm_town_court")
 e["prior_observed"]={"diff_path":orig.resource_path if orig is Texture2D else "","diff_pixels":orig.get_width() if orig is Texture2D else 0,"normal_null":n==null,"arm_null":a==null,"base_paid":v.terrain_art.paid_court_enabled,"base_town_court":v.terrain_art.town_court_ground_enabled,"base_normal_null":v.terrain_art.town_pavers_normal==null,"base_arm_null":v.terrain_art.town_pavers_arm==null,"actual_shader_sha256":actual_shader,"previous_pbr_flag":prior_flag,"previous_pbr_flag_type":typeof(prior_flag),"previous_town_court_flag":prior_town,"previous_town_court_flag_type":typeof(prior_town)}
 # Emit literal initial evidence before any fixture gate or subsequent
 # frame refresh; the native log survives an unexpected later stop.
 print("R111_NATIVE_COBBLE_PRIOR_OBSERVED "+JSON.stringify(e.prior_observed))
 if not check(orig is Texture2D and orig.get_width()==512 and orig.resource_path=="res://art/strongholds/forecourt/court_diff_512.res" and orig==v.terrain_art.town_pavers and n==null and a==null and v.terrain_art.paid_court_enabled and not v.terrain_art.town_court_ground_enabled and v.terrain_art.town_pavers_normal==null and v.terrain_art.town_pavers_arm==null,"exact prior paid-only diffuse512 and genuinely null auxiliaries"):finish();return
 if not check(actual_shader==(SHADER_A if bind_only else SHADER_B) and default_false(prior_town) and (bind_only or default_false(prior_flag)),"exact selected shader, prior town/PBR unset default false or explicit false"):finish();return
 v.sim.advance_ticks(4)
 var stable:=state()
 var cobble=v.r106_cobblestone
 for i:int in range(12):
  await process_frame
  v.refresh(0.)
  if not check(state()==stable,"native model unchanged during real presentation refresh"):finish();return
  if cobble.attempted:break
 var r:Dictionary=cobble.receipt(v);e["actual_bound_before_reset"]=r
 if not check(r.actual_bound and r.same_material_shader_and_legal_masks and r.actual_aux_bound,"actual scoped three matching source texture bindings: "+str(r.reason)):finish();return
 if not check(r.actual_prior_route.exact_paid_only and r.actual_prior_uniforms.diff.verified_original_512 and r.actual_prior_uniforms.normal.verified_exact_paid_only_missing_aux and r.actual_prior_uniforms.arm.verified_exact_paid_only_missing_aux,"actual prior route and missing aux witnessed via helper"):finish();return
 for role:String in UNIFORM:
  var tex:=m.get_shader_parameter(UNIFORM[role]) as Texture2D
  check(tex!=null and tex==cobble.textures.get(role) and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(PIN[role]),"actual current 2K source identity "+role)
 check(m.get_instance_id()==id and m.shader.code.sha256_text()==actual_shader,"same actual current material and exact shader")
 if bind_only:
  check(not r.actual_paid_only_aux_shader_sampling,"A does not falsely claim active shader sampling")
 else:
  check(r.actual_authorized_aux_shader_enabled and m.get_shader_parameter("r109_cobble_full_pbr")==true and r.shader_source_sha256==SHADER_B,"B authorized paid/timber source aux shading enabled; raster unverified")
 var court:Dictionary=v.r89_courtyard.receipt(v,true);e["actual_court"]=court
 check(court.actual_current_retired_paving.any(func(x):return x.seat==0 and x.actual_existing_gate_stone_pixels==2048 and x.actual_occupied_cells==81 and x.actual_original_query_body_retained),"actual legal original courtyard remains 81 cells with upgraded 2K source")
 var env:Dictionary=v.r82_native_environment_receipt();e["actual_environment"]=env
 check(env.actual_normal_maps_bound and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual existing normal and continuous ground retained")
 # Exercise genuine presentation reset; restore exact null originals,
 # never inject replacements and never alter model state.
 cobble.reset()
 check(m.get_shader_parameter("town_pavers")==orig and m.get_shader_parameter("town_pavers_normal")==n and m.get_shader_parameter("town_pavers_arm")==a,"actual reset exact previous diffuse reference and null aux")
 if not bind_only:
  var restored:Variant=m.get_shader_parameter("r109_cobble_full_pbr")
  e["restored_pbr_flag"]={"value":restored,"type":typeof(restored)}
  check(same_variant_value(restored,prior_flag),"actual reset exact prior PBR flag type and value")
 check(same_variant_value(m.get_shader_parameter("realm_town_court"),prior_town),"actual town flag unchanged exact type and value")
 check(state()==stable and not v.r89_courtyard._ground(v,true).is_empty(),"actual reset retains exact model and authorized foreground")
 e["actual_reset_complete"]=failures.is_empty()
 finish()
