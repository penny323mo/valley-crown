extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Private native capture of exact Riverwood model, no host install or input/save exposure.
const Riverwood=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const RiverwoodBot=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
func _init(view=null,native_qa:bool=false):
 super(view,native_qa)
func scope()->bool:
 var g=v()
 return qa_native and host==null and not disposed and is_instance_valid(g) and g.get_script().resource_path==PRODUCT and g._lab_scope() and not g.staff_overview and not g.title_active and not g.transition_pending and g.lab_wide and g.seat==0 and is_instance_valid(g.camera) and g.sim!=null and g.bots!=null and g.sim.get_script()==Riverwood and g.sim.riverwood_enabled() and g.sim.players.size()==4 and g.bots.get_script()==RiverwoodBot and is_same(g.bots.match_state,g.sim) and Versions.controller(g.sim,g.bots)
func input_allowed()->bool:return false
func snapshot(force_art:bool=false)->Dictionary:
 var s:Dictionary=super.snapshot(force_art)
 if not s.get("active",false):return s
 var g=v()
 if s.lineage!=Versions.RIVERWOOD:return {"schema":PROTOCOL,"session":0,"sequence":seq,"active":false}
 # Exact actual current full footprint helpers already support four-seat real
 # square geometry. No fake stock counts, hidden cells or substitute pose.
 s["settlement_authority"]=TevySettlement.capture(g,4)
 s["terrain_art_current"]=CurrentTerrain.snapshot(g,4)
 s["stock_art_current"]=CurrentStockArt.capture(g,s.stocks,4)
 s["riverwood_current"]={"schema":"vc-riverwood-current-authority/1","layout":g.sim.riverwood_identity,"geometry_receipt":g.sim.riverwood_receipt,"input_disabled_private_capture":true}
 return s
