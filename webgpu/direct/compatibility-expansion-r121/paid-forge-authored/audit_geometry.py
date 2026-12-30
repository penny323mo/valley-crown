from pathlib import Path
import json,struct,hashlib,numpy as np
R=Path(__file__).parent
p=R/'assets/tevy-blacksmith-forge-lod0-standard.glb';b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bn=b[28+n:]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(p)=='0ee382e9f4f25b083440605708fd15ea5e203861858d9e046f1ac9389a5bb533'
def arr(k):
 a=g['accessors'][k];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5122:'<i2',5121:'<u1',5120:'<i1'}[a['componentType']]);d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 x=np.ndarray((a['count'],d),dtype=dt,buffer=bn,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d*dt.itemsize),dt.itemsize)).copy()
 if a.get('normalized'):x=x.astype(float)/np.iinfo(dt).max
 return x
rows=[];allpos=[];tris=[]
def walk(i,translation,scale):
 nd=g['nodes'][i];assert 'rotation' not in nd and 'matrix' not in nd
 t=translation+scale*np.array(nd.get('translation',[0,0,0]));s=scale*np.array(nd.get('scale',[1,1,1]))
 if 'mesh' in nd:
  for q in g['meshes'][nd['mesh']]['primitives']:
   pos=arr(q['attributes']['POSITION'])*s+t;idx=arr(q['indices']).reshape(-1,3);used=pos[idx.ravel()]
   uv_ratio=None
   if 'TEXCOORD_0' in q['attributes']:
    uv=arr(q['attributes']['TEXCOORD_0']).astype(float);e=pos[idx[:,1:]]-pos[idx[:,0,None]];u=uv[idx[:,1:]]-uv[idx[:,0,None]]
    area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)*.5;uvarea=abs(u[:,0,0]*u[:,1,1]-u[:,0,1]*u[:,1,0])*.5
    if area.sum()>0 and uvarea.sum()>0:uv_ratio=float(np.sqrt(uvarea.sum()/area.sum()))
   mat=g['materials'][q['material']];rows.append({'name':nd['name'],'role':mat['name'],'triangles':len(idx),'vertices':len(pos),'bounds':[used.min(0).tolist(),used.max(0).tolist()],'uv_present':'TEXCOORD_0' in q['attributes'],'uv_repeats_per_source_m':uv_ratio})
   allpos.append(used);tris.append(pos[idx])
 for c in nd.get('children',[]):walk(c,t,s)
for i in g['scenes'][g['scene']]['nodes']:walk(i,np.zeros(3),np.ones(3))
allp=np.concatenate(allpos);tr=np.concatenate(tris);bounds=np.array([allp.min(0),allp.max(0)]);fit=.25
offset=np.array([-(bounds[0,0]+bounds[1,0])*.5,-bounds[0,1],-(bounds[0,2]+bounds[1,2])*.5])*fit
native=bounds*fit+offset
# Existing R119 base query rect 3.68 x 2.42 and projected roof height1.65.
# Sample barycentric lattice 5 subdivisions, all actual source triangle faces,
# all four diagonal headings and same 45-degree depression. This is offline
# source projection audit, not actual runtime native selection.
samples=[]
for a in range(6):
 for bb in range(6-a):
  c=5-a-bb;samples.append((tr[:,0]*a+tr[:,1]*bb+tr[:,2]*c)/5)
sample=np.concatenate(samples)*fit+offset
query={}
for sx,sz in [(1,1),(1,-1),(-1,1),(-1,-1)]:
 direction=np.array([sx,sz])/np.sqrt(2)
 ground=sample[:,[0,2]]+sample[:,1,None]*direction
 roof=sample[:,[0,2]]+(sample[:,1,None]-1.65)*direction
 half=np.array([1.84,1.21])
 ok=(np.abs(ground)<=half).all(1)|(np.abs(roof)<=half).all(1)
 query[str((sx,sz))]={'samples':len(ok),'inside_native_ground_or_roof_rect':int(ok.sum()),'misses':int((~ok).sum())}
# exact source old visual geometry and source AABB computed from old actual
# source asset min/max, same local native .36 mesh mount (not query body).
old=R.parent.parent/'vc-r119-four-fixed-worker-manual-save-private-source/project/art/settlement/siege-workshop.glb'
ob=old.read_bytes();oj=json.loads(ob[20:20+struct.unpack_from('<I',ob,12)[0]])
old_min=np.min([oj['accessors'][q['attributes']['POSITION']]['min'] for q in oj['meshes'][0]['primitives']],axis=0)+np.array(oj['nodes'][0]['translation'])
old_max=np.max([oj['accessors'][q['attributes']['POSITION']]['max'] for q in oj['meshes'][0]['primitives']],axis=0)+np.array(oj['nodes'][0]['translation'])
old_box=np.array([old_min,old_max])*.36
targets={'body_oak':1.2,'body_plank':1.2,'body_wood':1.2,'body_stone':.9,'body_dressed':.95,'body_daub':1.0,'body_shingle':1.8}
for row in rows:
 if row['name'] in targets:
  r=row['uv_repeats_per_source_m']/fit;row['uv_repeats_per_native_unit']=r;row['target_repeats_per_native_unit']=targets[row['name']];row['uv_scale']=targets[row['name']]/r
j={'schema':'vc-r121-forge-authored-geometry-audit/1','source_sha256':sha(p),'source_triangles':sum(x['triangles'] for x in rows),'source_meshes':len(rows),'source_bounds':bounds.tolist(),'uniform_scale':fit,'native_translation':offset.tolist(),'native_bounds':native.tolist(),'old_smithy_sha256':sha(old),'old_smithy_native_bounds':old_box.tolist(),'old_smithy_triangles':sum(oj['accessors'][q['indices']]['count']//3 for q in oj['meshes'][0]['primitives']),'native_legal_half_rect':[1.84,1.21],'native_query_height':1.65,'source_query_diagonal_lattice':query,'actual_runtime_query_proven':False,'roles':rows}
(R/'geometry-audit.json').write_text(json.dumps(j,indent=2)+'\n')
print('bounds',bounds,'offset',offset,'native',native,'old',old_box,'query',query)
for x in rows: print(x['name'],x['role'],x['triangles'],x.get('uv_repeats_per_native_unit'),x.get('uv_scale'))
