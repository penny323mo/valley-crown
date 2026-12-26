#!/usr/bin/env python3
"""Private actual Ash fortress source-derived masonry accessibility. No geometry/model changes."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
H=lambda b:hashlib.sha256(b).hexdigest()
PIN='bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81'
PINS={2:'a6860350b3a0955b6d2d083d25012627517d1846235df35697999f9c63915957',3:'f7b6f0f2b55c19c4b8b2f6d182c8e66893fac6c9d817f8c113ca428e22051a09'}
def canon(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('assets',type=Path);ap.add_argument('--out',type=Path);a=ap.parse_args()
 d={}
 for seat,h in PINS.items():
  b=(a.assets/f'ash-town_center-{seat}-source.json').read_bytes();assert H(b)==h
  d[seat]=json.loads(b);q=d[seat];assert q['actual_full_native_current_mask'] and q['actual_native_source_only'] and not q['actual_gameplay_mutation'] and q['actual_geometry_sha256']==PIN and q['actual_body_triangles']==5360 and q['actual_native_secondary_shadow_triangles']==5360 and q['actual_source_holder_world_scale']=='(1.0, 1.0, 1.0)'
 assert len(d[2]['actual_geometry_source_rows'])==len(d[3]['actual_geometry_source_rows'])==1
 n,n3=[d[x]['actual_geometry_source_rows'][0] for x in [2,3]]
 assert n['source_path']==n3['source_path']=='LicensedCompleteCastle' and n['source_role']==n3['source_role']=='body'
 assert n['source_local_matrix']==n3['source_local_matrix']==[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.] and n['surfaces']==n3['surfaces']
 raw=(a.assets/d[2]['actual_geometry_file']).read_bytes();assert H(raw)==PIN and len(raw)==929940
 def stream(s,k):
  x=s['streams'][k];b=raw[x['offset']:x['offset']+x['bytes']];assert H(b)==x['sha256']
  return np.frombuffer(b,dtype='<i4' if k=='index' else '<f4').reshape(x['count'],x['components'])
 alltris=[];parts={}
 for s in n['surfaces']:
  p,N,i=stream(s,'position'),stream(s,'normal'),stream(s,'index').reshape(-1,3)
  assert np.isfinite(p).all() and np.isfinite(N).all() and (i>=0).all() and (i<len(p)).all()
  assert np.linalg.norm(N,axis=1).min()>.8
  alltris.append(p[i].astype(np.float64));parts[s['surface']]=(s,p,N)
 tri=np.concatenate(alltris);assert len(tri)==5360
 e1,e2=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0];valid=np.linalg.norm(np.cross(e1,e2),axis=1)>1e-10
 deg=int((~valid).sum());tri=tri[valid];A=tri[:,0];e1,e2=tri[:,1]-A,tri[:,2]-A
 # Exact physical source local-space triangle grid; no fabricated occluder.
 radius=.58;cell=.35;epsilon=.007;minhit=.014;samples=16
 grid={}
 for i,(lo,hi) in enumerate(zip(np.floor(tri.min(1)/cell).astype(int),np.floor(tri.max(1)/cell).astype(int))):
  for x in range(lo[0],hi[0]+1):
   for y in range(lo[1],hi[1]+1):
    for z in range(lo[2],hi[2]+1):grid.setdefault((x,y,z),[]).append(i)
 cache={};candidates_total=0;rays_total=0
 def occlusion(p,n):
  nonlocal candidates_total,rays_total
  key=p.tobytes()+n.tobytes()
  if key in cache:return cache[key]
  p=p.astype(np.float64);n=n.astype(np.float64);n/=np.linalg.norm(n)
  start=p+n*epsilon;lo=np.floor((start-radius)/cell).astype(int);hi=np.floor((start+radius)/cell).astype(int)
  ids=np.array(sorted({i for x in range(lo[0],hi[0]+1) for y in range(lo[1],hi[1]+1) for z in range(lo[2],hi[2]+1) for i in grid.get((x,y,z),[])}),dtype=int)
  if not len(ids):cache[key]=(1.,0);return cache[key]
  candidates_total+=len(ids)
  axis=np.array([0.,1.,0.]) if abs(n[1])<.85 else np.array([1.,0.,0.])
  tangent=np.cross(axis,n);tangent/=np.linalg.norm(tangent);bitangent=np.cross(n,tangent)
  aa,ab,ac=A[ids],e1[ids],e2[ids];tv=start-aa;qv=np.cross(tv,ab);tn=(ac*qv).sum(1)
  weight=0.;hits=0
  for k in range(samples):
   u=(k+.5)/samples;phi=2*math.pi*((k*.6180339887498949)%1)
   ray=tangent*(math.sqrt(u)*math.cos(phi))+bitangent*(math.sqrt(u)*math.sin(phi))+n*math.sqrt(1-u)
   pv=np.cross(ray,ac);det=(ab*pv).sum(1);good=np.abs(det)>1e-10
   inv=np.zeros_like(det);inv[good]=1/det[good]
   U=(tv*pv).sum(1)*inv;V=(qv*ray).sum(1)*inv;D=tn*inv
   mask=good&(U>=-1e-8)&(V>=-1e-8)&(U+V<=1+1e-8)&(D>=minhit)&(D<=radius)
   if mask.any():
    nearest=float(D[mask].min());weight+=.65*math.exp(-nearest/.18)+.35*(1-nearest/radius);hits+=1
   rays_total+=1
  value=max(.28,1-.95*weight/samples);cache[key]=(value,hits);return cache[key]
 buf=bytearray();rows=[]
 for sid,name,tris in [(0,'Sandstone',2266),(1,'Sand_Trim',923)]:
  s,p,N=parts[sid];assert s['source_name']==name and s['triangles']==tris and s['material_capture']['shader_code']['sha256']=='6e5944da97cffc116fcb391ca88830d6f987694f46b75423ac5ee3de41f62332'
  results=[occlusion(x,y) for x,y in zip(p,N)];values=np.asarray([x[0] for x in results],dtype='<f4');hits=np.asarray([x[1] for x in results])
  assert np.isfinite(values).all() and values.min()>=.279999 and values.max()<=1 and len(values)==s['vertices']
  b=values.tobytes();rows.append({'surface':sid,'source_name':name,'vertices':len(values),'triangles':tris,'offset':len(buf),'bytes':len(b),'sha256':H(b),'source_position_sha256':s['streams']['position']['sha256'],'source_normal_sha256':s['streams']['normal']['sha256'],'source_index_sha256':s['streams']['index']['sha256'],'range':[float(values.min()),float(values.max())],'quantiles':[float(x) for x in np.quantile(values,[.05,.25,.5,.75,.95])],'occluded_vertices':int((hits>0).sum()),'strong_contact_vertices':int((values<.75).sum())});buf.extend(b)
 assert all(r['occluded_vertices']>0 and r['strong_contact_vertices']>0 for r in rows)
 m={'schema':'vc-ash-fortress-source-cavity-ao/1','private':True,'public':False,'actual_geometry_source_sha256':PIN,'source_seat_descriptor_sha256':[PINS[2],PINS[3]],'actual_geometry_unchanged':True,'actual_local_vertex_attribute_only':True,'actual_no_new_occluder':True,'actual_body_triangles':5360,'source_degenerate_occluders_ignored':deg,'actual_grid_cells':len(grid),'unique_vertex_normal_pairs':len(cache),'ray_samples_per_vertex':samples,'rays_tested':rays_total,'candidate_triangles_sum':candidates_total,'radius_m':radius,'origin_normal_offset_m':epsilon,'min_hit_m':minhit,'rows':rows,'bytes':len(buf),'sha256':H(buf)}
 print(json.dumps(m,sort_keys=True))
 if a.out:
  assert not a.out.exists();a.out.mkdir(parents=True)
  (a.out/'ash-fortress-cavity-ao.bin').write_bytes(buf);(a.out/'ash-fortress-cavity-ao.json').write_bytes(canon(m))
if __name__=='__main__':main()
