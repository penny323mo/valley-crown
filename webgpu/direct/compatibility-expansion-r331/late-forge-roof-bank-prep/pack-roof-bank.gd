extends SceneTree
## Future explicit headless tool only. Not included in the game PCK.
## Usage: godot --headless --path <exact-source> --script <tool> -- <fresh-output.pck>
const FILES={
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_ARM_r121_1k.png.bin":[1660867,"0b2b26e6baf5d9728df5fbcf9e61179570791f145616453e2f3f7d177858c315"],
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_Color.jpg.bin":[4437524,"393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1"],
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_NormalGL_r121_1k.png.bin":[2075360,"338ad277dafc4ce488101132c40f2dbd5b5afef20079452f60ee0399310f7f45"]
}
func fail(message:String)->void:
 push_error(message);quit(1)
func _initialize()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()!=1 or not args[0].is_absolute_path() or not args[0].ends_with(".pck") or FileAccess.file_exists(args[0]):
  fail("one explicit fresh absolute output required");return
 for path:String in FILES:
  var src:=FileAccess.open(path,FileAccess.READ)
  if src==null or src.get_length()!=FILES[path][0] or FileAccess.get_sha256(path)!=FILES[path][1]:
   fail("exact original raw source mismatch "+path);return
 var packer:=PCKPacker.new()
 if packer.pck_start(args[0],32)!=OK:
  fail("official PCKPacker start failed");return
 var names:=FILES.keys()
 names.sort()
 for path:String in names:
  if packer.add_file(path,ProjectSettings.globalize_path(path))!=OK:
   fail("official PCKPacker add failed "+path);return
 if packer.flush()!=OK:
  fail("official PCKPacker flush failed");return
 var out:=FileAccess.open(args[0],FileAccess.READ)
 if out==null:fail("official output unreadable");return
 print(JSON.stringify({"schema":"vc-r331-forge-roof-bank-build/1","bytes":out.get_length(),"sha256":FileAccess.get_sha256(args[0]),"files":FILES}))
 quit(0)
