extends RefCounted
## R93 genuine original Poly Haven CC0: exact 4096-source crop, no upscaling.
## Shared textures, mipmaps prepared once; retain exact original UV, geometry and rules.
static var cache: Dictionary = {}
static func _asset(path:String,expected:String,w:int,h:int,jpeg:bool)->Texture2D:
 if cache.has(path):return cache[path]
 if not FileAccess.file_exists(path):return null
 var bytes:=FileAccess.get_file_as_bytes(path)
 var ctx:=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(bytes)
 if ctx.finish().hex_encode()!=expected:return null
 var img:=Image.new()
 var error:int=img.load_jpg_from_buffer(bytes) if jpeg else img.load_png_from_buffer(bytes)
 if error!=OK or img.get_width()!=w or img.get_height()!=h:return null
 # Decode completed synchronously; encoded source need not overlap mips/upload.
 bytes.clear()
 img.generate_mipmaps()
 var result:=ImageTexture.create_from_image(img)
 cache[path]=result
 return result
static func photo()->Texture2D:
 return _asset("res://art/native-r82-environment/pine_source4k_crop_rgba.png.bin","c1b74f1f17074740bac2ec7d144288be116e9ae1e25c1156dc775f08a21c842a",836,1708,false)
static func tinted()->Texture2D:
 return _asset("res://art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin","2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4",836,1708,false)
static func bark()->Texture2D:
 return _asset("res://art/native-r82-environment/pine_source2k_bark.jpg.bin","359bb1be7aab30f5b79d391af9ef088503d6d135d529c9fc06bce60adf28ef60",2048,2048,true)
