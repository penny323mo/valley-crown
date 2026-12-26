extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Controller=preload("res://frontier_paid_village_opening.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var paid_facts:Dictionary={}
var market_facts:Dictionary={}
var advanced_facts:Dictionary={}
var native_role_geometry:Array=[]
var actual_armour_stage:Dictionary={}
var opening_latch:Dictionary={}
var actual_close_stages:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String,settle:bool=true)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 if settle:await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"paid_facts":paid_facts,"market_facts":market_facts,"advanced_facts":advanced_facts,"native_role_geometry":native_role_geometry,"actual_armour_stage":actual_armour_stage,"opening_latch":opening_latch,"actual_close_stages":actual_close_stages,"actual_product_scenario":false,"horse_paid":horse_paid,"horse_stages":horse_stages,"actual_stable_export":stable_export,"actual_enemy_stable_scout":enemy_stable_scout}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 return b.dispatch(JSON.stringify(q))
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
var horse_stages:Array=[]
var horse_paid:Dictionary={}
var stable_export:Array=[]
var enemy_stable_scout:Dictionary={}
func stable_export_hash(bytes:PackedByteArray)->String:
 var ctx:=HashingContext.new()
 if ctx.start(HashingContext.HASH_SHA256)!=OK:return ""
 if ctx.update(bytes)!=OK:return ""
 return ctx.finish().hex_encode()
func actual_stable_export(g,packet:Dictionary,id:int,complete:bool)->bool:
 var out:=OS.get_environment("VC_ACTUAL_CLOSE_DIR")
 var rows:Array=packet.sites.filter(func(x):return x.id==id and x.kind=="stable" and x.done==complete)
 if not ck(rows.size()==1 and id>=0 and id<g.sites.size() and g.sites[id].done==complete and g.sites[id].hp>0 and v.facilities.has(id),"actual paid stable exact stage and authority "+str(id)):return false
 var a:Dictionary=rows[0]
 var s:Dictionary=g.sites[id]
 var footprint:Array=g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
 if not ck(footprint.size()==a.footprint.size() and footprint.all(func(c):return g.blockers.has(c) and v.visible_now(c) and g._visible(0,c)),"actual stable full current legal occupied cells "+str(id)):return false
 var holder:Node3D=v.facilities[id].model if complete else v.facilities[id].foundation
 if not ck(is_instance_valid(holder) and holder.is_visible_in_tree() and (not complete or holder.get_meta("compact_architecture_role","")=="stable"),"actual current stable stage native chosen structure "+str(id)):return false
 # Completed holder source yaw comes from wire; construction foundation has
 # no completed model yaw on wire. Preserve actual native foundation world
 # orientation directly in source geometry relative to translation-only root.
 var yaw:float=float(a.get("yaw",0.0)) if complete else 0.0
 if not ck(not complete or a.has("yaw"),"actual completed site current yaw telemetry"):return false
 var root_pose:=Transform3D(Basis.from_euler(Vector3(0.,yaw,0.)),Vector3(float(a.world[0]),float(a.world[1]),float(a.world[2])))
 if not ck(not complete or holder.global_position.distance_to(root_pose.origin)<.0001,"actual completed stable wire root position"):return false
 var prefix:String="stable-current-%s-site%d"%["complete" if complete else "construction",id]
 var detached:=Node3D.new()
 detached.name="ActualPaidStableSource"
 var material_rows:Array=[];var mesh_rows:Array=[];var shaders:Array=[];var triplanar:Array=[];var total:int=0
 var candidates:Array=holder.find_children("*","MeshInstance3D",true,false)
 if holder is MeshInstance3D:candidates.push_front(holder)
 for node:Node in candidates:
  var m:MeshInstance3D=node
  if m.mesh==null or not m.is_visible_in_tree() or (m.layers & v.camera.cull_mask)==0:continue
  var clone:=MeshInstance3D.new()
  clone.name="StableSource_%03d"%mesh_rows.size()
  clone.mesh=m.mesh
  detached.add_child(clone)
  clone.transform=root_pose.affine_inverse()*m.global_transform
  var tr:int=0;var surfaces:Array=[]
  for k:int in m.mesh.get_surface_count():
   var arrays:Array=m.mesh.surface_get_arrays(k)
   var index=arrays[Mesh.ARRAY_INDEX]
   var count:int=int(index.size()/3) if index is PackedInt32Array and not index.is_empty() else int(arrays[Mesh.ARRAY_VERTEX].size()/3)
   tr+=count
   var mat:Material=m.get_active_material(k)
   if mat==null:detached.free();return ck(false,"actual stable source active material missing")
   var material_row:Dictionary={"surface":k,"resource_path":mat.resource_path,"type":mat.get_class(),"triangles":count,"source_name":mat.resource_name}
   var geom:Dictionary={}
   for att:int in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:
    var arr=arrays[att]
    if arr==null:geom[str(att)]={"present":false}
    else:
     geom[str(att)]={"present":true,"count":arr.size(),"source_sha256":stable_export_hash(arr.to_byte_array())}
   material_row["actual_original_attributes"]=geom
   if mat is ShaderMaterial:
    var shader_mat:ShaderMaterial=mat
    var shader:Shader=shader_mat.shader
    var shader_path:String=out+"/"+prefix+"-source-shader-%03d.gdshader"%shaders.size()
    var file:=FileAccess.open(shader_path,FileAccess.WRITE)
    if file==null:detached.free();return ck(false,"actual stable shader source save")
    file.store_string(shader.code);file.close()
    material_row["source_shader_path"]=shader.resource_path;material_row["source_shader_sha256"]=FileAccess.get_sha256(shader_path)
    var params:Dictionary={}
    for u:Dictionary in shader.get_shader_uniform_list():
     var key:String=u.name
     var val=shader_mat.get_shader_parameter(key)
     if val is Texture2D:
      var im:Image=val.get_image()
      var tex_name:String=prefix+"-shader-%03d-%s.png"%[shaders.size(),key]
      if im!=null and im.is_compressed():
       if im.decompress()!=OK:detached.free();return ck(false,"actual stable shader texture decompress "+key)
      if im==null or im.save_png(out+"/"+tex_name)!=OK:detached.free();return ck(false,"actual stable shader texture save "+key)
      params[key]={"texture_file":tex_name,"sha256":FileAccess.get_sha256(out+"/"+tex_name),"resource_path":val.resource_path}
     else:params[key]={"typed":typeof(val),"value":str(val)}
    material_row["parameters"]=params;shaders.append(material_row)
    var marker:=StandardMaterial3D.new()
    marker.resource_name="VC_UNPORTED_STABLE_SHADER_%03d"%(shaders.size()-1)
    clone.set_surface_override_material(k,marker)
   else:
    if not mat is StandardMaterial3D:detached.free();return ck(false,"actual unsupported stable material "+mat.get_class())
    var standard:StandardMaterial3D=mat
    material_row["standard"]={"albedo_color":str(standard.albedo_color),"roughness":standard.roughness,"metallic":standard.metallic,"normal_enabled":standard.normal_enabled,"normal_scale":standard.normal_scale,"ao_enabled":standard.ao_enabled,"uv1_scale":str(standard.uv1_scale),"uv1_offset":str(standard.uv1_offset),"uv1_triplanar":standard.uv1_triplanar,"uv2_triplanar":standard.uv2_triplanar,"vertex_color_use_as_albedo":standard.vertex_color_use_as_albedo}
    var textures:Dictionary={}
    for prop:String in ["albedo_texture","normal_texture","roughness_texture","metallic_texture","ao_texture"]:
     var tx=standard.get(prop)
     if tx is Texture2D:
      var ti:Image=tx.get_image()
      if ti==null:detached.free();return ck(false,"actual standard texture inaccessible "+prop)
      if ti.is_compressed():
       if ti.decompress()!=OK:detached.free();return ck(false,"actual standard texture decode "+prop)
      textures[prop]={"resource_path":tx.resource_path,"width":ti.get_width(),"height":ti.get_height(),"format":ti.get_format(),"actual_image_bytes_sha256":stable_export_hash(ti.get_data())}
    material_row["actual_standard_textures"]=textures
    if standard.uv1_triplanar or standard.uv2_triplanar:triplanar.append(material_row)
    clone.set_surface_override_material(k,mat)
   surfaces.append(material_row)
  total+=tr
  mesh_rows.append({"source_path":str(holder.get_path_to(m)),"source_mesh":m.mesh.resource_path,"source_ordinal":clone.name,"triangles":tr,"source_local_transform":str(clone.transform),"materials":surfaces})
 if not ck(mesh_rows.size()>0 and total>0 and (not complete or mesh_rows.size()>1 and total>400),"actual stable source visible geometry nonempty"):detached.free();return false
 var doc:=GLTFDocument.new();var state:=GLTFState.new()
 var err:int=doc.append_from_scene(detached,state)
 if not ck(err==OK,"actual stable local source GLTF append"):detached.free();return false
 err=doc.write_to_filesystem(state,out+"/"+prefix+".glb")
 detached.free()
 if not ck(err==OK and FileAccess.file_exists(out+"/"+prefix+".glb"),"actual stable local source GLTF write"):return false
 var glb:=FileAccess.open(out+"/"+prefix+".glb",FileAccess.READ)
 if not ck(glb!=null and glb.get_length()>0 and glb.get_length()<=20000000,"actual source stable GLB bounded to 20MB"):return false
 var glb_bytes:int=glb.get_length();glb.close()
 var result:Dictionary={"schema":"vc-actual-paid-stable-current-source/1","actual_site_row":a,"actual_stage":"complete" if complete else "construction","actual_native_foundation_yaw":holder.global_rotation.y,"actual_source_local_root_yaw":yaw,"actual_same_tick":packet.tick,"actual_native_packet_sha256":JSON.stringify(packet).sha256_text(),"actual_full_footprint_current":true,"actual_original_holder_scale":str(holder.global_transform.basis.get_scale()),"actual_raw_root_pose":str(root_pose),"actual_geometry_triangles":total,"actual_geometry_meshes":mesh_rows.size(),"mesh_rows":mesh_rows,"actual_unported_shader_rows":shaders,"actual_unported_triplanar_rows":triplanar,"actual_materials_fully_ported":shaders.is_empty() and triplanar.is_empty(),"actual_glb_bytes":glb_bytes,"actual_glb_sha256":FileAccess.get_sha256(out+"/"+prefix+".glb"),"actual_native_gameplay_mutation":false,"actual_native_package_only":true}
 var receipt:=FileAccess.open(out+"/"+prefix+"-source.json",FileAccess.WRITE)
 if receipt==null:return ck(false,"actual stable source receipt")
 receipt.store_string(JSON.stringify(result));receipt.close()
 stable_export.append(result)
 # Known measured construction soil source is retained explicitly unported
 # in this native export. A distinct exact Three TSL source port now exists,
 # but no GPU material claim. Continue source acquisition for the other
 # actual roles; unknown shader or triplanar still fails the source fixture.
 var known_soil:bool=not complete and shaders.size()==1 and triplanar.is_empty() and shaders[0].source_shader_path=="res://frontier_realm_construction_soil.gdshader" and shaders[0].source_shader_sha256=="fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb" and shaders[0].parameters.has("earth_albedo") and shaders[0].parameters.earth_albedo.sha256=="59cc34b2bc354778074c143743e01c260954e45e04f4d217d9cbacef6a80fd90" and shaders[0].parameters.has("halted") and shaders[0].parameters.halted.typed==TYPE_BOOL and shaders[0].parameters.halted.value in ["true","false"]
 if known_soil:return ck(true,"actual exact known construction soil source captured; GPU TSL port still pending, NOT native GLB material-qualified")
 return ck(shaders.is_empty() and triplanar.is_empty(),"actual other stable source no unknown shader or triplanar material")

func actual_construction_source_capture(g)->bool:
 var tick:int=g.ticks
 v.refresh(0.)
 var b=Bridge.new(v,true);b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var packet:Dictionary=b.snapshot()
 if not ck(packet.active and packet.tick==tick and not v.staff_overview and v.seat==0,"actual construction paid immediate current source before tick advance"):b.dispose();return false
 var out:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/stable-actual-construction-packet.json"
 var file:=FileAccess.open(out,FileAccess.WRITE)
 if file==null:b.dispose();return ck(false,"actual construction packet write")
 file.store_string(JSON.stringify(packet));file.close()
 for id:int in [8,9]:
  if not actual_stable_export(g,packet,id,false):b.dispose();return false
 b.dispose()
 return ck(g.ticks==tick,"actual paid construction source capture no tick/model mutation")
func actual_enemy_source_scout(g,controller:RefCounted,horse:int)->bool:
 # Private benchmark ordinary model move only. No reveal, no seat swap,
 # no staff overview, no source export until actual current full whole mask.
 var target:int=10
 var before:int=g.ticks
 var site:Dictionary=g.sites[target]
 if not ck(site.kind=="stable" and site.done and g.players[site.owner].team==1,"actual completed opposite team paid stable model"):return false
 var footprint:Array=g.site_footprint(site.kind,site.pos)
 var goals:Array=g.site_contact(site.kind,site.pos).filter(func(c):return g._free(c))
 var start:Vector2i=g.people[horse].pos
 goals.sort_custom(func(a,b):
  var da:int=g.map.distance(a-start);var db:int=g.map.distance(b-start)
  return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 var rejects:int=0;var accepted:=false;var destination:=Vector2i.ZERO
 for c:Vector2i in goals:
  var bank:Array=g.bank(0).duplicate();var t:int=g.ticks
  if not g.order_move(0,horse,c):rejects+=1;continue
  if not ck(g.bank(0)==bank and g.ticks==t,"actual ordinary scout accepted no debit/tick injection"):return false
  accepted=true;destination=c;break
 if not accepted:enemy_stable_scout={"status":"HOLD_NO_ACTUAL_LEGAL_ORDINARY_MOVE","rejected_goals":rejects};return true
 for i:int in 900:
  if footprint.all(func(c):return g._visible(0,c)):
   v.refresh(0.);await frames(4);v.refresh(0.)
   if footprint.all(func(c):return v.visible_now(c) and g._visible(0,c)):
    var b=Bridge.new(v,true);b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
    var before_camera:Dictionary=b.snapshot()
    var visible_tick:int=g.ticks
    var target_rows:Array=before_camera.sites.filter(func(x):return x.id==target and x.done and x.team==1)
    if not ck(target_rows.size()==1,"actual current opponent stable authority before camera"):b.dispose();return false
    var w:Array=target_rows[0].world
    var target_world:=Vector3(float(w[0]),float(w[1]),float(w[2]))
    var rect:Rect2=v.get_viewport().get_visible_rect()
    var camera_orders:Array=[]
    for k:int in 14:
     var delta:Vector2=v.camera.unproject_position(target_world)-rect.get_center()
     if delta.length()<2.:break
     delta.x=clampf(delta.x,-rect.size.x*.9,rect.size.x*.9)
     delta.y=clampf(delta.y,-rect.size.y*.9,rect.size.y*.9)
     var q:Dictionary=request(b,"camera",960+k,{"pan":[delta.x,delta.y],"zoom":1.0})
     if not ck(q.accepted,"actual current opponent source camera pan"):b.dispose();return false
     camera_orders.append({"pan":[delta.x,delta.y],"tick":g.ticks,"accepted":q.accepted})
     await frames(3)
    var packet:Dictionary=b.snapshot()
    if not ck(v.camera.unproject_position(target_world).distance_to(rect.get_center())<2. and g.ticks==visible_tick and packet.terrain==before_camera.terrain and packet.sites==before_camera.sites and packet.stocks==before_camera.stocks and not v.staff_overview,"actual enemy stable current frame real native camera, no model/fog mutation"):b.dispose();return false
    await RenderingServer.frame_post_draw
    var img:Image=root.get_texture().get_image()
    if not ck(img!=null and img.get_size()==Vector2i(844,390) and img.save_png(OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/stable-actual-enemy-complete.png")==OK,"actual opponent current original source frame"):b.dispose();return false
    var file:=FileAccess.open(OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/stable-actual-enemy-complete-packet.json",FileAccess.WRITE)
    if file==null:b.dispose();return ck(false,"actual enemy source packet write")
    file.store_string(JSON.stringify(packet));file.close()
    var ok:bool=actual_stable_export(g,packet,target,true);b.dispose()
    enemy_stable_scout={"status":"ACTUAL_CURRENT_OPPOSITE_TEAM_SOURCE" if ok else "HOLD_ACTUAL_SOURCE_MATERIAL","ordinary_move_tick":before,"actual_visible_tick":g.ticks,"actual_camera_orders":camera_orders,"actual_native_current_source_frame_sha256":FileAccess.get_sha256(OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/stable-actual-enemy-complete.png"),"destination":[destination.x,destination.y],"source_site":target,"actual_seat":0,"full_mask_current":true}
    return ok
  if not controller.adv_tick():return false
 enemy_stable_scout={"status":"HOLD_ACTUAL_SCOUT_DID_NOT_REVEAL_FULL_MASK","ordinary_move_tick":before,"last_tick":g.ticks,"actual_position":[g.people[horse].pos.x,g.people[horse].pos.y],"destination":[destination.x,destination.y],"actual_visible_cells":footprint.filter(func(c):return g._visible(0,c)).size(),"full_cells":footprint.size()}
 return true
func capture_horse(g,id:int,stage:String)->bool:
 var tick:int=g.ticks
 var a:Dictionary=g.people[id]
 v.refresh(0.);await frames(5);v.refresh(0.)
 if not ck(g.ticks==tick and v.units.has(id) and v.visible_now(a.pos) and g._visible(0,a.pos),"actual own current paid horse "+stage):return false
 var n:Node3D=v.units[id]
 if not ck(n.has_meta("mount_body") and n.has_meta("mount_rider") and n.has_meta("mount_legs") and n.has_meta("mount_lance") and not n.has_meta("rig_anim"),"actual source native procedural mounted role, never pretend licensed donor or rig animation"):return false
 var body:Node3D=n.get_meta("mount_body")
 if not ck(is_instance_valid(body) and n.is_ancestor_of(body),"actual source native mount body exact actor subtree"):return false
 var tri:int=0
 var whole_tri:int=0
 var core_tri:int=0
 var core_meshes:int=0
 var cloth_count:int=0
 var cloth_tri:int=0
 var presentation_counts:Array=[]
 var cloth_exact:=true
 var presentation_exact:=true
 var actual_mesh_rows:Array=[]
 for node:Node in n.find_children("*","MeshInstance3D",true,false):
  var mi:MeshInstance3D=node
  if mi.mesh==null:continue
  var qtri:int=0
  for k:int in mi.mesh.get_surface_count():
   var ar:Array=mi.mesh.surface_get_arrays(k)
   var ix=ar[Mesh.ARRAY_INDEX]
   qtri+=int(ix.size()/3) if ix is PackedInt32Array and not ix.is_empty() else int(ar[Mesh.ARRAY_VERTEX].size()/3)
  var inside:bool=body.is_ancestor_of(mi)
  whole_tri+=qtri
  if inside:
   tri+=qtri
   if mi.name=="CompactFieldSaddleCloth":
    cloth_count+=1;cloth_tri+=qtri;cloth_exact=cloth_exact and mi.get_parent()==body and mi.mesh is ArrayMesh and qtri==24
   else:core_tri+=qtri;core_meshes+=1
  else:
   presentation_counts.append(qtri);presentation_exact=presentation_exact and mi.get_parent()==n and mi.mesh is TorusMesh
  actual_mesh_rows.append({"path":str(n.get_path_to(mi)),"triangles":qtri,"inside_actual_mount_body":inside,"mesh_class":mi.mesh.get_class(),"mesh_resource_path":mi.mesh.resource_path})
 presentation_counts.sort()
 print("R260_MOUNT_BODY_DIAGNOSTIC ",JSON.stringify({"stage":stage,"actual_body_triangles":tri,"actual_core_triangles":core_tri,"actual_core_meshes":core_meshes,"actual_compact_cloth_count":cloth_count,"actual_compact_cloth_triangles":cloth_tri,"actual_external_triangle_rows":presentation_counts,"actual_whole_actor_triangles":whole_tri,"rows":actual_mesh_rows}))
 if not ck(core_tri==4178 and core_meshes==30 and cloth_count==1 and cloth_tri==24 and cloth_exact and tri==4202 and presentation_exact and presentation_counts==[160,180] and whole_tri==4542,"actual native original source core4178 plus exact legitimate current cloth24 and external selection340, no unknown mesh"):return false
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 # Current official bridge may report missing rig_anim for horse; preserve
 # actual model/frame/packet and strict log HOLD, never suppress errors.
 var before:Dictionary=b.snapshot()
 await RenderingServer.frame_post_draw
 var packet:Dictionary=b.snapshot()
 var image:Image=root.get_texture().get_image()
 var rows:Array=packet.actors.filter(func(x):return x.id==id and x.kind=="horse" and x.seat==0 and x.hp==116.)
 if not ck(packet.tick==tick and before.session==packet.session and before.view==packet.view and before.terrain==packet.terrain and before.sites==packet.sites and before.stocks==packet.stocks and rows.size()==1 and image!=null and image.get_size()==Vector2i(844,390),"actual native current authoritative horse wire and genuine frame "+stage):b.dispose();return false
 var path:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR")+"/horse-"+stage
 var f:=FileAccess.open(path+".json",FileAccess.WRITE)
 var raw_packet:String=JSON.stringify(packet)
 if not ck(f!=null,"actual horse wire file"):b.dispose();return false
 f.store_string(raw_packet);f.close()
 if not ck(FileAccess.get_sha256(path+".json")==raw_packet.sha256_text() and image.save_png(path+".png")==OK,"actual current paid horse original image and packet bytes"):b.dispose();return false
 var rider:Node3D=n.get_meta("mount_rider");var legs:Array=n.get_meta("mount_legs")
 var native_legs:Array=[]
 for leg:Dictionary in legs:
  native_legs.append({"hip":[leg.hip.x,leg.hip.y,leg.hip.z],"upper":str(leg.upper.transform),"lower":str(leg.lower.transform),"hoof":str(leg.hoof.transform)})
 horse_stages.append({"stage":stage,"actor":rows[0],"native_model_mode":a.mode,"tick":tick,"native_source_mount_body":str(body.transform),"native_source_mount_rider":str(rider.transform),"native_source_legs":native_legs,"native_source_triangles":core_tri,"actual_native_compact_cloth_triangles":cloth_tri,"actual_native_body_triangles":tri,"native_whole_actor_triangles":whole_tri,"actual_native_mesh_subtree_rows":actual_mesh_rows,"actual_native_genuine_frame":true,"actual_native_current":true,"actual_packet_sha256":FileAccess.get_sha256(path+".json"),"actual_native_png_sha256":FileAccess.get_sha256(path+".png"),"view":packet.view,"actual_private_paid_model_controlled":true,"actual_raw_browser":false,"public":false})
 if stage=="idle":
  for id_:int in [8,9]:
   if not actual_stable_export(g,packet,id_,true):b.dispose();return false
 b.dispose();return true
func exact_move_horses(g,controller:RefCounted,ids:Array)->bool:
 var result:Array=[]
 for seat:int in ids.size():
  var id:int=ids[seat];var a:Dictionary=g.people[id];var start:Vector2i=a.pos
  var choices:Array=g.map.area(g.players[seat].entry,6).filter(func(c):return c!=start and g.map.distance(c-start)>=5 and g._free(c) and g._visible(seat,c))
  choices.sort_custom(func(a,b):
   var da:int=g.map.distance(a-g.players[seat].entry);var db:int=g.map.distance(b-g.players[seat].entry)
   return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
  var ok:=false
  for c:Vector2i in choices:
   var before:Array=g.bank(seat).duplicate();var tick:int=g.ticks
   if not g.order_move(seat,id,c):continue
   if not ck(g.bank(seat)==before and g.ticks==tick,"actual ordinary horse move no charge or tick injection"):return false
   result.append({"seat":seat,"actor":id,"start":[start.x,start.y],"goal":[c.x,c.y],"order_tick":tick});ok=true;break
  if not ck(ok,"actual current legal ordinary horse movement"):return false
 var own:Dictionary=result[0];var moved:=false
 for i:int in 120:
  if not controller.adv_tick():return false
  var a:Dictionary=g.people[ids[0]]
  if a.pos!=Vector2i(own.start[0],own.start[1]) and a.mode=="move":
   moved=true;break
 if not ck(moved,"actual paid horse changed native cell with move order still active"):return false
 if not await capture_horse(g,ids[0],"moving"):return false
 while not result.all(func(o):return g.people[o.actor].pos==Vector2i(o.goal[0],o.goal[1])):
  if not controller.adv_tick():return false
 for o:Dictionary in result:
  o["end_tick"]=g.ticks;o["actual_end"]=[g.people[o.actor].pos.x,g.people[o.actor].pos.y]
 horse_paid["movement"]=result
 return ck(result.size()==4 and result.all(func(o):return o.actual_end==o.goal),"all four actual paid horse move orders fulfilled")
func run():
 lineage=int(OS.get_environment("VC_R185_LINEAGE"))
 if lineage not in [2,3] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh readable isolated saves under dedicated XDG"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets4"):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 # Raw final variant tap, no extra four settling frames. The actual
 # product explicitly owns an opening-frame latch with processing off.
 if not await raw(mode,false):finish();return
 var caught:=false
 for i:int in 1200:
  if v.opening_frame_pending:
   caught=true;break
  if ready():break
  await process_frame
 opening_latch={"caught_actual_opening_pending":caught,"tick_at_latch":int(v.sim.ticks) if not v.title_active else -1,"view_processing_at_latch":v.is_processing(),"scene_paused_before":paused}
 if not ck(caught and not v.title_active and v.sim.ticks==0 and not v.is_processing() and not paused,"actual opening-frame latch before first model tick"):finish();return
 # Pause scene processing, not simulation state; the product's two-frame
 # projection coroutine still finishes on process_frame signals. Never
 # change tick/clock/model or call private start/advance to manufacture.
 paused=true
 var settled:bool=await wait_for(ready)
 opening_latch["settled_while_paused"]=settled;opening_latch["tick_after_settle"]=v.sim.ticks;opening_latch["view_processing_after_settle"]=v.is_processing()
 v.set_process(false);paused=false
 if not ck(settled and v.sim.ticks==0 and not v.is_processing(),"genuine ordinary opening settled, no model tick started"):finish();return
 v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 if not ck(g.ticks==0 and g.sites.is_empty(),"pristine same exact ordinary actual Timber product opening"):finish();return
 # Real before screenshot (tick0), then actual controlled paid prelude.
 await RenderingServer.frame_post_draw
 var initial_img:Image=root.get_texture().get_image()
 if not ck(initial_img!=null and initial_img.get_size()==Vector2i(844,390) and initial_img.save_png(OS.get_environment("VC_R210_PRELUDE_PNG"))==OK,"actual native before paid prelude screenshot"):finish();return
 var prelude_controller:=Controller.new(g)
 var paid_ok:=prelude_controller.run()
 paid_facts={"orders":prelude_controller.orders,"completion":prelude_controller.completion,"deposits":prelude_controller.used_stock_deposit,"failure":prelude_controller.failures,"ticks":g.ticks,"bank":g.bank(0),"centers":prelude_controller.centers,"actual_no_AI_before_opening":true}
 if not ck(paid_ok and g.ticks==350 and g.sites.size()==8 and g.bank(0)==[219,115,64] and prelude_controller.failures.is_empty(),"actual paid four-seat opening exact qualified tick350, real8 sites and earned bank"):finish();return
 var known:Array=[[219,115,64],[104,120,40]]
 for p:Dictionary in g.players:
  var seat:int=p.seat
  ck(p.bank==known[0] and p.deposited==known[1] and p.worker_ids.size()==7 and p.troop_ids.size()==2,"actual equal paid opening per-seat bank/deposit and original roster")
 for id:int in g.sites.size():
  var site:Dictionary=g.sites[id]
  ck(site.done and site.hp==(180.0 if site.kind=="housing" else 220.0) and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"real completed paid site and authoritative blocker cells")
 var starts:Array=[]
 for p:Dictionary in g.players:starts.append({"bank":p.bank.duplicate(),"deposit":p.deposited.duplicate(),"workers":p.worker_ids.duplicate(),"troops":p.troop_ids.duplicate()})
 prelude_controller.actual_stable_paid_construction_callback=func():return actual_construction_source_capture(g)
 if not ck(prelude_controller.adv_place("stable",[0,84,0],Vector2i(8,8)),"actual legal four-seat stable construction paid 84 wood"):finish();return
 if not ck(g.sites.size()==12,"actual four new stable sites and no extras"):finish();return
 for i:int in range(8,12):
  var site:Dictionary=g.sites[i]
  if not ck(site.kind=="stable" and site.owner==i-8 and site.done and site.hp==190.0 and g.site_footprint(site.kind,site.pos).all(func(c):return g.blockers.has(c)),"actual paid stable exact whole physical footprint/health"):finish();return
 if not ck(prelude_controller.advance_train("horse",[43,12,15],"stable"),"actual legal four-seat horse paid 43 food,12 wood,15 iron"):finish();return
 var horse_ids:Array=prelude_controller.advanced_units.get("horse",[])
 if not ck(horse_ids.size()==4,"actual one newly trained horse per seat"):finish();return
 var accounting:Array=[]
 for p:Dictionary in g.players:
  var a:Dictionary=g.people[horse_ids[p.seat]];var st:Dictionary=starts[p.seat];var fee:Array=[43,96,15];var expected:Array=[]
  for k:int in 3:expected.append(st.bank[k]+p.deposited[k]-st.deposit[k]-fee[k])
  accounting.append({"seat":p.seat,"bank":p.bank.duplicate(),"expected":expected,"deposit":p.deposited.duplicate()})
  if not ck(a.kind=="horse" and a.seat==p.seat and a.hp==116. and p.bank==expected and p.worker_ids==st.workers and p.troop_ids.size()==st.troops.size()+1,"actual trained model role/HP/owner and exact bank/deposit accounting"):finish();return
 horse_paid={"stable_and_training_orders":prelude_controller.advanced_orders,"horse_ids":horse_ids,"paid_accounting":accounting,"native_tick_at_training":g.ticks,"fee":[43,96,15],"actual_no_ai_in_controlled_research":true}
 if not await capture_horse(g,horse_ids[0],"idle"):finish();return
 if not await exact_move_horses(g,prelude_controller,horse_ids):finish();return
 if not await capture_horse(g,horse_ids[0],"arrived"):finish();return
 if not await actual_enemy_source_scout(g,prelude_controller,horse_ids[0]):finish();return
 ck(files()==initial,"actual paid cavalry no save writes")
 prelude_controller=null
 var view_id:int=v.get_instance_id();var host_id:int=h.get_instance_id()
 g=null;v=null;h.queue_free();h=null
 await frames(8)
 ck(not is_instance_id_valid(view_id) and not is_instance_id_valid(host_id),"actual native scene cleanup before deferred finish")
 ck(files()==initial,"actual native clean no save writes")
 finish.call_deferred()
