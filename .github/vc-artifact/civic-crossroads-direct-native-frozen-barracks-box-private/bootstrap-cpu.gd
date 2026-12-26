extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var rows:Dictionary=p.new_packed
 if rows.size()!=12:quit(3);return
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
 var arm:String=OS.get_environment("VC_BOX_ARM")
 if arm not in ["old","candidate"]:quit(13);return
 var candidate:bool=arm=="candidate"
 var src:String=OS.get_environment("VC_BOX_BRIDGE_SOURCE")
 var wanted:String=OS.get_environment("VC_BOX_BRIDGE_SOURCE_SHA")
 var gd:String="frontier_v21_crossroads_webgpu_bridge.gd"
 if FileAccess.file_exists("res://"+gd) or not FileAccess.file_exists("res://"+gd+".remap"):quit(14);return
 if candidate:
  if wanted.length()!=64 or FileAccess.get_sha256(src)!=wanted or not pack.has_method("add_file_removal") or pack.add_file("res://"+gd,src)!=OK or pack.call("add_file_removal","res://"+gd+".remap")!=OK:quit(15);return
 if pack.flush()!=OK or not ProjectSettings.load_resource_pack(output,true):quit(9);return
 for path:String in rows:
  if candidate and path==gd+".remap":continue
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=rows[path].sha256:quit(16);return
 if candidate:
  if not FileAccess.file_exists("res://"+gd) or FileAccess.get_sha256("res://"+gd)!=wanted or FileAccess.file_exists("res://"+gd+".remap"):quit(17);return
  var bridge:GDScript=load("res://"+gd) as GDScript
  if bridge==null or bridge.source_code!=FileAccess.get_file_as_string(src) or bridge.reload()!=OK or not bridge.can_instantiate():quit(18);return
 else:
  if FileAccess.file_exists("res://"+gd) or not FileAccess.file_exists("res://"+gd+".remap"):quit(19);return
 print("VC_BOX_FROZEN exact original R2 typed paid PCK and isolated bridge source arm ",arm)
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
 print("R272d CPU EIGHTEEN NEW RAW SOURCE PATHS EXACT, original packed paths unchanged except explicit isolated bridge source and remap tombstone in candidate")
 set_script(qa);call_deferred("run")
