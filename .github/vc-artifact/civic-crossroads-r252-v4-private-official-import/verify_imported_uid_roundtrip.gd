extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
 var contract:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R159B_UID_CONTRACT")))
 var prior:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R252_PRIOR_UID_PATHS")))
 var expected:Dictionary=prior.duplicate(true)
 if prior.size()!=845 or contract.new_uid_source.size()!=12:quit(2);return
 for name_:String in contract.new_uid_source:
  var row:Dictionary=contract.new_uid_source[name_]
  var path:String="res://"+String(row.source)
  if expected.has(path):quit(3);return
  expected[path]=String(row.id)
 var seen:Dictionary={}
 for path:String in expected:
  var id:=int(expected[path])
  if id<=0 or seen.has(id) or ResourceUID.text_to_id(ResourceUID.id_to_text(id))!=id or not ResourceUID.has_id(id) or ResourceUID.get_id_path(id)!=path:push_error("actual imported native UID registry mismatch "+path);quit(4);return
  seen[id]=true
 if seen.size()!=857 or not String(Engine.get_version_info().string).contains("4.6.3"):quit(5);return
 var out:=FileAccess.open(OS.get_environment("VC_R252_IMPORTED_UID_RECEIPT"),FileAccess.WRITE)
 if out==null:quit(6);return
 out.store_string(JSON.stringify({"schema":"vc-r252-actual-imported-UID-registry/1","engine":Engine.get_version_info().string,"actual_prior_paths_exact":845,"actual_new_paths_exact":12,"actual_distinct":857,"actual_all_imported_registry_paths_roundtrip":true,"actual_source_uid_cache_sha256":FileAccess.get_sha256("res://.godot/uid_cache.bin"),"public":false},"  ",true));out.close()
 print("R252 ACTUAL IMPORTED UID REGISTRY all845 prior exact paths plus12 new exact paths");quit(0)
