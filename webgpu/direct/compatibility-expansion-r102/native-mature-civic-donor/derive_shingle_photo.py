from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np,hashlib,json
p=Path(__file__).parent;raw=p/'cedar-shingles-original.jpg';assert hashlib.sha256(raw.read_bytes()).hexdigest()=='275ac6e41e23664fa1eb93d166df637053db1758a5a8becd7b2ddbeb0f7c34c1'
im=Image.open(raw).convert('RGB');assert im.size==(4032,3024)
# 2480 original pixels square covers three overlapping cedar courses;
# downsample, never upscale. Neutralize uneven coarse illumination.
crop=(720,0,3200,2480); a=np.asarray(im.crop(crop).resize((2048,2048),Image.Resampling.LANCZOS),dtype=np.float32)
blur=np.asarray(Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(150)),dtype=np.float32)
mean=blur.mean((0,1),keepdims=True); a=np.clip(a-0.43*(blur-mean),0,255)
# Symmetric low-width edge overlap preserves internal real photographed
# shingles, no cloned AI grains. Edge continuity exact at both axes.
for axis in (0,1):
 b=a.swapaxes(0,axis).copy();n=80
 for k in range(n):
  w=.5*(1.-k/(n-1))**2
  left,right=b[k].copy(),b[-1-k].copy()
  b[k]=left*(1-w)+right*w;b[-1-k]=right*(1-w)+left*w
 a=b.swapaxes(0,axis)
z=np.asarray(np.clip(np.rint(a),0,255),dtype=np.uint8);assert np.max(abs(z[0].astype(int)-z[-1]))==0 and np.max(abs(z[:,0].astype(int)-z[:,-1]))==0
dst=p/'art/native-r102-civic/cedar-shingle-photo-diff-2048.png.bin';Image.fromarray(z).save(dst,format='PNG',optimize=True)
r={'source_page':'https://commons.wikimedia.org/wiki/File:Weathered_western_red_cedar_shingles.jpg','original_url':'https://upload.wikimedia.org/wikipedia/commons/2/29/Weathered_western_red_cedar_shingles.jpg','author':'Mike Trask','license':'CC-BY-SA-4.0','license_url':'https://creativecommons.org/licenses/by-sa/4.0/','original_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'original_dims':[4032,3024],'source_crop':crop,'no_upscale':True,'source_photo_cedar_cladding_not_roof_scan':True,'output':{'file':dst.name,'bytes':dst.stat().st_size,'sha':hashlib.sha256(dst.read_bytes()).hexdigest(),'size':2048},'derivative':'crop; downsample; low frequency illumination correction; 80px periodic edge blend','normal_arm':'none: matching physically calibrated high-resolution source not obtained; no invented normal map','release_hold':True}
(p/'shingle-map-pin.json').write_text(json.dumps(r,indent=2)+'\n')
Image.fromarray(z).resize((600,600),Image.Resampling.LANCZOS).save(p/'shingle-derivative-preview.jpg')
