extends RefCounted
## R93 genuine original Poly Haven CC0: exact 4096-source crop, no upscaling.
## Shared textures, mipmaps prepared once; retain exact original UV, geometry and rules.
static var cache: Dictionary = {}
# The exact already-archived R332 derivative preserves source top-mip
# alpha and the photographic RGB; lower mips use alpha-weighted color,
# avoiding black transparent borders in minified cards. It is available
# at initial fallback mesh creation, not several simulation ticks later.
const TINTED_SOURCE="res://art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin"
const TINTED_SHA="2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4"
const ALPHA_MIPS="res://art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin"
const ALPHA_MIPS_SHA="a597c33c593fff8aa2233e60ff4ac59909c9e18c34ede9165051eb0c9cfb5b11"
const ALPHA_RAW_SHA="d4391d3378ed304d600cf6827a074e453cf8533e79755606e77c5f9fa80d84d0"
const ALPHA_MIPS_BYTES:=1593316
const ALPHA_RAW_BYTES:=7614332
const SIZE:=Vector2i(836,1708)
const MIP_COUNT:=10
static var alpha_aware_texture:ImageTexture
static var alpha_aware_attempted:=false
static func _sha(bytes:PackedByteArray,expected:String)->bool:
 var ctx:=HashingContext.new()
 return ctx.start(HashingContext.HASH_SHA256)==OK and ctx.update(bytes)==OK and ctx.finish().hex_encode()==expected
static func _verified_alpha_mips()->ImageTexture:
 if alpha_aware_attempted:return alpha_aware_texture
 alpha_aware_attempted=true
 if FileAccess.get_sha256(TINTED_SOURCE)!=TINTED_SHA:return null
 var compressed:=FileAccess.get_file_as_bytes(ALPHA_MIPS)
 if compressed.size()!=ALPHA_MIPS_BYTES or not _sha(compressed,ALPHA_MIPS_SHA):return null
 var raw:=compressed.decompress(ALPHA_RAW_BYTES,FileAccess.COMPRESSION_ZSTD)
 compressed.clear()
 if raw.size()!=ALPHA_RAW_BYTES or not _sha(raw,ALPHA_RAW_SHA):return null
 var im:=Image.create_from_data(SIZE.x,SIZE.y,true,Image.FORMAT_RGBA8,raw)
 raw.clear()
 if im==null or im.get_size()!=SIZE or not im.has_mipmaps() or im.get_mipmap_count()!=MIP_COUNT:return null
 var tex:=ImageTexture.create_from_image(im)
 if tex==null or tex.get_size()!=Vector2(SIZE):return null
 alpha_aware_texture=tex
 return tex
static func actual_alpha_aware(tex:Texture2D)->bool:
 return alpha_aware_texture!=null and tex==alpha_aware_texture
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
 var verified:=_verified_alpha_mips()
 if verified!=null:return verified
 return _asset(TINTED_SOURCE,TINTED_SHA,SIZE.x,SIZE.y,false)
static func bark()->Texture2D:
 return _asset("res://art/native-r82-environment/pine_source2k_bark.jpg.bin","359bb1be7aab30f5b79d391af9ef088503d6d135d529c9fc06bce60adf28ef60",2048,2048,true)
