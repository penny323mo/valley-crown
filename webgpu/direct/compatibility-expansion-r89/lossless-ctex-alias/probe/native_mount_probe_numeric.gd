extends SceneTree
# Isolated pack mount only, no game scene, no model, no rendering claim.
func _initialize():
 call_deferred("run")

func run():
 var args=OS.get_cmdline_user_args()
 var failures:Array=[]
 var checked:=0
 var rows:Array=[]
 var e=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 if not e is Dictionary:
  print("R89_NATIVE_ALIAS_MOUNT_HOLD invalid expectations");quit(1);return
 var pack_path:String=e.pack
 var file_sha:String=FileAccess.get_sha256(pack_path)
 if file_sha!=e.expected_pack_sha256:
  print("R89_NATIVE_ALIAS_MOUNT_HOLD candidate sha mismatch");quit(1);return
 var mounted:=ProjectSettings.load_resource_pack(pack_path,true)
 # No original pack is mounted. Native path identities must each resolve.
 if not mounted:
  print("R89_NATIVE_ALIAS_MOUNT_HOLD actual mount failed");quit(1);return
 for path in e.entries:
  var actual:String=FileAccess.get_sha256("res://"+path)
  if actual!=e.entries[path]:
   failures.append({"path":path,"actual":actual,"expected":e.entries[path]})
  checked+=1
 for rep in e.representatives:
  var paths=["res://"+rep.path,"res://"+rep.canonical_payload_path]
  var row={"paths":paths,"expected_dimensions":rep.dimensions,"payload_hash":rep.sha256,"actual":[]}
  var held:Array=[]
  for path:String in paths:
   var texture=ResourceLoader.load(path,"CompressedTexture2D",ResourceLoader.CACHE_MODE_IGNORE)
   var ok:bool=texture is CompressedTexture2D
   var dims:Array=[texture.get_width(),texture.get_height()] if ok else []
   var actual={"resource_loaded":ok,"dimensions":dims,"resource_path":texture.resource_path if ok else null,"actual_payload_sha256":FileAccess.get_sha256(path)}
   row.actual.append(actual)
   if not ok or (dims.size()!=2 or int(dims[0])!=int(rep.dimensions[0]) or int(dims[1])!=int(rep.dimensions[1])) or actual.actual_payload_sha256!=rep.sha256:
    failures.append({"texture":path,"actual":actual})
   held.append(texture)
  row["distinct_texture_instances"]=held[0]!=null and held[1]!=null and held[0].get_instance_id()!=held[1].get_instance_id()
  if not row.distinct_texture_instances:failures.append({"distinct_texture_identity":paths})
  rows.append(row)
 var receipt={"actual_native_pack_mount":mounted,"actual_pack_sha256":file_sha,"actual_all_logical_paths_checked":checked,"failed":failures,"actual_representative_texture_resources":rows,"actual_original_pack_mounted":false,"actual_game_started":false,"actual_raster":false,"actual_browser":false,"public":false}
 print("R89_NATIVE_ALIAS_MOUNT "+JSON.stringify(receipt))
 quit(0 if failures.is_empty() and checked==e.entries.size() else 1)
