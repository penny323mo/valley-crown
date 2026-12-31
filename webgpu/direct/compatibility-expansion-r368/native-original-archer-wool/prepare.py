#!/usr/bin/env python3
"""Source-only actual imported native original archer LOD/role proof, no engine."""
from pathlib import Path
import json,hashlib,struct,difflib,re,sys,base64
import numpy as np,zstandard
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r361-integrated-private-source';P=B/'project';Q=W/'vc-r366-integrated-product-prep/source-receipt.json';E=W/'vc-r361-split-native-only-export/export-receipt.json'
sha=lambda x:hashlib.sha256(x).hexdigest();fs=lambda p:sha(p.read_bytes());read=lambda p:json.loads(p.read_text())
def need(ok,msg):
 if not ok:raise ValueError(msg)
need(fs(B/'actual-import-receipt.json')=='176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1' and fs(Q)=='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed' and fs(E)=='8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655','exact actual R361 and sealed R366 source')
compose=read(Q);src='art/frontier_units/archer.glb';atlas='art/frontier_units/archer_archer_atlas.png';raw=(P/src).read_bytes();need(sha(raw)=='802a9be2b7b21b78ca4374602aa2e4be3a4128361fd58271853f3652002e5d7d','native original source')
need(fs(P/atlas)=='7305bf3ac740a73c819e7ae75703132c7135a0fd4dccf6ba377875aad287151e','original native atlas')
with Image.open(P/atlas) as im:need(im.size==(1024,1024),'exact original 1K atlas')
# Exact original pack inspection. This is the actual R361 pack, not the
# derivative role-art source whose different LOD order has held before.
inspector=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py');need(fs(inspector)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db','exact PCK reader')
sys.path.insert(0,str(inspector.parent));from inspect_spacing_pck import Pack
pack=Pack(next(Path('/tmp/vc-r361-native-adoption-stage').glob('*.pck')));audit=read(E)['audit'];native=[];web=[];imports={}
for path in (src,atlas):
 native.append({'path':'res://'+path,'sha':fs(P/path),'bytes':(P/path).stat().st_size})
 key=path+'.import';data=pack.read(key);web.append({'path':'res://'+key,'sha':sha(data),'bytes':len(data)})
 # Read actual packed remap; unique exact actual imported destination.
 text=data.decode();dest,=re.findall(r'^path="res://([^"\r\n]+)"$',text,re.M);payload=pack.read(dest);need(sha(payload)==fs(P/dest),'actual R361 retained imported bytes '+dest)
 need(audit['packed_imports'].get(dest)==sha(payload),'actual export import hash '+dest)
 web.append({'path':'res://'+dest,'sha':sha(payload),'bytes':len(payload)});imports[dest]=sha(payload)
 if path==src:scn=payload;scene=dest
# Godot actual RSCC block stream Zstd mode2, exact original native imported
# compressed resource from existing actual pack, no imported tool invocation.
need(scn[:4]==b'RSCC','Godot compressed binary resource');mode,bs,total=struct.unpack_from('<III',scn,4);need(mode==2 and bs==4096,'fixed zstd block format');N=total//bs+1;lens=struct.unpack_from('<'+'I'*N,scn,16);o=16+4*N;need(o+sum(lens)==len(scn)-4 and scn[-4:]==b'RSCC','exact compressed extent');chunks=[]
for n in lens:chunks.append(zstandard.ZstdDecompressor().decompress(scn[o:o+n],max_output_size=bs));o+=n
dec=b''.join(chunks);need(len(dec)==total,'exact decompressed length')
def props(k):
 rows=[];i=0;tag=k.encode()+b'\0'
 while True:
  i=dec.find(tag,i)
  if i<0:break
  at=i+len(tag);ty,n=struct.unpack_from('<II',dec,at);need(ty==31 and at+8+n<len(dec),'packed byte property '+k);rows.append(dec[at+8:at+8+n]);i+=len(tag)
 return rows
vd=props('vertex_data');ad=props('attribute_data');ixraw=props('index_data');need([len(x) for x in vd]==[123400,1920] and [len(x) for x in ad]==[74040,1152] and [len(x) for x in ixraw]==[32256,264],'exact two native surface array lengths')
pos=np.frombuffer(vd[0][:6170*12],dtype='<f4').reshape(-1,3);uv=np.ndarray((6170,2),dtype='<f4',buffer=ad[0],offset=4,strides=(12,4));color=np.ndarray((6170,4),dtype='u1',buffer=ad[0],strides=(12,1));ix=np.frombuffer(ixraw[0],dtype='<u2').reshape(-1,3)
index_shas=[sha(np.frombuffer(x,dtype='<u2').astype('<i4').tobytes()) for x in ixraw];need(index_shas==['43d754893334344510b630366dfa40c6cb27c7022bb4afeedad65e0af8372e05','7e944fabfef3c523a40f4fd133df2771f4eb4dc71c41baa6b5fe92560096628c'],'exact native original imported index order')
par=np.arange(len(pos));seen={}
def find(i):
 while i!=par[i]:i=par[i]
 return i
def join(i,j):
 i,j=find(i),find(j);par[max(i,j)]=min(i,j)
for i,v in enumerate(pos):
 k=tuple(np.round(v*10000).astype(int))
 if k in seen:join(i,seen[k])
 else:seen[k]=i
for i,j,k in ix:join(i,j);join(i,k)
for i in range(len(par)):par[i]=find(i)
roles={};roleids={}
for k in sorted(set(par)):
 ids=np.where(par==k)[0];f=ix[par[ix[:,0]]==k];n=len(f)
 if n not in (522,95,176):continue
 name={522:'hood',95:'torso',176:'trouser'}[n];need(name not in roles and len(ids)=={522:354,95:81,176:126}[n] and np.all(color[ids]==255),'exact authored cloth components and vertex colors');p=pos[ids];roles[name]={'source_triangles':n,'vertices':len(ids),'minimum':p.min(0).tolist(),'maximum':p.max(0).tolist(),'imported_component_root':int(k),'native_original_shape':True};roleids[name]=k
need(len(roles)==3,'three exact original imported components');mask=np.isin(par,list(roleids.values()));need(np.bincount(mask[ix].sum(1),minlength=4).tolist()==[4583,0,0,793],'exact original full role partition')
selected=ix[mask[ix].sum(1)==3];x=uv[selected[:,1]]-uv[selected[:,0]];y=uv[selected[:,2]]-uv[selected[:,0]];need(np.all(np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])>1e-10),'zero degenerate authored UV triangles')
# Read actual native original packed LOD byte arrays (NOT old role-art LOD).
need(dec.count(b'lods\0')==1,'only first native surface has LOD');i=dec.find(b'lods\0')+5;need(struct.unpack_from('<II',dec,i)==(30,6),'three exact packed float/byte LOD pairs');i+=8;lods=[]
for idx in range(3):
 typ,t,bt,n=struct.unpack_from('<IfII',dec,i);i+=16;need(typ==4 and bt==31 and n%6==0 and i+n<len(dec),'actual LOD dictionary variant shape');b=dec[i:i+n];ar=np.frombuffer(b,dtype='<u2').reshape(-1,3);need(ar.max()<6170,'LOD bounds');counts=np.bincount(mask[ar].sum(1),minlength=4).tolist();need(counts[1:3]==[0,0] and counts[0]>0 and counts[3]>0,'original exact no mixed role native LOD');lods.append({'threshold':t,'index_count':int(ar.size),'index_sha256':sha(ar.astype('<i4').tobytes()),'raw_u16_sha256':sha(b),'kept_triangles':counts[0],'cloth_triangles':counts[3],'base64':base64.b64encode(b).decode()});i+=(n+3)//4*4
need([(x['kept_triangles'],x['cloth_triangles']) for x in lods]==[(1800,353),(564,327),(328,86)] and b'bone_aabbs\0' in dec[i:i+40],'exact actual native source LOD split counts')
# Original true 2K CC0 role originals already in current pack, no duplicate upload.
wool=['art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin','art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin','art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin'];pins={}
for f in wool:
 b=(P/f).read_bytes();need(sha(b)==sha(pack.read(f)),'actual prior packed original wool bytes')
 with Image.open(P/f) as im:need(im.size==(2048,2048),'actual original 2K wool map');pins[f]={'sha256':sha(b),'size':[2048,2048],'bytes':len(b)}
old='frontier_r159_native_archer_wool.gd';view='frontier_r46_parallel_fronts_view.gd';a=(P/old).read_text();b=(W/compose['changed_source'][view]['from']).read_text();need(sha(b.encode())==compose['changed_source'][view]['after'],'exact sealed R366 view');orig={old:a,view:b}
def rep(s,x,y,n=1):need(s.count(x)==n,'exact anchor '+x[:80]);return s.replace(x,y)
constants='\n# R368: original native 6P Warden archer, never reuse role-art LOD order.\nconst R368Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")\nconst R368_SOURCE="res://'+src+'"\nconst R368_ATLAS="res://'+atlas+'"\nconst R368_INDEX_SHA='+json.dumps(index_shas)+'\nconst R368_IMPORTED_POS_SHA="'+sha(pos.astype('<f4').tobytes())+'"\nconst R368_IMPORTED_UV_SHA="'+sha(uv.astype('<f4').tobytes())+'"\nconst R368_MIN_PROJECTED=18.\nconst R368_HOLD_PROJECTED=16.\n'
for name,rows in [('R368_NATIVE_AUTH',native),('R368_WEB_AUTH',web)]:constants+='const '+name+':Array[Dictionary]=[\n'+''.join(' '+json.dumps(x,separators=(',',':'))+',\n' for x in rows)+']\n'
constants+='const R368_LOD_AUTH:Array[Dictionary]=[\n'+''.join(' '+json.dumps(x,separators=(',',':'))+',\n' for x in lods)+']\nvar r368_auth_index:int=0\nvar r368_verified:Dictionary={}\nvar r368_reason:="not_started"\nvar r368_first_bound_tick:int=-1\nvar r368_lods:Array=[]\n'
a=rep(a,'var error:=""\n','var error:=""\n'+constants)
a=rep(a,' bound.clear();textures.clear();cached.clear();session=0;frame=-1;next_tick=0;error=""\n',' bound.clear();textures.clear();cached.clear();session=0;frame=-1;next_tick=0;error=""\n r368_auth_index=0;r368_verified.clear();r368_reason="not_started";r368_first_bound_tick=-1;r368_lods.clear()\n')
# Reuse exact old partition/repack contract as a separately scoped copy.
ma=a[a.index('func _actor(v,id:int)->Dictionary:'):a.index('func _role_groups')]
ma=ma.replace('func _actor(v,id:int)->Dictionary:','func _r368_actor(v,id:int,hold:bool=false)->Dictionary:')
ma=ma.replace(' var d:Dictionary=v.sim.people[id]',' var d:Dictionary=v.sim._actor(v.seat,id,false)\n if d.is_empty() or v.sim.players[d.seat].team!=0:return {}')
ma=ma.replace('or not actor.get_meta("compact_weathered_role",false)','or actor.get_meta("compact_weathered_role",false) or actor.get_meta("role_art_geometry",false) or actor.get_meta("visual_faction","")!="wardens"')
ma=ma.replace('rig.scene_file_path!=SOURCE','rig.scene_file_path!=R368_SOURCE').replace('or not rig.get_meta("weathered_archer_lod_restored",false)','or rig.get_meta("weathered_archer_lod_restored",false) or not rig.scale.is_equal_approx(Vector3.ONE*.68)')
ma=ma.replace(' var body:MeshInstance3D',' var h:float=v.camera.unproject_position(actor.global_position+Vector3.UP*1.32).distance_to(v.camera.unproject_position(actor.global_position))\n if h<(R368_HOLD_PROJECTED if hold else R368_MIN_PROJECTED):return {}\n var body:MeshInstance3D')
ma=ma.replace(' return {"actor":actor',' var gear:=sk.get_node_or_null("Wardrobe_spine_03") as BoneAttachment3D\n if gear==null or gear.bone_name!=&"spine_03" or gear.get_child_count()!=1 or not gear.get_child(0) is MeshInstance3D or int(actor.get_meta("wardrobe_parts",0))!=1:return {}\n return {"gear":gear,"gear_mesh":gear.get_child(0),"actor":actor')
mg=a[a.index('func _role_groups'):a.index('func _partition')].replace('func _role_groups','func _r368_roles')
mg=rep(mg,'b.position.y>1.43 and b.position.y<1.48 and b.end.y>1.85 and b.end.y<1.90 and b.position.z<-.28 and b.position.z>-.32','b.position.y>1.52 and b.position.y<1.53 and b.end.y>1.86 and b.end.y<1.87 and b.position.z<-.19 and b.position.z>-.20')
mb=a[a.index('func _build(r:Dictionary)->Dictionary:'):a.index('func tick(v):')].replace('func _build(r:Dictionary)->Dictionary:','func _r368_build(r:Dictionary)->Dictionary:')
mb=rep(mb,'if mesh==null or body.material_override','if mesh==null or mesh.resource_path.get_slice("::",0)!=R368_SOURCE or body.material_override')
mb=rep(mb,' if FileAccess.get_sha256(SOURCE)!=SOURCE_SHA or FileAccess.get_sha256(ATLAS)!=ATLAS_SHA or ShaderSource.code.sha256_text()!=SHADER_SHA:return {}',' if not _r368_authenticated() or m.albedo_texture.resource_path!=R368_ATLAS or ResourceLoader.load(R368_ATLAS)!=m.albedo_texture or ShaderSource.code.sha256_text()!=SHADER_SHA:return {}')
mb=rep(mb,'!=Data.INDEX_SHA[i]','!=R368_INDEX_SHA[i]')
mb=rep(mb,' var role:=_role_groups(a)',' var pbytes:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uvbytes:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]\n if _r368_digest(pbytes.to_byte_array())!=R368_IMPORTED_POS_SHA or _r368_digest(uvbytes.to_byte_array())!=R368_IMPORTED_UV_SHA:return {}\n var role:=_r368_roles(a)')
mb=rep(mb,' var lods:Array=Data.rows()',' var lods:Array=_r368_decode_lods()')
mb=rep(mb,'  if part.is_empty() or part.kept.is_empty() or part.cloth.is_empty():return {}','  if part.is_empty() or part.kept.is_empty() or part.cloth.is_empty():return {}\n  var expected:Dictionary={}\n  for pin:Dictionary in R368_LOD_AUTH:\n   if threshold==pin.threshold:expected=pin;break\n  if expected.is_empty() or part.kept.size()!=int(expected.kept_triangles)*3 or part.cloth.size()!=int(expected.cloth_triangles)*3:return {}')
# Existing exact array/LOD/tangent shader path remains. New native material
# retains same mesh body pose/skin and old two other mesh materials.
a+='''
func _r368_scope(v)->bool:
 return enabled() and R368Scope.active_view(v) and v.sim.r218_identity() and not v.orientation_suspended

func _r368_digest(raw:PackedByteArray)->String:
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(raw);return h.finish().hex_encode()

func _r368_pins()->Array:
 return R368_WEB_AUTH if OS.has_feature("web") else R368_NATIVE_AUTH

func _r368_authenticated()->bool:
 return r368_auth_index==_r368_pins().size() and r368_verified.size()==_r368_pins().size()

func _r368_auth_step()->bool:
 var pins:Array=_r368_pins()
 if r368_auth_index>=pins.size():return false
 var pin:Dictionary=pins[r368_auth_index];var f:=FileAccess.open(pin.path,FileAccess.READ)
 if f==null:return false
 var count:=f.get_length();f.close()
 if count!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
 r368_verified[pin.path]=pin.sha;r368_auth_index+=1;return true

func _r368_decode_lods()->Array:
 if not r368_lods.is_empty():return r368_lods
 var rows:Dictionary={}
 for pin:Dictionary in R368_LOD_AUTH:
  var raw:=Marshalls.base64_to_raw(pin.base64)
  if raw.size()!=int(pin.index_count)*2 or _r368_digest(raw)!=pin.raw_u16_sha256:return []
  var ix:=PackedInt32Array();ix.resize(int(pin.index_count))
  for i:int in ix.size():
   ix[i]=raw.decode_u16(i*2)
   if ix[i]>=6170:return []
  if LodRestore.digest(ix)!=pin.index_sha256:return []
  rows[float(pin.threshold)]=ix
 if rows.size()!=3:return []
 r368_lods=[rows,{}];return r368_lods

# Existing exact authenticated uploaded Fabric019 objects only. Do not
# decode/duplicate a second set of three 2K images. If neither shared owner
# has exact ready source maps yet, keep original native archer visible.
func _r368_shared_maps(v)->bool:
 var w=v.r316_worker.r193_worker_wool;var s=v.r359_spear.r145_woven
 var candidate:Dictionary={}
 for pin:Dictionary in PINS:
  var tex:=w.textures.get(pin.key) as Texture2D if w.error.is_empty() else null
  if tex==null and s.failure.is_empty():tex=s.textures.get(pin.key) as Texture2D
  if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048 or not tex.resource_name.contains(pin.sha):return false
  candidate[pin.key]=tex
 if not textures.is_empty():
  for pin:Dictionary in PINS:
   if textures.get(pin.key)!=candidate.get(pin.key):return false
  return true
 textures=candidate;return true

'''+ma+'\n'+mg+'\n'+mb+'''
func _r368_same_current(r:Dictionary,c:Dictionary)->bool:
 if c.is_empty() or c.actor!=r.actor or c.body!=r.body or c.rig!=r.rig or c.sk!=r.sk or c.anim!=r.anim or c.selection!=r.selection or c.gear!=r.gear or c.gear_mesh!=r.gear_mesh:return false
 if r.body.mesh!=r.mesh or r.body.skin!=r.skin or r.body.transform!=r.pose or r.body.get_active_material(2)!=r.material:return false
 for pin:Dictionary in PINS:
  if r.material.get_shader_parameter("weave_"+pin.key)!=textures.get(pin.key):return false
 return true

func _r368_hold(why:String):
 for r:Dictionary in bound.values():_restore(r)
 bound.clear();error=why;r368_reason="held"

func tick_six(v):
 if not _r368_scope(v):
  if session!=0:reset()
  return
 if session!=v.sim.get_instance_id():reset();session=v.sim.get_instance_id()
 if not error.is_empty():return
 for id:int in bound.keys():
  var c:=_r368_actor(v,id,true)
  if not _r368_same_current(bound[id],c):_restore(bound[id]);bound.erase(id)
 if v.match_paused or v.match_menu_open() or v.expanded_map_open() or v.debrief!=null or v.sim.ticks<26 or v.sim.ticks<next_tick:return
 var candidates:Array=[]
 for id:int in v.units:
  var row:=_r368_actor(v,id,bound.has(id))
  if not row.is_empty():row["id"]=id;candidates.append(row)
 candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,CAP);var ids:Array=chosen.map(func(r):return r.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 if chosen.is_empty():r368_reason="awaiting_current_close_own_archer";next_tick=v.sim.ticks+13;return
 var now_frame:int=Engine.get_process_frames()
 if frame==now_frame or v.r316_worker.r316_last_frame==now_frame or v.r359_spear.r359_last_frame==now_frame or v.r366_horse.r366_last_frame==now_frame:return
 if not _r368_authenticated():
  frame=now_frame;r368_reason="authenticating_original_native_archer"
  if not _r368_auth_step():_r368_hold("exact original native archer source/import held")
  return
 if not _r368_shared_maps(v):
  if not bound.is_empty():_r368_hold("exact shared original wool provider held")
  else:r368_reason="awaiting_existing_exact_original_wool_maps";next_tick=v.sim.ticks+13
  return
 for r:Dictionary in chosen:
  if bound.has(r.id):continue
  frame=now_frame
  var body:MeshInstance3D=r.body;var data:=_r368_build(r)
  if data.is_empty():_r368_hold("exact current native archer original mesh/LOD/material guard held");return
  r["original_mesh"]=body.mesh;r["override0"]=body.get_surface_override_material(0);r["override1"]=body.get_surface_override_material(1)
  r["mesh"]=data.mesh;r["material"]=data.material;r["role_counts"]=data.role_counts;r["lod_counts"]=data.lod_counts;r["pose"]=body.transform
  body.set_surface_override_material(0,null);body.set_surface_override_material(1,null);body.mesh=data.mesh
  if not _r368_same_current(r,_r368_actor(v,r.id,true)):
   _restore(r);_r368_hold("exact original native skin, bow equipment or LOD binding held");return
  bound[r.id]=r
  if r368_first_bound_tick<0:r368_first_bound_tick=v.sim.ticks
  r368_reason="actual_current_native_archer_role_bound";return
 r368_reason="current_native_archer_candidates_settled";next_tick=v.sim.ticks+13

func six_receipt(v)->Dictionary:
 var rows:Array=[]
 if _r368_scope(v) and v.sim.get_instance_id()==session and _r368_authenticated():
  for id:int in bound:
   var r:Dictionary=bound[id]
   if not _r368_same_current(r,_r368_actor(v,id,true)):continue
   rows.append({"id":id,"actual_current_original_2k_color_normal_rough":[2048,2048,2048],"actual_role_counts":r.role_counts,"actual_original_native_lod_partition":r.lod_counts,"actual_same_skin_animation_selection_and_original_equipment":true,"actual_original_author_full_mesh_triangles":5420,"actual_other_legacy_source_triangles":4627,"actual_original_atlas_pixels":1024,"actual_new_map_upload_count":0,"full_archer_hd_claim":false})
 return {"schema":"vc-r368-six-original-native-archer-authored-wool/1","current_rows":rows,"actual_source_authenticated":_r368_authenticated(),"actual_original_source_auth_files":r368_verified.size(),"actual_first_bound_tick":r368_first_bound_tick,"current_cap":CAP,"reason":r368_reason,"error":error,"actual_raster_verified":false,"physical_phone_verified":false,"actual_gameplay_mutation":false}
'''
b=rep(b,'var r366_horse=R366Horse.new()\n','var r366_horse=R366Horse.new()\nconst R368Archer=preload("res://frontier_r159_native_archer_wool.gd")\nvar r368_archer=R368Archer.new()\n')
b=rep(b,'\tr366_horse.tick_six(self)\n','\tr366_horse.tick_six(self)\n\tr368_archer.tick_six(self)\n')
b=rep(b,'r366_horse.reset();r316_worker.reset()','r366_horse.reset();r368_archer.reset();r316_worker.reset()',2)
b=rep(b,'\t\tresult["r366_native_six_authored_cavalry"]=r366_horse.six_receipt(self)\n','\t\tresult["r366_native_six_authored_cavalry"]=r366_horse.six_receipt(self)\n\t\tresult["r368_native_six_authored_archer"]=r368_archer.six_receipt(self)\n')
# Old methods untouched except reset extra vars. No new source resource or UID.
for name in ['_actor','_role_groups','_partition','_build','tick','receipt','_restore','_load']:
 pat=r'^func '+name+r'\(.*?(?=^func |\Z)';o=re.search(pat,orig[old],re.M|re.S);n=re.search(pat,a,re.M|re.S);need(o is not None and n is not None and (n.group().startswith(o.group()) if name=='receipt' else n.group()==o.group()),'old method unchanged '+name)
need('r368_archer.reset()' in b and b.count('r368_archer.reset()')==2 and b.count('r368_archer.tick_six(self)')==1,'exact view lifecycle')
files={};patch=''
for f,text in [(old,a),(view,b)]:
 (D/f).write_text(text);patch+=''.join(difflib.unified_diff(orig[f].splitlines(True),text.splitlines(True),'a/'+f,'b/'+f));files[f]={'before':sha(orig[f].encode()),'after':sha(text.encode()),'from':str((D/f).relative_to(W))}
(D/'source.patch').write_text(patch)
receipt={'schema':'vc-r368-six-original-native-archer-wool-source/1','source_only':True,'base_actual_R361_import':fs(B/'actual-import-receipt.json'),'base_sealed_R366_compose':fs(Q),'actual_prior_packed_export':fs(E),'actual_original_import_resource':scene,'actual_original_import_sha256':sha(scn),'actual_decompressed_import_sha256':sha(dec),'original_native_source_pins':native,'actual_prior_packed_remap_import_pins':web,'original_native_import_guard_pins':imports,'actual_exact_native_imported_original_index_hashes':index_shas,'actual_imported_original_position_sha256':sha(pos.astype('<f4').tobytes()),'actual_imported_original_uv_sha256':sha(uv.astype('<f4').tobytes()),'actual_imported_native_source_role_components':roles,'actual_imported_full_role_partition':[4583,733+60],'actual_imported_original_lod_partitions':[{k:v for k,v in x.items() if k!='base64'} for x in lods],'actual_second_native_surface_triangles':44,'actual_second_native_surface_has_lods':False,'original2k_wool_pins':pins,'original_source_CC0_role':'Quaternius/KayKit original native source; ambientCG Fabric019 CC0 genuine original 2K color normalGL roughness','actual_source_imported_uv_degenerate_selected_faces':0,'no_mixed_role_lod_triangles_exact_actual_source':True,'old_role_art_lod_order_not_reused':True,'new_texture_uploads':0,'new_binary_assets':0,'max_current_native_archers':2,'source_role_triangles':793,'other_original_1024_atlas_triangles':4627,'actual_source_old_4P_logic_preserved':True,'actual_new_engine_parser':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False,'public':False,'files':files,'patch_sha256':fs(D/'source.patch')}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');(D/'lane.json').write_text(json.dumps({'lane':'R368 six current own original native archer: exact imported 793 wool role triangles; genuine shared original2K Fabric019 color/normal/rough; exact THREE original native LOD partitions distinct from role-art and same native skin/equipment/camera; no new texture uploads; source-only','base_source_recipe_sha256':fs(Q),'files':files,'patch':str((D/'source.patch').relative_to(W)),'patch_sha256':fs(D/'source.patch'),'receipt':str((D/'source-receipt.json').relative_to(W)),'receipt_sha256':fs(D/'source-receipt.json'),'guard_pins':{f:fs(P/f) for f in (src,atlas,*wool,'art/native-r145-woven/SOURCE-CREDITS.md','frontier_r159_archer_wool.gdshader','frontier_r46_parallel_fronts_scope.gd','frontier_units.gd','frontier_equipment.gd','frontier_archer_lod_restore.gd')},'import_guard_pins':imports,'source_only':True},sort_keys=True,indent=2)+'\n');print('PASS',fs(D/'source-receipt.json'),fs(D/'source.patch'))
