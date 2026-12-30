
# New exact private advisory route only. Parent R21/R39 dispatch remains
# authoritative for every existing command, including separately paid raw tap.
const HousingPreview=preload("res://frontier_r46_parallel_ground_preview.gd")
const HousingModel="v45_civic_parallel_fronts_6p_native_model_candidate_v1"
const HOUSING_MIN_MS:=1250
var qa_parallel_housing_preview:=false
var preview_session:=0
var preview_last_ms:=-100000

func session()->int:
 var sid:=super.session()
 if sid>0 and sid!=preview_session:
  preview_session=sid;preview_last_ms=-100000
 return sid

func housing_enabled()->bool:
 if not scope():return false
 if qa_native and qa_parallel_housing_preview:return true
 return host!=null and str(host.six_authority_profile)==SixProfile and str(host.six_authority_geometry)==SixGeometry and str(host.six_authority_model)==HousingModel and str(host.ground_preview_profile)==HousingPreview.PROFILE

func dispatch(raw:String)->Dictionary:
 # Delegate every non-advisory command byte-for-byte to existing parent.
 # Do not parse huge/busy/disposed input into a new path.
 if disposed or busy or applying or raw.length()>MAX_REQUEST:return super.dispatch(raw)
 var q=JSON.parse_string(raw)
 if not q is Dictionary or q.get("type","")!="placement_preview_current_v1":return super.dispatch(raw)
 # Mirror original common gate exactly for this one new read-only type.
 if draw_budget.provisional_model_id!=0:return {"schema":PROTOCOL,"session":0,"request_id":0,"accepted":false,"reason":"native_camera_preload_pending","snapshot":{"schema":PROTOCOL,"session":0,"sequence":0,"active":false}}
 if q.get("schema","")!=PROTOCOL:return _reply(false,"bad_schema")
 if not input_allowed():return _reply(false,"not_live_input")
 var sid:=session()
 if not _integer(q.get("session")) or int(q.session)!=sid or not _integer(q.get("request_id")):return _reply(false,"stale_session_or_sequence")
 var request_id:int=int(q.request_id)
 if request_id<=last_request_id:return _reply(false,"stale_request",request_id)
 last_request_id=request_id
 if not housing_enabled():return _reply(false,"unknown_action",request_id)
 var g=v()
 if not HousingPreview.supported(g.sim):return _reply(false,"preview_scope",request_id)
 var sampled:=seq
 var kind:String=String(q.get("kind",""))
 var result:Dictionary
 if q.get("model","")!=HousingModel or q.get("geometry","")!=SixGeometry:
  result=HousingPreview._result("unsupported","interaction_scope")
 elif kind!="housing" or not g.placement_ui_active() or str(g.pending)!="housing" or g.rally_mode or g.construction_retreat_actor>=0:
  result=HousingPreview._result("unsupported","interaction_scope")
 elif not _integer(q.get("view_sequence")) or int(q.view_sequence)!=sampled:
  result=HousingPreview._result("unknown","stale_sample")
 elif not _xy(q.get("at")) or not _xy(q.get("expected_cell")) or not _integer(q.expected_cell[0]) or not _integer(q.expected_cell[1]):
  result=HousingPreview._result("unsupported","point_scope")
 elif not _world_point(g,Vector2(q.at[0],q.at[1])):
  result=HousingPreview._result("unsupported","point_scope")
 elif not _integer(q.get("worker")) or g.picked_units().size()!=1 or int(q.worker)!=int(g.picked_units()[0]):
  result=HousingPreview._result("unsupported","actor_scope")
 elif Time.get_ticks_msec()-preview_last_ms<HOUSING_MIN_MS:
  result=HousingPreview._result("unknown","rate_limited")
 else:
  var cell:Vector2i=g.cell_at(g.ground_on_screen(Vector2(q.at[0],q.at[1])))
  if int(q.expected_cell[0])!=cell.x or int(q.expected_cell[1])!=cell.y:
   result=HousingPreview._result("unknown","stale_sample")
  else:
   # Same exact native current cell, worker and actual human sight. Never
   # call build_open, _touch, _search, refresh, simulation advance or save.
   result=HousingPreview.capture(g.sim,g.seat,int(g.picked_units()[0]),kind,cell,func(c):return _visible(g,c))
   preview_last_ms=Time.get_ticks_msec()
 var reply:=_reply(true,"read_only_parallel_current_housing_preview",request_id)
 result.merge({"session":sid,"kind":kind,"sample_sequence":sampled,"tick":int(g.sim.ticks),"profile":HousingPreview.PROFILE,"geometry":SixGeometry,"model":HousingModel})
 reply["placement_preview_current_v1"]=result
 return reply
