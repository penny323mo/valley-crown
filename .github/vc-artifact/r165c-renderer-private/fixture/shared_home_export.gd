extends RefCounted
## QA-only normalized common render scene. Actual visible R164 meshes only,
## no asset fetching, saved state or simulation mutation. GLB is shared
## byte-for-byte by Godot, Three.js and Babylon.js, not a screenshot.
const OUT_LIMIT:=20*1024*1024
const MAX_TRIANGLES:=1500000
const MAX_NODES:=1800
var active_error:=""
var origin:Vector3
var mesh_cache:Dictionary={}
var material_cache:Dictionary={}
var rows:Array=[]
var coarse_materials:Dictionary={}
var wardrobe_surfaces:Dictionary={}
var groups:Dictionary={}
var controls:Dictionary={}
var stress_instances:Array=[]
var common_root:Node3D
func cleanup()->void:
 if is_instance_valid(common_root):common_root.free()
 common_root=null
 mesh_cache.clear();material_cache.clear();groups.clear()
var light_dir:=Vector3(-0.45,-0.80,-0.40).normalized()
var key_color:=Color(1.0,.93,.81)
var ambient_color:=Color(.77,.84,1.0)
func vec(v:Vector3)->Array:return [v.x,v.y,v.z]
func sha(b:PackedByteArray)->String:
 var c:=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(b);return c.finish().hex_encode()
func fail(msg:String)->bool:
 active_error=msg;push_error("R165 COMMON SCENE HOLD "+msg);return false
func vertex_arrays(a:Array)->Array:
 # Preserve exact positions, normals, tangents, colors, UVs, and indices.
 # GLB common snapshot is rigid frozen pose; skin is not exported live.
 var q:Array=a.duplicate()
 q[Mesh.ARRAY_BONES]=null;q[Mesh.ARRAY_WEIGHTS]=null
 return q
func known_wardrobe(src:Material,role:String)->bool:
 return role=="troop" and src is ShaderMaterial and src.shader!=null and sha(src.shader.code.to_utf8_buffer())=="2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4"
func wardrobe_family(a:Array)->Dictionary:
 if not a[Mesh.ARRAY_COLOR] is PackedColorArray:return {}
 var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
 if colors.size()!=a[Mesh.ARRAY_VERTEX].size():return {}
 var counts:Array[int]=[0,0,0];var alphas:=PackedFloat32Array()
 for c:Color in colors:
  if not is_finite(c.a) or c.a<0. or c.a>1.:return {}
  counts[2 if c.a>=.8 else (1 if c.a>=.45 else 0)]+=1
  alphas.append(c.a)
 return {"family_counts":counts,"vertex_alpha_sha256":sha(alphas.to_byte_array()),"roughness":(counts[0]*.95+counts[1]*.87+counts[2]*.73)/colors.size(),"metallic":counts[2]*.39/colors.size()}
func normalized_material(src:Material,role:String,family:Dictionary={}) -> StandardMaterial3D:
 var key:Array=[src,role,family.get("roughness",-1),family.get("metallic",-1)]
 if material_cache.has(key):return material_cache[key]
 var m:=StandardMaterial3D.new()
 m.resource_name="R165_"+role+"_"+str(material_cache.size())
 m.roughness=.87;m.metallic=0.;m.albedo_color=Color.WHITE
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 if src is StandardMaterial3D:
  m.albedo_color=src.albedo_color;m.albedo_texture=src.albedo_texture
  m.roughness=src.roughness;m.metallic=src.metallic
  m.normal_enabled=src.normal_enabled and src.normal_texture!=null;m.normal_texture=src.normal_texture;m.normal_scale=src.normal_scale
  m.vertex_color_use_as_albedo=src.vertex_color_use_as_albedo
  m.cull_mode=src.cull_mode
  m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR if src.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or src.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_HASH else (BaseMaterial3D.TRANSPARENCY_ALPHA if src.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA else BaseMaterial3D.TRANSPARENCY_DISABLED)
  m.alpha_scissor_threshold=src.alpha_scissor_threshold
  m.roughness_texture=src.roughness_texture;m.roughness_texture_channel=src.roughness_texture_channel
  m.metallic_texture=src.metallic_texture;m.metallic_texture_channel=src.metallic_texture_channel
  m.ao_enabled=src.ao_enabled and src.ao_texture!=null;m.ao_texture=src.ao_texture;m.ao_texture_channel=src.ao_texture_channel
  # World triplanar surfaces need shared UVs to be portable across all
  # engines. Their alternative UV projection is explicit in manifest.
  m.uv1_scale=Vector3.ONE;m.uv1_offset=Vector3.ZERO
 elif known_wardrobe(src,role):
  if family.is_empty():return null
  # Standard opaque shared GLTF baseline; original RGB and alpha/family
  # remain in COLOR_0. Family-averaged PBR vs actual shader per vertex,
  # procedural patina suppressed identically across all engines.
  m.vertex_color_use_as_albedo=true
  m.transparency=BaseMaterial3D.TRANSPARENCY_DISABLED
  m.cull_mode=BaseMaterial3D.CULL_DISABLED
  m.roughness=float(family.roughness);m.metallic=float(family.metallic)
  m.resource_name="R165c_wardrobe_"+str(material_cache.size())
  coarse_materials["wardrobe"]="exact source shader 2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4; opaque original vertex RGB and alpha family; vertex-count weighted scalar PBR shared all arms; procedural patina, weave and family-specific BRDF excluded; not production material equivalence"
 elif role=="terrain":
  m.albedo_texture=load("res://art/civic/meadow_photo.jpg") as Texture2D
  if m.albedo_texture==null:return null
  m.albedo_color=Color(.67,.77,.56);m.roughness=.96
  coarse_materials["terrain"]="actual ground triangle positions; normalized shared meadow PBR, custom fog/road/paid atlas shader excluded in all three comparison arms"
 elif src==null:
  m.albedo_color=Color(.62,.59,.54)
  coarse_materials[role]="source has no assigned material, same common neutral PBR"
 else:
  # Never quietly substitute a colored primitive or unsupported shader.
  fail("unsupported actual shader/material in "+role+" "+str(src.resource_path));return null
 material_cache[key]=m
 return m
func normalized_uv(a:Array,src:Material,transform:Transform3D,role:String)->Variant:
 var ps:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL] if a[Mesh.ARRAY_NORMAL] is PackedVector3Array else PackedVector3Array()
 var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] is PackedVector2Array else PackedVector2Array()
 var synth:bool=role=="terrain" or (src is StandardMaterial3D and src.uv1_triplanar)
 if not synth and uv.is_empty():
  # Untextured original source surface intentionally has no UV data.
  # Keep actual absent slot nil, no fabricated planar map.
  if src is StandardMaterial3D and (src.albedo_texture!=null or src.normal_texture!=null or src.roughness_texture!=null or src.metallic_texture!=null or src.ao_texture!=null):
   active_error="textured actual non-triplanar surface missing UV";return null
  return null
 if not synth and uv.size()!=ps.size():
  active_error="actual source UV count mismatch";return null
 if normals.size()!=0 and normals.size()!=ps.size():
  active_error="actual source normal count mismatch";return null
 var out:=PackedVector2Array();out.resize(ps.size())
 for i:int in ps.size():
  var p:Vector3=transform*ps[i]
  var n:Vector3=(transform.basis.inverse().transposed()*normals[i]).normalized() if normals.size()==ps.size() else Vector3.UP
  if role=="terrain":
   out[i]=Vector2(p.x,p.z)*.24
  elif src is StandardMaterial3D and src.uv1_triplanar:
   # Explicit deterministic dominant normal world projection, same on all
   # renderer arms. Geometry and triangle indices unchanged.
   var z:Vector3=src.uv1_scale;var offs:Vector3=src.uv1_offset
   if not src.uv1_world_triplanar:p=ps[i];n=normals[i] if normals.size()==ps.size() else Vector3.UP
   if absf(n.y)>=maxf(absf(n.x),absf(n.z)):out[i]=Vector2(p.x*z.x+offs.x,p.z*z.z+offs.z)
   elif absf(n.x)>=absf(n.z):out[i]=Vector2(p.z*z.z+offs.z,p.y*z.y+offs.y)
   else:out[i]=Vector2(p.x*z.x+offs.x,p.y*z.y+offs.y)
   coarse_materials["world_triplanar"]="same dominant-axis UV normalization in all arms; production shader blend not claimed"
  elif src is StandardMaterial3D and uv.size()==ps.size():out[i]=uv[i]*Vector2(src.uv1_scale.x,src.uv1_scale.y)+Vector2(src.uv1_offset.x,src.uv1_offset.y)
  elif uv.size()==ps.size():out[i]=uv[i]
  else:out[i]=Vector2.ZERO
 return out
func freeze_mesh(m:MeshInstance3D,role:String)->ArrayMesh:
 var source:Mesh=m.mesh
 if source==null:return null
 var skinned:=m.skin!=null
 if skinned:
  source=m.bake_mesh_from_current_skeleton_pose()
  if source==null:return null
 var transform:=m.global_transform
 # World-projection UVs depend on original transform; no incorrect shared
 # texture phase. For stress instances, repeat exact normalized result.
 var key:Array=[m.mesh,role,str(transform) if role=="terrain" else m.get_instance_id()]
 if not skinned and mesh_cache.has(key):return mesh_cache[key]
 var target:=ArrayMesh.new()
 var input_tris:=0
 for i:int in source.get_surface_count():
  var a:Array=source.surface_get_arrays(i)
  if a.is_empty() or not a[Mesh.ARRAY_VERTEX] is PackedVector3Array:return null
  if source.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:return null
  var n:int=a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] is PackedInt32Array and not a[Mesh.ARRAY_INDEX].is_empty() else a[Mesh.ARRAY_VERTEX].size()
  if n%3!=0:return null
  input_tris+=n/3
  var material:Material=m.get_active_material(i)
  var family:Dictionary={}
  if known_wardrobe(material,role):
   family=wardrobe_family(a)
   if family.is_empty():
    active_error="known wardrobe missing actual color family";return null
   var key_family:=str(m.get_path())+"/"+str(i)
   wardrobe_surfaces[key_family]=family
   print("R165C_WARDROBE_FAMILY ",JSON.stringify({"path":key_family,"source_sha":"2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4","family":family}))
  var normalized:=normalized_material(material,role,family)
  if normalized==null:return null
  var q:Array=vertex_arrays(a);active_error=""
  q[Mesh.ARRAY_TEX_UV]=normalized_uv(a,material,transform,role)
  if not active_error.is_empty():return null
  # Preserve source normals, colors, tangents and absent optional slots.
  # Reject nonzero custom channels rather than silently interpreting them.
  for channel:int in [Mesh.ARRAY_CUSTOM0,Mesh.ARRAY_CUSTOM1,Mesh.ARRAY_CUSTOM2,Mesh.ARRAY_CUSTOM3]:
   if q[channel]!=null:
    active_error="unsupported source custom array channel "+str(channel);return null
  print("R165_SURFACE_FORMAT ",JSON.stringify({"path":str(m.get_path()),"role":role,"surface":i,"vertices":a[Mesh.ARRAY_VERTEX].size(),"source_uv":a[Mesh.ARRAY_TEX_UV].size() if a[Mesh.ARRAY_TEX_UV] is PackedVector2Array else 0,"normalized_uv":q[Mesh.ARRAY_TEX_UV].size() if q[Mesh.ARRAY_TEX_UV] is PackedVector2Array else 0,"source_indices":n,"material":str(material.resource_path) if material!=null else "none"}))
  target.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,q)
  if target.get_surface_count()!=i+1:
   active_error="surface install failed at "+str(i);return null
  target.surface_set_material(i,normalized)
  var installed:Array=target.surface_get_arrays(i)
  if installed.is_empty() or installed[Mesh.ARRAY_VERTEX]!=a[Mesh.ARRAY_VERTEX] or installed[Mesh.ARRAY_INDEX]!=a[Mesh.ARRAY_INDEX]:return null
  if not family.is_empty() and wardrobe_family(installed)!=family:
   active_error="installed wardrobe family changed";return null
 if target.get_surface_count()!=source.get_surface_count():return null
 if input_tris<=0:return null
 target.resource_name="R165_"+role+"_"+str(mesh_cache.size())
 mesh_cache[key]=target
 return target
func copy_single(m:MeshInstance3D,role:String,root:Node3D,group:String)->bool:
 if m.mesh==null or not m.is_visible_in_tree():return true
 if not m.name.is_empty() and ("selection" in str(m.name).to_lower() or "shadow" in str(m.name).to_lower()):return true
 var frozen:=freeze_mesh(m,role)
 if frozen==null:return fail("cannot freeze exact actual mesh "+str(m.get_path())+" role="+role+" detail="+active_error)
 var clone:=MeshInstance3D.new();clone.name="M_%04d_%s" % [rows.size(),role];clone.mesh=frozen
 root.add_child(clone);clone.owner=root
 var at:=m.global_transform;at.origin-=origin;clone.transform=at
 clone.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if role=="terrain" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
 var tris:=0;var arrays:Array=[]
 for i:int in frozen.get_surface_count():
  var a:Array=frozen.surface_get_arrays(i)
  var n:int=a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] is PackedInt32Array and not a[Mesh.ARRAY_INDEX].is_empty() else a[Mesh.ARRAY_VERTEX].size()
  tris+=n/3;arrays.append({ "position":a[Mesh.ARRAY_VERTEX],"index":a[Mesh.ARRAY_INDEX],"normal":a[Mesh.ARRAY_NORMAL],"uv":a[Mesh.ARRAY_TEX_UV]})
 var row:Dictionary={"name":str(clone.name),"role":role,"group":group,"actual_path":str(m.get_path()),"actual_source":str(m.mesh.resource_path),"frozen_skinned_pose":m.skin!=null,"source_mesh_sha":sha(var_to_bytes(arrays)),"triangles":tris,"surfaces":frozen.get_surface_count(),"transform":[vec(at.basis.x),vec(at.basis.y),vec(at.basis.z),vec(at.origin)]}
 rows.append(row)
 if not groups.has(group):groups[group]=[]
 groups[group].append(clone)
 return true
func copy_holder(node:Node3D,role:String,root:Node3D,group:String)->bool:
 if not is_instance_valid(node) or not node.is_visible_in_tree():return false
 var before:=rows.size()
 if node is MeshInstance3D and not copy_single(node,role,root,group):return false
 for q:Node in node.find_children("*","MeshInstance3D",true,false):
  if q is MeshInstance3D and not copy_single(q,role,root,group):return false
 return rows.size()>before
func write_glb(root:Node3D,outfile:String)->bool:
 var gltf:=GLTFDocument.new();var state:=GLTFState.new()
 if gltf.append_from_scene(root,state)!=OK:return fail("actual normalized GLB scene encoding")
 var bytes:PackedByteArray=gltf.generate_buffer(state)
 if bytes.is_empty() or bytes.size()>OUT_LIMIT:return fail("actual single shared GLB exceeds bounded20MiB before writing")
 var file:=FileAccess.open(outfile,FileAccess.WRITE)
 if file==null:return fail("actual normalized GLB writing")
 file.store_buffer(bytes);file.close()
 return true
func stress_place(group:String,anchor:Vector3,role:String)->int:
 # Single canonical GLB; repeated instances are only a compact transform
 # manifest, no second asset or duplicate texture buffers.
 var parts:Array=groups[group];var minp:=Vector3.INF;var maxp:=-Vector3.INF
 for m:MeshInstance3D in parts:
  var bb:=m.transform*m.mesh.get_aabb();minp=minp.min(bb.position);maxp=maxp.max(bb.end)
 var center:=Vector3((minp.x+maxp.x)*.5,0.,(minp.z+maxp.z)*.5)
 var offset:=anchor-center
 for m:MeshInstance3D in parts:
  stress_instances.append({"source_node":str(m.name),"offset":vec(offset),"role":role})
 return parts.size()
func render_stats(scene:SceneTree,viewport:SubViewport,camera:Camera3D,dim:Vector2i,output:String)->Dictionary:
 var frame_ms:Array=[];var draw:Array=[];var primitives:Array=[];var objects:Array=[]
 for i:int in 46:
  var start:=Time.get_ticks_usec();viewport.render_target_update_mode=SubViewport.UPDATE_ONCE
  await RenderingServer.frame_post_draw
  if i>=10:
   frame_ms.append(float(Time.get_ticks_usec()-start)/1000.)
   draw.append(viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
   primitives.append(viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
   objects.append(viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME))
  await scene.process_frame
 var image:=viewport.get_texture().get_image()
 if image==null or image.get_size()!=dim or image.save_png(output)!=OK:return {}
 return {"file":output.get_file(),"sha":FileAccess.get_sha256(output),"cpu_wall_frame_ms":frame_ms,"draws":draw,"primitives":primitives,"objects":objects,"gpu_timestamp_ms":null,"gpu_memory_bytes":null,"metric_note":"native frame-post-draw elapsed, not measured dedicated GPU timestamp; VRAM unsupported here"}
func render_gltf(scene:SceneTree,filename:String,cam:Dictionary,dim:Vector2i,output:String,extra:Array=[])->Dictionary:
 # Render actual exported GLB re-import, not a parallel approximation.
 var doc:=GLTFDocument.new();var gltf:=GLTFState.new()
 if doc.append_from_file(filename,gltf)!=OK:return {}
 var decoded:=doc.generate_scene(gltf)
 if not decoded is Node3D:return {}
 for item:Dictionary in extra:
  var source:=decoded.find_child(item.source_node,true,false) as MeshInstance3D
  if source==null or source.mesh==null:decoded.free();return {}
  var clone:=source.duplicate() as MeshInstance3D
  if clone==null:decoded.free();return {}
  source.get_parent().add_child(clone)
  # Original GLTF node children all root-aligned; no transform surprises.
  clone.position+=Vector3(item.offset[0],item.offset[1],item.offset[2])
  clone.name="Stress-"+str(decoded.get_child_count())+"-"+item.role
 var viewport:=SubViewport.new();viewport.size=dim;viewport.own_world_3d=true
 viewport.msaa_3d=Viewport.MSAA_DISABLED;viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
 scene.root.add_child(viewport);viewport.add_child(decoded)
 var env:=WorldEnvironment.new();env.environment=Environment.new();env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color(.11,.14,.13);env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=ambient_color;env.environment.ambient_light_energy=.55;viewport.add_child(env)
 var light:=DirectionalLight3D.new();light.light_color=key_color;light.light_energy=1.7;light.shadow_enabled=true;light.directional_shadow_max_distance=100.;viewport.add_child(light);light.look_at_from_position(-light_dir*30.,Vector3.ZERO,Vector3.UP)
 var camera:=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.keep_aspect=Camera3D.KEEP_HEIGHT;camera.size=float(cam.size);camera.near=.1;camera.far=360.;viewport.add_child(camera)
 camera.global_transform=Transform3D(Basis(Vector3(cam.x[0],cam.x[1],cam.x[2]),Vector3(cam.y[0],cam.y[1],cam.y[2]),Vector3(cam.z[0],cam.z[1],cam.z[2])),Vector3(cam.position[0],cam.position[1],cam.position[2]));camera.current=true
 for x:Node in decoded.find_children("*","MeshInstance3D",true,false):
  if "terrain" in str(x.name):x.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 var stats:Dictionary=await render_stats(scene,viewport,camera,dim,output)
 viewport.queue_free();await scene.process_frame
 return stats
func run(scene:SceneTree,v,g,site_id:int,dir:String,dim:Vector2i)->bool:
 if dim!=Vector2i(844,390) or g.players.size()!=4 or v.seat!=0:return fail("exact four player representative home only")
 origin=v.focus;var common:=Node3D.new();common.name="R165CommonHome";common_root=common
 var ground:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 if ground==null or not copy_holder(ground,"terrain",common,"terrain"):return false
 var keep:Node3D=v.keep_views[0].get_node_or_null("LicensedCompleteCastle")
 if keep==null or not copy_holder(keep,"keep",common,"keep"):return false
 if not copy_holder(v.facilities[site_id].model,"garrison",common,"garrison"):return false
 var candidates:Array=[]
 for id:int in v.resource_views:
  var stock:Dictionary=g.stock[id]
  if stock.owner!=0 or stock.kind!=1 or stock.left<=0 or not g._visible(0,stock.pos):continue
  for piece:Node in v.resource_views[id]:
   if piece is MeshInstance3D and piece.is_visible_in_tree() and piece.has_meta("r043_crown") and piece.mesh==piece.get_meta("r043_crown"):candidates.append(piece)
 if candidates.is_empty():return fail("no current visible licensed Poly Haven woodland actual geometry")
 for i:int in mini(3,candidates.size()):
  if not copy_holder(candidates[i],"grove",common,"grove"+str(i)):return false
 var workers:=0;var troops:=0
 for id:int in g.players[0].worker_ids+g.players[0].troop_ids:
  if not v.units.has(id) or not g.people.has(id) or not v.units[id].is_visible_in_tree():continue
  var person:Dictionary=g.people[id];var unit:Node3D=v.units[id]
  # Authorized actual unit assets only: Quaternius/KayKit or Vinish
  # source chain explicitly named by actual Unit adapter, no AGPL donor.
  if person.kind=="worker" and workers<4:
   if not unit.has_meta("rig_mesh"):return fail("worker provenance absent")
   if not copy_holder(unit.get_meta("rig_mesh"),"worker",common,"worker"+str(workers)):return false
   workers+=1
  elif person.kind in ["spear","bow"] and troops<4:
   if not unit.has_meta("rig_mesh"):return fail("troop provenance absent")
   if not copy_holder(unit.get_meta("rig_mesh"),"troop",common,"troop"+str(troops)):return false
   troops+=1
 if workers<1 or troops<1:return fail("actual visible worker and troop both required")
 var totals:=0
 for r:Dictionary in rows:totals+=int(r.triangles)
 if totals>MAX_TRIANGLES or rows.size()>MAX_NODES:return fail("home geometry budget")
 var tr:Transform3D=v.camera.global_transform
 var cam:Dictionary={"position":vec(tr.origin-origin),"x":vec(tr.basis.x),"y":vec(tr.basis.y),"z":vec(tr.basis.z),"size":v.camera.size,"near":.1,"far":360.,"target":[0.,0.,0.]}
 var homefile:=dir.path_join("home.glb")
 if not write_glb(common,homefile):return false
 var home_rows:Array=rows.duplicate(true)
 var home_hash:String=FileAccess.get_sha256(homefile)
 # Additional workload is compact instances of the exact same GLB.
 var extra_units:=0;var extra_groves:=0;var extra_halls:=0
 for k:int in 72:
  var anchor:=Vector3(-12.+float(k%12)*2.,0.,-9.+float(k/12)*1.25)
  extra_units+=stress_place("troop0" if k%2==0 else "worker0",anchor,"unit")
 for k:int in 12:
  var anchor:=Vector3(-18.+float(k%6)*7.,0.,-15. if k<6 else 15.)
  extra_groves+=stress_place("grove0",anchor,"grove")
 for k:int in 6:
  var anchor:=Vector3(-20.+float(k%3)*20.,0.,-8. if k<3 else 9.)
  extra_halls+=stress_place("garrison",anchor,"garrison")
 var stress_tris:=totals
 var by_name:Dictionary={}
 for row:Dictionary in home_rows:by_name[row.name]=int(row.triangles)
 for item:Dictionary in stress_instances:stress_tris+=int(by_name[item.source_node])
 var stress_count:=home_rows.size()+stress_instances.size()
 if stress_count>MAX_NODES or stress_tris>MAX_TRIANGLES:return fail("stress geometry budget")
 var manifest:Dictionary={"schema":"vc-renderer-vertical-slice-v1","scope":"actual R164 visible home geometry frozen and normalized shared PBR; stress duplicates not simulation; no fake screenshots or full game claim","world_origin":vec(origin),"viewport":[dim.x,dim.y],"camera":cam,"light":{"direction":vec(light_dir),"rgb_srgb":[key_color.r,key_color.g,key_color.b],"intensity":1.7,"ambient_rgb_srgb":[ambient_color.r,ambient_color.g,ambient_color.b],"ambient_intensity":.55,"background":[.11,.14,.13],"shadow_map_target":2048,"shadow_distance":100.},"home":{"file":"home.glb","sha256":home_hash,"bytes":FileAccess.get_file_as_bytes(homefile).size(),"mesh_count":home_rows.size(),"triangles":totals,"actual_workers":workers,"actual_troops":troops,"actual_groves":mini(3,candidates.size()),"source_rows":home_rows},"stress":{"file":"home.glb","sha256":home_hash,"bytes":FileAccess.get_file_as_bytes(homefile).size(),"mesh_count":stress_count,"triangles":stress_tris,"extra_instances":stress_instances,"extra_units":72,"extra_groves":12,"extra_halls":6,"extra_mesh_counts":[extra_units,extra_groves,extra_halls]},"normalized_material_limits":coarse_materials,"wardrobe_surfaces":wardrobe_surfaces,"art_sources":"real licensed R164 local meshes and existing Poly Haven/Vinish/Quaternius/KayKit source credits; no new asset donor"}
 common.free();common_root=null
 var f:=FileAccess.open(dir.path_join("scene-manifest.json"),FileAccess.WRITE)
 if f==null:return false
 f.store_string(JSON.stringify(manifest,"  "));f.close()
 for key:String in ["home","stress"]:
  var stats:Dictionary=await render_gltf(scene,homefile,cam,dim,dir.path_join("godot-"+key+".png"),stress_instances if key=="stress" else [])
  if stats.is_empty():return fail("actual common GLB Godot render "+key)
  controls[key]=stats
 var receipt:=FileAccess.open(dir.path_join("godot-render-stats.json"),FileAccess.WRITE)
 if receipt==null:return false
 receipt.store_string(JSON.stringify(controls,"  "));receipt.close()
 return true
