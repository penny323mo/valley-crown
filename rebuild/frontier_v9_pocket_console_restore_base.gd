extends "res://frontier_v9_roster_preview_view.gd"
## Fresh typed no-save preview only. Parent R002 old route remains exact.
## Reuse real V7 field-console hierarchy and R002 placement/wood volume,
## never set old V9 slot predicate or replace any paid command callback.
const RecoveryWood=preload("res://frontier_v9_woodland_volume.gd")
var _pocket_restoring:bool=false
var lab_console_volume_count:int=0
var lab_console_original_count:int=0

func _console_active()->bool:
	return _lab_scope() and not staff_overview

# Existing dark field console builds genuine stacked resource labels,
# compact unit inspector and retractable existing command grid. No new
# polling, action nodes or displayed imitation of a paid command.
func fortified_field_hud_active()->bool:return _console_active() and r109_command_folio()
func placement_ui_active()->bool:return _console_active()

# Selecting a unit does not cover the neighbouring unit you're trying to
# select. Direct orders remain direct; explicit existing command tab
# reopens the same real buttons. Facility selection opens its train deck.
func compact_grid_after_selection():
	if not _console_active():super.compact_grid_after_selection();return
	if compact_grid_retract_enabled() and selected_facility>=0:
		compact_grid_want_open=true

func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	if not restored.is_empty() and (not _pocket_restoring or not _lab_scope() or restored.get("model")!=sim or restored.get("bot")==null):return false
	var ok:=super.rebuild_map_view(profile,dev_map,restored)
	if not ok or not _console_active():return ok
	# Apply the exact R002 volume transform to the actual stored mature
	# woodland mesh only when source envelope and existing fit gate agree.
	# Ordinary refresh chooses it only in fully current-visible full masks;
	# unknown pixels use the existing fog-aware original mesh unchanged.
	lab_console_volume_count=0;lab_console_original_count=0
	for id:int in resource_views:
		var pile:Dictionary=sim.stock[id]
		if pile.kind!=1 or pile.owner<0 or id not in sim.players[pile.owner].stocks:continue
		for piece:Node in resource_views[id]:
			if not piece is MeshInstance3D or not piece.has_meta("belt_photo_mesh") or not piece.has_meta("mature_grove_amount"):continue
			lab_console_original_count+=1
			var photo:Mesh=piece.get_meta("belt_photo_mesh")
			if not photo is ArrayMesh:continue
			var volume:Dictionary=RecoveryWood.derive(photo)
			if volume.is_empty() or not BeltPhotoPine.fits_stock(self,pile.pos,volume.mesh):continue
			piece.set_meta("v9_original_photo_mesh",photo)
			piece.set_meta("v9_volume_record",volume)
			piece.set_meta("belt_photo_mesh",volume.mesh)
			lab_console_volume_count+=1
	# Same existing authoritative rendering/visibility and conditional mesh
	# switch; no manual visible state or player knowledge mutations.
	refresh(0.0)
	return true
