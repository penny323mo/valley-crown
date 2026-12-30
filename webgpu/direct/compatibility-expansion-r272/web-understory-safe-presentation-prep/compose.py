from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r270-integrated-private-source';P=B/'project'
NAME='frontier_r178_native_meadow_understory.gd';before=(P/NAME).read_text()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b,1)
assert sha(B/'source-receipt.json')=='dc36974aadee2cabc2c2695d8a9529fb4bbf43bbc7f81184f8b6e00a64e18921'
assert sha(B/'actual-import-receipt.json')=='df40c0e5947a79351424e312fdf2b26865cd4f638f2c044b59f48f6ebbf01a6d'
assert sha(P/NAME)=='83718aa790604670e7b435bf90442584bade77605b609840a2d85c4726f7f178'
assert sha(D/'diagnostic-receipt.json')=='ff521ecbb185a2305f0a525ae1d5cc8265fc7e4710a8a28988237eced37be049'
s=one(before,'var node:MultiMeshInstance3D\nvar batch:MultiMesh','''# R272: Web ordinary shared-mesh pool avoids the suspect partially
# populated GLES3 MultiMesh instance stream. Still the same authored
# shrub surfaces, existing placement/visibility guards and 24-count cap.
# Offline native default remains old route; explicit flag enables proof.
const R272_NATIVE_PROOF_FLAG="--r272-native-safe-understory-private"
const R272_MAX_PROJECTED_LOGICAL_PX=60.
var node:Node3D
var batch:MultiMesh
var r272_regular_nodes:Array[MeshInstance3D]=[]
var r272_safe_path:=false
var r272_rejected_rows:int=0''')
s=one(s,' node=null;batch=null;source=null;display_mesh=null;rows.clear();road_cache.clear();protected_yards.clear();actor_cells.clear()',''' node=null;batch=null;source=null;display_mesh=null;rows.clear();road_cache.clear();protected_yards.clear();actor_cells.clear()
 r272_regular_nodes.clear();r272_safe_path=false;r272_rejected_rows=0''')
s=one(s,''' source=original;display_mesh=mesh
 batch=MultiMesh.new();batch.transform_format=MultiMesh.TRANSFORM_3D;batch.mesh=mesh
 batch.instance_count=CAP;batch.visible_instance_count=0
 node=MultiMeshInstance3D.new();node.name="R178CurrentMeadowUnderstory";node.multimesh=batch
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.hide();v.world.add_child(node)
 return true
func _show(rows_now:Array)->void:
 if not is_instance_valid(node):return
 # One existing MultiMesh, two actual source surfaces, max24 instances.
 for i:int in range(rows_now.size()):batch.set_instance_transform(i,rows_now[i].pose)
 batch.visible_instance_count=rows_now.size();node.visible=not rows_now.is_empty()
 rows=rows_now
''',''' source=original;display_mesh=mesh
 r272_safe_path=OS.has_feature("web") or R272_NATIVE_PROOF_FLAG in OS.get_cmdline_user_args()
 if r272_safe_path:
  # No new mesh allocations or added source bytes: every ordinary
  # MeshInstance shares the exact same two-surface qualified ArrayMesh.
  # Never submit unused or partially updated instance-buffer entries.
  node=Node3D.new();node.name="R272CurrentMeadowUnderstory"
  node.hide();v.world.add_child(node)
  if not node.global_transform.is_equal_approx(Transform3D.IDENTITY):
   node.queue_free();node=null;return false
  for i:int in CAP:
   var part:=MeshInstance3D.new()
   part.name="R272Understory"+str(i);part.mesh=display_mesh
   part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
   part.hide();node.add_child(part);r272_regular_nodes.append(part)
  return true
 batch=MultiMesh.new();batch.transform_format=MultiMesh.TRANSFORM_3D;batch.mesh=mesh
 batch.instance_count=CAP;batch.visible_instance_count=0
 var legacy:=MultiMeshInstance3D.new();legacy.name="R178CurrentMeadowUnderstory";legacy.multimesh=batch
 legacy.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node=legacy;node.hide();v.world.add_child(node)
 return true

func _r272_projection(v,pose:Transform3D)->Dictionary:
 # Existing current-cell gates still run. Explicit size/finite/depth
 # validation catches any world or camera transform outside plant scale.
 if display_mesh==null or not pose.is_finite() or v.camera==null:return {}
 var b:AABB=display_mesh.get_aabb()
 if not b.position.is_finite() or not b.size.is_finite() or b.size.x>1.40 or b.size.y>.64 or b.size.z>1.20 or b.position.y<-.02:return {}
 var scale:Vector3=pose.basis.get_scale()
 if not scale.is_finite() or scale.x<.60 or scale.z<.60 or scale.y<.60 or scale.x>.83 or scale.z>.83 or scale.y>.88:return {}
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 var low_depth:=INF;var high_depth:=-INF
 for i:int in range(8):
  var q:Vector3=pose*b.get_endpoint(i)
  if not q.is_finite() or v.camera.is_position_behind(q):return {}
  var z:float=-(v.camera.global_transform.affine_inverse()*q).z
  if not is_finite(z) or z<=v.camera.near+.05 or z>=v.camera.far:return {}
  var screen:Vector2=v.camera.unproject_position(q)
  if not screen.is_finite():return {}
  lo=lo.min(screen);hi=hi.max(screen);low_depth=minf(low_depth,z);high_depth=maxf(high_depth,z)
 var size:Vector2=hi-lo
 if not size.is_finite() or minf(size.x,size.y)<=.0 or maxf(size.x,size.y)>R272_MAX_PROJECTED_LOGICAL_PX:return {}
 return {"logical_box":[lo.x,lo.y,size.x,size.y],"camera_depth":[low_depth,high_depth]}

func _show(v,rows_now:Array)->void:
 if not is_instance_valid(node):return
 if r272_safe_path:
  # Hide all old rows before a synchronous re-commit. No partial old
  # transform is visible, and no Web MultiMesh path remains.
  node.hide()
  for part:MeshInstance3D in r272_regular_nodes:part.hide()
  rows=[]
  if r272_regular_nodes.size()!=CAP or not node.global_transform.is_equal_approx(Transform3D.IDENTITY):return
  for row:Dictionary in rows_now:
   if rows.size()>=CAP:break
   var projected:=_r272_projection(v,row.pose)
   if projected.is_empty():r272_rejected_rows+=1;continue
   var part:MeshInstance3D=r272_regular_nodes[rows.size()]
   part.transform=row.pose
   if part.mesh!=display_mesh or not part.global_transform.is_equal_approx(row.pose) or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
    r272_rejected_rows+=1;continue
   part.show();rows.append(row)
  node.visible=not rows.is_empty()
  return
 # Ordinary native legacy not affected; unchanged bounded MultiMesh route.
 for i:int in range(rows_now.size()):batch.set_instance_transform(i,rows_now[i].pose)
 batch.visible_instance_count=rows_now.size();node.visible=not rows_now.is_empty()
 rows=rows_now

func _r272_current_regular(v)->Dictionary:
 if not r272_safe_path or not is_instance_valid(node) or not node.is_visible_in_tree() or node.get_parent()!=v.world or not node.global_transform.is_equal_approx(Transform3D.IDENTITY) or r272_regular_nodes.size()!=CAP or batch!=null:return {}
 var result:Array=[]
 for i:int in CAP:
  var part:MeshInstance3D=r272_regular_nodes[i]
  if not is_instance_valid(part) or part.get_parent()!=node or part.mesh!=display_mesh or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return {}
  if i>=rows.size():
   if part.visible:return {}
   continue
  if not part.is_visible_in_tree() or not part.global_transform.is_equal_approx(rows[i].pose):return {}
  var box:=_r272_projection(v,part.global_transform)
  if box.is_empty():return {}
  result.append(box)
 return {"actual_regular_mesh_instances":result.size(),"actual_current_bounds":result,"actual_same_shared_mesh":true,"actual_unused_pool_hidden":true,"actual_multimesh_not_used":true}
''')
# Converted former calls preserve exact previous visibility/placement rules.
for a,b in [('if not rows.is_empty():_show([])','if not rows.is_empty():_show(v,[])'),('if kept.size()!=rows.size():_show(kept)','if kept.size()!=rows.size():_show(v,kept)'),('_show(_scan(v,ground))','_show(v,_scan(v,ground))')]:s=one(s,a,b)
# On zoom ratio changes can violate projected guard, rescan actual current
# existing source rows using existing tick loop. Do not add geometry.
s=one(s,'if Vector2(row.camera_ratio).is_equal_approx(ratio) and rect.has_point(v.camera.unproject_position(row.pose.origin)) and _r207_live_anchor(v,ground,row,wood) and row.support.all(func(c):return _cell_ok(v,ground,c)):kept.append(row)','if Vector2(row.camera_ratio).is_equal_approx(ratio) and rect.has_point(v.camera.unproject_position(row.pose.origin)) and _r207_live_anchor(v,ground,row,wood) and row.support.all(func(c):return _cell_ok(v,ground,c)) and (not r272_safe_path or not _r272_projection(v,row.pose).is_empty()):kept.append(row)')
s=one(s,' if Scope.active_view(v) and model_id==v.sim.get_instance_id() and is_instance_valid(node) and node.visible and node.multimesh==batch and batch.mesh==display_mesh and batch.visible_instance_count==rows.size():',''' var regular:Dictionary=_r272_current_regular(v) if Scope.active_view(v) and model_id==v.sim.get_instance_id() else {}
 var legacy_ok:bool=not r272_safe_path and is_instance_valid(node) and node is MultiMeshInstance3D and node.visible and (node as MultiMeshInstance3D).multimesh==batch and batch!=null and batch.mesh==display_mesh and batch.visible_instance_count==rows.size()
 if Scope.active_view(v) and model_id==v.sim.get_instance_id() and (legacy_ok or not regular.is_empty()):''')
s=one(s,'return {"schema":PROFILE,"actual_current_cluster_count":actual.size(),','''return {"schema":PROFILE,"r272_safe_understory":{"schema":"vc-r272-web-safe-regular-understory/1","actual_safe_path":r272_safe_path,"actual_regular_pool":regular,"actual_current_legal_rows":actual.size(),"actual_rejected_projection_rows":r272_rejected_rows,"configured_max_logical_projection_px":R272_MAX_PROJECTED_LOGICAL_PX,"configured_regular_cap":CAP,"actual_old_source_near_tree_geometry_unchanged":true,"no_new_assets":true,"actual_raster_verified":false},"actual_current_cluster_count":actual.size(),''')
out=D/NAME;out.write_text(s)
patch=D/(NAME+'.patch');patch.write_text(''.join(difflib.unified_diff(before.splitlines(True),s.splitlines(True),'a/'+NAME,'b/'+NAME)))
assert subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(P/NAME)],check=True,capture_output=True).stdout==out.read_bytes()
assert subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(out)],check=True,capture_output=True).stdout==(P/NAME).read_bytes()
r={'schema':'vc-r272-web-foliage-obstruction-safe-regular-understory-source/1','exact_actual_base_source_sha256':sha(B/'source-receipt.json'),'exact_actual_base_import_sha256':sha(B/'actual-import-receipt.json'),'actual_r271_diagnosis_receipt_sha256':sha(D/'diagnostic-receipt.json'),'source_changes':{NAME:{'before':sha(P/NAME),'after':sha(out),'patch':sha(patch),'forward_inverse_exact':True}},'actual_offending_gpu_draw_proven':False,'actual_fix_raster_verified':False,'web_safe_path_default':True,'native_proof_flag':'--r272-native-safe-understory-private','new_texture_bytes':0,'new_mesh_geometry':False,'new_source_uid':False,'existing_r149_r200_resource_forest_sha256':sha(P/'frontier_r82_native_environment.gd'),'existing_native_map_camera_model_sources_unchanged':True,'bounded_geometry_triangles':9216,'bounded_regular_instances':24,'bounded_drawcall_upper_opaque_two_surfaces':48,'actual_source_original_shrub_sha256':'c25bee09daf2fc5750118519026ae720fa4c1dfa9e06bb96ece86d8ef176ba76','scope':'Web-only conservative ordinary shared-MeshInstance3D pool eliminates suspect R207 partially populated MultiMesh. Existing placement/fog/road/actor/stock/yard/no collision gates preserved. Height and actual projected camera-depth/AABB bound, max60 logical px; reject unsafe decorative row, never touch resource trees. Native non-Web path unchanged unless explicit proof flag. Root cause remains uncertain; actual raster qualification required. No clone/import/runtime/export/push.','actual_runtime':False,'actual_raster':False,'public':False}
(D/'source-receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(D/'source-receipt.json'),sha(out))
