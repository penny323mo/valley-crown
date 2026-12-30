import struct,hashlib,numpy as np,json
from pathlib import Path
p=Path('../../vc-r143-four-chainmail-ridge-private-source/project/art/native-r130-actor-body/man-at-arms-skinned-body.bin')
raw=p.read_bytes(); n,nt,nc=struct.unpack_from('<III',raw,8); at=20
pos=np.frombuffer(raw,'<f4',n*3,at).reshape(n,3); at+=n*3*4
at+=n*3*4
uv=np.frombuffer(raw,'<f4',n*2,at).reshape(n,2); at+=n*2*4
at+=n*4*4*3
idx=np.frombuffer(raw,'<i4',nt,at).reshape(-1,3)
q=uv[idx]*512
mask=((q[:,:,0]>=130)&(q[:,:,0]<=254)&(q[:,:,1]>=258)&(q[:,:,1]<=382)).all(1)
t=idx[mask]; assert len(t)==454
area=np.cross(uv[t[:,1]]-uv[t[:,0]],uv[t[:,2]]-uv[t[:,0]])
assert (np.abs(area)>1e-10).all()
edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); lengths=np.linalg.norm(pos[edges[:,0]]-pos[edges[:,1]],axis=1)*.68
d=np.linalg.norm(uv[edges[:,0]]*4-uv[edges[:,1]]*4,axis=1)/np.maximum(lengths,1e-9)
seam={}
for i in set(t.ravel()):
 k=tuple(np.round(pos[i],5)); seam.setdefault(k,set()).add(tuple(np.round(uv[i],5)))
print(n,nt,nc,len(t),q[mask].min((0,1)),q[mask].max((0,1)),np.percentile(d,[0,5,25,50,75,95,100]),sum(len(v)>1 for v in seam.values()),len(seam))
r={'source_raw_sha':hashlib.sha256(raw).hexdigest(),'selected_triangles':len(t),'original_uv_bounds_pixels':[q[mask].min((0,1)).tolist(),q[mask].max((0,1)).tolist()],'nondegenerate_triangles':len(t),'selected_cw_indices_sha':hashlib.sha256(t.astype('<i4').tobytes()).hexdigest(),'actual_median_tile_uv_per_m':float(np.median(d)),'uv2_scale':float(1/.16/np.median(d)),'welded_positions':len(seam),'positions_multiple_uv':sum(len(v)>1 for v in seam.values()),'new_chart_transform':'positive uniform, original seam preserved; .16m design tile, not official scale; 64 source weave repeats per tile, 2.5mm nominal'}
Path('source-role-proof.json').write_text(json.dumps(r,indent=2)+'\n')
