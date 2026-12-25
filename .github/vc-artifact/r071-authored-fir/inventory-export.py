"""Executed only in exact pinned Blender with --disable-autoexec.
Inventory every actual authored collection/mesh; export a creator-named
static LOD intact, if it meets explicit bounded source donor gates.
Never synthesizes LOD, applies modifiers, renders, edits product or publishes.
"""
import bpy,sys,json,re,hashlib,math,traceback
from mathutils import Matrix
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];T=Path(args[0]);asset=args[1];P=Path(args[2]);pins=json.loads((P/'pins.json').read_text());out=T/'out'
def pointer(o):return o.name
LOD=re.compile(r'(?:^|[_.\s-])lod[_.\s-]*(\d+)(?:$|[_.\s-])',re.I)
def levels(name):return {int(x) for x in LOD.findall(name)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def triples(m):return sum(max(0,len(x.vertices)-2) for x in m.polygons)
def matrix(m):return [list(x) for x in m]
def source_mesh(o):
 m=o.data
 return {'object':o.name,'mesh':m.name,'triangles':triples(m),'vertices':len(m.vertices),'polygons':len(m.polygons),'materials':[x.name if x else None for x in m.materials],'uv_layers':[x.name for x in m.uv_layers],'color_attributes':[x.name for x in m.color_attributes],'modifiers':[{'name':x.name,'type':x.type,'show_viewport':x.show_viewport,'show_render':x.show_render} for x in o.modifiers],'collections':[x.name for x in o.users_collection],'object_lod_names':sorted(levels(o.name)|levels(m.name)),'collection_lod_names':sorted(set().union(*(levels(x.name) for x in o.users_collection))),'matrix_world':matrix(o.matrix_world),'bounds_local':[list(v) for v in o.bound_box],'hide_render':o.hide_render,'hide_viewport':o.hide_viewport,'parent':o.parent.name if o.parent else None,'library':o.library.filepath if o.library else None,'mesh_library':m.library.filepath if m.library else None}
assert bpy.app.version_string.startswith(pins['blender']['version'])
meshes=[o for o in bpy.data.objects if o.type=='MESH']
rows={o.name:source_mesh(o) for o in meshes}
collections=[{'name':c.name,'direct_objects':[x.name for x in c.objects],'all_objects':[x.name for x in c.all_objects],'children':[x.name for x in c.children],'hide_render':c.hide_render,'hide_viewport':c.hide_viewport,'lod_levels':sorted(levels(c.name)),'library':c.library.filepath if c.library else None} for c in bpy.data.collections]
materials=[{'name':m.name,'diffuse_color':list(m.diffuse_color),'surface_render_method':getattr(m,'surface_render_method',None),'nodes':[{'name':n.name,'type':n.type,'image':n.image.name if n.type=='TEX_IMAGE' and n.image else None} for n in m.node_tree.nodes] if m.node_tree else [],'library':m.library.filepath if m.library else None} for m in bpy.data.materials]
images=[{'name':x.name,'path':x.filepath,'size':list(x.size),'packed':bool(x.packed_file),'source':x.source,'colorspace':x.colorspace_settings.name} for x in bpy.data.images]
inv={'scope':'actual creator source inventory, no geometry evaluated/modified','asset':asset,'blender':bpy.app.version_string,'source_blend':Path(bpy.data.filepath).name,'all_mesh_objects':list(rows.values()),'collections':collections,'materials':materials,'image_datablocks':images}
(out/'creator-inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
print('CREATOR INVENTORY',asset,len(rows),len(collections),flush=True)
for x in sorted(rows.values(),key=lambda r:r['object']):print('OBJECT',x['object'],x['triangles'],x['object_lod_names'],x['collection_lod_names'],[a['type'] for a in x['modifiers']],flush=True)
# Candidates are ONLY exact creator-named LOD1+ objects or complete explicit
# LOD1+ collections. Do not cherry-pick geometry from multi-role collections.
groups={}
for c in bpy.data.collections:
 lv=levels(c.name)
 if len(lv)!=1 or next(iter(lv))<=0:continue
 objects=list(c.all_objects);mesh=[o.name for o in objects if o.type=='MESH']
 if mesh:
  groups[('collection',c.name)]=(next(iter(lv)),tuple(sorted(set(mesh))),[o.name for o in objects if o.type not in ('MESH','EMPTY')])
# Object groups outside an explicit LOD collection: name/mesh explicitly LOD,
# static single original tree object, no parent/child partial geometry.
for o in meshes:
 lv=levels(o.name)|levels(o.data.name)
 if len(lv)!=1 or next(iter(lv))<=0:continue
 if any(o.name in row[1] for row in groups.values()):continue
 if o.parent is not None or any(x.type=='MESH' for x in o.children_recursive):
  groups[('object',o.name)]=(next(iter(lv)),(o.name,),['parent_or_descendant_mesh_scope_uncertain']);continue
 groups[('object',o.name)]=(next(iter(lv)),(o.name,),[])
candidates=[]
for (kind,name),(level,names,other) in groups.items():
 r=[rows[x] for x in names];tri=sum(x['triangles'] for x in r)
 problems=[]
 if other:problems.append('nonmesh_or_uncertain_parent_group:'+','.join(other))
 for x in r:
  if x['modifiers']:problems.append(x['object']+':source_modifiers_require_evaluation')
  if x['library'] or x['mesh_library']:problems.append(x['object']+':linked_source_not_local')
  if x['triangles']<256 or x['triangles']>pins['max_candidate_original_triangles_per_object']:problems.append(x['object']+':per_object_triangle_budget_or_billboard')
  dims=[max(p[a] for p in x['bounds_local'])-min(p[a] for p in x['bounds_local']) for a in range(3)]
  if not all(math.isfinite(z) and z>0. for z in dims) or min(dims)/max(dims)<.025:problems.append(x['object']+':planar_or_degenerate_extent')
  if not x['uv_layers']:problems.append(x['object']+':no_authored_uv')
  if not x['materials'] or None in x['materials']:problems.append(x['object']+':missing_authored_material')
  if x['object_lod_names'] and x['object_lod_names']!=[level]:problems.append(x['object']+':mixed_lod_labels')
 if tri>pins['max_candidate_total_triangles']:problems.append('total_triangle_budget')
 candidates.append({'kind':kind,'creator_name':name,'lod_level':level,'mesh_names':list(names),'source_triangles':tri,'source_objects':len(names),'eligible_static_exact':not problems,'hold_reasons':problems})
eligible=[x for x in candidates if x['eligible_static_exact']]
# Prefer highest authored LOD (lowest detail) then lower triangles, do not
# assume a creator LOD1 is suitable if there are no actual authored UVs.
eligible.sort(key=lambda x:(-x['lod_level'],x['source_triangles'],x['creator_name']))
status={'scope':'author-original static creator LOD inventory and optional exact GLB; no product claim','asset':asset,'creator_inventory_sha256':sha(out/'creator-inventory.json'),'all_explicit_creator_lod_groups':candidates,'selected':None,'status':'HOLD_NO_BOUNDED_STATIC_CREATOR_LOD','not_published':True}
def save_status(): (out/'creator-lod-status.json').write_text(json.dumps(status,indent=2)+'\n')
save_status()
if not eligible:
 print('HOLD: no eligible complete creator-named static LOD1+; preserve inventory for actual authored branch reduction.',flush=True)
 sys.exit(0)
selected=eligible[0]
# Export the author original data and exact global transforms in a temporary
# active scene, no geometry rewrite or simplification.
scene=bpy.data.scenes.new('R071_author_original_export_ONLY')
bpy.context.window.scene=scene
for nm in selected['mesh_names']:
 src=bpy.data.objects[nm];ob=src.copy();ob.name=nm+'_R071_exact_export';ob.parent=None;ob.matrix_world=Matrix(rows[nm]["matrix_world"]);scene.collection.objects.link(ob)
 ob.hide_render=False;ob.hide_viewport=False;ob.hide_set(False);ob.select_set(True)
 # exact shared immutable creator mesh data and material slots.
 assert ob.data==src.data and all(abs(float(ob.matrix_world[r][c])-rows[nm]["matrix_world"][r][c])<1e-6 for r in range(4) for c in range(4)) and len(ob.modifiers)==0
bpy.context.view_layer.update()
candidate=out/'creator-original-lod.glb'
try:
 result=bpy.ops.export_scene.gltf(filepath=str(candidate),export_format='GLB',use_selection=True,export_apply=False,export_animations=False,export_cameras=False,export_lights=False,export_texcoords=True,export_normals=True,export_materials='EXPORT')
 if 'FINISHED' not in result:raise RuntimeError(str(result))
 if not candidate.exists() or candidate.stat().st_size>pins['max_candidate_glb_bytes']:raise RuntimeError('candidate byte budget exceeded')
 import struct
 raw=candidate.read_bytes();magic,version,size=struct.unpack_from('<4sII',raw,0);assert magic==b'glTF' and version==2 and size==len(raw)
 jslen,jtype=struct.unpack_from('<I4s',raw,12);assert jtype==b'JSON';doc=json.loads(raw[20:20+jslen])
 actual_tri=0
 for mesh in doc['meshes']:
  for prim in mesh['primitives']:
   assert prim.get('mode',4)==4 and 'POSITION' in prim['attributes'] and 'NORMAL' in prim['attributes'] and 'TEXCOORD_0' in prim['attributes']
   actual_tri+=doc['accessors'][prim['indices']]['count']//3 if 'indices' in prim else doc['accessors'][prim['attributes']['POSITION']]['count']//3
 assert actual_tri==selected['source_triangles'],(actual_tri,selected['source_triangles'])
 assert doc.get('images') and all('bufferView' in im and 'uri' not in im for im in doc['images'])
 assert all('uri' not in x for x in doc['buffers'])
 assert all('baseColorTexture' in m.get('pbrMetallicRoughness',{}) for m in doc.get('materials',[])), 'authored material export lost a base color map'
 status.update({'selected':selected,'status':'ACTUAL_AUTHORED_STATIC_LOD_EXPORTED_NOT_QUALIFIED','actual_export':{'bytes':len(raw),'sha256':sha(candidate),'triangle_count':actual_tri,'meshes':len(doc['meshes']),'source_objects':selected['source_objects'],'material_rows':[{'name':m.get('name'),'alpha_mode':m.get('alphaMode','OPAQUE'),'base_color':bool(m.get('pbrMetallicRoughness',{}).get('baseColorTexture')),'normal':bool(m.get('normalTexture')),'metalrough':bool(m.get('pbrMetallicRoughness',{}).get('metallicRoughnessTexture')),'ao':bool(m.get('occlusionTexture'))} for m in doc.get('materials',[])],'embedded_image_count':len(doc['images'])}})
 save_status();print('ACTUAL EXACT CREATOR LOD',selected['creator_name'],actual_tri,len(raw),flush=True)
except Exception as exc:
 status.update({'selected':selected,'status':'HOLD_AUTHORED_STATIC_LOD_EXPORT_GATE','failure':repr(exc)})
 save_status()
 # Keep failed export out of reviewed artifact path; it is not qualified.
 if candidate.exists():candidate.rename(T/'FAILED-creator-original-lod.glb')
 print('HOLD',repr(exc),flush=True);traceback.print_exc()
