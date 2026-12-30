extends "res://frontier_v37_food_access_legacy_slot_fence.gd"
## The existing renderer asks for old slot metadata during pause build.
## This route permits no legacy slot reads/writes or payload application.
class DeniedSlot extends RefCounted:
	func read_slot()->Dictionary:return {"ok":false,"error":"parallel_codec_not_qualified"}
	func read_verified()->Dictionary:return {"ok":false,"error":"parallel_codec_not_qualified"}
	func write_slot(_text:String)->Dictionary:return {"ok":false,"error":"parallel_codec_not_qualified"}
func selected_slot(_variant:bool,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false):return DeniedSlot.new()
func save(_view)->bool:return false
func load_saved(_view,_variant:bool=false,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false)->bool:return false
func mirror_verified()->Dictionary:return {"ok":false}
func save_mirror(_view)->bool:return false
func load_mirror(_view,_expected_sha:String)->bool:return false
func valley_verified(_count:int)->Dictionary:return {"ok":false}
func save_valley(_view)->bool:return false
func _valley_load_bytes(_count:int,_expected_sha:String)->Dictionary:return {}
func _valley_load_payload(_count:int,_checked:Dictionary)->bool:return false
func load_valley(_view,_count:int,_expected_sha:String)->bool:return false
