extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Separate current presentation and ordinary native input for qualified V45 geometry.
## Old 4P and V35 scene bridges remain untouched.
const SixScope=preload("res://frontier_r47_parallel_housing_scope.gd")
const SixSettlement=preload("res://frontier_r47_parallel_housing_settlement_authority.gd")
const SixStock=preload("res://frontier_r47_parallel_housing_stock_authority.gd")
const SixProfile="vc-r47-parallel-housing-six/1"
const SixGeometry="v45_civic_parallel_fronts_6p_native_geometry_candidate_v1"

func scope()->bool:
 return not disposed and SixScope.active_view(v())
func input_allowed()->bool:
 return scope() and not v().save_busy and super.input_allowed()
func lifecycle_state()->String:
 if scope() and v().save_busy:return "saving"
 return super.lifecycle_state()

# No host-driven 3D disable or legacy recovery lease: native fallback remains
# visible and fresh-only native pause/controller authority is retained.
func _native_draw_opted()->bool:return false
func _pre_camera_host()->bool:return false
func _art_delta_enabled()->bool:return true
func _grand_slot_enabled()->bool:return true
func _presentation_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
 # Six view has compact deck open/close, not legacy console paging.
 if not _grand_slot_enabled() or not c.is_valid() or not is_same(c.get_object(),g) or not b.is_visible_in_tree() or b.disabled:return {}
 if not g.pending.is_empty() or g.rally_mode or g.construction_retreat_actor>=0:return {}
 var method:=String(c.get_method())
 var args:Array=c.get_bound_arguments()
 if method!="compact_grid_manual" or args.size()!=1 or not args[0] is bool or not g.compact_grid_retract_enabled():return {}
 var action:=""
 if bool(args[0]) and b.name=="CompactGridReopen" and is_same(b,g.compact_grid_reopen) and not g.compact_grid_want_open:action="deck_open"
 elif not bool(args[0]) and b.name=="CompactGridClose" and is_same(b,g.compact_grid_close) and g.compact_grid_want_open:action="deck_close"
 if action.is_empty():return {}
 var picked:Array=g.picked_units().duplicate();picked.sort()
 var context:Array=[session(),action,method,args,picked,int(g.selected_facility),String(g.pending),String(g.deck_category),bool(g.compact_grid_want_open),b.text,[box.position.x,box.position.y,box.size.x,box.size.y]]
 return {"token":"button:"+str(b.get_instance_id())+":presentation:"+JSON.stringify(context).sha256_text(),"button":b,"action":action,"method":"presentation_control","rect":box}
func _current_ridge_opted(_g)->bool:return false
func mount_web(_pre_camera:bool=false)->bool:
 if not OS.has_feature("web"):return false
 var profile:Variant=JavaScriptBridge.eval("(function(){var h=window.ValleyCrownRenderBridge;return h&&h.enabled===true&&h.six_authority_profile==='vc-r47-parallel-housing-six/1'&&h.six_authority_model==='v45_civic_parallel_fronts_6p_native_model_candidate_v1'&&h.ground_preview_profile==='r46-parallel-ground-preview-v1'&&h.six_authority_geometry==='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'?'ready':'absent';})()",true)
 return str(profile)=="ready" and super.mount_web(false)

func snapshot(force_art:bool=false)->Dictionary:
 var packet:=super.snapshot(force_art)
 if not bool(packet.get("active",false)):return packet
 var g=v()
 # Unlike the 4P core packet's allied roster exception, this separate
 # 6P projection only admits current human-view + model-visible cells.
 for key:String in ["actors","sites","keeps","stocks","flags"]:
  var rows:Array=[]
  for row:Dictionary in packet[key]:
   var cell:=Vector2i(row.cell[0],row.cell[1])
   if _visible(g,cell):rows.append(row)
  packet[key]=rows
 var ids:Array=packet.actors.map(func(row):return row.id)
 packet.hud.selected=packet.hud.selected.filter(func(id):return id in ids)
 if not packet.sites.any(func(row):return row.id==packet.hud.facility):packet.hud.facility=-1
 packet["lineage"]=47
 # No hidden design atlas: only explicit topology identity and real public
 # coordinate basis. Actual actors/sites/known terrain/fog remain inherited.
 packet["six_authority"]={"profile":SixProfile,"count":6,"geometry":SixGeometry,"coordinate_space":"axial_qr","cell_basis_world_xz":[[g.CELL,0.0],[g.CELL*.5,g.CELL*sqrt(3.0)*.5]],"native_direct_scene":true,"host_native_draw_lease":false,"native_current_only_art":true,"model":SixScope.Model.PARALLEL_MODEL_ID,"save_mode":"fresh_only_codec_unqualified"}
 if housing_enabled():packet.six_authority["housing_preview_profile"]=HousingPreview.PROFILE
 packet["settlement_authority"]=SixSettlement.capture(g,6)
 packet["stock_art_current"]=SixStock.capture(g,packet.stocks,6)
 packet["nonwood_stock_art_current"]=NonwoodStockArt.capture(g,packet.stocks)
 return packet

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
