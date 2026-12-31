import json,struct,hashlib
from pathlib import Path
from PIL import Image
base=Path('vc-r358-integrated-private-source/project/art/native-r96-forest')
output=Path('vc-r367-tree-original-material-prep')
def digest(b):return hashlib.sha256(b).hexdigest()
metadata=(base/'european-beech-CC0.json').read_bytes()
meta=json.loads(metadata)
assert meta['slug']=='european-beech' and meta['license']=='CC0-1.0' and meta['version']==1
rows=[]
for lod,p in [(0,Path('vc-r107-official-tree-sources/european-beech-v1-lod0.glb')),(2,Path('vc-r82-exact-six-stage/stage/assets/woodland/european-beech-lod2.glb'))]:
 raw=p.read_bytes(); expected=next(x for x in meta['files'] if x['lod']==lod)
 assert digest(raw)==expected['sha256'] and len(raw)==expected['bytes']
 assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,4)[0]==2
 count=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+count]); binary=raw[28+count:]
 images=[]
 for i,img in enumerate(g['images']):
  v=g['bufferViews'][img['bufferView']]
  assert not v.get('extensions',{}).get('EXT_meshopt_compression')
  data=binary[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  assert data[:12]==b'\xabKTX 20\xbb\r\n\x1a\n'
  _,_,w,h,_,_,_,levels,_=struct.unpack_from('<9I',data,12)
  images.append({'name':img['name'],'sha256':digest(data),'bytes':len(data),'original_dimensions':[w,h],'original_mip_levels':levels})
 links=[]
 for material in g['materials']:
  pbr=material.get('pbrMetallicRoughness',{})
  linked={}
  for field,spec in [('baseColorTexture',pbr.get('baseColorTexture')),('normalTexture',material.get('normalTexture')),('metallicRoughnessTexture',pbr.get('metallicRoughnessTexture')),('occlusionTexture',material.get('occlusionTexture'))]:
   if spec is None:continue
   tex=g['textures'][spec['index']]; image_index=tex.get('extensions',{}).get('KHR_texture_basisu',{}).get('source',tex.get('source'))
   assert image_index is not None
   linked[field]={'image':images[image_index]['name'],'texcoord':spec.get('texCoord',0),'normal_scale':spec.get('scale',1) if field=='normalTexture' else None}
  links.append({'material':material['name'],'roughness_factor':pbr.get('roughnessFactor',1),'metallic_factor':pbr.get('metallicFactor',1),'texture_bindings':linked})
 rows.append({'lod':lod,'official_path':'https://tevy.dev'+expected['path'],'bytes':len(raw),'sha256':digest(raw),'original_images':images,'original_materials':links})
 lod0=rows[0]
 normal_sources=[x for x in lod0['original_images'] if 'normal' in x['name']]
 assert {x['name']:x['original_dimensions'] for x in normal_sources}=={'beech_bark_normal':[512,1024],'beech_leaves_normal':[512,512]}
 assert all('metallicRoughnessTexture' not in x['texture_bindings'] for x in lod0['original_materials'])
 png=base/'tevy-european-beech-lod2-standard_beech_leaves_normal.png'
 old_normal=Image.open(png); assert old_normal.size==(512,512)
receipt={'schema':'vc-r367-current-beech-original-material-ceiling/1','source_page':'https://tevy.dev/models/european-beech','official_metadata_url':'https://tevy.dev/models/european-beech.json','official_license':'CC0-1.0','official_metadata_local_sha256':digest(metadata),'official_lod_rows':rows,'live_leaf_normal_png':{'path':str(png),'sha256':digest(png.read_bytes()),'pixels':list(old_normal.size)},'conclusion':'Pinned authentic LOD0 provider original leaves normal remains 512x512; original bark normal 512x1024; original color leaf 2048-square and bark 1024x2048; roughness is authored scalar only, no original roughness maps. Current native qualified source already exhausts exact original v1 resolution. A generic alternative bark or leaf map is not the same authored UV/material and must not be represented as matching. No matching higher-resolution original found; no replacement, no upsampling, no downloads, no engine.'}
(output/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
