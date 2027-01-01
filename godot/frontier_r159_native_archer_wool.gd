extends RefCounted
## Exact authored archer role material. No new rig, no reskinned spear, no gameplay.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const Data=preload("res://frontier_archer_lod_data.gd")
const LodRestore=preload("res://frontier_archer_lod_restore.gd")
const AshArcher=preload("res://frontier_ash_archer.gd")
const ShaderSource=preload("res://frontier_r159_archer_wool.gdshader")
const SHADER_SHA="5bb9f3137596489130dabaf7b877efd411a5df35ec606d0bd9f180430fc96df7"
const SOURCE="res://art/frontier_units/archer-role-art.glb"
const SOURCE_SHA="07762832df37b57452e878fb9759849ef2806943e82a9e9d59e034b9035bb66e"
const ATLAS="res://art/frontier_units/archer-role-art_archer_atlas.png"
const ATLAS_SHA="7305bf3ac740a73c819e7ae75703132c7135a0fd4dccf6ba377875aad287151e"
const NAMES=["root","pelvis","spine_01","spine_02","spine_03","neck_01","Head","clavicle_l","upperarm_l","lowerarm_l","hand_l","prop_bow","clavicle_r","upperarm_r","lowerarm_r","hand_r","thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"]
const PINS=[
 {"key":"color","file":"Fabric019_2K-JPG_Color.jpg.bin","sha":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","bytes":1872742},
 {"key":"normal","file":"Fabric019_2K-JPG_NormalGL.jpg.bin","sha":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","bytes":8118019},
 {"key":"rough","file":"Fabric019_2K-JPG_Roughness.jpg.bin","sha":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f","bytes":1492264}]
# Old native .68 rig scale median source atlas UV .30-.33/m; .16m
# design tile (not official), 64 authored source weave repeats, approx2.5mm.
const UV2_SCALE=20.0
const TRIANGLES=793
const CAP=2
var textures:Dictionary={}
var bound:Dictionary={}
var cached:Dictionary={}
var session:=0
var frame:=-1
var next_tick:=0
var error:=""
var six_shared_original:Dictionary={}
var four_shared_original:Dictionary={}
func enabled()->bool:return "--r159-archer-wool-private" in OS.get_cmdline_user_args()
func _default_native_four(v)->bool:
 # Raw original source checks in _build are available on exact canonical
 # native R51. Do not claim imported Web auth or enable old CLI prototype.
 return not OS.has_feature("web") and Scope.active_view(v) and not enabled()
func _default_native_r102(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and SixScope.active_view(v) and not v.sim.r218_identity() and v.sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID

func _default_native_duel(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and DuelScope.active_view(v) and v.get_tree().current_scene==v

func _default_current(v,id:int,hold:bool=false)->Dictionary:
 var row:=_actor(v,id)
 if row.is_empty():return {}
 var at:Vector3=row.actor.global_position
 var top:Vector3=at+Vector3.UP*(1.8*.68)
 var height:float=v.camera.unproject_position(at).distance_to(v.camera.unproject_position(top))
 return row if not v.camera.is_position_behind(top) and height>=(16. if hold else 18.) else {}
func _restore(r:Dictionary):
 if is_instance_valid(r.body) and r.body.mesh==r.mesh:
  r.body.set_surface_override_material(0,null)
  r.body.set_surface_override_material(1,null)
  r.body.set_surface_override_material(2,null)
  r.body.mesh=r.original_mesh
  r.body.set_surface_override_material(0,r.override0)
  r.body.set_surface_override_material(1,r.override1)
func reset():
 for r:Dictionary in bound.values():_restore(r)
 bound.clear();textures.clear();cached.clear();six_shared_original.clear();four_shared_original.clear();session=0;frame=-1;next_tick=0;error=""
func _load(pin:Dictionary)->bool:
 var path:String="res://art/native-r145-woven/"+pin.file
 var bytes:=FileAccess.get_file_as_bytes(path)
 if bytes.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
 var im:=Image.new()
 if im.load_jpg_from_buffer(bytes)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var t:=ImageTexture.create_from_image(im)
 if t==null or t.get_width()!=2048:return false
 t.resource_name="R159 actual 2K Fabric019 "+pin.key+" "+pin.sha
 textures[pin.key]=t
 return true
# Native canonical 4P uses the same exact Fabric019 map set on worker
# tunic/cap, armored legs and archer clothing. Adopt one authenticated
# texture object across all three lanes; do not overwrite conflicting
# pinned objects or manufacture an upscaled source.
func _four_share_pin(v,pin:Dictionary)->bool:
 var worker:Dictionary=v.r83_worker_detail.r193_worker_wool.textures
 var armor:Dictionary=v.r130_armored_spear.r145_woven.textures
 var shared:Texture2D=null
 for provider:Dictionary in [worker,armor]:
  var current:Texture2D=provider.get(pin.key)
  if current==null:continue
  if current.get_size()!=Vector2(2048,2048) or not current.resource_name.contains(pin.sha) or (shared!=null and shared!=current):return false
  shared=current
 if shared==null:
  if not _load(pin):return false
  shared=textures[pin.key]
 textures[pin.key]=shared
 worker[pin.key]=shared;armor[pin.key]=shared;four_shared_original[pin.key]=true
 return true
func _actor(v,id:int)->Dictionary:
 if not v.units.has(id) or not v.sim.people.has(id):return {}
 var d:Dictionary=v.sim.people[id]
 if d.kind!="bow" or d.hp<=0. or d.seat!=v.seat or not v.visible_now(d.pos) or not v.sim._visible(v.seat,d.pos):return {}
 var actor:Node3D=v.units[id]
 if not is_instance_valid(actor) or not actor.is_visible_in_tree() or not actor.get_meta("compact_weathered_role",false):return {}
 var rig:=actor.get_meta("rig_mesh",null) as Node3D
 var anim:=actor.get_meta("rig_anim",null) as AnimationPlayer
 var selection:=actor.get_node_or_null("Selection") as MeshInstance3D
 if rig==null or rig.scene_file_path!=SOURCE or anim==null or selection==null or not rig.get_meta("weathered_archer_lod_restored",false):return {}
 for clip:String in ["idle","walk","attack","hit","death"]:
  if not anim.has_animation(clip):return {}
 var at:=actor.global_position+Vector3.UP*.6
 if v.camera.is_position_behind(at) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at)):return {}
 var body:MeshInstance3D
 for m:MeshInstance3D in rig.find_children("*","MeshInstance3D",true,false):
  if m.skin==null or not m.mesh is ArrayMesh or m.skin.get_bind_count()!=24:continue
  if body!=null:return {}
  body=m
 if body==null or not body.is_visible_in_tree():return {}
 var sk:=body.get_node_or_null(body.skeleton) as Skeleton3D
 if sk==null or sk.get_bone_count()!=24:return {}
 for i:int in 24:
  var name:StringName=body.skin.get_bind_name(i)
  if name.is_empty() and body.skin.get_bind_bone(i)>=0:name=sk.get_bone_name(body.skin.get_bind_bone(i))
  if str(name)!=NAMES[i] or sk.find_bone(name)!=i:return {}
 return {"actor":actor,"rig":rig,"anim":anim,"selection":selection,"body":body,"sk":sk,"skin":body.skin,"rank":v.camera.unproject_position(at).distance_to(v.get_viewport().get_visible_rect().get_center())}
func _role_groups(a:Array)->Dictionary:
 var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if p.size()!=6170 or ix.size()!=5376*3:return {}
 var parent:=PackedInt32Array();parent.resize(p.size())
 var seen:Dictionary={}
 for i:int in p.size():
  parent[i]=i
  var q:=Vector3i(roundi(p[i].x*10000.),roundi(p[i].y*10000.),roundi(p[i].z*10000.))
  if seen.has(q):AshArcher.join(parent,i,seen[q])
  else:seen[q]=i
 for j:int in range(0,ix.size(),3):
  AshArcher.join(parent,ix[j],ix[j+1]);AshArcher.join(parent,ix[j],ix[j+2])
 var bounds:Dictionary={};var counts:Dictionary={};var groups:Dictionary={}
 for j:int in range(0,ix.size(),3):
  var k:=AshArcher.representative(parent,ix[j])
  if not groups.has(k):groups[k]=PackedInt32Array()
  var arr:PackedInt32Array=groups[k];arr.append_array(ix.slice(j,j+3));groups[k]=arr
 for i:int in p.size():
  var k:=AshArcher.representative(parent,i)
  if bounds.has(k):bounds[k]=bounds[k].expand(p[i])
  else:bounds[k]=AABB(p[i],Vector3.ZERO)
  counts[k]=int(counts.get(k,0))+1
 var role:Dictionary={}
 for k:int in groups:
  var b:AABB=bounds[k];var n:int=int(groups[k].size()/3)
  if n==522 and counts[k]==354 and b.position.y>1.43 and b.position.y<1.48 and b.end.y>1.85 and b.end.y<1.90 and b.position.z<-.28 and b.position.z>-.32 and b.size.x>.29 and b.size.x<.33:role["hood"]=k
  elif n==95 and counts[k]==81 and b.position.y>1.27 and b.position.y<1.30 and b.end.y>1.55 and b.end.y<1.57 and b.size.x>.35 and b.size.x<.38:role["torso"]=k
  elif n==176 and counts[k]==126 and b.position.y>.41 and b.position.y<.44 and b.end.y>1.04 and b.end.y<1.06 and b.size.x>.35 and b.size.x<.38:role["trouser"]=k
 if role.size()!=3:return {}
 var keep:=PackedByteArray();keep.resize(p.size())
 for k:int in role.values():
  for i:int in groups[k]:keep[i]=1
 return {"vertices":keep,"role_counts":{"hood":522,"torso":95,"trouser":176}}
func _partition(ix:PackedInt32Array,mask:PackedByteArray)->Dictionary:
 var kept:=PackedInt32Array();var cloth:=PackedInt32Array()
 for j:int in range(0,ix.size(),3):
  var a:int=ix[j];var b:int=ix[j+1];var c:int=ix[j+2]
  if a<0 or b<0 or c<0 or a>=mask.size() or b>=mask.size() or c>=mask.size():return {}
  var count:int=mask[a]+mask[b]+mask[c]
  if count==0:kept.append_array(ix.slice(j,j+3))
  elif count==3:cloth.append_array(ix.slice(j,j+3))
  else:return {}
 return {"kept":kept,"cloth":cloth}
func _build(r:Dictionary)->Dictionary:
 var body:MeshInstance3D=r.body
 var mesh:=body.mesh as ArrayMesh
 var m:=body.get_active_material(0) as StandardMaterial3D
 var team:=body.get_active_material(1)
 if mesh==null or body.material_override!=null or mesh.get_surface_count()!=2 or m==null or team==null:return {}
 var key:Array=[mesh.get_instance_id(),m.get_instance_id(),team.get_instance_id()]
 if cached.has(key):return cached[key]
 if m.resource_name!="field_textured" or m.albedo_texture==null or m.albedo_texture.get_width()!=1024 or m.albedo_texture.get_height()!=1024 or m.normal_enabled or m.metallic!=0. or m.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or m.cull_mode!=BaseMaterial3D.CULL_DISABLED or m.uv1_triplanar or not m.uv1_scale.is_equal_approx(Vector3.ONE):return {}
 var original:=mesh.surface_get_material(0) as StandardMaterial3D
 if original==null or original.albedo_texture!=m.albedo_texture:return {}
 if FileAccess.get_sha256(SOURCE)!=SOURCE_SHA or FileAccess.get_sha256(ATLAS)!=ATLAS_SHA or ShaderSource.code.sha256_text()!=SHADER_SHA:return {}
 var a:Array=mesh.surface_get_arrays(0);var b:Array=mesh.surface_get_arrays(1)
 for i:int in 2:
  if mesh.surface_get_array_len(i)!=Data.VERTEX_COUNTS[i] or LodRestore.digest(mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX])!=Data.INDEX_SHA[i]:return {}
 var role:=_role_groups(a)
 if role.is_empty():return {}
 var mask:PackedByteArray=role.vertices
 var split:=_partition(a[Mesh.ARRAY_INDEX],mask)
 if split.is_empty() or split.cloth.size()!=TRIANGLES*3 or split.kept.size()!=(5376-TRIANGLES)*3:return {}
 var source_uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
 if source_uv.size()!=mask.size() or colors.size()!=mask.size():return {}
 var uv2:=PackedVector2Array();uv2.resize(mask.size())
 for i:int in mask.size():
  uv2[i]=source_uv[i]*UV2_SCALE
  if mask[i]==1 and not colors[i].is_equal_approx(Color.WHITE):return {}
 for j:int in range(0,split.cloth.size(),3):
  var x:int=split.cloth[j];var y:int=split.cloth[j+1];var z:int=split.cloth[j+2]
  if absf((source_uv[y]-source_uv[x]).cross(source_uv[z]-source_uv[x]))<=1.0e-10:return {}
 var lods:Array=Data.rows()
 if lods.size()!=2 or lods[0].size()!=3 or not lods[1].is_empty():return {}
 var keep_lod:Dictionary={};var cloth_lod:Dictionary={};var lod_counts:Array=[]
 for threshold:float in lods[0]:
  var part:=_partition(lods[0][threshold],mask)
  if part.is_empty() or part.kept.is_empty() or part.cloth.is_empty():return {}
  keep_lod[threshold]=part.kept;cloth_lod[threshold]=part.cloth
  lod_counts.append([threshold,part.kept.size()/3,part.cloth.size()/3])
 var ka:Array=a.duplicate();ka[Mesh.ARRAY_INDEX]=split.kept
 var ca:Array=a.duplicate();ca[Mesh.ARRAY_INDEX]=split.cloth;ca[Mesh.ARRAY_TEX_UV2]=uv2
 var material:=ShaderMaterial.new();material.shader=ShaderSource
 var params:Dictionary={"old_atlas":m.albedo_texture,"old_tint":Vector3(m.albedo_color.r,m.albedo_color.g,m.albedo_color.b),"old_roughness":m.roughness,"old_specular":m.metallic_specular,"weave_color":textures.color,"weave_normal":textures.normal,"weave_rough":textures.rough}
 for k:String in params:material.set_shader_parameter(k,params[k])
 for k:String in params:
  if material.get_shader_parameter(k)!=params[k]:return {}
 var result:=ArrayMesh.new()
 result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ka,[],keep_lod)
 result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,b,[],lods[1])
 result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ca,[],cloth_lod)
 result.surface_set_material(0,m);result.surface_set_material(1,team);result.surface_set_material(2,material)
 # Preserve every original per-vertex position, skin, normal, UV0, color
 # with Godot's existing repack precision. Exact source indices and LOD
 # partition are required; no dropped triangles or uncontrolled new LOD.
 var expected:=[ka,b,ca]
 for i:int in 3:
  var got:Array=result.surface_get_arrays(i)
  for k:int in [Mesh.ARRAY_INDEX,Mesh.ARRAY_BONES]:
   if got[k]!=expected[i][k]:return {}
  for k:int in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_COLOR,Mesh.ARRAY_WEIGHTS]:
   if got[k]==expected[i][k]:continue
   if got[k]==null or expected[i][k]==null or got[k].size()!=expected[i][k].size():return {}
   for j:int in got[k].size():
    if k==Mesh.ARRAY_COLOR:
     if not got[k][j].is_equal_approx(expected[i][k][j]):return {}
    else:
     var delta:float=got[k][j].distance_to(expected[i][k][j]) if k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV] else absf(got[k][j]-expected[i][k][j])
     if delta>(.0006 if k==Mesh.ARRAY_NORMAL else .00001):return {}
 var returned:PackedVector2Array=result.surface_get_arrays(2)[Mesh.ARRAY_TEX_UV2]
 if returned.size()!=uv2.size():return {}
 for i:int in returned.size():
  if returned[i].distance_to(uv2[i])>.00001:return {}
 var data={"mesh":result,"material":material,"role_counts":role.role_counts,"lod_counts":lod_counts}
 cached[key]=data
 return data
func tick_duel(v,house_job:bool):
 tick(v,false,true,house_job)

func tick(v,native_six:bool=false,native_duel:bool=false,duel_house_job:bool=false):
 var default_native:bool=_default_native_duel(v) if native_duel else (_default_native_r102(v) if native_six else _default_native_four(v))
 # Six uses its own instance, after the incumbent worker/spear/horse
 # stages. Existing inherited 4P tick and explicit CLI remain unchanged.
 if (native_six or native_duel) and not default_native:
  if session!=0:reset()
  return
 if not enabled() and not default_native:
  if session!=0:reset()
  return
 if not (DuelScope.active_view(v) if native_duel else (SixScope.active_view(v) if native_six else Scope.active_view(v))) or v.staff_overview:return
 if default_native:
  # Retire actual scope/visibility/LOD immediately, even in modal frames.
  for id:int in bound.keys():
   var row:Dictionary=bound[id]
   var live:=_default_current(v,id,true)
   if v.orientation_suspended or live.is_empty() or live.actor!=row.actor or live.body!=row.body or row.body.mesh!=row.mesh:
    _restore(row);bound.erase(id)
  if v.orientation_suspended or v.match_paused or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
  # Do not allocate another exact source texture on incumbent art stage
  # frames; normal title/first-frame loading remains independent.
  var work_frame:int=Engine.get_process_frames()
  if native_duel:
   if duel_house_job or v.duel_detailed_keep.full_aux_frame==work_frame or v.r316_duel_worker.r316_last_frame==work_frame or v.duel_product_materials.duel_ore.last_frame==work_frame or v.duel_product_materials.duel_spear.r359_last_frame==work_frame or v.duel_product_materials.duel_horse.r366_last_frame==work_frame:return
  elif native_six:
   if v.r293_woodland.forest_work_frame==work_frame or v.r142_keep.r296_frame==work_frame or v.r316_worker.r316_last_frame==work_frame or v.r359_spear.r359_last_frame==work_frame or v.r366_horse.r366_last_frame==work_frame or v.r356_last_frame==work_frame:return
   if v.r350_six_ore!=null and v.r350_six_ore.last_frame==work_frame:return
  elif v.r82_environment.forest_work_frame==work_frame or v.r82_native_architecture.last_upload_frame==work_frame or v.r83_worker_detail.last_load_frame==work_frame or v.r130_armored_spear.r195_last_action_frame==work_frame:return
 if session!=v.sim.get_instance_id():reset();session=v.sim.get_instance_id()
 if not error.is_empty() or v.sim.ticks<40 or v.sim.ticks<next_tick:return
 next_tick=v.sim.ticks+13
 var candidates:Array=[]
 for id:int in (v.sim.players[v.seat].troop_ids if default_native else v.units.keys()):
  var row:=_default_current(v,id,bound.has(id)) if default_native else _actor(v,id)
  if not row.is_empty():row["id"]=id;candidates.append(row)
 candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
 var chosen:Array=candidates.slice(0,CAP)
 var ids:Array=chosen.map(func(r):return r.id)
 for id:int in bound.keys():
  if id not in ids:_restore(bound[id]);bound.erase(id)
 if chosen.is_empty() or frame==Engine.get_process_frames():return
 frame=Engine.get_process_frames()
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if native_six or native_duel:
   var provider:Dictionary=v.r316_duel_worker.r193_worker_wool.textures if native_duel else v.r316_worker.r193_worker_wool.textures
   var shared:Texture2D=provider.get(pin.key)
   if shared!=null:
    if shared.get_size()!=Vector2(2048,2048) or not shared.resource_name.contains(pin.sha):
     error="six exact original wool shared identity held "+pin.key;return
    textures[pin.key]=shared;six_shared_original[pin.key]=true
   else:
    if not _load(pin):error="exact genuine original wool texture unavailable "+pin.key;return
    provider[pin.key]=textures[pin.key]
  elif default_native and OS.get_cmdline_user_args().is_empty():
   if not _four_share_pin(v,pin):error="four exact shared original wool source held "+pin.key
  elif not _load(pin):error="exact genuine original wool texture unavailable "+pin.key
  return
 for r:Dictionary in chosen:
  if bound.has(r.id):continue
  var b:MeshInstance3D=r.body;var data:=_build(r)
  if data.is_empty():error="actual native source role/LOD/material guard held; original retained";return
  r["original_mesh"]=b.mesh;r["override0"]=b.get_surface_override_material(0);r["override1"]=b.get_surface_override_material(1)
  r["mesh"]=data.mesh;r["material"]=data.material;r["role_counts"]=data.role_counts;r["lod_counts"]=data.lod_counts;r["pose"]=b.transform
  b.set_surface_override_material(0,null);b.set_surface_override_material(1,null);b.mesh=data.mesh
  if b.skin!=r.skin or b.get_node_or_null(b.skeleton)!=r.sk or b.transform!=r.pose or b.get_active_material(2)!=data.material:
   _restore(r);error="actual same live native binding guard held";return
  bound[r.id]=r;return
func duel_receipt(v)->Dictionary:
 return receipt(v,false,true)

func receipt(v,native_six:bool=false,native_duel:bool=false)->Dictionary:
 var rows:Array=[]
 var default_native:bool=_default_native_duel(v) if native_duel else (_default_native_r102(v) if native_six else _default_native_four(v))
 var active:bool=default_native if native_six or native_duel else (enabled() or default_native) and Scope.active_view(v)
 if active and session==v.sim.get_instance_id():
  for id:int in bound:
   var r:Dictionary=bound[id];var a:=_default_current(v,id,true) if default_native else _actor(v,id)
   if a.is_empty() or a.actor!=r.actor or a.body!=r.body or a.sk!=r.sk or a.anim!=r.anim or a.selection!=r.selection or r.body.mesh!=r.mesh or r.body.skin!=r.skin or r.body.transform!=r.pose or r.body.get_active_material(2)!=r.material:continue
   var good:=true
   for pin:Dictionary in PINS:
    if r.material.get_shader_parameter("weave_"+pin.key)!=textures.get(pin.key):good=false
   if good:rows.append({"id":id,"actual_current_2k_color_normal_rough":[2048,2048,2048],"actual_role_counts":r.role_counts,"actual_exact_lod_partition":r.lod_counts,"actual_same_skin_animation_selection_object":true,"actual_query_tested":false,"actual_original_atlas_pixels":1024,"full_archer_hd_claim":false})
 if native_duel:return {"schema":"vc-native-duel-archer-wool/1","private_enabled":enabled(),"actual_default_native_duel_admission":default_native,"actual_duel_shared_original_wool_objects":six_shared_original.size(),"actual_current_rows":rows,"actual_raster":false,"phone_verified":false,"error":error}
 return {"schema":"vc-r159-native-archer-wool/1","private_enabled":enabled(),"actual_default_native_four_admission":not native_six and default_native,"actual_default_native_r102_admission":native_six and default_native,"actual_six_shared_original_wool_objects":six_shared_original.size() if native_six else 0,"actual_four_shared_original_wool_objects":four_shared_original.size() if not native_six and default_native else 0,"actual_current_rows":rows,"actual_raster":false,"phone_verified":false,"error":error}
