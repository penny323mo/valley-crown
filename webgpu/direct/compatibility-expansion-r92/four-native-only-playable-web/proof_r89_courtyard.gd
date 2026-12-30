extends SceneTree
## Future isolated native fixture, excluded from actual export.
var failures:Array[String]=[]
var v
func _initialize():call_deferred("run")
func check(ok:bool,n:String)->bool:
 if not ok:failures.append(n);printerr("FAIL ",n)
 return ok
func finish(r:Dictionary):
 r.merge({"schema":"vc-r89-native-organic-courtyard-proof/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"browser":false,"phone":false})
 print("R89_NATIVE_COURTYARD_PROOF "+JSON.stringify(r))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 var duel:bool="--duel" in OS.get_cmdline_user_args()
 var path:String="res://frontier_r62_duel_art_view.tscn" if duel else "res://frontier_r51_spacing_view.tscn"
 var pack:=load(path) as PackedScene
 if not check(pack!=null,"actual existing route scene"):finish({});return
 v=pack.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(2 if duel else 4,true),"actual current native match"):finish({});return
 v.set_process(false)
 var landscape_ok:bool=bool(v.r62_refresh_actual_landscape()) if duel else bool(v.r53_refresh_actual_landscape())
 check(landscape_ok,"actual existing native landscape mount")
 v.refresh(0.)
 var p:Dictionary=v.sim.players[0]
 var cells:Array=v.sim.civic_keep_footprint(0).duplicate()
 var walking:Dictionary={}
 for c:Vector2i in v.sim.map.area(p.keep,v.sim.map.keep_radius+1):
  walking[c]=v.sim.map.can_walk(c)
 var stocks:Array=v.sim.stock.duplicate(true)
 var people:Dictionary=v.sim.people.duplicate(true)
 var bank:Array=v.sim.bank(0).duplicate()
 var sight:PackedByteArray=v.sight_now.duplicate()
 var holder:Node3D=v.keep_views[0]
 var paving:=holder.get_node_or_null("OccupiedPaving") as MeshInstance3D
 var query:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not check(paving!=null and query!=null,"existing original render/query nodes"):finish({});return
 var mesh:Mesh=paving.mesh
 var qmesh:Mesh=query.mesh
 var pose:Transform3D=query.global_transform
 var ray:Vector3=-v.camera.global_transform.basis.z
 var ground:Vector3=v.where(p.keep)
 var picked:int=v.stronghold_at(p.keep,ground,ray)
 var r:Dictionary=v.r89_courtyard.receipt(v,true)
 check(r.actual_current_retired_paving.any(func(x):return x.seat==0 and x.actual_legacy_square_hidden and x.actual_original_query_body_retained and x.actual_occupied_cells==cells.size() and x.actual_ground_source_pixels==[2048,2048] and x.actual_earth_atlas_samples>0 and x.actual_stone_atlas_samples>0),"actual old square retired after exact current real atlas and 2K source bind")
 check(not paving.visible and query.visible and picked==0,"actual old square hidden, existing castle query retained")
 # Explicit helper scope-loss restoration, not a fabricated fog change.
 v.r89_courtyard.sync(v,false)
 var restored:bool=paving.visible
 check(restored,"actual original square restored on helper scope loss")
 v.r89_courtyard.sync(v,true)
 check(not paving.visible and paving.mesh==mesh and query.mesh==qmesh and query.global_transform.is_equal_approx(pose) and v.stronghold_at(p.keep,ground,ray)==picked,"actual same paving mesh retained and same native keep query")
 check(v.sim.civic_keep_footprint(0)==cells and v.sim.stock==stocks and v.sim.people==people and v.sim.bank(0)==bank and v.sight_now==sight,"no model/resource/people/current sight change")
 for c:Vector2i in walking:check(v.sim.map.can_walk(c)==walking[c],"actual map walkability unchanged")
 finish({"route":"duel" if duel else "four","actual":r,"old_restored_on_explicit_scope_loss":restored,"actual_native_query":picked,"actual_native_mask_cells":cells.size(),"actual_unchanged_old_mesh":paving.mesh==mesh})
