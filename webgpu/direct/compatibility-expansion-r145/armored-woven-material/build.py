from pathlib import Path
import hashlib,json,os
B=Path('../../vc-r143-four-chainmail-ridge-private-source/project'); O=Path('overlay'); O.mkdir(exist_ok=True)
A=O/'art/native-r145-woven';A.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def write(name,s): (O/name).write_text(s)
rows=json.load(open('official-original-files.json'))
for n in rows:
 p=Path(n['name']); assert sha(p)==n['sha256']; out=A/(p.name+'.bin')
 if not out.exists():os.link(p,out)
(A/'SOURCE-CREDITS.md').write_text('''# R145 woven trouser role
Fabric019 by ambientCG, CC0 1.0: https://ambientcg.com/a/Fabric019 ; https://docs.ambientcg.com/license/ . Exact original source-authored procedural PBR (not a photographic scan claim), 2K JPG Color, NormalGL, Roughness retrieved as original archive ZIP member byte ranges, official archive total 23,217,018 bytes; member CRC and SHA verified. Physical tile metadata unspecified; implementation design calibration only. Original model and 512 dye/pattern atlas Vinish.Dev Man-at-Arms CC BY 4.0 retained; prior game credits apply. New material on exact 454 woven-leg triangles, original source skin/UV0/tangent. No upscaling, no 2K whole atlas claim. No raster/runtime verification.\n''')
(A/'source-files.json').write_text(json.dumps(rows,indent=2)+'\n')
s=(B/'frontier_r133_armored_leather_detail.gdshader').read_text().replace('leather','woven').replace('True matched 2K woven source','True original coauthored 2K woven-wool source').replace('photographic grain','woven grain').replace('dyed/stitch','dyed/weave').replace('median source linear luminance .03611304','median source linear luminance .90466117').replace('lum/.03611304,.72,1.28','lum/.90466117,.86,1.14').replace('n1*.48','n1*.32').replace('UV2).r,.6','UV2).r,.55')
write('frontier_r145_armored_woven_detail.gdshader',s); shader=sha(O/'frontier_r145_armored_woven_detail.gdshader')
r=(B/'frontier_r133_armored_leather.gd').read_text()
start=r.index('const ShaderSource'); end=r.index('var textures:Dictionary')
pins=[]
for k,n in zip(['color','normal','rough'],rows):
 assert k.lower() in n['name'].lower()
 pins.append(' {"key":"%s","path":"res://art/native-r145-woven/%s.bin","sha":"%s","bytes":%d}'%(k,n['name'],n['sha256'],n['bytes']))
scale=json.load(open('source-role-proof.json'))['uv2_scale']
head='''extends RefCounted
## Exact current woven leg role only. Private fourth material opt-in.
const ShaderSource=preload("res://frontier_r145_armored_woven_detail.gdshader")
const SHADER_SHA="%s"
const PINS=[
%s
]
const PHYSICAL_UV_SCALE=%.10f
const WOVEN_TRIS=454
'''%(shader,',\n'.join(pins),scale)
# Reuse exactly known original texture validation/load code; split new stage from actual chainmail.
s=head+'''var textures:Dictionary={}
var prior_mesh:ArrayMesh
var actual_mesh:ArrayMesh
var actual_material:ShaderMaterial
var finalized:=false
var failure:=""
var last_frame:=-1
func enabled()->bool:
 var args:=OS.get_cmdline_user_args()
 return "--r130-armored-spear-pilot" in args and "--r133-armored-leather-pilot" in args and "--r140-armored-chainmail-pilot" in args and "--r145-armored-woven-pilot" in args
func reset():
 textures.clear();prior_mesh=null;actual_mesh=null;actual_material=null;finalized=false;failure="";last_frame=-1
func _hold(why:String)->ArrayMesh:
 failure=why;finalized=true
 return prior_mesh
'''+r[r.index('func _load_pin'):r.index('func _skin_array_same')].replace('R133 original 2K leather','R145 original 2K woven wool')
s+='''func _woven_uv(p:Vector2)->bool:
 var q:=p*512.
 return q.x>=130. and q.x<=254. and q.y>=258. and q.y<=382.
func _build(leather,chainmail)->ArrayMesh:
 if prior_mesh==null or prior_mesh!=chainmail.actual_mesh or prior_mesh.get_surface_count()!=4 or prior_mesh.surface_get_material(3)!=chainmail.actual_material:return _hold("actual exact previous R140 source missing")
 var src:=prior_mesh.surface_get_material(0) as StandardMaterial3D
 if not _source_albedo_valid(src) or ShaderSource.code.sha256_text()!=SHADER_SHA:return _hold("exact original authored 512 material or woven shader source mismatch")
 var a:Array=prior_mesh.surface_get_arrays(0)
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 if ix.size()!=1928*3 or uv.size()!=10082:return _hold("exact actual R140 role topology mismatch")
 var kept:=PackedInt32Array();var woven:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var x:int=ix[i];var y:int=ix[i+1];var z:int=ix[i+2]
  if _woven_uv(uv[x]) and _woven_uv(uv[y]) and _woven_uv(uv[z]):
   if absf((uv[y]-uv[x]).cross(uv[z]-uv[x]))<=1.0e-10:return _hold("actual woven degenerate source UV")
   woven.append_array(PackedInt32Array([x,y,z]))
  else:kept.append_array(PackedInt32Array([x,y,z]))
 if woven.size()!=WOVEN_TRIS*3 or kept.size()!=1474*3:return _hold("exact original woven semantic partition mismatch")
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var map:Dictionary={"original_color":src.albedo_texture,"original_normal":src.normal_texture,"original_mr":src.roughness_texture,"woven_color":textures.color,"woven_normal":textures.normal,"woven_rough":textures.rough,"source_tint":Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"source_roughness":src.roughness,"source_metallic":src.metallic,"source_normal_scale":src.normal_scale,"source_specular":src.metallic_specular}
 for k:String in map:m.set_shader_parameter(k,map[k])
 for k:String in map:
  if m.get_shader_parameter(k)!=map[k]:return _hold("actual exact new shader binding "+k)
 var uv2:=PackedVector2Array();uv2.resize(uv.size())
 for i:int in uv.size():uv2[i]=(uv[i]*4.-Vector2(1.,2.))*PHYSICAL_UV_SCALE
 var old_arr:Array=a.duplicate();old_arr[Mesh.ARRAY_INDEX]=kept
 var woven_arr:Array=a.duplicate();woven_arr[Mesh.ARRAY_INDEX]=woven;woven_arr[Mesh.ARRAY_TEX_UV2]=uv2
 var arrays:=[old_arr,prior_mesh.surface_get_arrays(1),prior_mesh.surface_get_arrays(2),prior_mesh.surface_get_arrays(3),woven_arr]
 var mats:=[src,prior_mesh.surface_get_material(1),prior_mesh.surface_get_material(2),prior_mesh.surface_get_material(3),m]
 var out:=ArrayMesh.new()
 for i:int in arrays.size():
  out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays[i]);out.surface_set_material(i,mats[i])
  if not leather._skin_array_same(arrays[i],out.surface_get_arrays(i),i) or not chainmail._same_uv2(arrays[i],out.surface_get_arrays(i)):return _hold("actual exact role topology/skin/UV mismatch "+str(i))
 if not chainmail.admit_exact_woven_downstream(out,leather):return _hold("actual prior leather/chainmail material closure not retained")
 actual_material=m;actual_mesh=out;finalized=true
 return out
func step(mesh:ArrayMesh,leather,chainmail)->ArrayMesh:
 if not enabled():return mesh
 if finalized:return actual_mesh if actual_mesh!=null else mesh
 if Engine.get_process_frames()==last_frame:return mesh
 last_frame=Engine.get_process_frames()
 if prior_mesh==null:
  prior_mesh=mesh
  if mesh==null or mesh!=chainmail.actual_mesh or not chainmail.finalized or not chainmail.failure.is_empty():return _hold("prior actual R140 exact current source missing")
 if prior_mesh!=mesh:return _hold("prior body changed while staging exact woven source")
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if not _load_pin(pin):return _hold("exact original woven 2K bytes/decode "+pin.key)
  return mesh
 return _build(leather,chainmail)
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:
 var real:bool=actual_mesh!=null and mesh==actual_mesh and actual_material!=null and mesh.get_surface_count()==5 and mesh.surface_get_material(4)==actual_material
 if real:
  for pin:Dictionary in PINS:
   var key:String=pin.key
   if actual_material.get_shader_parameter("woven_"+key)!=textures.get(key):real=false
 return {"schema":"vc-r145-private-woven-leg/1","enabled":enabled(),"prepared_exact_mesh":real,"actual_current_bound":real and current_rows>0,"actual_current_rows":current_rows if real else 0,"actual_source_woven_leg_triangles":WOVEN_TRIS if real else 0,"original_atlas_pixels":512 if real else 0,"actual_2k_detail_pixels":[2048,2048,2048] if real else [],"actual_original_source_sha256":PINS.map(func(p):return p.sha) if real else [],"actual_original_dye_pattern_skin_retained":real,"design_tile_m":.16,"official_tile_m":null,"full_body_hd_claim":false,"actual_raster_qualified":false,"error":failure}
'''
write('frontier_r145_armored_woven.gd',s)
# Strict downstream exact partition plus prior material preservation. The chainmail
# gate verifies all roles; leather only admits the exact previously qualified prior.
l=r
l=rep(l,'var exact_chainmail_downstream:ArrayMesh','var exact_chainmail_downstream:ArrayMesh\nvar exact_woven_downstream:ArrayMesh')
l=rep(l,'exact_chainmail_downstream=null;actual_material','exact_chainmail_downstream=null;exact_woven_downstream=null;actual_material')
l=rep(l,'func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:', '''func admit_exact_woven_downstream(mesh:ArrayMesh,prior:ArrayMesh)->bool:
 if prior==null or prior!=exact_chainmail_downstream or mesh==null or mesh.get_surface_count()!=5 or prior.get_surface_count()!=4 or mesh.surface_get_material(2)!=actual_material:return false
 var before:Array=prior.surface_get_arrays(2);var after:Array=mesh.surface_get_arrays(2)
 if not _skin_array_same(before,after,2):return false
 if before[Mesh.ARRAY_TEX_UV2]!=after[Mesh.ARRAY_TEX_UV2]:
  if before[Mesh.ARRAY_TEX_UV2]==null or after[Mesh.ARRAY_TEX_UV2]==null or before[Mesh.ARRAY_TEX_UV2].size()!=after[Mesh.ARRAY_TEX_UV2].size():return false
  for j:int in before[Mesh.ARRAY_TEX_UV2].size():
   if before[Mesh.ARRAY_TEX_UV2][j].distance_to(after[Mesh.ARRAY_TEX_UV2][j])>.00001:return false
 exact_woven_downstream=mesh
 return true
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:''')
l=rep(l,'mesh==exact_chainmail_downstream and mesh.get_surface_count()==4)','mesh==exact_chainmail_downstream and mesh.get_surface_count()==4 or mesh==exact_woven_downstream and mesh.get_surface_count()==5)')
l=l.replace('real and mesh==exact_chainmail_downstream','real and (mesh==exact_chainmail_downstream or mesh==exact_woven_downstream)').replace('"woven_leg_triangles":454','"woven_leg_triangles":0 if real and mesh==exact_woven_downstream else 454')
write('frontier_r133_armored_leather.gd',l)
c=(B/'frontier_r140_armored_chainmail.gd').read_text()
c=rep(c,'var actual_mesh:ArrayMesh','var actual_mesh:ArrayMesh\nvar exact_woven_downstream:ArrayMesh')
c=rep(c,'actual_mesh=null;actual_material','actual_mesh=null;exact_woven_downstream=null;actual_material')
c=rep(c,'func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:', '''func admit_exact_woven_downstream(mesh:ArrayMesh,leather)->bool:
 if actual_mesh==null or mesh==null or actual_mesh.get_surface_count()!=4 or mesh.get_surface_count()!=5:return false
 for i:int in 4:
  if actual_mesh.surface_get_material(i)!=mesh.surface_get_material(i):return false
 var woven:=mesh.surface_get_material(4) as ShaderMaterial
 if woven==null or woven.shader==null or woven.shader.resource_path!="res://frontier_r145_armored_woven_detail.gdshader" or woven.shader.code.sha256_text()!="'''+shader+'''":return false
 for i:int in [1,2,3]:
  var a:Array=actual_mesh.surface_get_arrays(i);var b:Array=mesh.surface_get_arrays(i)
  if not leather._skin_array_same(a,b,i) or not _same_uv2(a,b):return false
 var src:Array=actual_mesh.surface_get_arrays(0)
 var ix:PackedInt32Array=src[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=src[Mesh.ARRAY_TEX_UV]
 var old:=PackedInt32Array();var moved:=PackedInt32Array()
 for i:int in range(0,ix.size(),3):
  var tri:PackedInt32Array=ix.slice(i,i+3)
  var inside:=true
  for q:int in tri:
   var p:=uv[q]*512.
   if p.x<130. or p.x>254. or p.y<258. or p.y>382.:inside=false;break
  if inside:moved.append_array(tri)
  else:old.append_array(tri)
 if moved.size()!=454*3 or old.size()!=1474*3:return false
 var original_rest:Array=src.duplicate();original_rest[Mesh.ARRAY_INDEX]=old
 var original_woven:Array=src.duplicate();original_woven[Mesh.ARRAY_INDEX]=moved
 if not leather._skin_array_same(original_rest,mesh.surface_get_arrays(0),0) or not leather._skin_array_same(original_woven,mesh.surface_get_arrays(4),4):return false
 if not leather.admit_exact_woven_downstream(mesh,actual_mesh):return false
 exact_woven_downstream=mesh
 return true
func receipt(mesh:ArrayMesh,current_rows:int)->Dictionary:''')
c=rep(c,'mesh==actual_mesh and actual_material!=null and mesh.get_surface_count()==4','(mesh==actual_mesh and mesh.get_surface_count()==4 or mesh==exact_woven_downstream and mesh.get_surface_count()==5) and actual_material!=null')
write('frontier_r140_armored_chainmail.gd',c)
body=(B/'frontier_r130_native_armored_spear.gd').read_text()
body=rep(body,'var r140_chainmail=R140Chainmail.new()','var r140_chainmail=R140Chainmail.new()\nconst R145Woven=preload("res://frontier_r145_armored_woven.gd")\nvar r145_woven=R145Woven.new()')
body=rep(body,' r140_chainmail.reset()',' r145_woven.reset()\n r140_chainmail.reset()')
body=rep(body,'  if not r140_chainmail.finalized:return\n for r:Dictionary in chosen:', '  if not r140_chainmail.finalized:return\n if r145_woven.enabled() and not r145_woven.finalized:\n  detail=r145_woven.step(detail,r133_leather,r140_chainmail)\n  if not r145_woven.finalized:return\n for r:Dictionary in chosen:')
body=rep(body,'"native_chainmail_semantic_source":r140_chainmail.receipt(detail,rows.size())}','"native_chainmail_semantic_source":r140_chainmail.receipt(detail,rows.size()),"native_woven_semantic_source":r145_woven.receipt(detail,rows.size())}')
write('frontier_r130_native_armored_spear.gd',body)
p=(B/'export_presets.cfg').read_text()
p=rep(p,'include_filter="art/native-r140-chainmail/','include_filter="art/native-r145-woven/*.bin,art/native-r145-woven/*.md,art/native-r145-woven/*.json,art/native-r140-chainmail/')
write('export_presets.cfg',p)
receipt={'schema':'vc-r145-source-only-woven-leg-overlay/1','base':'actual R143 private source','exact_files':[],'actual_runtime':False,'raster_verified':False,'source_role_proof_sha':sha(Path('source-role-proof.json')),'source_official_metadata_sha':sha(Path('Fabric019-metadata.json')),'source_official_zip_central_tail_sha':sha(Path('tail.bin')),'source_original_members':rows,'source_license':'CC0 ambientCG Fabric019 https://ambientcg.com/a/Fabric019','slot_triangles':[1474,2384,349,672,454],'private_fourth_flag':'--r145-armored-woven-pilot'}
for f in sorted(O.rglob('*')):
 if f.is_file():
  rel=f.relative_to(O); old=B/rel
  receipt['exact_files'].append({'path':str(rel),'base_sha256':sha(old) if old.is_file() else None,'sha256':sha(f),'bytes':f.stat().st_size})
Path('overlay-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(sha(Path('overlay-receipt.json')))
