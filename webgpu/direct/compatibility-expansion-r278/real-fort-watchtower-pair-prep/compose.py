from pathlib import Path
import hashlib,json,struct,difflib,subprocess,math
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r273-integrated-private-source';P=B/'project';B2=W/'vc-r270-integrated-private-source'/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(p,h):
 assert sha(p)==h;return json.loads(p.read_text())
k='frontier_r78_native_detailed_keep.gd';src=P/k;source_sha=sha(src);assert sha(B2/k)==source_sha
asset=P/'art/fort/fort.gltf';raw=P/'art/fort/modular_fort_01.bin';j=load(asset,'5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e')
assert sha(raw)=='de86e71af4cd5b37006914a8e7ae7de59b245b73364317f1886285a6aa797f57'
node=j['nodes'][1];assert node['name']=='tower_round' and node['mesh']==1 and 1 in j['scenes'][j.get('scene',0)]['nodes']
data=raw.read_bytes();verts=[];slots=[]
for prim in j['meshes'][1]['primitives']:
 acc=j['accessors'][prim['attributes']['POSITION']];bv=j['bufferViews'][acc['bufferView']];assert acc['componentType']==5126 and acc['type']=='VEC3'
 off=bv.get('byteOffset',0)+acc.get('byteOffset',0);stride=bv.get('byteStride',12)
 v=[struct.unpack_from('<3f',data,off+stride*i) for i in range(acc['count'])]
 verts+=v;idx=j['accessors'][prim['indices']];assert idx['count']%3==0
 slots.append({'name':j['materials'][prim['material']]['name'],'triangles':idx['count']//3,'vertices':len(v)})
assert sum(s['triangles'] for s in slots)==4772 and all(all(math.isfinite(x) for x in p) for p in verts)
lo=[min(p[i] for p in verts) for i in range(3)];hi=[max(p[i] for p in verts) for i in range(3)]
assert all(abs(a-b)<.001 for a,b in zip(lo,[-7.91963768,4.768e-7,-7.91855335]))
assert all(abs(a-b)<.001 for a,b in zip(hi,[7.91880703,13.49815178,7.91989136]))
# Raw glTF Z differs from Godot conversion sign; normalized symmetric envelope
# makes proof conservative under both orientations and four cardinal seat yaws.
size=[1.26,1.72,1.26];base=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]
fits=[]
for sign in [-1,1]:
 for yaw in [0,90,180,270]:
  ang=math.radians(yaw); c=math.cos(ang);s=math.sin(ang)
  highest=0;physical=0
  for p in verts:
   x,y,z=[(p[i]-base[i])*size[i]/(hi[i]-lo[i]) for i in range(3)];x+=sign*1.83;y+=.035;z+=.60
   wx=c*x+s*z;wz=-s*x+c*z
   # Actual fixed camera 45deg horizontal heading and elevation: conservative both horizontal signs.
   physical=max(physical,abs(wx),abs(wz))
   highest=max(highest,abs(wx)+y/math.sqrt(2),abs(wz)+y/math.sqrt(2))
  assert physical<3.825 and highest<3.825
  fits.append({'shoulder_sign':sign,'seat_yaw_degrees':yaw,'physical_abs_max_m':physical,'conservative_projected_ground_abs_max_m':highest,'occupied_square_extent_m':3.825})
text=src.read_text()
tag='var r263_committed:=false\n'
assert text.count(tag)==1
text=text.replace(tag,tag+'''# Optional distinct genuine authored round shoulder bastions, no merged
# geometry or model/query additions. Only after original 2K masonry commit.
const R278_FLAG="--r278-native-fort-round-shoulders-private"
const R278_SOURCE="res://art/fort/fort.gltf"
const R278_SOURCE_SHA="5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e"
const R278_DIMENSIONS=Vector3(1.26,1.72,1.26)
var r278_holder:Node3D
var r278_parts:Array[MeshInstance3D]=[]
var r278_source_mesh:Mesh
var r278_error:=""
var r278_last_actor_tick:int=-1
var r278_last_camera:=Transform3D.IDENTITY
var r278_safe:=false
''')
tag='func reset():\n'
text=text.replace(tag,tag+'''\tif is_instance_valid(r278_holder):r278_holder.hide();r278_holder.queue_free()
\tr278_holder=null;r278_parts.clear();r278_source_mesh=null;r278_error="";r278_last_actor_tick=-1;r278_last_camera=Transform3D.IDENTITY;r278_safe=false
''',1)
tag='func r263_tick(v)->bool:\n'
text=text.replace(tag,'''# The existing query body and logical footprint remain authoritative.
# Refuse an authored tower if its current projected ground point would
# resolve to anything other than the real own keep; refuse actor occlusion
# not already covered by the original authoritative keep query volume.
func _r278_current_safe(v)->bool:
\tif not current_visible_detail(v) or v.camera==null or r278_parts.size()!=2:return false
\tvar footprint:Array=v.sim.civic_keep_footprint(v.seat)
\tvar ray:Vector3=-v.camera.global_transform.basis.z
\tvar base:Node3D=v.keep_views[v.seat]
\tfor part:MeshInstance3D in r278_parts:
\t\tif not is_instance_valid(part) or part.mesh!=r278_source_mesh or part.layers!=original_layers or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return false
\t\tfor local:Vector3 in _corners(part.mesh.get_aabb()):
\t\t\tvar world:Vector3=part.to_global(local)
\t\t\tvar cell:Vector2i=v.cell_at(world)
\t\t\tif cell not in footprint or not _current_cell(v,cell) or v.camera.is_position_behind(world):return false
\t\t\tvar ground:Vector3=v.ground_on_screen(v.camera.unproject_position(world))
\t\t\tif v.stronghold_at(v.cell_at(ground),ground,ray)!=v.seat:return false
\t\t# Small current-only near keep set; no hidden enemy visibility read.
\t\tfor a:Dictionary in v.sim.people.values():
\t\t\tif v.sim.map.distance(a.pos-v.sim.players[v.seat].keep)>10 or not _current_cell(v,a.pos) or a.hp<=0. or not v.units.has(a.id):continue
\t\t\tvar u:Node3D=v.units[a.id]
\t\t\tif not is_instance_valid(u) or not u.is_visible_in_tree():continue
\t\t\tvar at:Vector3=u.global_position+Vector3.UP*.52
\t\t\tif part.mesh.get_aabb().intersects_segment(part.to_local(at),part.to_local(at-ray*10.))!=null and not Precinct.occludes_anchor(base,at,ray):return false
\treturn true

func _r278_tick(v)->bool:
\tif not R278_FLAG in OS.get_cmdline_user_args() or not _r263_requested():return false
\tif not current_visible_detail(v):
\t\tif is_instance_valid(r278_holder):r278_holder.hide()
\t\tr278_safe=false
\t\treturn false
\tif is_instance_valid(r278_holder):
\t\tif r278_last_actor_tick!=v.sim.ticks or not r278_last_camera.is_equal_approx(v.camera.global_transform):
\t\t\tr278_last_actor_tick=v.sim.ticks;r278_last_camera=v.camera.global_transform
\t\t\tr278_safe=_r278_current_safe(v);r278_holder.visible=r278_safe
\t\treturn false
\tif not _r263_current(v) or not r278_error.is_empty():return false
\tvar frame:int=Engine.get_process_frames()
\tif v.r82_native_architecture.last_upload_frame==frame:return false
\tvar packed:=ResourceLoader.load(R278_SOURCE,"PackedScene") as PackedScene
\tif packed==null:r278_error="authentic Poly Haven tower unavailable";return false
\tvar source:=packed.instantiate()
\tvar mesh_node:=source.find_child("tower_round",true,false) as MeshInstance3D
\tif mesh_node==null or not mesh_node.mesh is ArrayMesh:source.free();r278_error="authentic tower partition unavailable";return false
\tvar mesh:Mesh=mesh_node.mesh
\tif mesh.get_surface_count()!=2 or Curtain.triangle_count(mesh)!=4772:
\t\tsource.free();r278_error="authentic tower triangle count mismatch";return false
\tvar bounds:AABB=mesh.get_aabb()
\tif absf(bounds.size.x-15.83845)>.03 or absf(bounds.size.y-13.49815)>.03 or absf(bounds.size.z-15.83845)>.03:
\t\tsource.free();r278_error="authentic tower dimensions mismatch";return false
\tvar mats:Array[StandardMaterial3D]=[]
\tfor slot:int in range(2):
\t\tvar role:String=Curtain.material_role(mesh.surface_get_material(slot))
\t\tvar expected:String=["wall","trim"][slot]
\t\tvar prior:StandardMaterial3D=mesh.surface_get_material(slot) as StandardMaterial3D
\t\tif role!=expected or prior==null or prior.albedo_texture==null or prior.normal_texture==null or (mesh as ArrayMesh).surface_get_array_index_len(slot)!=[792,3980][slot]*3:
\t\t\tsource.free();r278_error="authentic tower wall/trim source mismatch";return false
\t\tvar m:=prior.duplicate() as StandardMaterial3D
\t\tif m==null:source.free();r278_error="tower material clone unavailable";return false
\t\tm.albedo_texture=v.r70_native_hd.textures.get("fort_wall_diff");m.normal_enabled=true;m.normal_texture=r263_textures.normal
\t\tm.roughness_texture=r263_textures.arm;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
\t\tm.ao_enabled=true;m.ao_texture=r263_textures.arm;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
\t\tm.metallic=0.;m.metallic_texture=null;m.roughness=.95;m.normal_scale=.20 if slot==0 else .15
\t\tm.uv1_triplanar=true;m.uv1_world_triplanar=true;m.uv1_scale=Vector3.ONE*.8
\t\tm.albedo_color=Color(.91,.93,.87) if slot==0 else Color(1.08,1.05,.95)
\t\tm.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
\t\tmats.append(m)
\tsource.free()
\tr278_source_mesh=mesh;r278_holder=Node3D.new();r278_holder.name="R278AuthenticRoundShoulders"
\tr278_holder.hide();v.keep_views[v.seat].add_child(r278_holder)
\tfor side:float in [-1.,1.]:
\t\tvar part:=MeshInstance3D.new();part.mesh=mesh;part.name="AuthenticRoundShoulder"+str(r278_parts.size())
\t\tpart.transform=Curtain.fit(mesh,R278_DIMENSIONS,Vector3(side*1.83,.035,.60),0.)
\t\tpart.layers=original_layers;part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\t\tfor slot:int in range(2):part.set_surface_override_material(slot,mats[slot])
\t\tr278_holder.add_child(part);r278_parts.append(part)
\tr278_last_actor_tick=v.sim.ticks;r278_last_camera=v.camera.global_transform
\tr278_safe=_r278_current_safe(v);r278_holder.visible=r278_safe
\tv.r82_native_architecture.last_upload_frame=frame
\treturn true

func _r278_receipt(v)->Dictionary:
\tvar rows:Array=[]
\tif r278_safe and is_instance_valid(r278_holder) and r278_holder.is_visible_in_tree() and _r278_current_safe(v):
\t\tfor part:MeshInstance3D in r278_parts:
\t\t\tvar bound:bool=true
\t\t\tfor slot:int in range(2):
\t\t\t\tvar m:=part.get_active_material(slot) as StandardMaterial3D
\t\t\t\tif m==null or m.albedo_texture!=v.r70_native_hd.textures.get("fort_wall_diff") or m.normal_texture!=r263_textures.normal or m.ao_texture!=r263_textures.arm or m.roughness_texture!=m.ao_texture:bound=false
\t\t\tif bound:rows.append({"actual_mesh_triangles":4772,"actual_original_source_sha256":R278_SOURCE_SHA,"actual_current_shared_mesh":part.mesh==r278_source_mesh,"actual_mesh_role_pixels":[2048,2048,2048],"actual_native_query_unchanged":true})
\treturn {"schema":"vc-r278-authentic-round-shoulders-private/1","actual_current_rows":rows,"actual_current_count":rows.size(),"actual_total_source_triangles":rows.size()*4772,"error":r278_error,"actual_raster_verified":false}

'''+tag+'''\tif _r278_tick(v):return true
''',1)
tag='"r263_original_fort_masonry":_r263_receipt(v),'
assert text.count(tag)==1;text=text.replace(tag,tag+'"r278_authentic_round_shoulders":_r278_receipt(v),')
dst=D/k;dst.write_text(text)
patch=D/(k+'.patch');patch.write_text(''.join(difflib.unified_diff(src.read_text().splitlines(keepends=True),text.splitlines(keepends=True),'a/'+k,'b/'+k)))
assert subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(src)],check=True,capture_output=True).stdout==dst.read_bytes()
assert subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(dst)],check=True,capture_output=True).stdout==src.read_bytes()
rp=W/'vc-r274-native-web-safe-understory-browser-proof'/'receipt.json'; r={'schema':'vc-r278-authentic-round-shoulders-source/1','source_change':{'path':k,'before':source_sha,'after':sha(dst),'patch':sha(patch),'exact_forward_inverse':True,'same_r270_and_r273_before':True},'source_asset':'art/fort/fort.gltf','source_sha256':sha(asset),'source_binary_sha256':sha(raw),'credit':{'provider':'Poly Haven','author':'Rico Cilliers','asset':'Modular Fort 01','url':'https://polyhaven.com/a/modular_fort_01','license':'CC0-1.0','provenance':'art/REALM-FORT-PROVENANCE.json'},'source_cpu_vertices':len(verts),'source_slots':slots,'source_bounds':[lo,hi],'source_geometry_count_per_tower':4772,'two_tower_added_triangles':9544,'source_footprint_conservative_cardinal_proofs':fits,'new_source_assets':0,'new_raw_bytes':0,'new_uid':False,'mount_only_after_r263_current':True,'explicit_private_flag':'--r278-native-fort-round-shoulders-private','default_unchanged':True,'actual_r274_opening_receipt_sha256':sha(rp),'actual_source_raster':False,'actual_source_runtime':False,'actual_import':False,'public':False,'scope':'Pair of authentic round masonry watchtowers, current own 4P existing keep shoulder occupied cells and query-compatible camera, four ordinary surface drawcalls, no merge/multimesh, original old keep body and tower source shared. Existing exact true2K diffuse/normal/ARM bound, no new raw byte/source asset. Camera ray/occupied cell and current live actor occlusion checks can withhold or hide towers, no nav/resources/legal/fog/old queries change. Geometry source static proof only, actual visibility/donor/runtime and raster not proven.'}
dump(D/'source-receipt.json',r);print(sha(D/'source-receipt.json'))
