extends SceneTree
## Actual engine text/id roundtrip and exact mounted sidecar proof. This raw
## private mount does not regenerate the imported official UID registry.
func _initialize()->void:call_deferred("run")
func run()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R238_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("actual admitted R236 donor resource mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R238_OVERLAY"),true):quit(3);return
 var contract:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R238_UID_CONTRACT")))
 var used:Dictionary={}
 for uid:String in contract.reserved_uid_ids:
  var id:=int(uid)
  var code:=ResourceUID.id_to_text(id)
  if id<=0 or ResourceUID.text_to_id(code)!=id or used.has(id):quit(4);return
  used[id]=true
 if used.size()!=845 or contract.new_uid_source.size()!=12:quit(5);return
 for name_:String in contract.new_uid_source:
  var item:Dictionary=contract.new_uid_source[name_]
  var path:String="res://"+name_
  if FileAccess.get_sha256(path)!=item.sha256 or FileAccess.get_file_as_string(path)!=String(item.uid)+"\n" or not FileAccess.file_exists("res://"+String(item.source)):quit(6);return
  var id:=ResourceUID.text_to_id(item.uid)
  if id<=0 or str(id)!=str(item.id) or ResourceUID.id_to_text(id)!=item.uid or used.has(id):quit(7);return
  used[id]=true
 if used.size()!=857 or not String(Engine.get_version_info().string).contains("4.6.3"):quit(8);return
 var f:=FileAccess.open(OS.get_environment("VC_R238_UID_RECEIPT"),FileAccess.WRITE)
 if f==null:quit(9);return
 f.store_string(JSON.stringify({"schema":"vc-r238-on-r236-actual-engine-UID-roundtrip/1","engine":Engine.get_version_info().string,"actual_donor_uid_count":845,"actual_new_sidecar_count":12,"actual_combined_distinct":857,"actual_all_prior_ids_roundtrip":true,"actual_new_ids_roundtrip":true,"actual_raw_mounted_sidecars_exact":true,"actual_official_imported_uid_registry":false,"public":false,"uids":contract.new_uid_source},"  ",true));f.close()
 print("R238 on R236 ACTUAL ENGINE UID 845 prior +12 new distinct exact raw sidecars; imported official UID registry pending");quit(0)
