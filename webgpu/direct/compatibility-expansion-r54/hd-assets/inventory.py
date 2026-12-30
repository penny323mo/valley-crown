#!/usr/bin/env python3
import hashlib,io,json,struct,pathlib,math,statistics
from PIL import Image
base=pathlib.Path('/tmp/vc-r48-parallel-private/assets')

def sha(b):return hashlib.sha256(b).hexdigest()
def im_rows(b):
 if b.startswith(b'\xabKTX 20\xbb\r\n\x1a\n'):
  v=struct.unpack_from('<9I',b,12);return dict(width=v[2],height=v[3],mime='KTX2',mip_levels=v[7],vk_format=v[0],supercompression=v[8])
 try:
  im=Image.open(io.BytesIO(b));w,h=im.size;return dict(width=w,height=h,mime=im.format,mode=im.mode)
 except Exception:return dict(mime='unknown')
def glb(path):
 b=path.read_bytes();assert b[:4]==b'glTF';jlen,jtyp=struct.unpack_from('<II',b,12);assert jtyp==0x4e4f534a;j=json.loads(b[20:20+jlen]);blob=b[28+jlen:];ims=[]
 for i,im in enumerate(j.get('images',[])):
  ent={'index':i,'name':im.get('name'),'mime_type':im.get('mimeType')};
  if 'bufferView' in im:
   v=j['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);l=v['byteLength'];raw=blob[off:off+l];ent|=im_rows(raw);ent|={'bytes':l,'sha256':sha(raw)}
  elif 'uri' in im:ent['uri']=im['uri']
  ims.append(ent)
 def bindings(t):
  if 'index' not in t:return None
  tex=j['textures'][t['index']];sr=tex.get('source',tex.get('extensions',{}).get('KHR_texture_basisu',{}).get('source'))
  samp=j.get('samplers',[{}])[tex.get('sampler',0)] if 'sampler' in tex else {};return {'image':sr,'dimensions':[ims[sr].get('width'),ims[sr].get('height')] if sr is not None else None,'mag':samp.get('magFilter'),'min':samp.get('minFilter'),'wrapS':samp.get('wrapS'),'wrapT':samp.get('wrapT')}
 mats=[];triangles=0
 for i,m in enumerate(j.get('materials',[])):
  pbr=m.get('pbrMetallicRoughness',{}); maps={name:q for name,t in {'base':pbr.get('baseColorTexture',{}),'metal_rough':pbr.get('metallicRoughnessTexture',{}),'normal':m.get('normalTexture',{}),'ao':m.get('occlusionTexture',{}),'emissive':m.get('emissiveTexture',{})}.items() if (q:=bindings(t)) is not None}
  n=0
  for mesh in j.get('meshes',[]):
   for prim in mesh['primitives']:
    if prim.get('material')==i and prim.get('mode',4)==4:n+=(j['accessors'][prim['indices']]['count'] if 'indices' in prim else j['accessors'][prim['attributes']['POSITION']]['count'])//3
  triangles+=n;mats.append({'material':i,'name':m.get('name'),'triangles':n,'maps':maps})
 return {'file':str(path.relative_to(base)),'bytes':len(b),'sha256':sha(b),'triangles_material_sum':triangles,'images':ims,'materials':mats}
files=['strongholds/stone-keep-compound.glb','tevy/castle-keep-lod1.glb','roles/worker-team0.glb','roles/worker-team1.glb','roles/spear-team0.glb','roles/spear-team1.glb','roles/bow-team0.glb','roles/bow-team1.glb','roles/donor-man-at-arms.glb','landscape/photo-ore-cluster.glb','statics/stock-2.glb','woodland/scots-pine-lod2.glb','woodland/norway-spruce-lod2.glb','woodland/european-beech-lod2.glb','nonwood/apple-tree-lod2.glb']
texture_files=[str(x.relative_to(base)) for sub in ['terrain-pbr','textures','fort-masonry-r48','native-ridge'] for x in (base/sub).glob('*') if x.suffix in ['.jpg','.png']]
report={'scope':'R48 private archive exact GLB/image bytes; role/static maps as authored and bound in model, not proof of runtime decode/sampling or visual improvement; R46 same files compared by hash','glb':[glb(base/f) for f in files], 'texture_files':[]}
for f in texture_files:
 b=(base/f).read_bytes();old=pathlib.Path('/tmp/vc-r46-parallel-private/assets')/f;report['texture_files'].append({'file':f,'bytes':len(b),'sha256':sha(b),**im_rows(b),'same_in_R46':old.exists() and sha(old.read_bytes())==sha(b)})
for row in report['glb']:
 old=pathlib.Path('/tmp/vc-r46-parallel-private/assets')/row['file'];row['same_in_R46']=old.exists() and sha(old.read_bytes())==row['sha256']
P=pathlib.Path(__file__).parent/'current-inventory.json';P.write_text(json.dumps(report,indent=2)+'\n')
for row in report['glb']:
 print(row['file'],row['triangles_material_sum'],row['bytes'],'images',[(i.get('width'),i.get('height'),i.get('mime'),i.get('bytes')) for i in row['images']], 'mapless primitives tris',sum(m['triangles'] for m in row['materials'] if not m['maps']))
for row in report['texture_files']:
 print(row['file'],row['width'],row['height'],row['bytes'])
