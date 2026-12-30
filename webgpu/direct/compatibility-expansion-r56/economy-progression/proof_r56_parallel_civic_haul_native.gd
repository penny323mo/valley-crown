extends SceneTree
const Entry=preload("res://frontier_r56_parallel_civic_haul_fresh_entry.gd")
const Scenario=preload("res://frontier_r56_civic_haul_native_scenario.gd")
func _initialize():
	var result:Dictionary=Scenario.run(Entry,6)
	print("R56_CIVIC_HAUL_ACTUAL "+JSON.stringify(result))
	quit(0 if result.get("pass",false) else 1)
