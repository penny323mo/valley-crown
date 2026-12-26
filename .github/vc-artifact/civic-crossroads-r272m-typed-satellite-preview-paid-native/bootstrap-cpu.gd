extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var rows:Dictionary=p.new_packed
 if rows.size()!=11:quit(3);return
 for path:String in rows:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=rows[path].sha256:push_error("actual pinned PCK compiled path mismatch "+path);quit(4);return
 var sources:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R265_CPU_PINS")))
 if sources.size()!=18:quit(6);return
 var pack:=PCKPacker.new()
 var output:String=OS.get_environment("VC_R265_CPU_OVERLAY")
 if pack.pck_start(output)!=OK:quit(7);return
 for name:String in sources:
  var actual:String=OS.get_environment("VC_R265_CPU_SOURCE_DIR").path_join(name)
  if FileAccess.file_exists("res://"+name) or FileAccess.get_sha256(actual)!=sources[name].sha256 or pack.add_file("res://"+name,actual)!=OK:quit(8);return
 var model_source:String=OS.get_environment("VC_R272_MODEL_SOURCE")
 var wanted:String=OS.get_environment("VC_R272_MODEL_SOURCE_SHA")
 if wanted.length()!=64 or FileAccess.get_sha256(model_source)!=wanted or FileAccess.file_exists("res://frontier_compact_satellite_match.gd") or not FileAccess.file_exists("res://frontier_compact_satellite_match.gd.remap"):quit(13);return
 if not pack.has_method("add_file_removal") or pack.add_file("res://frontier_compact_satellite_match.gd",model_source)!=OK or pack.call("add_file_removal","res://frontier_compact_satellite_match.gd.remap")!=OK:quit(14);return
 if pack.flush()!=OK or not ProjectSettings.load_resource_pack(output,true):quit(9);return
 if not FileAccess.file_exists("res://frontier_compact_satellite_match.gd") or FileAccess.get_sha256("res://frontier_compact_satellite_match.gd")!=wanted or FileAccess.file_exists("res://frontier_compact_satellite_match.gd.remap"):quit(15);return
 for path:String in rows:
  if path=="frontier_compact_satellite_match.gd.remap":continue
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=rows[path].sha256:quit(16);return
 var model:GDScript=load("res://frontier_compact_satellite_match.gd") as GDScript
 if model==null or model.source_code!=FileAccess.get_file_as_string(model_source) or model.reload()!=OK or not model.can_instantiate():quit(17);return
 var timber:GDScript=load("res://frontier_v17_civic_crossroads_timber_match.gd") as GDScript
 if timber==null or not timber.can_instantiate() or not timber.new().has_method("_satellite_placement_routes_survive"):quit(18);return
 var inherits:Script=timber
 var found:bool=false
 while inherits!=null:
  if is_same(inherits,model):found=true;break
  inherits=inherits.get_base_script()
 if not found:quit(19);return
 print("R272M actual original guarded PCK readonly; isolated typed satellite source override and compiled Timber inheritance exact ",wanted)
 for name:String in sources:
  if not FileAccess.file_exists("res://"+name) or FileAccess.get_sha256("res://"+name)!=sources[name].sha256:quit(10);return
 # Load each actual packed source directly first, rather than allowing a
 # failed transitive preload to reach QA implicit_new and timeout.
 for name:String in sources:
  var direct: GDScript=load("res://"+name) as GDScript
  if direct==null or direct.reload()!=OK or not direct.can_instantiate():
   push_error("R270b exact direct source cannot compile "+name);quit(12);return
  print("R270b exact individual packed source compiled ",name)
 var qa:=load(OS.get_environment("VC_R198_QA")) as GDScript
 if qa==null or not qa.can_instantiate():quit(5);return
 print("R272d CPU EIGHTEEN NEW RAW SOURCE PATHS EXACT, original packed paths unchanged except explicit isolated model source and remap tombstone")
 set_script(qa);call_deferred("run")
