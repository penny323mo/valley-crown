import sys,json,struct, pathlib, numpy as np
from PIL import Image,ImageDraw
def load(path):
 b=pathlib.Path(path).read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bin=b[28+n:]
 def arr(k):
  a=g['accessors'][k]; v=g['bufferViews'][a['bufferView']]; ct=a['componentType']; dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5122:'<i2',5121:'<u1',5120:'<i1'}[ct]); d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; y=np.ndarray((a['count'],d),dtype=dt,buffer=bin,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d*dt.itemsize),dt.itemsize)).copy()
  if a.get('normalized'):y=y.astype(float)/np.iinfo(dt).max
  return y
 rows={}
 for n in g['nodes']:
  if 'mesh' not in n:continue
  q=g['meshes'][n['mesh']]['primitives'][0];p=arr(q['attributes']['POSITION']).astype(float)*n['scale']+n['translation'];uv=arr(q['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in q['attributes'] else np.zeros((len(p),2));ids=arr(q['indices']).reshape(-1,3)
  if n['name'].startswith('portcullis_'):p+=next(x for x in g['nodes'] if x['name']=='portcullis')['translation']
  e=p[ids[:,1:]]-p[ids[:,0,None]]; u=uv[ids[:,1:]]-uv[ids[:,0,None]]
  area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)*.5; uvarea=abs(u[:,0,0]*u[:,1,1]-u[:,0,1]*u[:,1,0])*.5
  rows[n['name']]={'triangles':len(ids),'vertices':len(p),'bounds':[p.min(0).tolist(),p.max(0).tolist()],'source_area':float(area.sum()),'uv_repeats_per_source_m':float(np.sqrt(uvarea.sum()/area.sum())),'role':g['materials'][q['material']]['name'],'p':p,'ids':ids}
 return rows
old,new=map(load,sys.argv[1:3]); angles=[]
for az in [0,45,90,135,180,225,270,315]:
 a=np.deg2rad(az);eye=np.array([np.cos(a),1,np.sin(a)]);eye/=np.linalg.norm(eye);right=np.cross([0,1,0],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
 def mask(rows):
  im=Image.new('1',(768,768));d=ImageDraw.Draw(im)
  for r in rows.values():
   p=r['p']; xy=np.column_stack([p@right,-p@up])*13+np.array([384,384]); pts=xy[r['ids']]
   for tri in pts: d.polygon([tuple(x) for x in tri],fill=1)
  return np.asarray(im)
 x,y=mask(old),mask(new);union=np.count_nonzero(x|y);xor=np.count_nonzero(x^y);angles.append({'azimuth':az,'elevation':45,'silhouette_iou':float(np.count_nonzero(x&y)/union),'symmetric_difference_pct':100*xor/union})
 def bounds(rows):
  p=np.concatenate([r['p'] for r in rows.values()]);return [p.min(0).tolist(),p.max(0).tolist()]
out={'source_bounds_lod1':bounds(old),'source_bounds_lod0':bounds(new),'roles':{k:{'lod1':{a:b for a,b in old[k].items() if a not in ['p','ids']},'lod0':{a:b for a,b in new[k].items() if a not in ['p','ids']},'uv_density_ratio':new[k]['uv_repeats_per_source_m']/old[k]['uv_repeats_per_source_m'] if old[k]['uv_repeats_per_source_m'] else None} for k in old},'offline_projected_geometry_only':angles,'actual_game_raster':False}
print(json.dumps(out,indent=2))
