"""Original true R212 paid packet + exact source R196 meshes/Tevy source bounds.
CPU footprint proof; no actual renderer/model mutation or visual approval."""
from pathlib import Path
import json,hashlib,math,struct,sys,base64
P,A,M,O=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads(P.read_bytes());a=json.loads(A.read_bytes());m=json.loads((M/'barracks-source.json').read_bytes());raw=(M/'geometry.bin').read_bytes();assert H(P)=='6c34455135581c6e7551e01480b3102779ab453c3d4d7905ed77fd5a235dad05' and H(A)=='21a6741031fc66226c1fb1c44f703bd1a77d11d88a1866c6543a43579975def2' and H(M/'barracks-source.json')=='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9' and H(M/'geometry.bin')==m['geometry_sha256'];assert j['tick']==350 and j['lineage']==3 and j['seat']==0 and j['active'];t=j['terrain'];assert t['width']==257 and t['radius']==128 and not t['hex'];cur,exp,known=[base64.b64decode(t[k])for k in ('current_b64','explored_b64','known_terrain_b64')];cell=.85
HOU=next(x for x in a['actual_rows']if x['file']=='timber-frame-house-lod1.glb');lo,hi=HOU['actual_decoded_world_bounds'];k=min(2.2/(hi[0]-lo[0]),1.8/(hi[2]-lo[2]));scale=[1.1,1.32,1.48];R=[[(lo[0]-hi[0])/2*k*scale[0],.24,(lo[2]-hi[2])/2*k*scale[2]],[(hi[0]-lo[0])/2*k*scale[0],(hi[1]-lo[1])*k*scale[1]+.24,(hi[2]-lo[2])/2*k*scale[2]]];foundation=[[-1.15,0,-.94],[1.15,.24,.94]];stairs1=[[-.38,0,.91],[.38,.16,1.09]];stairs2=[[-.38,0,1.02],[.38,.08,1.22]]
parts=[]
for surface in m['surfaces']:
 f=surface['streams']['position'];vals=struct.unpack_from('<'+'f'*(f['count']*3),raw,f['offset']);M4=surface['local_matrix'];old=[];new=[]
 for x,y,z in zip(vals[::3],vals[1::3],vals[2::3]):
  p=[M4[0]*x+M4[4]*y+M4[8]*z+M4[12],M4[1]*x+M4[5]*y+M4[9]*z+M4[13],M4[2]*x+M4[6]*y+M4[10]*z+M4[14]];old.append(p);new.append([p[0],p[1]*(1.08+.11*max(0,p[1])),p[2]])
 f=surface['streams']['index'];ix=struct.unpack_from('<'+'i'*f['count'],raw,f['offset']);assert len(ix)==surface['triangles']*3
 def sq(a,b,c):
  u=[b[i]-a[i]for i in range(3)];v=[c[i]-a[i]for i in range(3)];return sum(x*x for x in [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]])
 for i in range(0,len(ix),3):
  z=ix[i:i+3];assert sq(*[old[k]for k in z])>1e-15 and sq(*[new[k]for k in z])>1e-15
 parts.append((surface,old,new,ix))
def sat(pts,X,Z):
 q=[(X-cell/2,Z-cell/2),(X+cell/2,Z-cell/2),(X+cell/2,Z+cell/2),(X-cell/2,Z+cell/2)];axes=[(1,0),(0,1)]
 for i in range(3):
  dx,dz=pts[(i+1)%3][0]-pts[i][0],pts[(i+1)%3][1]-pts[i][1];
  if math.hypot(dx,dz)>1e-12:axes.append((-dz,dx))
 for u,v in axes:
  a=[x*u+z*v for x,z in pts];b=[x*u+z*v for x,z in q];e=1e-8*math.hypot(u,v)
  if max(a)<min(b)+e or max(b)<min(a)+e:return False
 return True
out=[]
for a in j['settlement_authority']['rows']:
 if a['kind'] not in ('housing','barracks'):continue
 native=next(x for x in j['sites']if x['id']==a['id']);assert native['done'] and native['kind']==a['kind'] and native['world']==a['pose']['world'];mask=set(map(tuple,a['cells']));assert mask==set(map(tuple,native['footprint']));assert all(cur[(z+128)*257+x+128] and exp[(z+128)*257+x+128] and known[(z+128)*257+x+128] in (1,2,3)for x,z in mask);wx,wy,wz=a['pose']['world'];yaw=a['pose']['yaw'];c=math.cos(yaw);s=math.sin(yaw);f=lambda q,f=1:[wx+f*(c*q[0]+s*q[2]),wy+f*q[1],wz+f*(-s*q[0]+c*q[2])];base=a['cell']
 if a['kind']=='housing':
  assert len(mask)==9 and mask=={(base[0]+x,base[1]+z)for x in [-1,0,1]for z in[-1,0,1]};corners=[f([x,y,z])for lo,hi in [R,foundation,stairs1,stairs2]for x in [lo[0],hi[0]]for y in [lo[1],hi[1]]for z in [lo[2],hi[2]]];margins=[min(x-(base[0]-1.5)*cell,(base[0]+1.5)*cell-x,z-(base[1]-1.5)*cell,(base[1]+1.5)*cell-z)for x,y,z in corners];assert min(margins)>.01;out.append({'id':a['key'],'kind':a['kind'],'cells':9,'source_triangles':10946,'authored_triangles':36,'actual_source_bound_corners':len(corners),'min_edge_margin_m':min(margins),'source_y_height':(HOU['actual_decoded_world_bounds'][1][1]-HOU['actual_decoded_world_bounds'][0][1])*k,'new_y_height':R[1][1],'actual_full_runtime_sat_pending':True})
 else:
  assert len(mask)==21;checks=0;verts=0;oldHi=0;newHi=0
  for surface,old,new,ix in parts:
   points=[f(q,1.15)for q in new];oldHi=max(oldHi,max(f(q,1.15)[1]for q in old));newHi=max(newHi,max(q[1]for q in points));assert all((math.floor(x/cell+.5),math.floor(z/cell+.5))in mask for x,y,z in points);verts+=len(points)
   for i in range(0,len(ix),3):
    pts=[(points[k][0],points[k][2])for k in ix[i:i+3]]
    for X in range(math.ceil(min(x for x,z in pts)/cell-.5),math.floor(max(x for x,z in pts)/cell+.5)+1):
     for Z in range(math.ceil(min(z for x,z in pts)/cell-.5),math.floor(max(z for x,z in pts)/cell+.5)+1):
      if sat(pts,X*cell,Z*cell):assert (X,Z)in mask
    checks+=1
  assert checks==4856 and verts==6662;out.append({'id':a['key'],'kind':a['kind'],'cells':21,'triangles':checks,'source_vertices':verts,'old_height_m':oldHi,'new_height_m':newHi,'actual_source_all_triangle_xz_exact':True,'cpu_paid_sat_complete':True,'zero_new_degenerate_triangles':True,'actual_full_runtime_sat_pending':True})
assert len(out)==4;O.write_text(json.dumps({'scope':'actual paid native R212 packet source CPU bound/geometry; not actual render', 'actual_packet_sha256':H(P),'actual_source_decoder_sha256':H(A),'actual_barracks_manifest_sha256':m['schema'] and 'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9','actual_rows':out,'no_entity_or_rule_change':True,'public':False},indent=2,sort_keys=True)+'\n');print(H(O),json.dumps(out))
