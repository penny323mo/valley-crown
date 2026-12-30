"""Create a compact external-coat glTF derivative of exact R259; no runtime/import.
The original R219 authored coat images remain the only image resources.
"""
import struct,json,hashlib,pathlib,copy
D=pathlib.Path(__file__).resolve().parent
W=D.parent
B=W/'vc-r258-integrated-private-source/project'
O=B/'art/native-r219-mounted/original-author-horse-lod1.glb'
R=W/'vc-r259-native-horse-tack-authentic-material-prep/original-author-horse-tack-material-charts.glb'
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,sha):
 b=p.read_bytes(); assert h(b)==sha
 magic,version,total,jlen,jtag=struct.unpack_from('<4sIIII',b);assert magic==b'glTF' and version==2 and total==len(b) and jtag==0x4e4f534a
 j=json.loads(b[20:20+jlen]); n,t=struct.unpack_from('<II',b,20+jlen);assert t==0x004e4942 and 28+jlen+n==total
 data=b[28+jlen:];assert len(data)>=j['buffers'][0]['byteLength'];return j,data
o,ob=read(O,'50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70')
r,rb=read(R,'42102fcb3f5cacfe42faf730c414373dee8cdd8188bb044bc0a6405649b495a4')
def view(j,b,i):
 v=j['bufferViews'][i];assert v['buffer']==0
 return b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
fmt={5121:'B',5123:'H',5125:'I',5126:'f'}
comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def rows(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];size=struct.calcsize('<'+fmt[a['componentType']]*comp[a['type']]); stride=v.get('byteStride',size)
 q=view(j,b,a['bufferView']);start=a.get('byteOffset',0)
 return [q[start+k*stride:start+k*stride+size] for k in range(a['count'])]
def inds(j,b,i):
 a=j['accessors'][i]
 return [struct.unpack('<'+fmt[a['componentType']],q)[0] for q in rows(j,b,i)]
for key in ('nodes','materials','scenes','skin' if 'skin' in o else 'skins','textures','samplers','animations'):
 assert o[key]==r[key],key
assert len(o['meshes'])==len(r['meshes'])==1
role_checks=[]
for slot,(a,b) in enumerate(zip(o['meshes'][0]['primitives'],r['meshes'][0]['primitives'])):
 ai=inds(o,ob,a['indices']);bi=inds(r,rb,b['indices']);assert len(ai)==len(bi)
 for attr in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):
  aa=rows(o,ob,a['attributes'][attr]);bb=rows(r,rb,b['attributes'][attr]);assert [aa[x] for x in ai]==[bb[x] for x in bi],(slot,attr)
 if slot not in (1,2):
  assert a==b
  au=rows(o,ob,a['attributes']['TEXCOORD_0']);bu=rows(r,rb,b['attributes']['TEXCOORD_0']);assert au==bu
 else:
  assert len(ai)//3 in (240,868) and 'TANGENT' in b['attributes']
 role_checks.append({'slot':slot,'triangles':len(ai)//3,'same_position_normal_joint_weights_per_triangle':True,'uv_only_tack_slots_changed':slot in (1,2)})
# Raw image bytes independently verified against existing actual imported files.
image_pins={}
removed=set()
j=copy.deepcopy(r)
for i,img in enumerate(j['images']):
 assert img==r['images'][i] and img==o['images'][i]
 idx=img.pop('bufferView');removed.add(idx);raw=view(r,rb,idx);assert raw==view(o,ob,idx)
 filename='original-author-horse-lod1_'+img['name']+'.png'
 p=B/'art/native-r219-mounted'/filename;assert raw==p.read_bytes()
 img['uri']='../native-r219-mounted/'+filename;img.pop('mimeType',None)
 image_pins[filename]={'sha256':h(raw),'bytes':len(raw),'uri':img['uri']}
# No accessor consumes the removed image views. Repack all surviving views
# byte-exact, remap indexes, preserve all animations/bones/node material data.
m={};newv=[];payload=bytearray()
for old,v in enumerate(j['bufferViews']):
 if old in removed:continue
 while len(payload)%4:payload.append(0)
 q=copy.deepcopy(v);q['byteOffset']=len(payload);chunk=view(r,rb,old);payload.extend(chunk)
 m[old]=len(newv);newv.append(q)
for a in j['accessors']:
 assert 'sparse' not in a and a['bufferView'] in m
 a['bufferView']=m[a['bufferView']]
j['bufferViews']=newv;j['buffers'][0]['byteLength']=len(payload)
assert all(view(j,payload,m[i])==view(r,rb,i) for i in m)
assert all(rows(j,payload,i)==rows(r,rb,i) for i in range(len(j['accessors'])))
while len(payload)%4:payload.append(0)
jb=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
while len(jb)%4:jb+=b' '
out=struct.pack('<4sIIII',b'glTF',2,28+len(jb)+len(payload),len(jb),0x4e4f534a)+jb+struct.pack('<II',len(payload),0x004e4942)+payload
p=D/'native-r267-horse-tack-shared-coat.glb'
p.write_bytes(out)
rec={'schema':'vc-r267-compact-r259-chart-shared-existing-coat-asset/1','source_r259_sha256':h(R.read_bytes()),'source_r219_sha256':h(O.read_bytes()),'compact_sha256':h(out),'compact_bytes':len(out),'original_r259_bytes':R.stat().st_size,'bytes_removed':R.stat().st_size-len(out),'exact_accessor_rows_preserved':True,'all_original_nodes_clips_skin_authored_material_definitions_preserved':True,'role_checks':role_checks,'coat_original_existing_external_uris':image_pins,'duplicate_image_bytes_embedded':False,'actual_native_import_or_render':False}
(D/'shared-coat-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print(rec['compact_sha256'],rec['compact_bytes'],rec['bytes_removed'])
