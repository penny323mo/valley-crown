extends SceneTree
## Future single private V45 advisory/paid parity qualification. NOT executed
## in R46 preparation; no browser/pack/bridge runtime claim.
const Candidate=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const Preview=preload("res://frontier_r46_parallel_ground_preview.gd")
const OldSix=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
const TARGET:=Vector2i(25,-111) # Actual R45 prior native receipt target only.
const WORKER:=1
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"r46-parallel-housing-native-preview-proof/1","scope":"isolated exact native V45 source; view callback mirrors model visibility; one preview and independent paid placement; no actual bridge dispatch/browser/PCK","pass":false}
func _initialize():call_deferred("run")
func note(ok:bool,label:String):
	if not ok:failures.append(label)
func finish(reason:String=""):
	if not reason.is_empty():failures.append(reason)
	receipt["failures"]=failures
	receipt["pass"]=failures.is_empty()
	print("R46_PARALLEL_HOUSING_NATIVE_PREVIEW ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func digest(g)->String:
	var hash_ctx:=HashingContext.new()
	hash_ctx.start(HashingContext.HASH_SHA256)
	hash_ctx.update(var_to_bytes([g.players,g.people,g.stock,g.sites,g.outposts,g.blockers,g.deployment_dirty,g.ticks,g.winner,g._bfs_seen,g._bfs_target,g._bfs_parent,g._bfs_epoch,g.map.solid,g.map.static_solid,g.map.stock_cover,g.map.reclaimed,g.map.mirror_layout_id,g.open_identity,g.satellite_fields,g.home_survey,g.home_sight_indices]))
	return hash_ctx.finish().hex_encode()
func run():
	# Exact script gate refuses any old model even before setup (no duplicate
	# old model initialization or new fixture side effects required).
	var old:=OldSix.new()
	note(not Preview.supported(old),"old V35 script not rejected")
	var g:=Candidate.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Candidate.VALLEY_COMPACT_HALL_COMBAT,0,Candidate.PARALLEL_MODEL_PROFILE,Candidate.PARALLEL_MODEL_ID):
		finish("exact V45 setup rejected: "+g.open_failure);return
	if not Preview.supported(g):finish("exact V45 preview scope rejected");return
	var worker:int=g.players[0].worker_ids[0]
	if worker!=WORKER or g.map.distance(TARGET-g.players[0].entry)!=20 or TARGET in g.map.seats[0].yards:finish("actual R45 prior target/worker differs");return
	var footprint:Array[Vector2i]=g.site_footprint("housing",TARGET)
	if footprint.size()!=13 or not footprint.has(TARGET) or not footprint.all(func(c):return g._visible(0,c)):finish("actual exact current 13-cell footprint missing");return
	var expected:Array=footprint.map(func(c):return [c.x,c.y])
	var before_digest:=digest(g)
	var before:Array=g.bank(0)
	var begin:=Time.get_ticks_msec()
	var row:=Preview.capture(g,0,worker,"housing",TARGET,func(c):return g._visible(0,c))
	receipt["preview_elapsed_ms"]=Time.get_ticks_msec()-begin
	var hidden_cell:Vector2i=footprint[0]
	if hidden_cell==TARGET:hidden_cell=footprint[1]
	var partial:=Preview.capture(g,0,worker,"housing",TARGET,func(c):return c!=hidden_cell and g._visible(0,c))
	var unsupported:=Preview.capture(g,0,worker,"barracks",TARGET,func(c):return g._visible(0,c))
	var read_only:bool=before_digest==digest(g)
	receipt.merge({"target":[TARGET.x,TARGET.y],"worker":worker,"model":g.open_identity,"geometry":g.map.mirror_layout_id,"preview":row,"partial":partial,"unsupported":unsupported,"model_read_only":read_only,"native_footprint":expected,"bank_before":before})
	note(row.get("schema","")==Preview.SCHEMA and row.get("profile","")==Preview.PROFILE and row.get("model","")==Candidate.PARALLEL_MODEL_ID and row.get("geometry","")==g.map.mirror_layout_id and row.get("state","")=="allowed" and row.get("footprint",[])==expected and row.get("worker",-1)==worker and row.get("payment",true)==false and row.get("model_mutated",true)==false,"exact native advisory does not match actual 13-cell footprint")
	note(partial.get("state","")=="unknown" and not partial.has("footprint") and not partial.has("worker") and not partial.has("cell"),"partial current view leaked footprint")
	note(unsupported.get("state","")=="unsupported" and not unsupported.has("footprint"),"unsupported other kind admitted")
	note(read_only and before==[115,110,24],"advisory altered native state or initial bank")
	if not failures.is_empty():finish();return
	# Independent actual paid model order, not an approval from the advisory.
	var paid:bool=g.build_open(0,worker,"housing",TARGET)
	var after:Array=g.bank(0)
	var reserved:bool=paid and footprint.all(func(c):return g.blockers.has(c))
	receipt.merge({"paid":paid,"bank_after":after,"all_13_reserved":reserved,"sites":g.sites.size()})
	note(paid and reserved and after==[115,65,24] and g.sites.size()==1,"single authoritative payment did not reserve the 13 cells and charge 45 wood")
	if paid and g.sites.size()==1:
		var s:Dictionary=g.sites[0]
		note(s.owner==0 and s.kind=="housing" and s.pos==TARGET and s.builder==worker and not s.done,"paid site identity not exact")
	finish()
