from pathlib import Path
import json,struct,math,hashlib,io
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r361-integrated-private-source/project'
p=P/'art/settlement/storehouse.glb'; b=p.read_bytes(); l=struct.unpack_from('<I',b,12)[0]; g=json.loads(b[20:20+l]); buf=b[28+l:]
assert hashlib.sha256(b).hexdigest()=='8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f'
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
 return {'triangles':len(ids),'uv_degenerate_faces':deg,'world_density_meter':math.sqrt(U/A)/.55}
results={}
for x in g['meshes'][0]['primitives']:
 name=g['materials'][x['material']]['name']
 if name not in ['Timber','Boards','Door_Wood','Tile_Red','Stone_Trim']:continue
 pos=read(x['attributes']['POSITION']); uv=read(x['attributes']['TEXCOORD_0']); ix=[a[0] for a in read(x['indices'])]; ids=[tuple(ix[k:k+3]) for k in range(0,len(ix),3)]
 original=formula(pos,uv,ids)
 mat=g['materials'][x['material']]
 refs={}
 for role,ref in [('color',mat['pbrMetallicRoughness'].get('baseColorTexture')),('normal',mat.get('normalTexture'))]:
  if not ref:continue
  im=g['images'][g['textures'][ref['index']]['source']]; bv=g['bufferViews'][im['bufferView']]
  raw=buf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
  png=Image.open(io.BytesIO(raw)); extracted=P/'art/settlement'/('storehouse_'+im['name']+'.jpg')
  assert extracted.read_bytes()==raw
  refs[role]={'name':im['name'],'pixels':list(png.size),'sha256':hashlib.sha256(raw).hexdigest()}
 original['maps']=refs
 results[name]=original
print(json.dumps(results,indent=2))
