#!/usr/bin/env python3
"""Derive alpha-coverage-preserving RGBA mip chains from exact authored GLB images.
Only source asset processing, no rendering, hidden-world geometry or upscaling.
"""
from pathlib import Path
import hashlib,struct,json,io
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
ROOT=Path('/workspace/scratch/539b1a9434de')
OUT=Path(__file__).resolve().parent/'art/native-r96-forest'
SOURCES={
 'pine':(OUT/'tevy-scots-pine-lod1-standard.glb','db1f0e6a2e9dd04f37887f444aa2f94a7f815ac7da3230914f32bcb0ab5e6b07','pine_needles_color_1024',1024),
 'spruce':(OUT/'tevy-norway-spruce-lod1-standard.glb','2db9348a0eedf550fe8ed60bda8eeb54f40a048a13cff61ae682fed63fb2fbcd','spruce_needles_color_1024',1024),
 'beech':(OUT/'tevy-european-beech-lod2-standard.glb','3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f','beech_leaves_color_512',512)}
CUT=.42
def sha(b):return hashlib.sha256(b).hexdigest()
def src_image(path,pin,name):
 raw=path.read_bytes();assert sha(raw)==pin
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);start=20+n+8
 rows=[x for x in g['images'] if x.get('name')==name];assert len(rows)==1
 v=g['bufferViews'][rows[0]['bufferView']];b=raw[start+v['byteOffset']:start+v['byteOffset']+v['byteLength']]
 return b,np.array(Image.open(io.BytesIO(b)).convert('RGBA'))
def srgb_to_lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def lin_to_srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0.)**(1/2.4)-.055)
def byte(x):return np.clip(np.rint(x*255),0,255).astype(np.uint8)
def scaled_alpha(a,target):
 # Quantization-aware (byte cutoff ceil(.32*255)=82). Only positive
 # genuine coverage can survive; never fill a fully transparent texel.
 cutoff=int(np.ceil(CUT*255))
 possible=[1.,.5,4.]
 pos=np.unique(a[a>0])
 for x in pos:
  step=(cutoff-.5)/255/x
  if .5<=step<=4:
   possible += [max(.5,step-1e-8),min(4.,step+1e-8)]
 # Small cumulative coverage lookup avoids O(pixels^2).
 sorted_a=np.sort(a.ravel());n=a.size;desired=target*n
 def count(scale):return n-int(np.searchsorted(sorted_a,(cutoff-.5)/255/scale,side='left'))
 scale=min(possible,key=lambda k:(abs(count(k)-desired),abs(k-1)))
 result=byte(np.clip(a*scale,0,1));result[a==0]=0
 return scale,result
receipt={}
for name,(path,pin,imname,dim) in SOURCES.items():
 png,im=src_image(path,pin,imname);assert im.shape==(dim,dim,4)
 alpha=im[:,:,3].astype(float)/255
 color=srgb_to_lin(im[:,:,:3].astype(float)/255);premult=color*alpha[:,:,None]
 target=float(np.mean(im[:,:,3]>=int(np.ceil(CUT*255))))
 base=im.copy()
 # Fill only RGB of fully transparent top-mip texels from nearest
 # genuinely covered source pixel. Original visible RGBA unchanged.
 nearest=distance_transform_edt(alpha==0,return_distances=False,return_indices=True)
 clear=alpha==0;base[clear,:3]=im[nearest[0][clear],nearest[1][clear],:3]
 assert np.array_equal(base[:,:,3],im[:,:,3]) and np.array_equal(base[~clear],im[~clear])
 levels=[base.tobytes()];metrics=[{'width':dim,'coverage_new_cutoff':target,'coverage_original_cutoff':float(np.mean(im[:,:,3]>=128)),'alpha_mean':float(alpha.mean()),'scale':1.,'visible_top_rgba_unchanged':True}]
 for mip in range(1,dim.bit_length()):
  f=2**mip;size=dim//f
  a=alpha.reshape(size,f,size,f).mean(axis=(1,3))
  p=premult.reshape(size,f,size,f,3).mean(axis=(1,3))
  rgb=np.zeros_like(p);valid=a>0
  rgb[valid]=p[valid]/a[valid,None]
  if np.any(valid) and np.any(~valid):
   near=distance_transform_edt(~valid,return_distances=False,return_indices=True)
   rgb[~valid]=rgb[near[0][~valid],near[1][~valid]]
  scale,new_a=scaled_alpha(a,target)
  rgba=np.concatenate([byte(np.clip(lin_to_srgb(rgb),0,1)),new_a[:,:,None]],axis=-1)
  assert not np.any((a==0)&(new_a!=0))
  levels.append(rgba.tobytes())
  metrics.append({'width':size,'coverage_new_cutoff':float(np.mean(new_a>=int(np.ceil(CUT*255)))),'coverage_original_box_cutoff':float(np.mean(byte(a)>=128)),'coverage_unscaled_new_cutoff':float(np.mean(byte(a)>=int(np.ceil(CUT*255)))),'alpha_mean':float(new_a.mean()/255),'scale':scale})
 blob=b''.join(levels);assert len(blob)==sum((dim//2**m)**2*4 for m in range(dim.bit_length()))
 nameout=name+'-leaf-rgba8-full-mips.bin';(OUT/nameout).write_bytes(blob)
 receipt[name]={'glb_source_sha256':pin,'image_name':imname,'original_embedded_png_sha256':sha(png),'original_image_pixels':[dim,dim],'raw_output':{'name':nameout,'sha256':sha(blob),'bytes':len(blob),'format':f'RGBA8 full mip chain {dim}..1'},'new_alpha_scissor_cutoff':CUT,'source_authored_original_cutoff':.5,'method':'original visible RGBA unchanged top mip; transparent RGB nearest donor fill only; premultiplied linear-color box filtering lower levels, per-level alpha scaling bounded .5..4 to match original target coverage, zero alpha never manufactured','metrics':metrics,'actual_gpu':False}
(OUT/'LEAF-MIP-PROVENANCE.json').write_text(json.dumps({'schema':'vc-r96-authentic-alpha-coverage-preserving-mips/1','source':receipt,'no_upscale':True,'actual_render':False,'source_only':True},indent=2,sort_keys=True)+'\n')
for n,v in receipt.items():
 print(n,v['raw_output'])
 for m in v['metrics']:
  if m['width'] in [512,32,16,8,4]:print(m)
