extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var rows:Dictionary=p.new_packed
 if rows.size()!=9:quit(3);return
 for path:String in rows:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=rows[path].sha256:push_error("actual pinned PCK compiled path mismatch "+path);quit(4);return
 var sources:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R265_CPU_PINS")))
 if sources.size()!=1:quit(6);return
 var pack:=PCKPacker.new()
 var output:String=OS.get_environment("VC_R265_CPU_OVERLAY")
 if pack.pck_start(output)!=OK:quit(7);return
 for name:String in sources:
  var actual:String=OS.get_environment("VC_R265_CPU_SOURCE_DIR").path_join(name)
  if FileAccess.file_exists("res://"+name) or FileAccess.get_sha256(actual)!=sources[name].sha256 or pack.add_file("res://"+name,actual)!=OK:quit(8);return
 if pack.flush()!=OK or not ProjectSettings.load_resource_pack(output,false):quit(9);return
 for name:String in sources:
  if not FileAccess.file_exists("res://"+name) or FileAccess.get_sha256("res://"+name)!=sources[name].sha256:quit(10);return
 # Load each actual packed source directly first, rather than allowing a
 # failed transitive preload to reach QA implicit_new and timeout.
 for name:String in sources:
  var direct: GDScript=load("res://"+name) as GDScript
  if direct==null or direct.reload()!=OK or not direct.can_instantiate():
   push_error("R272 live logistics exact source cannot compile "+name);quit(12);return
  print("R272 live logistics exact individual source compiled ",name)
 var qa:=load(OS.get_environment("VC_R198_QA")) as GDScript
 if qa==null or not qa.can_instantiate():quit(5);return
 print("R272 live logistics ONE NEW PRIVATE RAW SOURCE PATH, original packed paths unchanged")
 set_script(qa);call_deferred("run")
