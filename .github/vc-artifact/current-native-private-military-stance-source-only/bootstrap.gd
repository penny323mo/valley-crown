extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var model:String="frontier_team_match.gd"
 var bridge:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var mr:String="4ab01626a347b99d994019d5b35d48a0d9d8dbfb1bb62b39255a7c2586297440"
 var mg:String="fd9a36d450612e8eed6603b7b93425f126520589efcbade5d25fee6128f2a8bc"
 var br:String="1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34"
 var bg:String="33a2a8793bcb74719bd2a45b843b59f2f296ba3f968c70bc9fb7f8b996adfc0a"
 if FileAccess.get_sha256("res://"+model+".remap")!=mr or FileAccess.get_sha256("res://"+model+"c")!=mg or FileAccess.get_sha256("res://"+bridge+".remap")!=br or FileAccess.get_sha256("res://"+bridge+"c")!=bg or FileAccess.file_exists("res://"+model) or FileAccess.file_exists("res://"+bridge):quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(3);return
 if FileAccess.file_exists("res://"+model+".remap") or FileAccess.file_exists("res://"+model+"c") or FileAccess.get_sha256("res://"+bridge+".remap")!=br or FileAccess.get_sha256("res://"+bridge+"c")!=bg or FileAccess.file_exists("res://"+bridge):quit(4);return
 var hashes:Dictionary={model:"803e27771c56129a556c54cb253a5ccb6a461433d149610df70eca7be9cf1d5e","frontier_paid_village_opening.gd":"fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6","qa_paid_village_native_visible.gd":"705d9bb7d2a623e9b94cd7d50c2e4963a71089102933d0daa6f03fcbf0a328af"}
 for f:String in hashes:
  if FileAccess.get_sha256("res://"+f)!=hashes[f]:quit(5);return
 var g:=load("res://"+model) as GDScript
 var b:=load("res://"+bridge) as GDScript
 var q:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if g==null or b==null or q==null or not g.can_instantiate() or not b.can_instantiate() or not q.can_instantiate() or g.source_code!=FileAccess.get_file_as_string(g.resource_path):quit(6);return
 if OS.get_environment("VC_MILITARY_STANCE_PARSE_ONLY")=="1":quit(0);return
 set_script(q);call_deferred("run")
