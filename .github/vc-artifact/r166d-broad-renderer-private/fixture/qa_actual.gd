extends SceneTree
## QA only: real ordinary raw Timber launch, optional private same-model
## Ash-side viewpoint at fixed tick, rebuild only legitimate Ash current sight.
## No ordinary player-switch claim; no simulation mutation or saved slots.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const NewScope=preload("res://frontier_v19_civic_crossroads_timber_product_save_scope.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Session=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const Warden=preload("res://frontier_v16_crossroads_warden_gatecourt.gd")
const Ash=preload("res://frontier_v14_civic_tall_ash.gd")
const FIXED_TICK:=10
var arm:=OS.get_environment("VC_ARM")
var outdir:=OS.get_environment("VC_FRAME_DIR")
var n:=int(OS.get_environment("VC_N"))
var w:=int(OS.get_environment("VC_W"))
var dim:Vector2i
var h
var v
var g
var checks:=0
var ash_seat:=-1
var side:=OS.get_environment("VC_SIDE")
var failures:Array=[]
var raws:Array=[]
var receipts:Array=[]
var facts:Dictionary={}
var initial:Dictionary={}
func _initialize()->void:run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R163_TIMBER_TERRAIN_CURRENT ","PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(nf:int=4):
 for i:int in nf:await process_frame
func wait_for(p:Callable,nf:int=1200)->bool:
 for i:int in nf:
  if p.call():return true
  await process_frame
 return false
func sha(b:PackedByteArray)->String:
 # Godot HashingContext rejects update(empty). Canonical SHA256(empty) is exact.
 if b.is_empty():return "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
 var c:=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(b);return c.finish().hex_encode()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"real enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 if not ck(minf(r.size.x,r.size.y)>=43.9 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"unmodified real 44px control "+name_):return false
 raws.append({"button":name_,"point":str(r.get_center()),"rect":str(r)})
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7)
 id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func session_sha()->String:
 var r:Dictionary=Session.new()._save_session(g,v.bots,1,null)
 if not ck(r.get("ok",false),"strict actual Timber V3 session encoding (read only)"):return ""
 return str(r.text).sha256_text()
func camera_state()->Dictionary:
 var b:Basis=v.camera.global_transform.basis
 return {"size":v.camera.size,"focus":str(v.focus),"position":str(v.camera.global_position),"basis":[str(b.x),str(b.y),str(b.z)]}
func terrain_cover_checks()->bool:
 # The exact official R164 garrison build did NOT adopt the private R163c
 # folded-field cover. Never mount it through an overlay or fabricate a pass.
 var art=v.product_landscape
 if not ck(art!=null and art.get_script().resource_path.ends_with("frontier_v19_timber_gate_forecourt.gd"),"exact official Timber ground helper"):return false
 if not ck(v.world.find_child("TimberCurrentFieldVerge",true,false)==null,"actual official R164 has no private R163c field cover"):return false
 facts.field_cover={"scope":"official R164 no private R163c field-cover overlay","private_cover_absent":true}
 return true

## QA ONLY: retain the existing rendered actor pose. Disabling the view's
## process does not stop independent AnimationPlayer/AnimationTree children.
## No actor/model position, animation seek, visibility or gameplay writes.
func freeze_actor_visuals(label:String)->bool:
 var ids:Array=v.units.keys();ids.sort()
 var root_count:=0;var player_count:=0;var tree_count:=0;var skeleton_count:=0
 for id:Variant in ids:
  var actor:=v.units[id] as Node3D
  if not is_instance_valid(actor):continue
  root_count+=1
  # Pause native animation at its attained pose before disabling processing.
  for item:Node in actor.find_children("*","AnimationPlayer",true,false):
   var player:=item as AnimationPlayer
   player.pause();player.process_mode=Node.PROCESS_MODE_DISABLED;player_count+=1
  for item:Node in actor.find_children("*","AnimationTree",true,false):
   var tree:=item as AnimationTree
   tree.active=false;tree.process_mode=Node.PROCESS_MODE_DISABLED;tree_count+=1
  for item:Node in actor.find_children("*","Skeleton3D",true,false):skeleton_count+=1
  actor.process_mode=Node.PROCESS_MODE_DISABLED
 if not ck(root_count>=9 and (player_count+tree_count)>0 and skeleton_count>0,"real actor animation and skeleton visual freeze "+label):return false
 facts["actor_visual_freeze_"+label]={"actor_roots":root_count,"animation_players":player_count,"animation_trees":tree_count,"skeletons":skeleton_count}
 return true
func actor_visual_state()->Dictionary:
 var rows:Array=[];var ids:Array=v.units.keys();ids.sort()
 var stats:Dictionary={"actor_roots":0,"node3d_transforms":0,"skeletons":0,"bone_poses":0,"animation_players":0,"animation_trees":0,"mesh_instances":0,"blend_capable_meshes":0,"zero_blend_capable_meshes":0,"blend_shape_values":0,"primitive_no_blend_meshes":0,"null_mesh_instances":0,"unsupported_mesh_classes":[]}
 var mesh_classes:Dictionary={}

 for id:Variant in ids:
  var actor:=v.units[id] as Node3D
  if not is_instance_valid(actor):continue
  stats.actor_roots+=1
  var actor_rows:Array=[];var children:Array=actor.find_children("*","Node3D",true,false);children.push_front(actor)
  for node:Node3D in children:
   stats.node3d_transforms+=1
   var row:Array=[str(actor.get_path_to(node)),node.transform,node.visible,node.is_visible_in_tree(),int(node.process_mode)]
   if node is Skeleton3D:
    var sk:=node as Skeleton3D;var poses:Array=[]
    stats.skeletons+=1;stats.bone_poses+=sk.get_bone_count()
    for b:int in sk.get_bone_count():poses.append([sk.get_bone_name(b),sk.get_bone_pose_position(b),sk.get_bone_pose_rotation(b),sk.get_bone_pose_scale(b)])
    row.append(poses)
   if node is MeshInstance3D:
    var mi:=node as MeshInstance3D;var blends:Array=[];stats.mesh_instances+=1
    if mi.mesh==null:stats.null_mesh_instances+=1;row.append("null_mesh")
    else:
     var cls:String=mi.mesh.get_class();mesh_classes[cls]=int(mesh_classes.get(cls,0))+1;row.append(cls)
     if mi.mesh.has_method("get_blend_shape_count"):
      var count:int=int(mi.mesh.call("get_blend_shape_count"));stats.blend_capable_meshes+=1
      if count==0:stats.zero_blend_capable_meshes+=1
      if count<0:stats.unsupported_mesh_classes.append(cls+":negative_blend_count")
      for j:int in maxi(0,count):blends.append(mi.get_blend_shape_value(j));stats.blend_shape_values+=1
     elif mi.mesh is PrimitiveMesh:stats.primitive_no_blend_meshes+=1
     else:stats.unsupported_mesh_classes.append(cls)
    row.append(blends)
   actor_rows.append(row)
  for item:Node in actor.find_children("*","AnimationPlayer",true,false):
   var player:=item as AnimationPlayer;var position:=0.;stats.animation_players+=1
   if not String(player.current_animation).is_empty():position=player.current_animation_position
   actor_rows.append([str(actor.get_path_to(player)),String(player.assigned_animation),String(player.current_animation),position,player.is_playing(),int(player.process_mode)])
  for item:Node in actor.find_children("*","AnimationTree",true,false):
   var tree:=item as AnimationTree;stats.animation_trees+=1;actor_rows.append([str(actor.get_path_to(tree)),tree.active,int(tree.process_mode)])
  rows.append([id,actor_rows])
 stats.mesh_classes=mesh_classes
 return {"rows":rows,"stats":stats}
func actor_visual_sha()->String:
 var state:Dictionary=actor_visual_state();var stats:Dictionary=state.stats;facts.last_actor_visual_probe_stats=stats
 var supported:int=int(stats.blend_capable_meshes)+int(stats.primitive_no_blend_meshes)+int(stats.null_mesh_instances)
 if not ck(not state.rows.is_empty() and int(stats.actor_roots)>=9 and int(stats.node3d_transforms)>=int(stats.actor_roots) and int(stats.skeletons)>0 and int(stats.bone_poses)>0 and int(stats.animation_players)+int(stats.animation_trees)>0 and int(stats.mesh_instances)>0 and stats.unsupported_mesh_classes.is_empty() and supported==int(stats.mesh_instances),"nonempty actual actor transforms/skeletons and supported mesh type coverage"):return ""
 return sha(var_to_bytes(state))
func capture(label:String)->bool:
 var before:=session_sha()
 var cam:=camera_state()
 var current:=sha(v.sight_now)
 var explored:=sha(v.sight_then)
 var ticks:int=g.ticks
 var visual_before:String=actor_visual_sha()
 await frames(2);await RenderingServer.frame_post_draw
 var visual_after:String=actor_visual_sha()
 if not ck(not visual_before.is_empty() and not visual_after.is_empty() and visual_after==visual_before,"exact actual actor visual pose during capture "+label):return false
 if label.begins_with("swatch-") and not ck(visual_after==String(receipts[1].actor_visual_sha),"exact actual actor visual pose vs close baseline "+label):return false
 var image:=root.get_texture().get_image()
 var actual_draws:int=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
 var actual_primitives:int=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
 if not ck(image!=null and image.get_size()==dim,"actual framebuffer "+label):return false
 if not ck(session_sha()==before and g.ticks==ticks and sha(v.sight_now)==current and sha(v.sight_then)==explored and camera_state()==cam,"same actual model/fog/clock/camera through capture "+label):return false
 var file:=outdir.path_join(label+".png")
 if not ck(not FileAccess.file_exists(file) and image.save_png(file)==OK,"actual unedited native PNG "+label):return false
 var own:MeshInstance3D=v.keep_views[ash_seat].get_node("LicensedCompleteCastle")
 var bb:=own.mesh.get_aabb()
 var roi:=Rect2()
 for i:int in 8:
  var corner:=bb.position+Vector3(bb.size.x if i&1 else 0.,bb.size.y if i&2 else 0.,bb.size.z if i&4 else 0.)
  var screen:Vector2=root.get_stretch_transform()*v.camera.unproject_position(own.to_global(corner))
  if i==0:roi=Rect2(screen,Vector2.ZERO)
  else:roi=roi.expand(screen)
 var roi_entry:Vector3=v.where(g.players[ash_seat].entry)
 var threshold:Vector3=own.to_global(Vector3(0.,0.,2.0))
 for pos:Vector3 in [roi_entry,threshold]:
  for delta:Vector3 in [Vector3(-.9,0.,-.9),Vector3(-.9,0.,.9),Vector3(.9,0.,-.9),Vector3(.9,0.,.9)]:
   roi=roi.expand(root.get_stretch_transform()*v.camera.unproject_position(pos+delta))
 receipts.append({"label":label,"file":file,"sha256":FileAccess.get_sha256(file),"tick":ticks,"seed":1,"session_sha":before,"camera":cam,"current_sight":current,"explored_sight":explored,"viewport":[dim.x,dim.y],"actor_visual_sha":visual_after,"actor_visual_probe_stats":facts.last_actor_visual_probe_stats.duplicate(true),"actual_draw_calls":actual_draws,"actual_primitives":actual_primitives,"keep_projected_rect":[roi.position.x,roi.position.y,roi.end.x,roi.end.y]})
 return true
## Private real-scene export, no renderer/engine migration claim.
var export_textures:Dictionary={}
var export_texture_payloads:Dictionary={}
var export_mats:Dictionary={}
var export_texture_bytes:=0
var export_material_resources:Dictionary={}
var export_material_rows:Array=[]
var export_nodes:Array=[]
var export_mesh_rows:Array=[]
var export_failed:=false
const EXPORT_TEXTURE_CAP:int=6*1024*1024
const EXPORT_GLB_CAP:int=40*1024*1024 # Hosted private actual only, not mobile download target
func v2a(vv:Vector2)->Array:return [vv.x,vv.y]
func v3a(vv:Vector3)->Array:return [vv.x,vv.y,vv.z]
func c4a(cc:Color)->Array:return [cc.r,cc.g,cc.b,cc.a]
func matrix4(tf:Transform3D)->Array:
 return [tf.basis.x.x,tf.basis.x.y,tf.basis.x.z,0.,tf.basis.y.x,tf.basis.y.y,tf.basis.y.z,0.,tf.basis.z.x,tf.basis.z.y,tf.basis.z.z,0.,tf.origin.x,tf.origin.y,tf.origin.z,1.]
func texture_meta(tex:Texture2D,export_pixels:bool)->Dictionary:
 var key:RID=tex.get_rid();var basic:Dictionary={"resource_path":tex.resource_path,"type":tex.get_class(),"width":tex.get_width(),"height":tex.get_height()}
 if not export_pixels:return basic
 if export_textures.has(key):return export_textures[key]
 var im:Image=tex.get_image()
 if im==null or im.is_empty():export_failed=true;return basic
 if im.is_compressed() and im.decompress()!=OK:export_failed=true;return basic
 # Actual imported/RGBA image pixels; export no synthetic replacement.
 var raw:PackedByteArray=im.get_data();var png:PackedByteArray=im.save_png_to_buffer()
 if png.is_empty():export_failed=true;return basic
 var payload_sha:String=sha(png)
 if export_texture_payloads.has(payload_sha):
  basic.merge(export_texture_payloads[payload_sha]);export_textures[key]=basic;return basic
 if export_texture_bytes+png.size()>EXPORT_TEXTURE_CAP:export_failed=true;return basic
 var id:String="texture-%03d"%export_textures.size();var file:String=id+".png";var fa:=FileAccess.open(outdir.path_join(file),FileAccess.WRITE)
 if fa==null:export_failed=true;return basic
 fa.store_buffer(png);fa.close();export_texture_bytes+=png.size()
 var payload:Dictionary={"file":file,"sha256":FileAccess.get_sha256(outdir.path_join(file)),"bytes":png.size(),"actual_image_format":int(im.get_format()),"actual_pixel_data_sha256":sha(raw),"actual_image_width":im.get_width(),"actual_image_height":im.get_height()}
 export_texture_payloads[payload_sha]=payload;basic.merge(payload);export_textures[key]=basic;return basic
func export_value(value:Variant,pixels:bool)->Variant:
 if typeof(value)==TYPE_NIL or (typeof(value)==TYPE_OBJECT and not is_instance_valid(value)):return null
 if value is Texture2D:return texture_meta(value as Texture2D,pixels)
 if value is Color:return c4a(value)
 if value is Vector2:return v2a(value)
 if value is Vector3:return v3a(value)
 if value is Vector4:return [value.x,value.y,value.z,value.w]
 if value is Vector2i:return [value.x,value.y]
 if value is Vector3i:return [value.x,value.y,value.z]
 if value is Vector4i:return [value.x,value.y,value.z,value.w]
 if value is Transform3D:return matrix4(value)
 if value is Resource:return {"type":value.get_class(),"resource_path":value.resource_path,"unported_resource":true}
 if value is Array:
  var arr:Array=[]
  if value.size()>4096:export_failed=true;return {"oversize_array":value.size()}
  for xx:Variant in value:arr.append(export_value(xx,pixels))
  return arr
 if value is Dictionary:
  var dd:Dictionary={}
  for k:Variant in value:dd[String(k)]=export_value(value[k],pixels)
  return dd
 if value==null or value is bool or value is int or value is float or value is String or value is StringName:return value
 # Packed shader arrays and other exact Godot values remain encoded, not dropped.
 var bytes:PackedByteArray=var_to_bytes(value)
 if bytes.size()>1024*1024:export_failed=true
 return {"godot_variant_type":type_string(typeof(value)),"godot_variant_base64":Marshalls.raw_to_base64(bytes),"sha256":sha(bytes)}
func actual_material(mat:Material)->Dictionary:
 if mat==null:return {"id":"null","requires_shader":false,"resource":null}
 var key:RID=mat.get_rid()
 if export_mats.has(key):return export_mats[key]
 var id:String="VCMat_%03d"%export_material_rows.size();var row:Dictionary={"id":id,"type":mat.get_class(),"source_resource_path":mat.resource_path,"requires_shader":false}
 var res:Material
 if mat is BaseMaterial3D:
  var props:Array=["albedo_color","albedo_texture","roughness","roughness_texture","metallic","metallic_texture","metallic_specular","normal_enabled","normal_texture","normal_scale","ao_enabled","ao_texture","emission_enabled","emission","emission_texture","emission_energy_multiplier","shading_mode","cull_mode","transparency","vertex_color_use_as_albedo","vertex_color_is_srgb","texture_filter","texture_repeat","uv1_scale","uv1_offset"]
  var vals:Dictionary={}
  for name_:String in props:vals[name_]=export_value(mat.get(name_),false)
  row["pbr_actual"]=vals;res=mat.duplicate(false) as Material;res.resource_name=id
 elif mat is ShaderMaterial:
  var sm:=mat as ShaderMaterial;var sh:Shader=sm.shader
  if sh==null:export_failed=true;return {"id":id,"requires_shader":true,"resource":null}
  var shader_file:String=id+".gdshader";var out:=FileAccess.open(outdir.path_join(shader_file),FileAccess.WRITE)
  if out==null:export_failed=true;return {"id":id,"requires_shader":true,"resource":null}
  out.store_string(sh.code);out.close();var params:Dictionary={}
  for prop:Dictionary in sm.get_property_list():
   var name_:String=String(prop.name)
   if name_.begins_with("shader_parameter/"):params[name_.trim_prefix("shader_parameter/")]=export_value(sm.get(name_),true)
  row.merge({"requires_shader":true,"shader_source":shader_file,"shader_sha256":FileAccess.get_sha256(outdir.path_join(shader_file)),"shader_parameters_actual":params,"glb_material_status":"placeholder only; must port actual shader before visual admission"},true)
  # Explicit placeholder name and conspicuous flag; not a claim of equivalent render.
  var placeholder:=StandardMaterial3D.new();placeholder.resource_name="VC_SHADER_UNPORTED_"+id;placeholder.albedo_color=Color(.5,.5,.5);res=placeholder
 else:
  row["requires_shader"]=true;row["unsupported_material_type"]=mat.get_class();export_failed=true
  var placeholder:=StandardMaterial3D.new();placeholder.resource_name="VC_SHADER_UNPORTED_"+id;res=placeholder
 export_material_rows.append(row);var info:Dictionary={"id":id,"requires_shader":bool(row.requires_shader),"resource":res};export_mats[key]=info
 return info
func aabb_hits_camera(box:AABB,tf:Transform3D)->bool:
 # Plane orientation established from actual known frustum interior; tests box corners, so giant terrain is not accidentally dropped.
 var interior:Vector3=v.camera.global_position-v.camera.global_transform.basis.z*(v.camera.near+minf(10.,(v.camera.far-v.camera.near)*.5))
 for pl:Plane in v.camera.get_frustum():
  var sign_:float=1. if pl.distance_to(interior)>=0. else -1.;var any_inside:=false
  for i:int in 8:
   var point:Vector3=tf*(box.position+Vector3(box.size.x if i&1 else 0.,box.size.y if i&2 else 0.,box.size.z if i&4 else 0.))
   if pl.distance_to(point)*sign_>=-.05:any_inside=true;break
  if not any_inside:return false
 return true
func export_role(path:String)->String:
 var low:String=path.to_lower()
 if "unit" in low or "actor" in low:return "actor_visual"
 if "keep" in low or "castle" in low:return "architecture"
 if "tree" in low or "forest" in low or "grove" in low:return "woodland"
 if "stock" in low or "resource" in low:return "resource"
 if "cover" in low or "grass" in low or "terrain" in low or "ground" in low or "road" in low:return "terrain_or_cover"
 return "scene_mesh"
func emit_mesh(proxy:Node3D,mesh:Mesh,tf:Transform3D,materials:Array,path:String,kind:String,actor_id:int=-1,baked:bool=false)->bool:
 if mesh==null or mesh.get_surface_count()==0:return false
 # Immutable source mesh shared among actual repeated instances; material overrides on proxy only.
 var node:=MeshInstance3D.new();node.name="VCNode_%05d"%export_nodes.size();node.mesh=mesh;node.transform=tf;proxy.add_child(node)
 var ids:Array=[];var shader_ids:Array=[];var triangles:=0;var vertices:=0;var surface_rows:Array=[]
 for i:int in mesh.get_surface_count():
  if i>=materials.size():return false
  var info:Dictionary=actual_material(materials[i]);ids.append(info.id)
  if bool(info.requires_shader):shader_ids.append(info.id)
  if info.resource!=null:node.set_surface_override_material(i,info.resource)
  var arr:Array=mesh.surface_get_arrays(i)
  if arr.is_empty() or arr[Mesh.ARRAY_VERTEX]==null:return false
  var n:int=arr[Mesh.ARRAY_VERTEX].size();vertices+=n
  var idx:int=0 if arr[Mesh.ARRAY_INDEX]==null else arr[Mesh.ARRAY_INDEX].size();var prim:int=-1
  if mesh.has_method("surface_get_primitive_type"):prim=int(mesh.call("surface_get_primitive_type",i))
  elif mesh is PrimitiveMesh:prim=Mesh.PRIMITIVE_TRIANGLES
  if prim!=Mesh.PRIMITIVE_TRIANGLES:return false
  var tri:int=int((idx if idx>0 else n)/3.);triangles+=tri
  var vv:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var lo:Vector3=vv[0];var hi:Vector3=vv[0]
  for pp:Vector3 in vv:lo=lo.min(pp);hi=hi.max(pp)
  surface_rows.append({"vertices":n,"triangles":tri,"position_min":v3a(lo),"position_max":v3a(hi),"position_sha":sha(var_to_bytes(vv)),"has_normals":arr[Mesh.ARRAY_NORMAL]!=null and arr[Mesh.ARRAY_NORMAL].size()==n,"has_uv":arr[Mesh.ARRAY_TEX_UV]!=null and arr[Mesh.ARRAY_TEX_UV].size()==n,"has_colors":arr[Mesh.ARRAY_COLOR]!=null and arr[Mesh.ARRAY_COLOR].size()==n,"has_skin_data":arr[Mesh.ARRAY_BONES]!=null and arr[Mesh.ARRAY_BONES].size()>0})
 export_nodes.append({"name":String(node.name),"source_path":path,"kind":kind,"role":("actor_visual" if actor_id>=0 else export_role(path)),"actor_id":actor_id,"matrix":matrix4(tf),"material_ids":ids,"requires_shader_ids":shader_ids,"source_mesh_resource_path":mesh.resource_path,"vertices":vertices,"triangles":triangles,"surface_geometry":surface_rows,"baked_actual_skeleton_pose":baked})
 return not export_failed
func visible_actor_id(node:Node)->int:
 for id:Variant in v.units:
  var actor:Node=v.units[id]
  if is_instance_valid(actor) and (actor==node or actor.is_ancestor_of(node)):return int(id)
 return -1
# Actual inherited view resource_views maps finite stock IDs to their actual
# visible render node/parents. This is authority, not source node-name guessing.
func actual_resource_owner(node:Node)->Dictionary:
 for id:Variant in v.resource_views:
  for piece:Variant in v.resource_views[id]:
   if is_instance_valid(piece) and piece is Node and (piece==node or piece.is_ancestor_of(node)):
    var pile:Dictionary=g.stock[int(id)]
    var fully_current:bool=g.map.stock_mask.has(pile.pos) and v.visible_now(pile.pos) and g._visible(v.seat,pile.pos)
    if fully_current:
     for c:Vector2i in g.map.stock_mask[pile.pos]:
      if not v.visible_now(c) or not g._visible(v.seat,c):fully_current=false;break
    return {"id":int(id),"kind":int(pile.kind),"remaining":int(pile.left),"fully_current":fully_current,"cell":[pile.pos.x,pile.pos.y]}
 return {}
func export_actual_world()->bool:
 var start:String=session_sha();var sight:String=sha(v.sight_now);var old_camera:Dictionary=camera_state();var pose:String=actor_visual_sha();var proxy:=Node3D.new();proxy.name="ValleyCrown_ActualVisibleFrame"
 var counts:Dictionary={"source_visible_mesh_nodes":0,"source_visible_multimesh_nodes":0,"frustum_excluded":0,"actual_instances_exported":0,"baked_actor_meshes":0,"actor_ids":[]}
 var actor_ids:Dictionary={}
 var wood_ids:Dictionary={};var noncurrent_stock_excluded:=0
 for item:Node in v.world.find_children("*","MeshInstance3D",true,false):
  var node:=item as MeshInstance3D
  if not node.is_visible_in_tree() or node.mesh==null or (node.layers&v.camera.cull_mask)==0:continue
  counts.source_visible_mesh_nodes+=1
  if not aabb_hits_camera(node.mesh.get_aabb(),node.global_transform):counts.frustum_excluded+=1;continue
  var stock_row:Dictionary=actual_resource_owner(node)
  if not stock_row.is_empty() and (not stock_row.fully_current or int(stock_row.remaining)<=0):
   noncurrent_stock_excluded+=1;continue
  var source_mesh:Mesh=node.mesh;var skinned:=false
  for i:int in source_mesh.get_surface_count():
   var arr:Array=source_mesh.surface_get_arrays(i)
   if not arr.is_empty() and arr[Mesh.ARRAY_BONES]!=null and arr[Mesh.ARRAY_BONES].size()>0:skinned=true
  var baked:=false
  if skinned:
   if not ck(node.skin!=null,"actual skinned source node has skin "+str(node.get_path())):proxy.free();return false
   source_mesh=node.bake_mesh_from_current_skeleton_pose()
   if not ck(source_mesh!=null and source_mesh.get_surface_count()==node.mesh.get_surface_count(),"actual current skeletal pose baked "+str(node.get_path())):proxy.free();return false
   baked=true;counts.baked_actor_meshes+=1
  var materials:Array=[]
  for i:int in node.mesh.get_surface_count():materials.append(node.get_active_material(i))
  var aid:int=visible_actor_id(node)
  if aid>=0:actor_ids[aid]=true
  if not ck(emit_mesh(proxy,source_mesh,node.global_transform,materials,str(node.get_path()),"mesh",aid,baked),"actual visible frustum source mesh exported "+str(node.get_path())):proxy.free();return false
  if not stock_row.is_empty():
   var emitted:Dictionary=export_nodes[-1]
   emitted["actual_current_stock"]=stock_row
   if int(stock_row.kind)==1:
    emitted["role"]="woodland"
    if not wood_ids.has(stock_row.id):wood_ids[stock_row.id]={"stock":stock_row,"mesh_count":0,"triangles":0}
    var wr:Dictionary=wood_ids[stock_row.id];wr.mesh_count=int(wr.mesh_count)+1;wr.triangles=int(wr.triangles)+int(emitted.triangles)

 for item:Node in v.world.find_children("*","MultiMeshInstance3D",true,false):
  var node:=item as MultiMeshInstance3D
  if not node.is_visible_in_tree() or node.multimesh==null or node.multimesh.mesh==null or (node.layers&v.camera.cull_mask)==0:continue
  counts.source_visible_multimesh_nodes+=1;var mm:MultiMesh=node.multimesh;var count:int=mm.visible_instance_count if mm.visible_instance_count>=0 else mm.instance_count
  if mm.transform_format!=MultiMesh.TRANSFORM_3D:proxy.free();return ck(false,"unsupported world multimesh transform format")
  var mats:Array=[]
  for i:int in mm.mesh.get_surface_count():mats.append(node.material_override if node.material_override!=null else mm.mesh.surface_get_material(i))
  for i:int in count:
   var tf:Transform3D=node.global_transform*mm.get_instance_transform(i)
   if not aabb_hits_camera(mm.mesh.get_aabb(),tf):counts.frustum_excluded+=1;continue
   if counts.actual_instances_exported>=1200:proxy.free();return ck(false,"actual visible instance export budget exceeded; no silent truncation")
   if not emit_mesh(proxy,mm.mesh,tf,mats,str(node.get_path())+"#"+str(i),"multimesh_instance"):proxy.free();return ck(false,"actual multimesh asset export failed")
   var stock_row:Dictionary=actual_resource_owner(node)
   if not stock_row.is_empty():
    if not stock_row.fully_current or int(stock_row.remaining)<=0:proxy.free();return ck(false,"unqualified MultiMesh stock authority")
    var emitted:Dictionary=export_nodes[-1];emitted["actual_current_stock"]=stock_row
    if int(stock_row.kind)==1:
     emitted["role"]="woodland"
     if not wood_ids.has(stock_row.id):wood_ids[stock_row.id]={"stock":stock_row,"mesh_count":0,"triangles":0}
     var wr:Dictionary=wood_ids[stock_row.id];wr.mesh_count=int(wr.mesh_count)+1;wr.triangles=int(wr.triangles)+int(emitted.triangles)

   var row:Dictionary=export_nodes[-1]
   if mm.use_colors:row["actual_instance_color"]=c4a(mm.get_instance_color(i))
   if mm.use_custom_data:row["actual_instance_custom_data"]=c4a(mm.get_instance_custom_data(i))
   counts.actual_instances_exported+=1
 counts.actor_ids=actor_ids.keys();counts.actor_ids.sort()
 counts["actual_current_woodland_stock_ids"]=wood_ids.keys();counts.actual_current_woodland_stock_ids.sort()
 counts["actual_current_woodland_rows"]=wood_ids.values();counts["noncurrent_stock_meshes_excluded"]=noncurrent_stock_excluded
 var architecture_count:int=export_nodes.filter(func(row):return row.role=="architecture" and row.triangles>0).size()
 var ground_count:int=export_nodes.filter(func(row):return str(row.source_path).ends_with("/ContinuousLandscape") and row.triangles>0).size()
 if not ck(export_nodes.size()>20 and counts.baked_actor_meshes>0 and counts.actor_ids.size()>0 and architecture_count>0 and ground_count==1 and wood_ids.size()>=2 and wood_ids.values().all(func(row):return row.mesh_count>0 and row.triangles>0) and not export_failed,"actual wide visible ground/architecture/posed units and >=2 independently authorized finite woodland stock meshes"):proxy.free();return false
 var camera:=Camera3D.new();camera.name="Actual45DegreeCamera";camera.transform=v.camera.global_transform;camera.projection=v.camera.projection;camera.size=v.camera.size;camera.near=v.camera.near;camera.far=v.camera.far;camera.keep_aspect=v.camera.keep_aspect;proxy.add_child(camera)
 var lights:Array=[];var ambient:Array=[]
 for item:Node in v.world.find_children("*","DirectionalLight3D",true,false):
  var src:=item as DirectionalLight3D;var light:=DirectionalLight3D.new();light.name="ActualDirectionalLight%02d"%lights.size();light.transform=src.global_transform;light.light_color=src.light_color;light.light_energy=src.light_energy;light.shadow_enabled=src.shadow_enabled;proxy.add_child(light)
  lights.append({"matrix":matrix4(src.global_transform),"direction":v3a(-src.global_transform.basis.z),"rgb_srgb":c4a(src.light_color),"intensity":src.light_energy,"shadow":src.shadow_enabled})
 for item:Node in v.world.find_children("*","WorldEnvironment",true,false):
  var env:Environment=(item as WorldEnvironment).environment
  if env!=null:ambient.append({"rgb_srgb":c4a(env.ambient_light_color),"intensity":env.ambient_light_energy,"ambient_source":int(env.ambient_light_source),"tonemap_mode":int(env.tonemap_mode),"background_color":c4a(env.background_color)})
 var doc:=GLTFDocument.new();var st:=GLTFState.new();var err:int=doc.append_from_scene(proxy,st)
 if not ck(err==OK,"actual Godot glTF scene append"):proxy.free();return false
 var glb:PackedByteArray=doc.generate_buffer(st);proxy.free()
 print("R166_ACTUAL_GLB_BYTES ",glb.size()," cap ",EXPORT_GLB_CAP)
 if not ck(not glb.is_empty() and glb.size()<=EXPORT_GLB_CAP,"actual GLB bounded bytes, no silent geometry truncation"):return false
 var f:=FileAccess.open(outdir.path_join("scene.glb"),FileAccess.WRITE)
 if f==null:return false
 f.store_buffer(glb);f.close()
 var cam:Dictionary={"position":v3a(v.camera.global_position),"x":v3a(v.camera.global_transform.basis.x),"y":v3a(v.camera.global_transform.basis.y),"z":v3a(v.camera.global_transform.basis.z),"matrix":matrix4(v.camera.global_transform),"size":v.camera.size,"near":v.camera.near,"far":v.camera.far,"keep_aspect":int(v.camera.keep_aspect),"projection":int(v.camera.projection),"target":v3a(v.focus)}
 var manifest:Dictionary={"schema":"vc-actual-world-visible-frame-v1","scope":"private actual asset export, static posed current camera scene; shader ports and fog not yet qualified, no gameplay or public claim","viewport":[dim.x,dim.y],"tick":g.ticks,"camera":cam,"lights":lights,"ambient":ambient,"scene_file":"scene.glb","scene_sha256":FileAccess.get_sha256(outdir.path_join("scene.glb")),"scene_bytes":glb.size(),"actual_model_sha":start,"current_sight_sha":sight,"explored_sight_sha":sha(v.sight_then),"actor_visual_sha":pose,"actual_source_pck":"R164 exact official PCK 9cd1436d4b63163b54af58c458f0c0aec1f1c00857f0d85a0166d01f2987a9c5 direct per runner","counts":counts,"nodes":export_nodes,"materials":export_material_rows,"shader_texture_bytes":export_texture_bytes,"shader_textures":export_textures.values(),"requires_current_fog_port":true,"unsupported_shader_materials_are_not_visual_admission":true,"multi_mesh_instance_color_metadata_requires_web_port":true}
 var mf:=FileAccess.open(outdir.path_join("scene.json"),FileAccess.WRITE)
 if mf==null:return false
 mf.store_string(JSON.stringify(manifest,"  "));mf.close();facts.actual_world_export={"scene_manifest_sha256":FileAccess.get_sha256(outdir.path_join("scene.json")),"scene_glb_sha256":manifest.scene_sha256,"bytes":glb.size(),"nodes":export_nodes.size(),"shader_materials":export_material_rows.filter(func(m):return bool(m.requires_shader)).size(),"counts":counts}
 return ck(session_sha()==start and sha(v.sight_now)==sight and camera_state()==old_camera and actor_visual_sha()==pose,"actual world export preserved exact live model/fog/camera/actor pose")

func finish():
 if is_instance_valid(h):h.queue_free();await frames()
 ck(files()==initial and not NewRoute.ordinary_active() and not OldRoute.ordinary_active(),"disposable no-save and cleared title authorities")
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:
  f.store_string(JSON.stringify({"scope":"actual ordinary Timber V3 visible scene WebGPU export research; frozen actual actor pose and camera; no public gameplay qualification","renderer":RenderingServer.get_video_adapter_name(),"arm":arm,"side":side,"n":n,"viewport":[dim.x,dim.y],"checks":checks,"failures":failures,"facts":facts,"raw":raws,"captures":receipts},"  "));f.close()
 else:failures.append("receipt missing")
 quit(0 if failures.is_empty() else 1)
func run():
 if arm!="new" or side!="warden" or n!=4 or w!=844 or outdir.is_empty() or DisplayServer.get_name()=="headless" or not OS.get_cmdline_user_args().is_empty():quit(2);return
 dim=Vector2i(w,320 if w==568 else 390);root.size=dim
 await frames(3);initial=files()
 # Distinguish filesystem/path failure from actual slot inventory.
 # Same previous no-save requirement, strengthened by actual directory readability.
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var xdg:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 var output_ok:bool=DirAccess.dir_exists_absolute(outdir)
 var user_ok:bool=DirAccess.open("user://")!=null
 print("R163_QA_PROFILE actual user_dir=",profile," output_dir=",outdir," xdg_data=",xdg," output_ok=",output_ok," user_open=",user_ok," initial=",str(initial))
 facts.profile_probe={"profile":profile,"xdg_data":xdg,"output_dir":outdir,"output_exists":output_ok,"profile_open":user_ok,"initial_slot_inventory":initial}
 if not ck(output_ok and outdir==outdir.simplify_path(),"actual canonical capture directory exists"):await finish();return
 if not ck(user_ok and not xdg.is_empty() and profile.begins_with(xdg+"/"),"actual readable isolated user profile under dedicated XDG data"):await finish();return
 if not ck(initial.is_empty(),"fresh isolated no-save profile"):await finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets"+str(n)) or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual raw New map ready"):await finish();return
 v.set_process(false);g=v.sim
 if not ck(g.ticks<=FIXED_TICK and v.seat==0 and NewScope.enabled() and Versions.controller(g,v.bots) and not v.match_paused and g.get_script()==Versions.TimberModel,"frozen bounded actual opening in Timber V3 lineage"):await finish();return
 while g.ticks<FIXED_TICK:
  var prior:int=g.ticks;v.advance_one()
  if not ck(g.ticks==prior+1,"ordinary exact simulation tick advance"):await finish();return
 v.refresh(0.)
 var elevation:=rad_to_deg(asin(absf(v.camera.global_transform.basis.z.y)))
 if not ck(g.ticks==FIXED_TICK and v.camera.projection==Camera3D.PROJECTION_ORTHOGONAL and absf(elevation-45.)<.05 and not v.staff_overview,"existing 45 degree actual camera, exact ordinary tick 10"):await finish();return
 # Freeze exact model before switching only QA presentation viewpoint.
 var state:=session_sha()
 if not ck(not state.is_empty(),"strict prior model digest"):await finish();return
 for p:Dictionary in g.players:
  if p.team==(1 if side=="ash" else 0):
   ash_seat=p.seat
   break
 if not ck(ash_seat>=0,"real first Ash-side seat"):await finish();return
 v.seat=ash_seat
 v.seen_flags.clear();v.seen_stocks.clear();v.seen_sites.clear();v.seen_keeps.clear();v.sight_sources.clear()
 v.dirty_sight.reset(g.map.width*g.map.width);v.sight_now=v.dirty_sight.now;v.sight_then=v.dirty_sight.explored
 # Reset only QA view caches; do not change model-owned seat/controller/home food.
 v.realm_map_terrain.fill(0)
 for marker:Node3D in v.own_keep_markers.values():marker.free()
 v.own_keep_markers.clear()
 for yard:Node3D in v.yard_nodes:yard.free()
 v.yard_nodes.clear()
 for cell:Vector2i in g.map.seats[ash_seat].yards:v.yard_nodes.append(v.draw_yard_hint(v.where(cell)))
 v.match_camera_offset=v.default_match_camera_offset(ash_seat)
 v.focus=v.where(g.players[ash_seat].entry);v.camera.size=29.;v.pan(Vector3.ZERO);v.refresh(0.)
 await frames(3)
 if not ck(session_sha()==state and g.ticks==FIXED_TICK and v.seat==ash_seat and not v.staff_overview and v.selected_group.is_empty(),"same exact real model, fixed private Ash current-sight viewpoint"):await finish();return
 facts.mask_hash=str(g.map.civic_keep_cells).sha256_text()
 facts.solid_sha=sha(g.map.static_solid)
 facts.dynamic_solid_sha=sha(g.map.solid)
 facts.artery_hash=str(g.map.artery_paths).sha256_text()
 facts.stock_hash=str(g.map.stock_mask).sha256_text()
 facts.visible_actor_positions=[]
 for id:int in g.players[ash_seat].worker_ids+g.players[ash_seat].troop_ids:
  if not ck(v.units.has(id) and is_instance_valid(v.units[id]),"actual owned actor still presented"):await finish();return
  facts.visible_actor_positions.append({"id":id,"position":str(g.people[id].pos),"world":str(v.units[id].position),"screen":str(v.camera.unproject_position(v.units[id].position))})
 facts.normal_framing={"scope":"QA perspective only; not selectable product seat","seat":ash_seat,"camera":camera_state()}
 facts.player_zero_opening_framing=v.opening_frame_receipt
 if not terrain_cover_checks() or not freeze_actor_visuals("opening"):await finish();return
 await frames(2)
 if not await capture("opening"):await finish();return
 # Separate explicit QA close inspection. No candidate-based framing,
 # actor, resource or gameplay state writes. Same fixed camera both runs.
 # Second capture uses the SAME actual normal opening 29m pose, not a
 # synthetic scene or debug reveal. Recheck exact real camera and source sight.
 if not ck(is_equal_approx(v.camera.size,29.) and not v.staff_overview,"actual same ordinary 29m opening camera for wider representative world"):await finish();return
 v.refresh(0.)
 if not freeze_actor_visuals("world"):await finish();return
 await frames(2)
 if not await capture("world"):await finish();return
 if not export_actual_world():await finish();return
 await finish()
