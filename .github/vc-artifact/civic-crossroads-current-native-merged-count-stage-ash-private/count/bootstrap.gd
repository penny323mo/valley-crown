extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R724_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R724 immutable PCK resource mismatch "+nm);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R724_OVERLAY"),true):quit(4);return
 var nm:String="frontier_v15_civic_crossroads_product_landscape_view.gd"
 var br:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var candidate:bool=OS.get_environment("VC_R724_CANDIDATE")=="1"
 if candidate:
  if FileAccess.file_exists("res://"+nm+".remap") or FileAccess.file_exists("res://"+nm+"c") or FileAccess.get_sha256("res://"+nm)!=p.candidate_source[nm]:quit(5);return
  if FileAccess.file_exists("res://"+br+".remap") or FileAccess.get_sha256("res://"+br)!=p.candidate_source[br]:quit(10);return
 for k:String in p.actual_packed_resources:
  if candidate and k in [nm+".remap",nm+"c",br+".remap"]:continue
  if FileAccess.get_sha256("res://"+k)!=p.actual_packed_resources[k].sha256:quit(6);return
 if candidate:
  var ash:String="frontier_v25_current_ash_settlement_authority.gd"
  if FileAccess.get_sha256("res://"+ash)!=p.candidate_source[ash]:quit(13);return
  var ah:=load("res://"+ash) as GDScript
  if ah==null or not ah.can_instantiate() or ah.source_code!=FileAccess.get_file_as_string("res://"+ash):quit(14);return
  var b:=load("res://"+br) as GDScript
  if b==null or not b.can_instantiate() or b.source_code!=FileAccess.get_file_as_string("res://"+br):quit(11);return
  var v:=load("res://"+nm) as GDScript
  if v==null or not v.can_instantiate() or v.source_code!=FileAccess.get_file_as_string("res://"+nm):quit(12);return
 var qa:String="qa-native-count-rebase-parity.gd"
 if FileAccess.get_sha256("res://"+qa)!=p.candidate_source[qa]:quit(7);return
 var q:=load("res://"+qa) as GDScript
 if q==null or not q.can_instantiate():quit(8);return
 set_script(q);call_deferred("run")
