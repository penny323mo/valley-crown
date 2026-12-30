"""Build a true photographed linen material, not an enlargement of old atlas.
Only old source chart colors used for original macro tint vertices. All source
photo pixels are preserved spatially (no resize); neutralization changes hue
and dynamic range only. Actual source-dependent proof, no browser/render.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import hashlib, json, struct, io
ROOT=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r48-parallel-private/assets/roles')
def sha(b):return hashlib.sha256(b).hexdigest()
def srgb2lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def lin2srgb(a):return np.where(a<=.0031308,a*12.92,1.055*(a**(1/2.4))-.055)
def read_glb(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0]
 assert struct.unpack_from('<III',b,0)==(0x46546c67,2,len(b))
 return b,json.loads(b[20:20+n]),b[28+n:]
def acc(j,b,k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']]
 typ=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
 cols={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 start=v.get('byteOffset',0)+a.get('byteOffset',0)
 return np.ndarray((a['count'],cols),typ,b,start,(v.get('byteStride',typ.itemsize*cols),typ.itemsize)).copy()
def img(j,b,k):
 v=j['bufferViews'][j['images'][k]['bufferView']];start=v.get('byteOffset',0);raw=b[start:start+v['byteLength']]
 return raw,Image.open(io.BytesIO(raw)).convert('RGB')
orig=Path(ROOT/'source-viking-farmer.glb');raw,j,b=read_glb(orig)
assert sha(raw)=='d3f06f10f877dd30cfe9b13f7204e4e9da1db4dd046f42e212f4fa14d2646a62'
donor=[]
for i,x in enumerate(j['images']):
 rb,im=img(j,b,i);donor.append({'name':x.get('name'),'dimensions':list(im.size),'sha256':sha(rb)})
assert next(x for x in donor if x['name']=='wool')['dimensions']==[256,256]
diff=ROOT/'rough_linen_diff_2k.jpg';normal=ROOT/'rough_linen_nor_gl_2k.jpg'
assert sha(diff.read_bytes())=='e71016e08dfebea1dd4e8a2a675e3b617a889a782af782f1abb795906f4db1b4'
assert sha(normal.read_bytes())=='c5733ad50cfe0f90c546f3d4076590c1c78a4fd1a83c967cc9c92dc8175b99e6'
im=Image.open(diff).convert('RGB');ni=Image.open(normal).convert('RGB')
assert im.size==ni.size==(2048,2052)
raw_rgb=np.asarray(im,dtype=np.float32)/255
lum=srgb2lin(raw_rgb)@np.asarray([.2126,.7152,.0722],dtype=np.float32)
# Preserve source weave; neutralize blue to tintable cloth in linear color.
# Uniform .70 target mean with modest global contrast; preserve exact pixel positions.
scale=.70/float(lum.mean())
neutral=np.clip(lum*scale,.18,.98)
derived=(lin2srgb(neutral)*255+.5).astype(np.uint8)
out=ROOT/'rough_linen_neutral_diff_r55_2k.png'
Image.fromarray(derived).save(out,optimize=True)
dm=float(srgb2lin(derived.astype(np.float32)/255).mean())
assert dm>.55 and dm<.8
roles={}
for team,pin in [(0,'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7'),(1,'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66')]:
 raw,j,b=read_glb(BASE/f'worker-team{team}.glb')
 assert sha(raw)==pin
 p=j['meshes'][0]['primitives'][0];m=j['materials'][p['material']]
 assert m['name']=='Mobile single PBR atlas'
 uv=acc(j,b,p['attributes']['TEXCOORD_0']);idx=acc(j,b,p['indices']).reshape(-1,3)
 assert uv.shape==(9240,2) and idx.shape==(5150,3)
 u,v=uv.T;shirt=(u>=.75)&(u<1)&(v>=.25)&(v<.5);flags=shirt[idx]
 assert shirt.sum()==768 and flags.all(1).sum()==1045 and not (flags.any(1)&~flags.all(1)).any()
 raw_atlas,atlas=img(j,b,j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
 assert atlas.size==(512,512)
 a=np.asarray(atlas)/255.0
 # Texture samples use pixel centers and linear interpolation, all positions
 # lie internally in exact atlas cell; tide edge samples are not cross-region.
 ids=np.where(shirt)[0];coord=uv[ids]*np.array([512,512])-.5
 x0=np.floor(coord[:,0]).astype(int);y0=np.floor(coord[:,1]).astype(int);tx=coord[:,0]-x0;ty=coord[:,1]-y0
 assert x0.min()>=384 and x0.max()+1<512 and y0.min()>=128 and y0.max()+1<256
 # Texture hardware interpolates after sRGB decode, not interpolating encoded pixels.
 lin=srgb2lin(a)
 v0=lin[y0,x0]*(1-tx[:,None])+lin[y0,x0+1]*tx[:,None]
 v1=lin[y0+1,x0]*(1-tx[:,None])+lin[y0+1,x0+1]*tx[:,None]
 base=v0*(1-ty[:,None])+v1*ty[:,None]
 colors=np.clip(base/dm,0,1)
 assert colors.max()<1.0
 tuples=[[int(k),round(float(c[0]),7),round(float(c[1]),7),round(float(c[2]),7)]for k,c in zip(ids,colors)]
 clips={}
 for an in j['animations']:
  clips[an['name']]=max(float(j['accessors'][s['input']]['max'][0]) for s in an['samplers'])
 assert len(j['skins'][0]['joints'])==20 and len(clips)==8
 # Prove exact unchanged source data roles, not any fabricated skin topology.
 roles[f'actor:worker:{team}']={'sha256':pin,'bytes':len(raw),'sourceMaterial':m['name'],'sourceAtlasSha':sha(raw_atlas),'bodyVertices':9240,'bodyTriangles':5150,'shirtVertices':768,'shirtTriangles':1045,'otherBodyTriangles':4105,'clips':clips,'skinJointCount':20,'geometryAttributeSha':{k:sha(acc(j,b,v).tobytes())for k,v in p['attributes'].items()},'sourceIndexSha':sha(idx.tobytes()),'tintEntries':tuples,'sourceTintLinearRange':[base.min(0).tolist(),base.max(0).tolist()],'originalRoleDrawSlots':4}
# Both faction tunics currently use the exact same chart pigment. Keep role
# pins separately; share the same HD maps and vertex chart only if equal.
assert roles['actor:worker:0']['tintEntries']==roles['actor:worker:1']['tintEntries']
colors=roles['actor:worker:0'].pop('tintEntries');roles['actor:worker:1'].pop('tintEntries')
def row(p,file,role,derived=False):
 return {'role':role,'file':file,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'width':2048,'height':2052,'derived':derived}
rows=[row(out,'character-r55/'+out.name,'diffuse',True),row(normal,'character-r55/'+normal.name,'normal')]
source={'asset':'rough_linen','authors':['Rico Cilliers (processing)','colormass (photography)'],'license':'CC0 1.0','licenseURL':'https://polyhaven.com/license','assetURL':'https://polyhaven.com/a/rough_linen','originals':[{'name':diff.name,'url':'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rough_linen/'+diff.name,'sha256':sha(diff.read_bytes()),'bytes':diff.stat().st_size,'dimensions':[2048,2052]},{'name':normal.name,'url':'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rough_linen/'+normal.name,'sha256':sha(normal.read_bytes()),'bytes':normal.stat().st_size,'dimensions':[2048,2052]}],'neutralAlbedo':{'method':'per-pixel Rec.709 linear photographic luminance * uniform gain, clipped 0.18…0.98, encoded sRGB grayscale; no resizing or generated pattern','linearGain':scale,'actualLinearMean':dm,'sourceLinearLuminanceMean':float(lum.mean()),'sourceLuminanceStd':float(lum.std()),'derivedLinearLuminanceStd':float(neutral.std())}}
report={'scope':'exact asset/source/geometry proof only; not a render or game test','source':source,'runtimeMaps':rows,'roles':roles,'sourceOriginalDonor':{'url':'https://vinish-models.pages.dev/vikings/viking-farmer.glb','license':'CC BY 4.0','credit':'Vinish.Dev; original existing CC BY 4.0 source, original notice retained','sha256':sha(orig.read_bytes()),'bytes':orig.stat().st_size,'embeddedImages':donor},'atlasChart':'original UV [0.75,1) × [0.25,0.5): 768 vertices, 1,045 triangles; all triangles fully inside or outside; UV transform 4× + (-3,-1)','macroTint':'sample original 512x512 chart at each existing source vertex in linear color; divide by mean tintable new material; original pixel-exact non-tunic material retained; within shirt original painted pixel pattern intentionally replaced by licensed photographic weave','estimatedSharedGPUBytesRGBA8MipmapsUpperBound':int(2048*2052*4*4/3*2),'runtimeTransferBytes':sum(r['bytes']for r in rows)}
(ROOT/'source-result.json').write_text(json.dumps(report,indent=2)+'\n')
(ROOT/'worker-tunic-pins-r55.mjs').write_text('export const SOURCE='+json.dumps(source,separators=(',',':'))+';\nexport const MAP_PINS='+json.dumps(rows,separators=(',',':'))+';\nexport const ROLE_PINS='+json.dumps(roles,separators=(',',':'))+';\nexport const TINT_ENTRIES='+json.dumps(colors,separators=(',',':'))+';\n')
print(json.dumps({'pass':True,'roles':list(roles),'shirtTriangles':1045,'rolesSharedTint':True,'sourceDimensions':list(im.size),'runtimeMaps':rows,'runtimeTransferBytes':report['runtimeTransferBytes'],'estimatedSharedGPUBytesRGBA8MipmapsUpperBound':report['estimatedSharedGPUBytesRGBA8MipmapsUpperBound']},indent=2))
