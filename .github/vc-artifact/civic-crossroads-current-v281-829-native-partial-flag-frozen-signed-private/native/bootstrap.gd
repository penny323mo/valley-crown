extends SceneTree
const PINS={"frontier_v21_crossroads_webgpu_bridge.gdc":"e3638e14f8797005a00cecd8d1d3680f01ff97975a45b260b9848a751a8ba887","frontier_v21_crossroads_webgpu_bridge.gd.remap":"1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34","frontier_v26_current_outpost_stock_presentation.gdc":"c683cae72caf2372dde737f3f28e3ff0482b1bf694c2d9cbbd8466d194d5fe4a","frontier_v26_current_outpost_stock_presentation.gd.remap":"47ecf3a9cbb451ddf9d876c903b90ecdf59b91f4b94bed3bc4432e39179225cb","frontier_team_landmark.gdc":"f8005c5a609d7981bc2ee7caed41317ed968e02d384262b0456067f3f8bea4e6","frontier_team_landmark.gd.remap":"5a9a7655ac982e1d145842994afc92c797a3e02f89c4fc1bce274e46357b7c20","frontier_v15_civic_crossroads_product_landscape_view.gdc":"43a82eba3721394454b1b7c5d2a8c41425e46b2fd45cf7234f1777fccc017198","frontier_v15_crossroads_ridge.gdc":"e5d6a569cd47df620a473990ed38249a0b8619903169f898c74474028ff7e750"}
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var qa:String="qa-native-partial-flag-replay.gd"
 for k:String in PINS:
  if FileAccess.get_sha256("res://"+k)!=PINS[k]:quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_RIDGE_OVERLAY"),true):quit(4);return
 for k:String in PINS:
  if FileAccess.get_sha256("res://"+k)!=PINS[k]:quit(5);return
 if FileAccess.get_sha256("res://"+qa)!="cd882f7b733473a5f18f8d1fea5550311f9d79ac654ffa60c0c97013903224f9":quit(6);return
 var q:=load("res://"+qa) as GDScript
 if q==null or not q.can_instantiate() or q.source_code!=FileAccess.get_file_as_string("res://"+qa):quit(7);return
 print("ACTUAL_PARTIAL_FLAG_OFFICIAL_PCK_UNCHANGED_QA_ONLY_MOUNT_PASS")
 set_script(q);call_deferred("run")
