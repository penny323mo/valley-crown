#!/usr/bin/env python3
"""Build exact source-only full/mobile asset profile; never encode fake KTX2."""
from pathlib import Path
from PIL import Image
import numpy as np, json, hashlib, shutil, subprocess
ROOT=Path(__file__).resolve().parent
HD=Path('/tmp/vc-r54-prep/hd-assets'); LINEN=Path('/tmp/vc-r55-prep/character-art')
HD_SHA='5316db5698127896b72240f0705269b80ef534e1e53d68b6c2a30c414a1d3261'
sha=lambda b:hashlib.sha256(b).hexdigest()
def verify(p,b,d,w,h):
 raw=p.read_bytes();assert len(raw)==b and sha(raw)==d and Image.open(p).size==(w,h),str(p)
 return raw
def mip(w,h,block=None):
 n=0; levels=0
 while True:
  n+=w*h*4 if not block else ((w+block[0]-1)//block[0])*((h+block[1]-1)//block[1])*block[2];levels+=1
  if w==h==1:return n,levels
  w=max(1,w//2);h=max(1,h//2)
assert sha((HD/'hd-source-manifest-r54.json').read_bytes())==HD_SHA
h=json.loads((HD/'hd-source-manifest-r54.json').read_text())
l=json.loads((LINEN/'source-result.json').read_text()); originals={p['name']:p for p in l['source']['originals']}; originaldiff=originals['rough_linen_diff_2k.jpg']; originalnor=originals['rough_linen_nor_gl_2k.jpg']
for p in originaldiff,originalnor:verify(LINEN/p['name'],p['bytes'],p['sha256'],*p['dimensions'])
assert l['runtimeMaps'][0]['sha256']=='7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682' and l['runtimeMaps'][1]['sha256']==originalnor['sha256']=='c5733ad50cfe0f90c546f3d4076590c1c78a4fd1a83c967cc9c92dc8175b99e6'
v=np.asarray(Image.open(LINEN/originalnor['name']).convert('RGB'),dtype=np.float32)/255*2-1; assert v.shape==(2052,2048,3)
# Exact normalized vector average, not an sRGB image resize; normal map source unchanged in full profile.
vd=v.reshape(1026,2,1024,2,3).mean((1,3)); n=np.linalg.norm(vd,axis=-1,keepdims=True); vd=np.divide(vd,n,out=np.zeros_like(vd),where=n>1e-8);vd[n[:,:,0]<=1e-8]=[0,0,1]
encoded=np.rint(np.clip((vd+1)*.5,0,1)*255).astype('uint8'); dest=ROOT/'derived-1k';dest.mkdir(exist_ok=True); target=dest/'rough_linen_nor_gl_derived_1k_r57.png';Image.fromarray(encoded).save(target,format='PNG',optimize=True)
raw=target.read_bytes();assert Image.open(target).size==(1024,1026)
# Quantized vector length independent of texture runtime; no GPU quality claim.
q=encoded.astype(np.float32)/255*2-1; lengths=np.linalg.norm(q,axis=-1)
linen=[]
for y in l['runtimeMaps']:
 p=LINEN/Path(y['file']).name;verify(p,y['bytes'],y['sha256'],y['width'],y['height']);role='linen_'+y['role'];origin=originaldiff if role=='linen_diffuse' else originalnor
 row={**y,'role':role,'color':role=='linen_diffuse','encoding':'image/png' if role=='linen_diffuse' else 'image/jpeg','officialSha256':origin['sha256'],'sourceDimensions':origin['dimensions'],'original_url':origin['url'],'license':'CC0 1.0','official_asset':l['source']['assetURL'],'sourcePath':str(p),'group':'linen','fullResolutionSource':True}
 if role=='linen_diffuse':row['recipe']=l['source']['neutralAlbedo']['method']
 linen.append(row)
lnorm={**linen[1],'file':'hd-material-r57/'+target.name,'sha256':sha(raw),'bytes':len(raw),'sourcePath':str(target),'width':1024,'height':1026,'encoding':'image/png','derived':True,'fullResolutionSource':False,'recipe':'linear OpenGL normal vectors: exact 2x2 area average, renormalize, quantize to RGB8 lossless PNG; no diffuse resampling'}
profiles={}
for name, preset in [('full-2k','full'),('mobile-balanced-2k-diffuse','balanced')]:
 rows=[]
 for g in ('wall','ground'):
  for p in h['profiles'][g+':'+preset]['pins']:
   p=dict(p); src=HD/p.pop('local_file');verify(src,p['bytes'],p['sha256'],p['width'],p['height']);p['sourcePath']=str(src);p['group']=g;p['fullResolutionSource']=p['width']==2048 and p['height']==2048; rows.append(p)
 rows.extend(linen if preset=='full' else [linen[0],lnorm]);assert len(rows)==9 and all(r['width']>=2048 and r['height']>=2048 for r in rows if r['color'])
 for r in rows:r['rgba8MipBytes'],r['mipLevels']=mip(r['width'],r['height'])
 profiles[name]={'pins':rows,'sourceTransferBytes':sum(r['bytes'] for r in rows),'requestedRGBA8MipPayloadEstimateBytes':sum(r['rgba8MipBytes'] for r in rows),'maxTextureDimension':max(max(r['width'],r['height']) for r in rows),'diffuseResolutionUnchanged':True,'normalArmResolution': 'all original 2K' if preset=='full' else 'explicit vector-normalized/linear 2x2 1K derivatives; never automatic silent fallback','compressedArtifactAvailable':False}
v=profiles['full-2k']['pins'];compressed={k:sum(mip(r['width'],r['height'],(a,a,b))[0] for r in v) for k,a,b in [('astc_rgba_4x4',4,16),('etc2_rgba8',4,16),('etc2_rgb8_opaque',4,8)]}
manifest={'schema':'vc-r57-exact-mobile-material-profile/1','scope':'source file SHA/dimensions, explicit noncompressed fallback, theoretical mip payload only; actual GPU memory/FPS/browser not measured','source_manifest_sha256':HD_SHA,'linenSourceResultSha256':sha((LINEN/'source-result.json').read_bytes()),'profiles':profiles,'linenDerivedQuantizedUnitLength':{'min':float(lengths.min()),'max':float(lengths.max()),'mean':float(lengths.mean())},'futureAll2KBlockPayloadTheoreticalBytes':compressed,'compressedArtifactsProduced':0,'noHiddenDiffuseDowngrade':True}
(ROOT/'source-profile-result.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
runtime={k:{**x,'pins':[{i:j for i,j in p.items() if i!='sourcePath'} for p in x['pins']]} for k,x in profiles.items()}
(ROOT/'mobile-profile-pins-r57.mjs').write_text('/* Generated from verified local photo-derived source bytes. */\nexport const R57_MOBILE_PROFILES=Object.freeze('+json.dumps(runtime,ensure_ascii=False,separators=(',',':'))+');\n')
print(json.dumps({k:{i:x[i] for i in ['sourceTransferBytes','requestedRGBA8MipPayloadEstimateBytes','maxTextureDimension','normalArmResolution']} for k,x in profiles.items()},indent=2))
print('future hypothetical blocks',compressed,'linen derivative',lnorm['sha256'],lnorm['bytes'])
