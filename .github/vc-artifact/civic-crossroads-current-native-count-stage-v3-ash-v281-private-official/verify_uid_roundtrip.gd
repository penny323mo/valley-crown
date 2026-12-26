extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
 var contract:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R159B_UID_CONTRACT")))
 var uids:Dictionary=contract.get("new_uid_source",{})
 var used:Dictionary={}
 for uid:String in contract.get("reserved_uid_ids",[]):
  var id:=int(uid)
  var text:=ResourceUID.id_to_text(id)
  if id<=0 or ResourceUID.text_to_id(text)!=id or used.has(id):quit(7);return
  used[id]=true
 if used.size()!=848 or uids.size()!=1:quit(2);return
 for f:String in uids:
  var value:Dictionary=uids[f]
  var text:=FileAccess.get_file_as_string("res://"+f)
  if text!=str(value.uid)+"\n" or not FileAccess.file_exists("res://"+str(value.source)):quit(3);return
  var id:=ResourceUID.text_to_id(value.uid)
  if id<=0 or str(id)!=str(value.id) or ResourceUID.id_to_text(id)!=value.uid or used.has(id):quit(4);return
  used[id]=true
 if used.size()!=849 or Engine.get_version_info().string.find("4.6.3")<0:quit(5);return
 var f:=FileAccess.open(OS.get_environment("VC_R159B_UID_RECEIPT"),FileAccess.WRITE)
 if f==null:quit(6);return
 f.store_string(JSON.stringify({"actual_roundtrip":true,"engine":Engine.get_version_info().string,"old_distinct":848,"new_distinct":1,"combined":849,"all_prior_ids_engine_roundtrip":true,"uids":uids},"  "))
 f.close()
 print("ACTUAL UID all848 prior plus one distinct V281 outpost helper real engine roundtrips")
 quit(0)
