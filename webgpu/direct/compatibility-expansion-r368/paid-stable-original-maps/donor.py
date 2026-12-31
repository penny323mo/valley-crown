from pathlib import Path
import json,struct,math,hashlib,io
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r361-integrated-private-source/project'
p=P/'art/settlement/stable.glb'; b=p.read_bytes(); l=struct.unpack_from('<I',b,12)[0]; g=json.loads(b[20:20+l]); buf=b[28+l:]
assert hashlib.sha256(b).hexdigest()=='4539422edfadb091a1394f16952b0a0013b075e7a91a0fe4f70b4e69a2fb7694'
def read(n):
 a=g['accessors'][n];v=g['bufferViews'][a['bufferView']];fmt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']];cnt={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];size=struct.calcsize('<'+fmt*cnt);stride=v.get('byteStride',size);off=v.get('byteOffset',0)+a.get('byteOffset',0)
 return [struct.unpack_from('<'+fmt*cnt,buf,off+i*stride) for i in range(a['count'])]
def formula(pos,uv,ids):
 A=U=0.;deg=0
 for i,j,q in ids:
  a=[pos[j][t]-pos[i][t] for t in range(3)]; c=[pos[q][t]-pos[i][t] for t in range(3)]
  ar=math.sqrt(sum((a[(t+1)%3]*c[(t+2)%3]-a[(t+2)%3]*c[(t+1)%3])**2 for t in range(3)))/2
  uu=abs((uv[j][0]-uv[i][0])*(uv[q][1]-uv[i][1])-(uv[q][0]-uv[i][0])*(uv[j][1]-uv[i][1]))/2
  A+=ar;U+=uu;deg+=uu<1e-10
 return {'triangles':len(ids),'uv_degenerate_faces':deg,'world_density_meter':math.sqrt(U/A)/.30}
results={}
for x in g['meshes'][0]['primitives']:
 name=g['materials'][x['material']]['name']
 if name not in ['Timber','Boards','Door_Wood','Tile_Red']:continue
 pos=read(x['attributes']['POSITION']); uv=read(x['attributes']['TEXCOORD_0']); ix=[a[0] for a in read(x['indices'])]; ids=[tuple(ix[k:k+3]) for k in range(0,len(ix),3)]
 original=formula(pos,uv,ids); changed=0
 if name=='Boards':
  remove=[]
  for i,j,q in ids:
   tri=[pos[k] for k in (i,j,q)]
   if max(v[0] for v in tri)-min(v[0] for v in tri)>8.8 and max(v[1] for v in tri)-min(v[1] for v in tri)>2.8 and all(abs(v[2]-2.25)<.003 for v in tri):remove.append((i,j,q))
  assert len(remove)==2
  ids=[t for t in ids if t not in remove]
  i,j,q=remove[0]
  a,c,e=pos[i],pos[j],pos[q]; av,cv,ev=uv[i],uv[j],uv[q]
  def affine(p):
   x,y=p[0]-a[0],p[1]-a[1]; vx,vy=c[0]-a[0],c[1]-a[1]; wx,wy=e[0]-a[0],e[1]-a[1]; den=vx*wy-vy*wx
   v1=(x*wy-y*wx)/den; v2=(vx*y-vy*x)/den
   return tuple(av[t]+(cv[t]-av[t])*v1+(ev[t]-av[t])*v2 for t in range(2))
  pp=[];uu=[];ii=[]
  def quad(x0,x1,y0,y1,z):
   idx=len(pp);vs=[(x1,y1,z),(x0,y1,z),(x0,y0,z),(x1,y0,z)];pp.extend(vs);uu.extend(affine(v) for v in vs);ii.extend([(idx,idx+1,idx+2),(idx,idx+2,idx+3)])
  for x0,x1 in [[-4.4856,-3.75],[-2.25,-.75],[.75,2.25],[3.75,4.4856]]:quad(x0,x1,.0144,2.8856,2.25)
  for k in [-3.,0.,3.]:
   quad(k-.75,k+.75,2.30,2.8856,2.25);quad(k-.75,k+.75,.0144,1.42,.85)
  results['BoardPanels']={'refined':formula(pp,uu,ii),'source':name,'refinement':'exact existing affine R132b quads'}
 elif name=='Door_Wood':
  r=math.radians(-48)
  for i,(x,y,z) in enumerate(pos):
   if y<.03 or y>1.36 or z<2.245 or z>2.345:continue
   for center in [-3.,0.,3.]:
    if abs(x-center)>.77:continue
    hx,hz=center-.75,2.283;dx,dz=x-hx,z-hz;pos[i]=(hx+math.cos(r)*dx+math.sin(r)*dz,y,hz-math.sin(r)*dx+math.cos(r)*dz);changed+=1;break
 elif name=='Tile_Red':
  for i,(x,y,z) in enumerate(pos):
   if z<=.15:continue
   t=max(0,min(1,(z-.15)/2.80));d=.42*t*t*(3.-2.*t)
   pos[i]=(x,y+1.145*d,z-d);changed+=1
 results[name]={'original':original,'refined':formula(pos,uv,ids),'source_moved_vertices':changed}
print(json.dumps(results,indent=2))
