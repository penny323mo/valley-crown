#!/usr/bin/env python3
"""Source-only exact R366 actual worker role closure -> R375 six-only wool trousers and wraps."""
from pathlib import Path
import json,hashlib,struct,difflib,re,sys
import numpy as np,zstandard
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r366-integrated-private-source'; P=B/'project'; E=W/'vc-r361-split-native-only-export/export-receipt.json'
sha=lambda b:hashlib.sha256(b).hexdigest(); fs=lambda p:sha(p.read_bytes()); read=lambda p:json.loads(p.read_text())
def need(x,msg):
 if not x:raise ValueError(msg)
need(fs(B/'actual-import-receipt.json')=='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db' and fs(B/'source-receipt.json')=='d8d7d45428fb4d9512064ba65d1345d4fe616d5a71d4b027f2cf77418f0c5d38','exact R366 actual source/import seal')
I=read(B/'actual-import-receipt.json');need(I['actual_import_exit']==0 and I['source_files_sha256']=='fbd5004a8a8a4e822fd45f1f924cc948632a9b72bbda84a575bb1a3a4c29e241' and I['changed_imports']=={},'exact R366 actual unchanged imports')
need(fs(E)=='8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655','exact R361 actual pack reference')
file='frontier_r316_six_worker_wool.gd';orig=(P/file).read_text();need(sha(orig.encode())=='0a99eae56dd04e9b3b7395892a87f4296ab2bfc81e4a3b41a7e9252e46b7836c','exact original R316/R355 controller source')
root='art/native-r83-workers/';source=root+'vinish-farmer-detail-body.glb';raw=(P/source).read_bytes();need(sha(raw)=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca','exact authored body original')
ln=struct.unpack_from('<I',raw,12)[0]; j=json.loads(raw[20:20+ln]);buf=raw[28+ln:]
def acc(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(dt);return np.ndarray((a['count'],c),dtype=d,buffer=buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d.itemsize*c),d.itemsize))
# Source actual prior packed import authentication distinct from a new candidate.
inspector=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py');need(fs(inspector)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db','exact actual pack inspector')
sys.path.insert(0,str(inspector.parent));from inspect_spacing_pck import Pack
pack=Pack(next(Path('/tmp/vc-r361-native-adoption-stage').glob('*.pck'))); audit=read(E)['audit'];imports={}; guards={}
for path in [source]+[root+'vinish-farmer-detail-body_'+n+'.jpg' for n in ('wool','wool_normal','wrap','wrap_normal')]:
 guards[path]=fs(P/path)
 remap=pack.read(path+'.import');need(('\"path\":\"res://'+path+'.import\",\"sha\":\"'+sha(remap)+'\"') in orig,'exact R316 existing actual packed remap pin '+path)
 dest,=re.findall(r'^path="res://([^"\r\n]+)"$',remap.decode(),re.M);need(('path="res://'+dest+'"') in (P/(path+'.import')).read_text(),'same original remap destination');payload=pack.read(dest);need(sha(payload)==fs(P/dest)==audit['packed_imports'][dest],'exact original actual prior pack and actual R366 imported payload '+dest)
 imports[dest]=sha(payload)
 if path==source:
  need(payload[:4]==b'RSCC','actual compressed imported source');mode,bs,total=struct.unpack_from('<III',payload,4);N=total//bs+1;need(mode==2 and bs==4096,'exact zstd compressed imported role source')
  lens=struct.unpack_from('<'+'I'*N,payload,16);o=16+4*N;out=[]
  for n in lens:out.append(zstandard.ZstdDecompressor().decompress(payload[o:o+n],max_output_size=bs));o+=n
  scene_raw=b''.join(out);need(len(scene_raw)==total and o==len(payload)-4 and payload[-4:]==b'RSCC','actual imported scene full extent')
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
roles={}
for s in j['meshes'][0]['primitives']:
 material=j['materials'][s['material']]; role=material['name']
 if role not in ['Wool_Brown','Wrap_Wool']:continue
 ab=s['attributes'];p=acc(ab['POSITION']).astype(float);uv=acc(ab['TEXCOORD_0']).astype(float);tang=acc(ab['TANGENT']);ix=acc(s['indices']).reshape(-1,3);x=p[ix[:,1]]-p[ix[:,0]];y=p[ix[:,2]]-p[ix[:,0]];area=np.linalg.norm(np.cross(x,y),axis=1)/2;dx=uv[ix[:,1]]-uv[ix[:,0]];dy=uv[ix[:,2]]-uv[ix[:,0]];ua=np.abs(dx[:,0]*dy[:,1]-dy[:,0]*dx[:,1])/2
 count,verts,want_repeat,texname,event={'Wool_Brown':(1476,800,15.88361996,'wool',True),'Wrap_Wool':(1260,686,12.64194815,'wrap',True)}[role];repeat=float(np.sqrt(ua.sum()/area.sum()));degen=int((ua<=1e-10).sum());need(len(ix)==count and len(p)==verts and len(tang)==verts and abs(repeat-want_repeat)<.0001 and degen==36,'exact authored role topology and source UV '+role)
 color_path=root+'vinish-farmer-detail-body_'+texname+'.jpg';normal_path=root+'vinish-farmer-detail-body_'+texname+'_normal.jpg'
 for f in (color_path,normal_path):
  need(('res://'+f).encode()+b'\0' in scene_raw,'actual prior packed role material external texture '+f)
  with Image.open(P/f) as im:need(im.size==(256,256),'old true 256 source '+f)
 with Image.open(P/color_path) as im:
  color=np.asarray(im.convert('RGB'),dtype=float)/255.; med=np.median(color,axis=(0,1));need(np.max(med)-np.min(med)<.002,'authored original neutral texture')
 # Source median old linear luminance vs existing R193 shader's preserved .7156935.
 # The tint adjustment is only a design compensation, not a rendered equivalence claim.
 gain=lin(float(med[0]))/.7156935
 roles[role]={'triangles':count,'vertices':verts,'degenerate':degen,'repeat':repeat,'design_scale':6.25/repeat,'median_old_srgb':float(med[0]),'median_tint_gain':gain,'old_color_path':color_path,'old_normal_path':normal_path,'source_tint_linear_glb':material['pbrMetallicRoughness']['baseColorFactor'],'original_skin_uv_tangent':all(k in ab for k in ['JOINTS_0','WEIGHTS_0','TEXCOORD_0','TANGENT'])}
need(len(roles)==2 and sum(r['triangles'] for r in roles.values())==2736,'two authored original wool roles')
newpaths=['art/native-r145-woven/Fabric019_2K-JPG_'+n+'.jpg.bin' for n in ('Color','NormalGL','Roughness')];pins={}
for f in newpaths:
 b=(P/f).read_bytes();need(sha(b)==sha(pack.read(f)),'same original prior pack 2K '+f)
 with Image.open(P/f) as im:need(im.size==(2048,2048),'actual genuine original 2K '+f)
 pins[f]={'sha256':sha(b),'bytes':len(b),'pixels':[2048,2048]};guards[f]=sha(b)
for f in ['art/native-r145-woven/SOURCE-CREDITS.md','art/native-r83-workers/SOURCE-CREDITS.md','frontier_r193_worker_wool.gdshader','frontier_r193_native_worker_wool.gd','frontier_r83_native_worker_detail.gd','frontier_r224_native_worker_leather.gd','frontier_r46_parallel_fronts_scope.gd']:
 guards[f]=fs(P/f)
need('original source-authored procedural PBR (not a photographic scan claim)' in (P/'art/native-r145-woven/SOURCE-CREDITS.md').read_text(),'official original license and no-photo claim')
need(guards['frontier_r193_worker_wool.gdshader']=='2f895b6d2e7d46565d05f3bfedb3dd21f7723eaa3b1cdd93c037551783500868','existing cloth shader exact');
const='\n# R375: actual original 256px wool trouser and wrap surfaces only.\nconst R375_EXTRA_WOOL:Dictionary={\n'
for k,r in roles.items():
 const+=' '+json.dumps(k)+':'+json.dumps({'triangles':r['triangles'],'repeat':r['repeat'],'degenerate':r['degenerate'],'scale':r['design_scale'],'tint_gain':r['median_tint_gain'],'color':'res://'+r['old_color_path'],'normal':'res://'+r['old_normal_path']},separators=(',',':'))+',\n'
const+='}\nconst R375_WOOL_MIN:=18.\nvar r375_materials:Dictionary={}\nvar r375_error:=""\nvar r375_first_bound_tick:int=-1\n'
def rep(s,a,b):
 need(s.count(a)==1,'ambiguous anchor '+repr(a));return s.replace(a,b)
s=rep(orig,'var r316_last_scope:=false\n','var r316_last_scope:=false\n'+const)
s=rep(s,' super.reset()\n r325_auth_frames',' super.reset()\n r375_materials.clear();r375_error="";r375_first_bound_tick=-1\n r325_auth_frames')
s=rep(s,'  elif current.height<R224WorkerLeather.MIN_PROJECTED:\n   r224_worker_leather.restore(bound[id])','  else:\n   if current.height<R224WorkerLeather.MIN_PROJECTED:r224_worker_leather.restore(bound[id])\n   if current.height<R375_WOOL_MIN:_r375_restore(bound[id])')
s=rep(s,' if _r355_current_leather_step(chosen):return\n r316_next_tick',' if _r355_current_leather_step(chosen):return\n if _r375_extra_wool_step(v,chosen):return\n r316_next_tick')
s=rep(s,'"r355_actual_current_original_leather":r224_worker_leather.current(self,row,current.height)})','"r355_actual_current_original_leather":r224_worker_leather.current(self,row,current.height),"r375_actual_current_original_extra_wool":_r375_current_roles(row,current.height)})')
s=rep(s,'"full_body_hd_claim":false,"actual_raster_verified":false','"r375_new_wool_error":r375_error,"r375_first_current_bound_tick":r375_first_bound_tick,"r375_added_raw_assets":0,"r375_added_texture_uploads":0,"full_body_hd_claim":false,"actual_raster_verified":false')
s+='''
# Existing live role source/hash/UV guard, no new asset, no extra uploads.
# Restore only the override owned by this six-only adapter; the inherited
# R316 two faction cloth and R355 leather roles keep their exact objects.
func _r375_restore(row:Dictionary)->void:
 if not row.has("r375_extra_wool"):return
 var body:MeshInstance3D=row.body
 if is_instance_valid(body) and body.mesh==detail_mesh:
  for slot:int in row.r375_extra_wool:
   var role:Dictionary=row.r375_extra_wool[slot]
   if body.get_surface_override_material(slot)==role.material:body.set_surface_override_material(slot,role.old_override)
 row.r375_extra_wool.clear()

func _restore(row:Dictionary)->void:
 _r375_restore(row)
 super._restore(row)

func _r375_exact_maps()->bool:
 if R193WorkerWool.ShaderSource.code.sha256_text()!=R193WorkerWool.SHADER_SHA:return false
 for pin:Dictionary in R193WorkerWool.PINS:
  var tex:Texture2D=r193_worker_wool.textures.get(pin.key)
  if not r193_worker_wool._same_texture(tex,pin):return false
 return true

func _r375_tint(original:StandardMaterial3D,spec:Dictionary)->Vector3:
 # Design-only median gain compensates source neutral texture changes;
 # preserve relative authored brown pigment without copying the old pixels.
 var c:Color=original.albedo_color
 return Vector3(c.r,c.g,c.b)*float(spec.tint_gain)

func _r375_source_slot(slot:int,role:String)->StandardMaterial3D:
 if not R375_EXTRA_WOOL.has(role) or slot<0 or slot>=body_material_slots.size() or body_material_slots[slot]!=role or detail_mesh==null:return null
 var spec:Dictionary=R375_EXTRA_WOOL[role]
 var source:=detail_mesh.surface_get_material(slot) as StandardMaterial3D
 if source==null or source.resource_name!=role or _triangles(detail_mesh,slot)!=int(spec.triangles):return null
 if source.albedo_texture==null or source.normal_texture==null or source.albedo_texture.get_size()!=Vector2(256,256) or source.normal_texture.get_size()!=Vector2(256,256):return null
 if source.albedo_texture.resource_path!=spec.color or source.normal_texture.resource_path!=spec.normal or ResourceLoader.load(spec.color)!=source.albedo_texture or ResourceLoader.load(spec.normal)!=source.normal_texture:return null
 if not source.normal_enabled or absf(source.roughness-.95)>.01 or source.metallic!=0. or source.cull_mode!=BaseMaterial3D.CULL_BACK or source.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or source.uv1_triplanar or not source.uv1_scale.is_equal_approx(Vector3.ONE):return null
 var a:Array=detail_mesh.surface_get_arrays(slot)
 var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ta:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if uv.size()!=p.size() or ta.size()!=p.size()*4 or absf(_r115_rest_repeat(slot)-float(spec.repeat))>.03:return null
 var deg:int=0
 for i:int in range(0,ix.size(),3):
  if absf((uv[ix[i+1]]-uv[ix[i]]).cross(uv[ix[i+2]]-uv[ix[i]]))*.5<=1.e-10:deg+=1
 if deg!=int(spec.degenerate):return null
 return source

func _r375_expected_material(slot:int,role:String,source:StandardMaterial3D)->ShaderMaterial:
 if not _r375_exact_maps():return null
 var key:Array=[slot,source.get_instance_id()]
 if r375_materials.has(key):return r375_materials[key]
 var spec:Dictionary=R375_EXTRA_WOOL[role]
 var m:=ShaderMaterial.new();m.shader=R193WorkerWool.ShaderSource
 var parameters:Dictionary={"wool_color":r193_worker_wool.textures.color,"wool_normal":r193_worker_wool.textures.normal,"wool_rough":r193_worker_wool.textures.rough,"faction_dye":_r375_tint(source,spec),"physical_scale":float(spec.scale),"source_specular":source.metallic_specular}
 for k:String in parameters:m.set_shader_parameter(k,parameters[k])
 for k:String in parameters:
  if m.get_shader_parameter(k)!=parameters[k]:return null
 r375_materials[key]=m
 return m

func _r375_exact_row(row:Dictionary,slot:int,entry:Dictionary)->bool:
 var role:String=body_material_slots[slot]
 if not R375_EXTRA_WOOL.has(role):return false
 var body:MeshInstance3D=row.body;var source:StandardMaterial3D=entry.source;var m:ShaderMaterial=entry.material
 if not _r115_current_body(row,body) or body.get_surface_override_material(slot)!=m or body.get_active_material(slot)!=m or source!=body.mesh.surface_get_material(slot) or m.shader!=R193WorkerWool.ShaderSource:return false
 var spec:Dictionary=R375_EXTRA_WOOL[role]
 if m.get_shader_parameter("faction_dye")!=_r375_tint(source,spec) or absf(float(m.get_shader_parameter("physical_scale"))-float(spec.scale))>.00001:return false
 if not _r375_exact_maps():return false
 for pin:Dictionary in R193WorkerWool.PINS:
  if m.get_shader_parameter("wool_"+pin.key)!=r193_worker_wool.textures[pin.key]:return false
 return true

func _r375_current_roles(row:Dictionary,height:float)->Array:
 if height<R375_WOOL_MIN or not row.has("r375_extra_wool") or row.r375_extra_wool.size()!=2:return []
 var result:Array=[]
 for slot:int in row.r375_extra_wool:
  var entry:Dictionary=row.r375_extra_wool[slot]
  if not _r375_exact_row(row,slot,entry):return []
  var role:String=body_material_slots[slot];var spec:Dictionary=R375_EXTRA_WOOL[role]
  result.append({"role":role,"old_source_color_and_normal_pixels":[256,256],"actual_original_2k_color_normal_rough_pixels":[2048,2048,2048],"actual_role_triangles":spec.triangles,"actual_original_authored_uv_degenerate_normal_gated":spec.degenerate,"actual_existing_shared_map_objects":true,"actual_same_native_skin_animation_tools":true,"original_tint":entry.source.albedo_color.to_html(false),"design_median_gain":spec.tint_gain,"design_uv_scale":spec.scale})
 return result

func _r375_extra_wool_step(v,chosen:Array)->bool:
 if not r375_error.is_empty() or not _r375_exact_maps():return false
 for a:Dictionary in chosen:
  if not bound.has(a.id) or a.height<R375_WOOL_MIN:continue
  var row:Dictionary=bound[a.id];var body:MeshInstance3D=row.body
  # The current native selection, animation, tools, exact R316 faction
  # wool slots and original body must still be present. No visibility scope widen.
  if a.body!=body or not _r115_current_body(row,body) or not is_instance_valid(row.r316_selection) or row.actor.get_node_or_null("Selection")!=row.r316_selection:continue
  if not row.has("r193_cloth") or row.r193_cloth.size()!=2:continue
  var base_cloth_good:bool=true
  for base_slot:int in row.r193_cloth:
   if not _r316_current_material(row,base_slot):base_cloth_good=false;break
  if not base_cloth_good:continue
  var existing:=_r375_current_roles(row,a.height)
  if existing.size()==2:continue
  _r375_restore(row)
  var replacements:Dictionary={}
  for role:String in R375_EXTRA_WOOL:
   var slot:int=body_material_slots.find(role);var source:=_r375_source_slot(slot,role)
   if source==null or body.get_active_material(slot)!=source or body.get_surface_override_material(slot)!=null:r375_error="exact original native wool slot held: "+role;return false
   var m:=_r375_expected_material(slot,role,source)
   if m==null:r375_error="exact original 2K reused wool map held: "+role;return false
   replacements[slot]={"source":source,"material":m,"old_override":body.get_surface_override_material(slot)}
  if replacements.size()!=2:return false
  row["r375_extra_wool"]=replacements
  for slot:int in replacements:body.set_surface_override_material(slot,replacements[slot].material)
  if _r375_current_roles(row,a.height).size()!=2:
   _r375_restore(row);r375_error="exact current native extra wool assignment held";return true
  if r375_first_bound_tick<0:r375_first_bound_tick=v.sim.ticks
  return true
 return false
'''
# Scope: one existing source code path, no shader or geometry modification.
need(s.count('func _restore(')==1 and s.count('super._restore(row)')==1,'subclass restore chain exact')
need('r355_actual_current_original_leather' in s and 'if _r355_current_leather_step(chosen):return' in s and 'if _r375_extra_wool_step(v,chosen):return' in s,'existing leather first and bounded same frame')
need('ImageTexture.create' not in s and 'Image.new' not in s and 'ArrayMesh.new' not in s,'no duplicate raw upload or geometry fabrication')
need(not any(re.match(r'^\s*\t',line) for line in s[s.index('func _r375_restore'):].splitlines()),'new direct helper uses existing spaces indentation')
(D/file).write_text(s); patch=''.join(difflib.unified_diff(orig.splitlines(True),s.splitlines(True),fromfile='a/'+file,tofile='b/'+file));(D/'source.patch').write_text(patch)
receipt={'schema':'vc-r375-six-extra-worker-wool-source/1','source_only':True,'official_actual_base_r366_import_sha256':fs(B/'actual-import-receipt.json'),'official_actual_base_r366_source_receipt_sha256':fs(B/'source-receipt.json'),'base_source_files_sha256':I['source_files_sha256'],'prior_actual_packed_import_reference_sha256':fs(E),'unchanged_authenticated_import_bytes':imports,'guard_pins':guards,'source_roles':roles,'actual_original_map_files':pins,'asset_license':'ambientCG Fabric019 CC0 original source-authored procedural 2K; Vinish.Dev CC BY 4.0 authored farmer existing geometry','source_change':{'path':file,'before':sha(orig.encode()),'after':sha(s.encode())},'new_source_paths':0,'new_shader_paths':0,'new_uid_paths':0,'new_raw_asset_paths':0,'additional_texture_uploads':0,'old_color_and_normal_pixels':256,'original_new_color_normal_roughness_pixels':2048,'source_only_additional_original2k_role_triangles_per_worker':2736,'source_only_additional_nondegenerate_original_uv_triangles_per_worker':2664,'previous_source_skin_tool_geometry_animation_untouched':True,'max_current_workers':3,'min_logical_projected_height':18,'other_worker_body_roles_unchanged':True,'full_body_hd_claim':False,'physical_tile_metadata_known':False,'actual_new_runtime':False,'actual_new_raster':False,'actual_phone_verified':False,'static_checks':'exact GLB role/index/UV/bind; old dimensions/pin and actual packed imports; exact original three CC0 raw files; source anchors and helper ownership, no Godot parser yet','limitations':'Current R366 actual source and prior packed import equality only. R375 source conditional; not rendered, uploaded or parsed. Original neutral tint compensation is a design estimate, not pixel-identical result. Face/hair/skin/other roles remain untouched. Existing material topology, normal gating and original fallback retained.'}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n'); lane={'lane':'R375 current six own workers original wool trousers and wraps, 2736 exact authored role triangles; reuse original CC0 2K color/normal/rough; no new GPU map, native animation/skin/selection unchanged','base_actual_import_sha256':fs(B/'actual-import-receipt.json'),'base_source_receipt_sha256':fs(B/'source-receipt.json'),'files':{file:{'before':sha(orig.encode()),'after':sha(s.encode()),'from':'vc-r375-unit-art-prep/'+file}},'receipt':'vc-r375-unit-art-prep/source-receipt.json','receipt_sha256':fs(D/'source-receipt.json'),'patch':'vc-r375-unit-art-prep/source.patch','patch_sha256':fs(D/'source.patch'),'guard_pins':guards,'import_guard_pins':imports,'source_only':True};(D/'lane.json').write_text(json.dumps(lane,indent=2,sort_keys=True)+'\n');print('PASS source-only',lane['receipt_sha256'],lane['files'][file],roles)
