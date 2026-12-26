extends SceneTree
func _initialize():call_deferred("mount")
func mount():
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R242_PINS")))
 for n:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+n)!=p.actual_packed_resources[n].sha256:push_error("R242 immutable actual resource mismatch "+n);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R242_OVERLAY"),true):quit(3);return
 var arm:=OS.get_environment("VC_R242_ARM")
 if arm=="candidate":
  for n:String in ["frontier_realm_launch","frontier_v15_civic_crossroads_product_landscape_view"]:
   if FileAccess.file_exists("res://"+n+".gd.remap") or FileAccess.file_exists("res://"+n+".gdc"):quit(4);return
  for n:String in p.candidate_sources:
   if FileAccess.get_sha256("res://"+n)!=p.candidate_sources[n]:quit(5);return
   var s:=load("res://"+n) as GDScript
   if s==null or not s.can_instantiate() or not s.has_source_code() or s.source_code.sha256_text()!=p.candidate_sources[n]:quit(6);return
 elif arm=="legacy":
  for n:String in p.actual_packed_resources:
   if FileAccess.get_sha256("res://"+n)!=p.actual_packed_resources[n].sha256:quit(7);return
 else:quit(8);return
 if FileAccess.get_sha256("res://qa_native_nonweb_title_parity.gd")!=p.research_source_sha256:quit(9);return
 var q:=load("res://qa_native_nonweb_title_parity.gd") as GDScript
 if q==null or not q.can_instantiate():quit(10);return
 set_script(q);call_deferred("run")
