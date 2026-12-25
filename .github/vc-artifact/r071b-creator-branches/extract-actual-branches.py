"""Actual official author Fir C LOD2, no synthetic geometry or game render.
Extract actual creator mesh topology, generic UV channels and template meshes.
Select only exact complete authored twig connected components, source positions,
actual source per-loop UV and normals; evaluate source/candidate alpha-mask
projection coverage at four real 45-degree yaw directions.
"""
import bpy,numpy as np,sys,json,hashlib,math,shutil,traceback
from pathlib import Path
from mathutils import Euler
args=sys.argv[sys.argv.index('--')+1:];T=Path(args[0]);P=Path(args[1]);O=T/'out';pins=json.loads((P/'pins.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.version_string.startswith('4.3.2')
name='fir_tree_01_c_LOD2'
def read_attr(a):
 # Official source generic vector/color attrs, not guessed UV.
 props={'FLOAT_VECTOR':('vector',3),'FLOAT2':('vector',2),'FLOAT_COLOR':('color',4),'BYTE_COLOR':('color',4),'FLOAT':('value',1),'INT':('value',1),'INT8':('value',1),'BOOLEAN':('value',1),'INT32_2D':('value',2)}
 if a.data_type not in props:return None
 prop,w=props[a.data_type];v=np.empty(len(a.data)*w,np.float32)
 try:a.data.foreach_get(prop,v);return v.reshape(-1,w)
 except Exception:
  try:return np.asarray([list(getattr(x,prop)) if w>1 else [getattr(x,prop)] for x in a.data],dtype=np.float32)
  except Exception:return None
def hasharr(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def tri_arrays(obj):
 m=obj.data;m.calc_loop_triangles()
 pos=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',pos);pos=pos.reshape(-1,3)
 face=np.asarray([list(x.vertices) for x in m.loop_triangles],np.uint32);loops=np.asarray([list(x.loops) for x in m.loop_triangles],np.uint32)
 mat=np.asarray([x.material_index for x in m.loop_triangles],np.uint8)
 norm=np.empty(len(m.corner_normals)*3,np.float32);m.corner_normals.foreach_get('vector',norm);norm=norm.reshape(-1,3)
 loop_vertices=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',loop_vertices)
 assert np.array_equal(loop_vertices[loops],face)
 assert pos.shape[0]==pins['exact_objects'][obj.name]['vertices'] and len(face)==pins['exact_objects'][obj.name]['triangles']
 assert np.isfinite(pos).all() and np.isfinite(norm).all() and np.allclose(np.linalg.norm(norm,axis=1),1,atol=.025)
 assert face.max()<len(pos) and loops.max()<len(norm)
 return m,pos,face,loops,mat,norm,loop_vertices
def attribute_rows(m):
 rows=[];arrays={}
 for a in m.attributes:
  v=read_attr(a);r={'name':a.name,'domain':a.domain,'type':a.data_type,'count':len(a.data)}
  if v is not None and np.isfinite(v).all():
   k='attribute_'+str(len(arrays));arrays[k]=v;r.update({'array_key':k,'shape':list(v.shape),'min':v.min(axis=0).tolist() if len(v) else [],'max':v.max(axis=0).tolist() if len(v) else [],'sha256':hasharr(v)})
  rows.append(r)
 return rows,arrays
def node_socket_desc(s):
 if s is None:return None
 if not s.is_linked:return {'unlinked':True,'default':serialize(s.default_value) if hasattr(s,'default_value') else None}
 if len(s.links)!=1:return {'multiple_links':len(s.links)}
 l=s.links[0];n=l.from_node;d={'node':n.name,'type':n.type,'socket':l.from_socket.name}
 if n.type=='ATTRIBUTE':d['attribute_name']=n.attribute_name
 if n.type=='UVMAP':d['uv_map']=n.uv_map
 if n.type=='REROUTE':d['upstream']=node_socket_desc(n.inputs[0])
 if n.type=='MAPPING':d.update({'vector_type':n.vector_type,'inputs':{x.name:node_socket_desc(x) for x in n.inputs}})
 return d
def serialize(x):
 try:return list(x)
 except TypeError:return float(x) if isinstance(x,(float,int)) else str(x)
def uv_desc(s,m):
 # Resolve actual source material link graph, not heuristic generic UV names.
 if not s.is_linked:
  if m.uv_layers.active is None:raise ValueError('image Vector unlinked and no standard source UV layer')
  return {'source':'standard_uv','name':m.uv_layers.active.name,'mapping':[]}
 if len(s.links)!=1:raise ValueError('multiple image uv links')
 l=s.links[0];n=l.from_node
 if n.type=='REROUTE':return uv_desc(n.inputs[0],m)
 if n.type=='ATTRIBUTE':
  if l.from_socket.name!='Vector':raise ValueError('non-vector authored generic attribute')
  return {'source':'actual_material_generic_attribute','name':n.attribute_name,'mapping':[]}
 if n.type=='UVMAP':return {'source':'standard_uv','name':n.uv_map or m.uv_layers.active.name,'mapping':[]}
 if n.type=='TEX_COORD' and l.from_socket.name=='UV' and m.uv_layers.active is not None:return {'source':'standard_uv','name':m.uv_layers.active.name,'mapping':[]}
 if n.type=='MAPPING' and n.vector_type=='POINT':
  d=uv_desc(n.inputs['Vector'],m)
  for k in ['Location','Rotation','Scale']:
   if n.inputs[k].is_linked:raise ValueError('linked mapping input')
  d['mapping'].append({k:list(n.inputs[k].default_value) for k in ['Location','Rotation','Scale']});return d
 raise ValueError('unsupported author UV node '+n.type+' '+l.from_socket.name)
def uv_values(d,m,loop_vertices,tri_loops):
 a=m.attributes.get(d['name'])
 if a is not None:
  v=read_attr(a)
  if v is None or v.shape[1] not in [2,3] or a.domain not in ['CORNER','POINT']:raise ValueError('unsupported source UV attr '+str((a.name,a.data_type,a.domain)))
  q=v if a.domain=='CORNER' else v[loop_vertices]
  d['actual_attribute_domain']=a.domain;d['actual_attribute_type']=a.data_type;d['actual_raw_attribute_sha256']=hasharr(v)
 else:
  l=m.uv_layers.get(d['name'])
  if l is None:raise ValueError('author linked UV attribute absent '+d['name'])
  v=np.empty(len(l.data)*2,np.float32);l.data.foreach_get('uv',v);q=v.reshape(-1,2);d.update({'actual_attribute_domain':'CORNER','actual_attribute_type':'UVLayer','actual_raw_attribute_sha256':hasharr(q)})
 assert len(q)==len(loop_vertices) and np.isfinite(q).all()
 out=np.pad(q,((0,0),(0,3-q.shape[1]))) if q.shape[1]==2 else q.copy()
 for x in d['mapping']:
  M=np.asarray(Euler(x['Rotation'],'XYZ').to_matrix(),dtype=np.float64)
  out=(out*np.asarray(x['Scale']))@M.T+np.asarray(x['Location'])
 return out[tri_loops][...,:2].astype(np.float32)
def mat_graph(m,objmesh):
 rows=[]
 if not m.node_tree:return rows
 for n in m.node_tree.nodes:
  if n.type=='ATTRIBUTE':rows.append({'node':n.name,'type':n.type,'attribute_name':n.attribute_name,'attribute_type':n.attribute_type})
  elif n.type=='BSDF_PRINCIPLED':
   rows.append({'node':n.name,'type':n.type,'sockets':{s.name:node_socket_desc(s) for s in n.inputs if s.name in ['Base Color','Metallic','Roughness','IOR','Specular IOR Level','Alpha','Normal','Transmission Weight']}})
  elif n.type=='TEX_IMAGE' and n.image:
   r={'node':n.name,'type':n.type,'image':n.image.name,'path':n.image.filepath,'colorspace':n.image.colorspace_settings.name,'vector_link':node_socket_desc(n.inputs['Vector']),'interpolation':n.interpolation,'extension':n.extension}
   try:r['resolved_uv']=uv_desc(n.inputs['Vector'],objmesh)
   except Exception as e:r['uv_hold']=repr(e)
   rows.append(r)
 return rows
obj=bpy.data.objects.get(name);assert obj is not None and obj.type=='MESH' and not obj.modifiers
m,pos,face,loops,mats,norm,lv=tri_arrays(obj)
expected=pins['exact_objects'][name];assert m.name==expected['mesh'] and [x.name for x in m.materials]==expected['materials']
assert np.allclose(np.asarray(obj.bound_box),np.asarray(expected['bounds_local']),atol=1e-6)
assert np.allclose(np.asarray(obj.matrix_world),np.asarray(expected['matrix_world']),atol=1e-6)
attrs,arrays=attribute_rows(m);graphs={x.name:mat_graph(x,m) for x in m.materials}
source={'position':pos,'triangles':face,'triangle_loop_indices':loops,'triangle_material_index':mats,'corner_normals':norm,'loop_vertex_indices':lv,**arrays}
# Actual creator template meshes preserved with their genuine standard UVs.
templates=[];template_arrays={}
for k,(nm,ex) in enumerate(sorted(pins['exact_objects'].items())):
 if nm==name:continue
 o=bpy.data.objects[nm];assert o.type=='MESH' and not o.modifiers
 om,op,of,ol,omat,on,olv=tri_arrays(o)
 assert om.name==ex['mesh'] and len(om.uv_layers)==1 and [x.name for x in om.materials]==ex['materials']
 layer=om.uv_layers[0];uv=np.empty(len(layer.data)*2,np.float32);layer.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
 assert len(uv)==len(olv)
 stem='template_'+str(k);chunks={'positions':op,'triangles':of,'triangle_corner_uv':uv[ol], 'triangle_corner_normal':on[ol]}
 for key,v in chunks.items():template_arrays[stem+'_'+key]=v
 templates.append({'object':nm,'template_key':stem,'triangles':len(of),'vertices':len(op),'uv':layer.name,'array_sha256':{k:hasharr(v) for k,v in chunks.items()}})
np.savez_compressed(O/'actual-creator-twig-templates.npz',**template_arrays)
material_uv={}
for i,mat in enumerate(m.materials):
 rr=[]
 for node in mat.node_tree.nodes:
  if node.type!='TEX_IMAGE' or not node.image:continue
  try:
   d=uv_desc(node.inputs['Vector'],m);uv=uv_values(d,m,lv,loops)
   key='actual_material_uv_'+str(i)+'_'+str(len(rr));source[key]=uv
   rr.append({'image':node.image.name,'image_path':node.image.filepath,'key':key,'description':d,'array_sha256':hasharr(uv),'min':uv[mats==i].min((0,1)).tolist(),'max':uv[mats==i].max((0,1)).tolist()})
  except Exception as e:rr.append({'image':node.image.name,'hold':repr(e)})
 material_uv[mat.name]=rr
np.savez_compressed(O/'actual-full-fir-c-lod2-source.npz',**source)
# Bounded authentic source twig PBR donor maps always retained, including HOLD;
# this is authorized CC0 source research, not candidate promotion.
texture_rows=[]
for tag in ['diff','alpha','nor_gl','rough','mask']:
 src=T/('source/textures/fir_tree_01_twig_'+tag+'_1k.png');dst=O/src.name;shutil.copyfile(src,dst)
 expected=next(x for x in pins['prior_actual_source_rows'] if x['path']=='textures/'+src.name)
 assert dst.stat().st_size==expected['bytes'] and sha(dst)==expected['actual_sha256']
 texture_rows.append({'name':dst.name,'sha256':sha(dst),'bytes':dst.stat().st_size})
receipt={'actual_original_twig_texture_rows':texture_rows,'scope':'actual official creator source geometry extraction, no reconstruction, game or renderer','source_object':name,'actual_original_triangles':len(face),'actual_original_vertices':len(pos),'actual_original_material_partition':{mat.name:int((mats==i).sum()) for i,mat in enumerate(m.materials)},'generic_attributes':attrs,'material_graphs':graphs,'actual_material_uv_arrays':material_uv,'source_array_sha256':{k:hasharr(v) for k,v in source.items()},'source_npz_sha256':sha(O/'actual-full-fir-c-lod2-source.npz'),'actual_template_meshes':templates,'template_npz_sha256':sha(O/'actual-creator-twig-templates.npz'),'no_gameplay_or_release':True}
(O/'actual-source-extraction.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('EXACT ACTUAL CREATOR SOURCE',len(face),len(pos),receipt['actual_original_material_partition'],flush=True)
# Actual branch-level derivation: no new tree geometry. Material UV must be
# explicitly resolved from genuine source node graph for all source twig maps.
twig='fir_tree_01_twig';ti=[x.name for x in m.materials].index(twig);tids=np.flatnonzero(mats==ti)
rows=material_uv[twig]
def uv_map_for(tag):
 r=[x for x in rows if '_twig_'+tag in x['image']]
 assert len(r)==1 and 'key' in r[0],('actual twig UV graph missing',tag,r)
 return source[r[0]['key']]
status={'scope':'source-preserving actual original connected components; CPU geometry/alpha analysis only, not gameplay or screenshot','actual_source_extraction_sha256':sha(O/'actual-source-extraction.json'),'result':'HOLD_UNSET','no_public':True}
def save_status(): (O/'actual-branch-selection.json').write_text(json.dumps(status,indent=2)+'\n')
try:
 uv=uv_map_for('alpha')
 for tag in ['diff','nor_gl','rough']:
  aa=uv_map_for(tag);assert np.array_equal(aa[tids],uv[tids]),('source map UVs differ',tag)
 # Load exact author's original alpha PNG explicitly Non-Color; Blender UV
 # v=0 at bottom, pixels array follows same bottom-up convention.
 image=bpy.data.images.load(str(T/'source/textures/fir_tree_01_twig_alpha_1k.png'),check_existing=False);image.colorspace_settings.name='Non-Color'
 w,h=image.size;pixels=np.empty(w*h*4,np.float32);image.pixels.foreach_get(pixels);alpha=pixels.reshape(h,w,4)[...,0]
 assert alpha.min()>=0 and alpha.max()<=1 and alpha.min()<.1 and alpha.max()>.9
 # Connected components within actual twig material. Exact original faces,
 # sharing source vertex index; never infer an arbitrary replacement axis.
 parent=np.arange(len(pos),dtype=np.int32)
 def find(a):
  a=int(a)
  while parent[a]!=a:parent[a]=parent[parent[a]];a=int(parent[a])
  return a
 def union(a,b):
  aa,bb=find(a),find(b)
  if aa!=bb:parent[max(aa,bb)]=min(aa,bb)
 for f in face[tids]:
  union(f[0],f[1]);union(f[0],f[2])
 comp={}
 for i in tids:comp.setdefault(find(face[i,0]),[]).append(int(i))
 keys=sorted(comp);groups=[np.asarray(comp[k],np.int32) for k in keys]
 print('ACTUAL TWIG COMPONENTS',len(groups),'triangles',len(tids),flush=True)
 assert len(groups)>=8
 # Four orthographic 45deg camera directions, source Blender Z-up.
 # Projection into exact source bounds, measured alpha threshold. No render.
 N=144
 corners=np.asarray(obj.bound_box)
 projs=[]
 for angle in [45,135,225,315]:
  a=math.radians(angle);right=np.array([math.cos(a),math.sin(a),0.]);up=np.array([-math.sin(a)/math.sqrt(2),math.cos(a)/math.sqrt(2),1/math.sqrt(2)])
  M=np.stack([right,up],axis=1)
  bb=corners@M;lo=bb.min(0);hi=bb.max(0);scale=(N-6)/max(hi-lo);offset=np.array([3.,3.])-lo*scale
  projs.append((pos@M)*scale+offset)
 def alpha_at(q):
  q=q%1.;x=q[:,0]*(w-1);y=q[:,1]*(h-1);x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);x1=np.minimum(x0+1,w-1);y1=np.minimum(y0+1,h-1);u=x-x0;v=y-y0
  return (1-v)*((1-u)*alpha[y0,x0]+u*alpha[y0,x1])+v*((1-u)*alpha[y1,x0]+u*alpha[y1,x1])
 def raster(mask,xy,tuv):
  lo=np.maximum(np.floor(xy.min(0)).astype(int),0);hi=np.minimum(np.ceil(xy.max(0)).astype(int),N-1)
  if np.any(hi<lo):return
  a,b,c=xy;ab=b-a;ac=c-a;den=ab[0]*ac[1]-ab[1]*ac[0]
  if abs(den)<1e-8:return
  xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
  q=np.stack([xx.ravel(),yy.ravel()],axis=-1)-a
  v=(q[:,0]*ac[1]-q[:,1]*ac[0])/den;w0=(ab[0]*q[:,1]-ab[1]*q[:,0])/den;u=1-v-w0;valid=(u>=-1e-6)&(v>=-1e-6)&(w0>=-1e-6)
  if not valid.any():return
  q=np.stack([u[valid],v[valid],w0[valid]],axis=-1)@tuv
  aa=alpha_at(q)>=.5
  ix=xx.ravel()[valid].astype(int)[aa];iy=yy.ravel()[valid].astype(int)[aa];mask[iy,ix]=True
 masks=[]
 for ids in groups:
  board=np.zeros((4,N,N),bool)
  for k,p in enumerate(projs):
   for i in ids:raster(board[k],p[face[i]],uv[i])
  masks.append(board)
 masks=np.array(masks);target=masks.any(0);assert np.all(target.sum((1,2))>100)
 costs=np.asarray([len(x) for x in groups]);cent=np.array([pos[face[ids]].mean((0,1)) for ids in groups])
 # Guarantee actual populated source height/azimuth strata participate.
 hbin=np.clip(((cent[:,2]-cent[:,2].min())/max(np.ptp(cent[:,2]),1e-6)*4).astype(int),0,3)
 abin=np.floor((np.arctan2(cent[:,1],cent[:,0])+np.pi)/(2*np.pi)*8).astype(int)%8
 active={(int(a),int(b)) for a,b in zip(hbin,abin)}
 selected=set();coverage=np.zeros_like(target);spent=0;budget=pins['target_foliage_triangles_per_tree']
 for a,b in sorted(active):
  choices=np.flatnonzero((hbin==a)&(abin==b));i=max(choices,key=lambda k:(int(masks[k].sum())/costs[k],-int(costs[k]),-int(k)))
  if spent+costs[i]>budget:raise ValueError('source stratum coverage exceeds budget')
  selected.add(int(i));spent+=int(costs[i]);coverage|=masks[i]
 while spent<budget:
  remaining=[i for i in range(len(groups)) if i not in selected and spent+costs[i]<=budget]
  if not remaining:break
  scores=[(int((masks[i]&~coverage).sum())/costs[i],-int(costs[i]),-int(i),i) for i in remaining]
  gain,_,_,i=max(scores)
  if gain<=0:break
  selected.add(i);spent+=int(costs[i]);coverage|=masks[i]
 recall=(coverage.sum((1,2))/target.sum((1,2))).tolist()
 assert not (coverage&~target).any()
 ids=np.sort(np.concatenate([groups[i] for i in sorted(selected)]));assert len(ids)==spent<=budget and len(np.unique(ids))==len(ids)
 status.update({'actual_full_twig_components':len(groups),'actual_full_twig_triangles':len(tids),'actual_source_alpha_min_max':[float(alpha.min()),float(alpha.max())],'alpha_cutoff':.5,'projection_pixel_size':N,'yaw_degrees':[45,135,225,315],'source_mask_pixels':target.sum((1,2)).tolist(),'selected_mask_pixels':coverage.sum((1,2)).tolist(),'actual_source_alpha_recall':recall,'selected_components':len(selected),'selected_triangles':spent,'actual_source_strata':len(active),'all_strata_retained':True,'candidate_is_exact_original_face_subset':True})
 # Always report the actual projection result; no output candidate when
 # strict source coverage fails. This is source-only, not gameplay.
 if min(recall)<pins['min_alpha_projection_recall_each_angle']:
  status['result']='HOLD_EXACT_SOURCE_SUBSET_COVERAGE';save_status();sys.exit(0)
 np.savez_compressed(O/'actual-mobile-twig-branch-subset.npz',source_face_ids=ids,positions=pos[face[ids]],normals=norm[loops[ids]],source_uv=uv[ids],source_material_index=mats[ids])
 status.update({'result':'ACTUAL_SOURCE_BRANCH_SUBSET_EXTRACTED_NOT_GAME_QUALIFIED','candidate_npz_sha256':sha(O/'actual-mobile-twig-branch-subset.npz')})
 save_status()
 print('ACTUAL SOURCE BRANCH SUBSET',status['result'],spent,recall,flush=True)
except Exception as exc:
 status.update({'result':'HOLD_SOURCE_UV_OR_SELECTION_GATE','failure':repr(exc)});save_status();traceback.print_exc()
 for q in O.glob('actual-mobile-twig-branch-subset.npz'):q.rename(T/('FAILED-'+q.name))
 print('HOLD',repr(exc),flush=True)
