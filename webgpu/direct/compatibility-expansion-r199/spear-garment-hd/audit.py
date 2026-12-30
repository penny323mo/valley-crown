import numpy as np,struct,hashlib,json
from pathlib import Path
from PIL import Image
P=Path('../../vc-r196-integrated-field-roof-wool-helmet-private-source/project')
p=P/'art/native-r130-actor-body/man-at-arms-skinned-body.bin';raw=p.read_bytes()
n,nt,nc=struct.unpack_from('<III',raw,8);at=20
def read(k,d):
 global at
 x=np.frombuffer(raw,d,n*k,at).reshape(n,k);at+=n*k*4;return x
pos=read(3,'<f4');normal=read(3,'<f4');uv=read(2,'<f4');tangent=read(4,'<f4');bones=read(4,'<i4');weights=read(4,'<f4');ti=np.frombuffer(raw,'<i4',nt,at).reshape(-1,3)
rows={}
atlas=np.asarray(Image.open(P/'art/frontier_donor/man-at-arms_base.png').convert('RGB'));mr=np.asarray(Image.open(P/'art/frontier_donor/man-at-arms_metal-rough.png').convert('RGB'))
for name,x in [('striped',0),('red',2)]:
 q=uv[ti]*512; mask=((q[:,:,0]>=x*128+2)&(q[:,:,0]<=x*128+126)&(q[:,:,1]>=258)&(q[:,:,1]<=382)).all(1)
 idx=ti[mask];u=uv[idx];loc=pos[idx];a=u[:,1]-u[:,0];b=u[:,2]-u[:,0];det=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
 edges=np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);dist=np.linalg.norm(pos[edges[:,1]]-pos[edges[:,0]],axis=1)*.68
 uv_dist=np.linalg.norm(uv[edges[:,1]]*4-uv[edges[:,0]]*4,axis=1)
 med=float(np.median(uv_dist[dist>1e-6]/dist[dist>1e-6]))
 rgb=atlas[260:381,x*128+4:x*128+125].reshape(-1,3);m=mr[260:381,x*128+4:x*128+125].reshape(-1,3)
 welded={}
 for i in np.unique(idx):welded.setdefault(tuple(np.round(pos[i],5)),set()).add(tuple(np.round(uv[i],5)))
 rows[name]={'triangles':len(idx),'indices_sha256':hashlib.sha256(idx.astype('<i4').tobytes()).hexdigest(),'bounds':[loc.min((0,1)).tolist(),loc.max((0,1)).tolist()],'uv_pixels':[q[mask].min((0,1)).tolist(),q[mask].max((0,1)).tolist()],'degenerate_uv_faces':int((det<=1.e-10).sum()),'source_median_tile_uv_per_native_world_m':med,'design_scale_0p16m_tile':6.25/med,'source_tangent_present':bool(np.isfinite(tangent[idx]).all()),'welded_positions':len(welded),'welded_positions_multiple_authored_chart_uv':sum(len(v)>1 for v in welded.values()),'color_rgb_percentiles':np.percentile(rgb,[0,5,50,95,100],axis=0).tolist(),'metal_rough_rgb_unique':np.unique(m,axis=0).tolist()[:30]}
print(json.dumps(rows,indent=2)); Path('geometry-proof.json').write_text(json.dumps({'source_raw_sha256':hashlib.sha256(raw).hexdigest(),'roles':rows},indent=2)+'\n')
