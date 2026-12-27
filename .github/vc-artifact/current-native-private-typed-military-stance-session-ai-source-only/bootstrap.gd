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
 var hashes:Dictionary={model:"803e27771c56129a556c54cb253a5ccb6a461433d149610df70eca7be9cf1d5e","frontier_current_timber_military_stance_match.gd":"24321265eada93d2fad584738bc2285c1ff9803d542f59e5270371c2e5b2c3fd","frontier_current_timber_military_stance_checkpoint.gd":"472f87bfadd98464489b33f4df02cfeeebabb9362c4f1367ce07051110e0055c","frontier_current_timber_military_stance_ai.gd":"0db1facf924c6661b6802bf511410d8d9c232411a17f20f11a49fff14c629cfc","frontier_current_timber_military_stance_session.gd":"37442585e83a397c062fd35658083f3cd50db80e1d60163353b0825617c30db1","qa_current_typed_stance.gd":"f5d83a7a84c9036989b482d3978a412ce496a790012e90b3a121e8e2cd86bfe4"}
 for f:String in hashes:
  if FileAccess.get_sha256("res://"+f)!=hashes[f]:quit(5);return
 var g:=load("res://"+model) as GDScript
 var b:=load("res://"+bridge) as GDScript
 var q:=load("res://qa_current_typed_stance.gd") as GDScript
 var typed_model:=load("res://frontier_current_timber_military_stance_match.gd") as GDScript
 var typed_codec:=load("res://frontier_current_timber_military_stance_checkpoint.gd") as GDScript
 if typed_model==null or typed_codec==null or not typed_model.can_instantiate() or not typed_codec.can_instantiate():quit(7);return
 var typed_ai:=load("res://frontier_current_timber_military_stance_ai.gd") as GDScript
 var typed_session:=load("res://frontier_current_timber_military_stance_session.gd") as GDScript
 if typed_ai==null or typed_session==null or not typed_ai.can_instantiate() or not typed_session.can_instantiate():quit(8);return
 if g==null or b==null or q==null or not g.can_instantiate() or not b.can_instantiate() or not q.can_instantiate() or g.source_code!=FileAccess.get_file_as_string(g.resource_path):quit(6);return
 if OS.get_environment("VC_MILITARY_STANCE_PARSE_ONLY")=="1":quit(0);return
 set_script(q);call_deferred("run")
