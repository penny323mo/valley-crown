import pathlib,struct,json,numpy as np,hashlib
p=pathlib.Path(__file__).parent
def audit(slug,drop=()):
 path=p/'art/native-r102-civic'/f'tevy-{slug}-lod0-standard.glb'
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bn=b[28+n:]
 def arr(k):
  a=g['accessors'][k];v=g['bufferViews'][a['bufferView']];ct=a['componentType'];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5122:'<i2',5121:'<u1',5120:'<i1'}[ct]);d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];a2=np.ndarray((a['count'],d),dtype=dt,buffer=bn,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d*dt.itemsize),dt.itemsize)).copy()
  if a.get('normalized'):a2=a2.astype(float)/np.iinfo(dt).max
  return a2
 def walk(i,translation,scale):
  nd=g['nodes'][i]
  if nd['name'] in drop:return
  assert 'rotation' not in nd and 'matrix' not in nd
  t=translation+scale*np.array(nd.get('translation',[0,0,0]));s=scale*np.array(nd.get('scale',[1,1,1]))
  if 'mesh' in nd:
   for q in g['meshes'][nd['mesh']]['primitives']:
    pos=arr(q['attributes']['POSITION'])*s+t;idx=arr(q['indices']).reshape(-1,3); used=pos[idx.ravel()]
    uv_ratio=None
    if 'TEXCOORD_0' in q['attributes']:
     uv=arr(q['attributes']['TEXCOORD_0']).astype(float); e=pos[idx[:,1:]]-pos[idx[:,0,None]]; u=uv[idx[:,1:]]-uv[idx[:,0,None]]
     area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)*.5; uvarea=abs(u[:,0,0]*u[:,1,1]-u[:,0,1]*u[:,1,0])*.5
     if area.sum()>0 and uvarea.sum()>0:uv_ratio=float(np.sqrt(uvarea.sum()/area.sum()))
    r=g['materials'][q['material']]; rows.append({'name':nd['name'],'role':r['name'],'triangles':len(idx),'vertices':len(pos),'aabb':[used.min(0).tolist(),used.max(0).tolist()],'uv_present':'TEXCOORD_0' in q['attributes'],'uv_repeats_per_source_m':uv_ratio});allpos.append(used)
  for c in nd.get('children',[]):walk(c,t,s)
 rows=[];allpos=[]
 for i in g['scenes'][g['scene']]['nodes']:walk(i,np.zeros(3),np.ones(3))
 pos=np.concatenate(allpos); box=np.array([pos.min(0),pos.max(0)])
 return {'sha256':hashlib.sha256(b).hexdigest(),'triangle_count':sum(x['triangles'] for x in rows),'roles':rows,'bounds':box.tolist(),'removed_subtrees':list(drop)},box
hall,hb=audit('medieval-tavern',('sign',));tower,tb=audit('round-tower')
def put(box,x,z):
 center=np.array([(box[0][0]+box[1][0])/2,box[0][1],(box[0][2]+box[1][2])/2])
 t=np.array([x,0.,z])-center
 return box+t,t
hp,ht=put(hb,-6.,3.7);tp,tt=put(tb,8.,-5.0)
assert hp[1][0]<tp[0][0]
allp=np.array([np.minimum(hp[0],tp[0]),np.maximum(hp[1],tp[1])])
old=np.array([[-1.858,0.,-1.448368515],[1.858,3.261199911,1.747200011]])
scale=.985*min(*(old[1]-old[0])/np.array([32.4000015,27.8517941,24.39950878]))
anchor=np.array([(old[0][0]+old[1][0])/2,old[0][1],(old[0][2]+old[1][2])/2])
center=np.array([(allp[0][0]+allp[1][0])/2,allp[0][1],(allp[0][2]+allp[1][2])/2]);offset=anchor-center*scale
new=allp*scale+offset
assert np.all(new[0]>=old[0]) and np.all(new[1]<=old[1])
# Existing R78 original source footprint rectangle, centered at same native anchor.
prev_extent=np.array([32.4000015,27.8517941,24.39950878])*scale
assert np.all((new[1]-new[0])<=prev_extent+1e-8)
out={'schema':'vc-r102-actual-source-civic-composition-audit/1','hall':hall,'tower':tower,'group_triangles':hall['triangle_count']+tower['triangle_count'],'group_source_bounds':allp.tolist(),'hall_source_position':ht.tolist(),'tower_source_position':tt.tolist(),'gap_x_source_m':float(tp[0][0]-hp[1][0]),'shared_uniform_scale_equal_to_r78':scale,'group_native_translation':offset.tolist(),'native_bounds':new.tolist(),'native_dimensions':(new[1]-new[0]).tolist(),'original_native_query_bounds':old.tolist(),'prior_r78_fitted_extent':prev_extent.tolist(),'source_no_overlap':True,'inside_original_aabb':True,'actual_native_occupied_cells_unverified':True,'raster_verified':False}
print(json.dumps(out,indent=2))
