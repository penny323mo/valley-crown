# Future explicit private V45 bridge composition only. This fragment assumes
# exact R44 patched base frontier_v21_crossroads_webgpu_bridge.gd (e3809ffee...):
# inherited dispatch validates input/session/strict request_id and routes
# placement_preview_current_v1 to this override; inherited session resets
# ground_preview_last_ms. Do not append to old R39/V35 bridge or enable host
# profile until an independently exact new PCK is qualified.
const ParallelGroundPreview=preload("res://frontier_r46_parallel_ground_preview.gd")
const ParallelGroundProfile:="r46-parallel-ground-preview-v1"
const ParallelGroundBridgeProfile:="vc-r46-parallel-fronts-six/1"

func _ground_preview_current_reply(g,q:Dictionary,sid:int,request_id:int)->Dictionary:
	if host==null or str(host.ground_preview_profile)!=ParallelGroundProfile or str(host.six_authority_profile)!=ParallelGroundBridgeProfile or not scope() or not ParallelGroundPreview.supported(g.sim):return _reply(false,"unknown_action",request_id)
	var kind:String=String(q.get("kind",""))
	var sampled:=seq
	var result:Dictionary
	if kind!="housing" or not g.placement_ui_active() or str(g.pending)!="housing" or g.rally_mode or g.construction_retreat_actor>=0:
		result=ParallelGroundPreview._result("unsupported","interaction_scope")
	elif not _integer(q.get("view_sequence")) or int(q.view_sequence)!=sampled:
		result=ParallelGroundPreview._result("unknown","stale_sample")
	elif not _xy(q.get("at")):
		result=ParallelGroundPreview._result("unsupported","point_scope")
	elif not _world_point(g,Vector2(q.at[0],q.at[1])):
		result=ParallelGroundPreview._result("unsupported","point_scope")
	elif g.picked_units().size()!=1:
		result=ParallelGroundPreview._result("unsupported","actor_scope")
	elif Time.get_ticks_msec()-ground_preview_last_ms<GROUND_PREVIEW_MIN_MS:
		result=ParallelGroundPreview._result("unknown","rate_limited")
	else:
		var cell:Vector2i=g.cell_at(g.ground_on_screen(Vector2(q.at[0],q.at[1])))
		result=ParallelGroundPreview.capture(g.sim,g.seat,int(g.picked_units()[0]),kind,cell,func(c):return _visible(g,c))
		ground_preview_last_ms=Time.get_ticks_msec()
	var reply:=_reply(true,"read_only_parallel_current_housing_preview",request_id)
	# Exact actual model + map scope was validated before any row. Unknown
	# and unsupported never publish cells, actor or hidden restriction data.
	result.merge({"session":sid,"kind":kind,"sample_sequence":sampled,"tick":int(g.sim.ticks),"profile":ParallelGroundProfile,"geometry":ParallelGroundPreview.MAP_ID,"model":ParallelGroundPreview.MODEL_ID})
	reply["placement_preview_current_v1"]=result
	return reply
