from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
def one(s,a,b):
 if s.count(a)!=1:raise ValueError('exact anchor '+a[:120])
 return s.replace(a,b,1)
def patch(project):
 p=Path(project)
 for old,new in [('frontier_v22_tevy_settlement_authority.gd','frontier_r39_six_settlement_authority.gd'),('frontier_v22_current_stock_art_authority.gd','frontier_r39_six_stock_authority.gd')]:
  src=(p/old).read_text()
  src=one(src,'const TerrainScope=preload("res://frontier_v22_current_terrain_authority.gd")','const SixScope=preload("res://frontier_v37_food_access_scope.gd")')
  src=one(src,'not TerrainScope.exact_map_scope(v,requested_count)','not (SixScope.scene(v) and SixScope.controller(v.sim,v.bots) and v._lab_scope() and requested_count==6 and v.sim.map.mirror_layout_id=="v35_civic_crossroads_6p_food_access_geometry_v1" and v.sim.map.hex and v.sim.map.width==337)')
  # Existing 4P helper branch unreachable through this dedicated call; deny directly.
  src=one(src,' if requested_count==4:\n',' if requested_count!=6:\n  return {"schema":'+('Schema,"eligible":false' if 'settlement' in old else 'SCHEMA,"rows":[]')+'}\n if requested_count==4:\n')
  (p/new).write_text(src)
 (p/'frontier_r39_six_render_bridge.gd').write_bytes((HERE/'frontier_r39_six_render_bridge.gd').read_bytes())
 view=p/'frontier_v37_food_access_view.gd'
 s=view.read_text()
 s=one(s,'var web_readback_timer:Timer','const SixRenderBridge=preload("res://frontier_r39_six_render_bridge.gd")\nvar six_render_bridge\nvar pocket_busy:bool:\n\tget:return save_busy\nvar web_readback_timer:Timer')
 s=one(s,'func _publish_web_readback():','func _publish_web_readback():\n\tif six_render_bridge==null:\n\t\tvar candidate=SixRenderBridge.new(self)\n\t\tif candidate.mount_web():six_render_bridge=candidate\n\t\telse:candidate.dispose()')
 s+='''

# This private 6P direct native canvas does not grant the 4P renderer
# viewport recovery/disable lease. Standard native pause and input remain.
func external_viewport_recovery_active()->bool:return false
func external_viewport_resume_ready()->bool:return false
func external_viewport_recovery_snapshot()->Dictionary:return {}
func external_viewport_resume_from_bridge()->bool:return false
func _exit_tree():
	if six_render_bridge!=null:six_render_bridge.dispose();six_render_bridge=null
	super._exit_tree()
'''
 view.write_text(s)
 return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [view,p/'frontier_r39_six_render_bridge.gd',p/'frontier_r39_six_settlement_authority.gd',p/'frontier_r39_six_stock_authority.gd']}
