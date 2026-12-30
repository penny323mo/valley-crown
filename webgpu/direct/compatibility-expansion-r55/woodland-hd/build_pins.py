from pathlib import Path
import json,struct,hashlib
base=Path('/tmp/vc-r54-parallel-private/assets/woodland');here=Path(__file__).resolve().parent
plans=[
 ['pine-mature','scots-pine','lod1','woodland-hd-r55/scots-pine-lod1.glb',here/'donor/scots-pine-lod1.glb'],
 ['spruce-mature','norway-spruce','lod1','woodland-hd-r55/norway-spruce-lod1.glb',here/'donor/norway-spruce-lod1.glb'],
 ['pine-secondary','scots-pine','lod2','woodland/scots-pine-lod2.glb',base/'scots-pine-lod2.glb'],
 ['spruce-secondary','norway-spruce','lod2','woodland/norway-spruce-lod2.glb',base/'norway-spruce-lod2.glb'],
 ['beech-secondary','european-beech','lod2','woodland/european-beech-lod2.glb',base/'european-beech-lod2.glb']]
source={}
for key,slug,lod,path,f in plans:
 b=f.read_bytes();hh=hashlib.sha256(b).hexdigest();i=int(lod[-1]);m=json.loads((base/(slug+'.metadata.json')).read_text());pin=next(v for v in m['files'] if v['lod']==i);assert pin['sha256']==hh and pin['bytes']==len(b) and m['license']=='CC0-1.0';n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bin=b[20+n+8:];ims=[]
 for im in j['images']:
  v=j['bufferViews'][im['bufferView']];raw=bin[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];assert raw[:12]==bytes.fromhex('ab4b5458203230bb0d0a1a0a');dims=list(struct.unpack_from('<II',raw,20));ims.append({'name':im['name'],'dimensions':dims,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
 mats=[]
 for ma in j['materials']:
  color=ma['pbrMetallicRoughness']['baseColorTexture']['index'];norm=ma['normalTexture']['index']; image=lambda i:j['textures'][i]['extensions']['KHR_texture_basisu']['source'];mats.append({'name':ma['name'],'alphaMode':ma.get('alphaMode','OPAQUE'),'alphaCutoff':ma.get('alphaCutoff',.5),'doubleSided':ma.get('doubleSided',False),'colorImage':ims[image(color)]['name'],'normalImage':ims[image(norm)]['name'],'colorDimensions':ims[image(color)]['dimensions'],'normalDimensions':ims[image(norm)]['dimensions']})
 tri=sum(j['accessors'][p['indices']]['count']//3 for M in j['meshes'] for p in M['primitives']);assert tri==pin['triangles']
 source[key]={'file':path,'sha256':hh,'bytes':len(b),'triangles':tri,'primitiveCount':sum(len(M['primitives']) for M in j['meshes']),'materials':mats,'images':ims,'slug':slug,'lod':i,'license':m['license'],'url':'https://tevy.dev'+pin['path'],'metadataSha256':hashlib.sha256((base/(slug+'.metadata.json')).read_bytes()).hexdigest()}
# Each immutable composition SHA covers original byte pins, whole source placement recipe and revision, not a claim of GLB identity.
recipe={
 'pine-led': [{'source':'pine-mature','scale':.175,'yaw':.52,'x':-.51,'z':-.13},{'source':'beech-secondary','scale':.112,'yaw':-1.12,'x':.64,'z':.49},{'source':'spruce-secondary','scale':.145,'yaw':1.34,'x':.46,'z':-.72}],
 'spruce-led':[{'source':'spruce-mature','scale':.158,'yaw':-.35,'x':.05,'z':-.31},{'source':'pine-secondary','scale':.128,'yaw':.82,'x':-.69,'z':.46},{'source':'spruce-secondary','scale':.124,'yaw':-1.47,'x':.75,'z':.56}]
}
recipe['pine-led-low']=[{**p,'source':'pine-secondary' if p['source']=='pine-mature' else p['source']} for p in recipe['pine-led']]
recipe['spruce-led-low']=[{**p,'source':'spruce-secondary' if p['source']=='spruce-mature' else p['source']} for p in recipe['spruce-led']]
for name,placements in recipe.items():
 info={'schema':'vc-r55-authored-woodland-composition/1','name':name,'sourcePlacement':[{**p,'sha256':source[p['source']]['sha256']} for p in placements], 'placementRule':'whole source root from actual local bbox centerXZ, minY, positive uniform scale then local yaw; ground y0; native root unchanged'};r=json.dumps(info,sort_keys=True,separators=(',',':')).encode();recipe[name]={'placements':placements,'canonicalIdentity':r.decode(),'sha256':hashlib.sha256(r).hexdigest(),'triangles':sum(source[p['source']]['triangles'] for p in placements),'sourcePrimitiveCount':sum(source[p['source']]['primitiveCount'] for p in placements)}
res={'schema':'vc-r55-woodland-source-pins/1','sources':source,'recipes':recipe,'credits':{'asset':'Tevy, Scots Pine / Norway Spruce / European Beech','license':'CC0-1.0','licenseURL':'https://creativecommons.org/publicdomain/zero/1.0/','attribution':'Original GLB v1 LOD1/2 bytes, all whole-source triangles and PBR maps; uniform scale and rotation/reposition only; no altered atlas, invented source/resource or upscaling.'}}
(here/'woodland-pins-r55.mjs').write_text('export const WOODLAND_PINS = '+json.dumps(res,indent=2)+';\n');(here/'source-manifest.json').write_text(json.dumps(res,indent=2)+'\n');print([(k,v['triangles'],v['primitiveCount']) for k,v in source.items()]);print([(k,v['triangles'],v['sourcePrimitiveCount'],v['sha256']) for k,v in recipe.items()])
