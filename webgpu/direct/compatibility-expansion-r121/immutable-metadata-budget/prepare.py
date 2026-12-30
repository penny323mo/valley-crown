import hashlib,json,pathlib
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r119-four-fixed-worker-manual-save-private-source/project')
O=pathlib.Path(__file__).parent
sha=lambda x:hashlib.sha256(x).hexdigest()
entries={}
def load(name):
 b=(P/name).read_bytes();entries[name]={'before':sha(b),'bytes_before':len(b)};return b.decode()
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def out(name,s):
 b=s.encode();p=O/name;assert not p.exists();p.write_bytes(b);entries[name].update(after=sha(b),bytes_after=len(b))
name='frontier_r89_native_courtyard.gd'
s=load(name)
s=one(s,'var failure:=""','''var failure:=""
# Cache only the digest of the actual immutable shader TEXT, never a
# live material/authority/model/visibility decision. Read actual source on
# every call and recompute on any source/id change (including in-place edits).
var shader_digest_id:int=0
var shader_digest_code:String=""
var shader_digest_value:String=""
func _actual_shader_sha(shader:Shader)->String:
 if shader==null:return ""
 var id:int=shader.get_instance_id()
 var source:String=shader.code
 if id!=shader_digest_id or source!=shader_digest_code or shader_digest_value.is_empty():
  shader_digest_id=id;shader_digest_code=source;shader_digest_value=source.sha256_text()
 return shader_digest_value''')
s=one(s,'m.shader.code.sha256_text()!=route.shader','_actual_shader_sha(m.shader)!=route.shader')
# Cache owns one bounded text and digest only. Reset also clears on route world release.
s=one(s,' for id:int in retired.keys():_restore(id)\n failure=""',' for id:int in retired.keys():_restore(id)\n failure=""\n shader_digest_id=0;shader_digest_code="";shader_digest_value=""')
out(name,s)
name='frontier_r78_native_detailed_keep.gd'
s=load(name)
a='\tvar current:bool=Scope.active_view(v) and v.sim.get_instance_id()==model_id and is_instance_valid(original) and is_instance_valid(donor) and donor.is_visible_in_tree() and original.is_visible_in_tree() and original.mesh==original_mesh and original.global_transform.is_equal_approx(original_pose) and original.layers==0 and original.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _current_own_keep(v) and v.sim.players[v.seat].hp>0.'
s=one(s,'func receipt(v)->Dictionary:\n'+a,'''# Same actual native live predicate as the full readback. No cached
# camera, model, cell visibility or retained query geometry state.
func current_visible_detail(v)->bool:
'''+a.replace('var current:bool=','return ')+'''
func current_expected_detail(v,source_sha:String,triangles:int)->bool:
 return source_sha==AssetSHA and triangles==SOURCE_TRIANGLES and current_visible_detail(v)
func receipt(v)->Dictionary:
 var current:bool=current_visible_detail(v)'''.replace('\n return','\n\treturn').replace('\n var','\n\tvar'))
out(name,s)
name='frontier_r82_native_architecture.gd'
s=load(name)
a='\tvar proof:Dictionary=v.r78_detailed_keep_receipt()\n\tif not proof.get("actual_visible_detail",false) or proof.get("source_asset_sha256","")!="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42" or proof.get("source_triangles",0)!=15600 or not proof.get("original_visible_query_body_retained",false):return null'
s=one(s,a,'\tif not v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600):return null')
out(name,s)
name='frontier_r95_native_lead_roof.gd'
s=load(name)
a=' var keep:Dictionary=v.r78_detailed_keep_receipt()\n if not keep.get("actual_visible_detail",false) or keep.get("source_asset_sha256","")!="111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42" or keep.get("source_triangles",0)!=15600 or not keep.get("original_visible_query_body_retained",false):return null'
s=one(s,a,' if not v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600):return null')
s=one(s,' var a:Array=target.mesh.surface_get_arrays(0)\n if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()!=94*3:return null',''' # Exact ArrayMesh index count is already available without copying
 # every vertex/normal/UV/index array on periodic readback.
 if target.mesh is ArrayMesh:
  if (target.mesh as ArrayMesh).surface_get_array_index_len(0)!=94*3:return null
 else:
  var a:Array=target.mesh.surface_get_arrays(0)
  if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()!=94*3:return null''')
out(name,s)
(O/'source-receipt.json').write_text(json.dumps({'schema':'vc-r120-immutable-metadata-budget-source/1','source_only':True,'no_actual_runtime':True,'exact_live_gates_retained':True,'entries':entries},indent=2,sort_keys=True)+'\n')
