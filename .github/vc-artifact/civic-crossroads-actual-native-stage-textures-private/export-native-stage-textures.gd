extends SceneTree
## Actual resource-only read from immutable official native PCK, no scene or gameplay.
const SHADER_PATH:String="res://frontier_realm_construction_soil.gdshader"
const SHADER_SHA:String="fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb"
const MATERIAL_ROWS:Dictionary={
 "soil":{"resource":"res://art/civic/civic_earth.png","import":"res://art/civic/civic_earth.png.import","import_bytes":200,"import_sha":"5adb27659a24735d16042fb963bdc4db1511270dfead253decc8abb2ba3de2a1","ctex":"res://.godot/imported/civic_earth.png-17ab49f8655f3de65f0e615269f9d592.ctex","ctex_bytes":391994,"ctex_sha":"af665e3c47434a62c4af92739b73c0e29c9dfedc25df7312bd83443a24228812","stage":"PaidConstructionScene/WeatheredOccupiedEarth","triangles":84,"material_class":"ShaderMaterial","slot":"earth_albedo"},
 "timber":{"resource":"res://art/settlement/barracks_boards.jpg","import":"res://art/settlement/barracks_boards.jpg.import","import_bytes":204,"import_sha":"ea90730713cf0339fb483336cec13749e5c0c9d42522ccdf87211f323c11b168","ctex":"res://.godot/imported/barracks_boards.jpg-46c2482c6448722d1aee77a5f6c64d6b.ctex","ctex_bytes":50442,"ctex_sha":"a8d876d8ab24510478a1a856e808f484981dabc75f52ec779ff57ad5bd57c491","stage":"PaidConstructionScene/StakesAndCarpentry","triangles":288,"material_class":"StandardMaterial3D","slot":"albedo_texture"},
 "stone":{"resource":"res://art/settlement/barracks_ashlar.jpg","import":"res://art/settlement/barracks_ashlar.jpg.import","import_bytes":204,"import_sha":"378ab40fb6702ed3f61a6e55b8f7d36aaede52931bb9a1ae2226a0e4badd4c68","ctex":"res://.godot/imported/barracks_ashlar.jpg-6a45475fed48008b8a7de9f6a57fed79.ctex","ctex_bytes":5884,"ctex_sha":"1a97b1775805e696955d7ebfdcb6db04401acfb6a8fbd3db65e8d5e970baddf7","stage":"PaidConstructionScene/DressedStoneStock","triangles":72,"material_class":"StandardMaterial3D","slot":"albedo_texture"}
}
var checks:int=0
func _initialize()->void:call_deferred("export_exact")
func hash_bytes(b:PackedByteArray)->String:
 var hc:=HashingContext.new()
 if hc.start(HashingContext.HASH_SHA256)!=OK or hc.update(b)!=OK:return ""
 return hc.finish().hex_encode()
func ck(ok:bool,message:String)->bool:
 checks+=1
 print("VC_NATIVE_STAGE_TEXTURE ",("PASS " if ok else "HOLD ")+message)
 if not ok:push_error("VC_NATIVE_STAGE_TEXTURE HOLD "+message);quit(1)
 return ok
func write_bytes(path:String,b:PackedByteArray)->bool:
 var f:=FileAccess.open(path,FileAccess.WRITE)
 if f==null:return false
 f.store_buffer(b);f.close()
 return FileAccess.get_sha256(path)==hash_bytes(b) and FileAccess.get_file_as_bytes(path).size()==b.size()
func export_exact()->void:
 var out:String=OS.get_environment("VC_TEXTURE_EXPORT_OUT")
 var pck:String=OS.get_environment("VC_TEXTURE_EXPORT_PCK")
 var donor_sha:String="8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d"
 if not ck(not out.is_empty() and out.is_absolute_path() and FileAccess.get_sha256(pck)==donor_sha and FileAccess.get_file_as_bytes(pck).size()==57943500,"exact immutable official donor PCK"):return
 var version:Dictionary=Engine.get_version_info()
 if not ck(int(version.major)==4 and int(version.minor)==6 and int(version.patch)==3 and str(version.status)=="stable","exact Godot4.6.3 stable native resource reader"):return
 if not ck(root.get_child_count()==0,"no instantiated game scene"):return
 var shader_raw:PackedByteArray=FileAccess.get_file_as_bytes(SHADER_PATH)
 var shader:Shader=ResourceLoader.load(SHADER_PATH,"Shader",ResourceLoader.CACHE_MODE_IGNORE) as Shader
 if not ck(shader_raw.size()==848 and hash_bytes(shader_raw)==SHADER_SHA and shader!=null and shader.resource_path==SHADER_PATH and shader.code.sha256_text()==SHADER_SHA,"actual bound soil shader original code/path"):return
 if not ck(write_bytes(out.path_join("frontier_realm_construction_soil.gdshader"),shader_raw),"preserve exact shader bytes"):return
 var rows:Dictionary={}
 for kind:String in MATERIAL_ROWS:
  var spec:Dictionary=MATERIAL_ROWS[kind]
  var imp:PackedByteArray=FileAccess.get_file_as_bytes(spec["import"])
  var ctex:PackedByteArray=FileAccess.get_file_as_bytes(spec["ctex"])
  if not ck(imp.size()==spec.import_bytes and hash_bytes(imp)==spec.import_sha and ctex.size()==spec.ctex_bytes and hash_bytes(ctex)==spec.ctex_sha,"exact packed import metadata and ctex "+kind):return
  var texture:CompressedTexture2D=ResourceLoader.load(spec.resource,"CompressedTexture2D",ResourceLoader.CACHE_MODE_IGNORE) as CompressedTexture2D
  if not ck(texture!=null and texture.get_class()=="CompressedTexture2D" and texture.resource_path==spec.resource,"actual native texture type and resource path "+kind):return
  var im:Image=texture.get_image()
  if not ck(im!=null and not im.is_empty(),"actual native get_image "+kind):return
  var original_format:int=im.get_format()
  var compressed:bool=im.is_compressed()
  var mipmaps:bool=im.has_mipmaps()
  if compressed:
   if not ck(im.decompress()==OK,"actual image decompression "+kind):return
  var decoded_format:int=im.get_format()
  if mipmaps:im.clear_mipmaps()
  var w:int=im.get_width()
  var h:int=im.get_height()
  if not ck(w==texture.get_width() and h==texture.get_height() and w>0 and h>0 and w<=4096 and h<=4096,"exact native original base dimensions "+kind):return
  im.convert(Image.FORMAT_RGBA8)
  var rgba:PackedByteArray=im.get_data()
  if not ck(not im.is_compressed() and not im.has_mipmaps() and im.get_format()==Image.FORMAT_RGBA8 and rgba.size()==w*h*4,"actual base RGBA8 bytes "+kind):return
  var rgba_path:String=out.path_join(kind+".rgba")
  var png_path:String=out.path_join(kind+".png")
  if not ck(write_bytes(rgba_path,rgba) and im.save_png(png_path)==OK,"actual native lossless outputs "+kind):return
  var check:=Image.new()
  var png:PackedByteArray=FileAccess.get_file_as_bytes(png_path)
  if not ck(check.load_png_from_buffer(png)==OK and check.get_width()==w and check.get_height()==h,"actual exported PNG readback "+kind):return
  check.convert(Image.FORMAT_RGBA8)
  if not ck(check.get_data()==rgba,"identical decoded PNG original base RGBA "+kind):return
  rows[kind]={"material":spec,"actual_resource_path":texture.resource_path,"actual_resource_class":texture.get_class(),"original_get_image_format":original_format,"original_get_image_compressed":compressed,"original_get_image_mipmaps":mipmaps,"decoded_format_before_rgba8":decoded_format,"actual_width":w,"actual_height":h,"actual_rgba8_bytes":rgba.size(),"actual_rgba8_sha256":hash_bytes(rgba),"actual_png_bytes":png.size(),"actual_png_sha256":hash_bytes(png),"actual_png_rgba_exact":true,"actual_original_pixel_source":true}
 if not ck(rows.size()==3 and root.get_child_count()==0 and FileAccess.get_sha256(pck)==donor_sha,"three original decoded texture maps no game scene/PCK mutation"):return
 var receipt:Dictionary={"schema":"vc-actual-native-paid-stage-texture-resources/1","actual_native_only":true,"actual_no_gameplay_or_scene":true,"actual_no_pck_mutation":true,"actual_donor_pck_sha256":donor_sha,"actual_godot_version":version,"actual_stage_tree_audit_sha256":"447dbd77ad1420d75abb42ed65ed69a5c656d133b5b32ef6f719e6c9251d1cfa","actual_shader_source_sha256":SHADER_SHA,"actual_shader_source_bytes":shader_raw.size(),"actual_rows":rows,"checks":checks,"public":false,"actual_webgpu_material_equivalence":false}
 var f:=FileAccess.open(out.path_join("receipt.json"),FileAccess.WRITE)
 if not ck(f!=null,"actual resource receipt output"):return
 f.store_string(JSON.stringify(receipt,"  ",true)+"\n");f.close()
 print("VC_NATIVE_STAGE_TEXTURE_RESULT ",JSON.stringify(receipt));quit(0)
