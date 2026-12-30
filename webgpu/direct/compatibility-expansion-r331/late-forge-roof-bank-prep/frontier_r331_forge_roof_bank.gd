extends RefCounted
## Source-only optional Web presentation bank. Never mutates native model, input,
## command/payment/AI, fog or save. Default full pack and non-Web path unchanged.
const PIN=preload("res://frontier_r331_forge_roof_bank_pin.gd")
const FLAG="--r331-forge-roof-bank-private"
const FILES={
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_ARM_r121_1k.png.bin":[1660867,"0b2b26e6baf5d9728df5fbcf9e61179570791f145616453e2f3f7d177858c315"],
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_Color.jpg.bin":[4437524,"393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1"],
 "res://art/native-r121-forge/roof/WoodSiding012_2K-JPG_NormalGL_r121_1k.png.bin":[2075360,"338ad277dafc4ce488101132c40f2dbd5b5afef20079452f60ee0399310f7f45"]
}
var state:String="idle"
var reason:String=""
var token:int=0
var request:HTTPRequest
var requested_once:bool=false
var verified_pack:bool=false
var verified_paths:bool=false
var mounted_bank:bool=false
var bytes_received:int=0
func enabled()->bool:
 return OS.has_feature("web") and FLAG in OS.get_cmdline_user_args()
func _hex64(s:String)->bool:
 if s.length()!=64:return false
 for i in range(64):
  if not s.substr(i,1) in "0123456789abcdef":return false
 return true
func _raw_state()->int:
 # 0 absent, 1 all exact, -1 partial or corrupt. Never overwrite main paths.
 var count:int=0
 for path:String in FILES:
  if not FileAccess.file_exists(path):continue
  count+=1
  var f:=FileAccess.open(path,FileAccess.READ)
  if f==null or f.get_length()!=FILES[path][0] or FileAccess.get_sha256(path)!=FILES[path][1]:return -1
 return 0 if count==0 else (1 if count==FILES.size() else -1)
func reset()->void:
 token+=1
 if is_instance_valid(request):
  request.cancel_request()
  request.queue_free()
 request=null
 # Once a pack was mounted, Godot's resource pack is process-global. Revalidate
 # on next active view, never unmount or replace existing paths.
 state="idle";reason="";requested_once=false;verified_pack=false;verified_paths=false;mounted_bank=false;bytes_received=0
func _hold(why:String)->void:
 state="hold";reason=why
func ready()->bool:
 return not enabled() or state=="ready"
func _same_origin_url(name:String)->String:
 # Fixed relative filename from exact digest; no user URL, no redirects.
 # Web browser support must be verified in a separate private actual proof.
 var win=JavaScriptBridge.get_interface("window")
 if win==null:return ""
 var loc=win.location
 if loc==null:return ""
 var url=JavaScriptBridge.create_object("URL",name,str(loc.href))
 if url==null or str(url.origin)!=str(loc.origin) or str(url.search)!="" or str(url.hash)!="":return ""
 if str(url.protocol)!="https:" and not (str(url.protocol)=="http:" and str(url.hostname) in ["localhost","127.0.0.1","[::1]"]):return ""
 if not str(url.pathname).ends_with("/"+name):return ""
 return str(url.href)
func prefetch(v,age:int)->void:
 if not enabled() or state=="ready" or state=="hold" or requested_once:return
 # Age I fresh opening does not download the bank. Restored AgeIII match
 # follows the same gate before authored art, even if the scene is already active.
 if age<2:return
 var current:int=_raw_state()
 if current==1:
  state="ready";verified_paths=true;return
 if current!=0:
  _hold("partial or nonexact forge roof paths already present");return
 if not _hex64(PIN.PACK_SHA) or PIN.PACK_BYTES<8173751 or PIN.PACK_BYTES>9*1024*1024:
  _hold("unsealed private forge bank pin");return
 var name:String="forge-roof-"+PIN.PACK_SHA+".pck"
 var url:String=_same_origin_url(name)
 if url.is_empty():
  _hold("no exact same-origin forge bank URL");return
 requested_once=true;state="loading";reason="exact forge materials loading"
 request=HTTPRequest.new()
 request.timeout=25.0
 request.max_redirects=0
 request.body_size_limit=PIN.PACK_BYTES
 v.add_child(request)
 request.request_completed.connect(_on_completed.bind(token),CONNECT_ONE_SHOT)
 var err:Error=request.request(url,PackedStringArray(),HTTPClient.METHOD_GET)
 if err!=OK:
  request.queue_free();request=null;_hold("forge bank request start failed")
func _on_completed(result:int,code:int,_headers:PackedStringArray,body:PackedByteArray,epoch:int)->void:
 if epoch!=token or state!="loading":return
 if is_instance_valid(request):request.queue_free()
 request=null
 bytes_received=body.size()
 if result!=HTTPRequest.RESULT_SUCCESS or code!=200 or body.size()!=PIN.PACK_BYTES:
  _hold("forge bank HTTP/length mismatch");return
 var h:=HashingContext.new()
 if h.start(HashingContext.HASH_SHA256)!=OK or h.update(body)!=OK or h.finish().hex_encode()!=PIN.PACK_SHA:
  _hold("forge bank SHA mismatch");return
 verified_pack=true
 if _raw_state()!=0:
  _hold("forge paths changed before mount");return
 var path:String="user://r331-forge-roof-"+PIN.PACK_SHA+".pck"
 var f:=FileAccess.open(path,FileAccess.WRITE)
 if f==null:
  _hold("forge bank temporary file unavailable");return
 f.store_buffer(body);f.close()
 body=PackedByteArray()
 if FileAccess.get_sha256(path)!=PIN.PACK_SHA:
  _hold("forge bank file SHA mismatch");return
 if not ProjectSettings.load_resource_pack(path,false):
  _hold("exact companion pack mount failed");return
 if _raw_state()!=1:
  _hold("mounted forge roof paths not exact");return
 verified_paths=true;mounted_bank=true;state="ready";reason=""
func readback()->Dictionary:
 return {"schema":"vc-r331-private-forge-roof-bank/1","enabled":enabled(),"state":state,"reason":reason,"requested_once":requested_once,"actual_bytes_received":bytes_received,"actual_verified_pack":verified_pack,"actual_mounted_bank":mounted_bank,"actual_all_original_paths_verified":verified_paths,"native_authority_changed":false,"actual_raster":false,"physical_phone":false}
