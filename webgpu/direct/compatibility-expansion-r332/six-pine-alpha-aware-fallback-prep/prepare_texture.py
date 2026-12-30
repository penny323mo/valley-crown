from pathlib import Path
import json,hashlib,zstandard
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt
B=Path('vc-r329-integrated-private-source/project');O=Path('vc-r332-six-pine-alpha-aware-fallback-prep/project/art/native-r82-environment')
src=B/'art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4'
a=np.array(Image.open(src).convert('RGBA'));h,w=a.shape[:2];assert (w,h)==(836,1708)
alpha=a[:,:,3];zero=alpha==0;target=np.mean(alpha>=49)
assert np.mean(np.max(a[zero,:3],axis=1)<20)>.999
def fill(x):
 m=x[:,:,3]==0
 if m.all() or not m.any():return x
 _,indices=distance_transform_edt(m,return_indices=True)
 x[m,:3]=x[indices[0][m],indices[1][m],:3]
 return x
top=fill(a.copy());assert np.array_equal(top[:,:,3],alpha) and np.array_equal(top[~zero],a[~zero])
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
def byte(x):return np.clip(np.rint(x*255),0,255).astype(np.uint8)
def fbox(x,sz):return np.array(Image.fromarray(x.astype(np.float32),mode='F').resize(sz,Image.Resampling.BOX))
rgb=linear(a[:,:,:3]/255);op=alpha/255
premul=rgb*op[:,:,None];levels=[top];metrics=[];wh=(w,h)
# compare naive original independent RGB/alpha box to the exact same
# dimensions; no claim it is measured Godot runtime mip selection.
while True:
 if len(levels)>1:cur=levels[-1]
 else:cur=top
 n=np.array(Image.fromarray(a).resize(wh,Image.Resampling.NEAREST)) if wh==(w,h) else np.stack([byte(fbox(a[:,:,i]/255,wh)) for i in range(4)],axis=2)
 def m(x):
  cut=x[:,:,3]>=49;return {'coverage':float(cut.mean()),'visible_mean_rgb':[float(y) for y in x[cut,:3].mean(0)] if cut.any() else [],'visible_dark_rgb_fraction':float(np.mean(np.max(x[cut,:3],axis=1)<35)) if cut.any() else 0.}
 metrics.append({'dimensions':wh,'candidate':m(cur),'old_naive_box_reference':m(n),'candidate_alpha_scale':1. if len(levels)==1 else scale})
 if wh==(1,1):break
 wh=(max(1,wh[0]//2),max(1,wh[1]//2))
 al=fbox(op,wh);pr=np.stack([fbox(premul[:,:,i],wh) for i in range(3)],axis=2)
 rgb2=pr/np.maximum(al[:,:,None],1e-12);rgb2[al<=0]=0
 # Choose a bounded alpha multiplier with closest coverage to the exact
 # source. Zero alphas stay zero and no top pixel is altered.
 vals=np.sort(al[al>0].ravel())
 scale=1.
 if vals.size:
  count=max(1,min(vals.size,round(target*al.size)))
  ideal=(48.5/255)/max(float(vals[-count]),1e-8)
  candidates=[.5,1.,4.,max(.5,min(4.,ideal*(1-1e-6))),max(.5,min(4.,ideal*(1+1e-6)))]
  scale=min(candidates,key=lambda z:(abs(np.mean(byte(al*z)>=49)-target),abs(z-1)))
 out=np.concatenate([byte(srgb(rgb2)),byte(al*scale)[:,:,None]],axis=2);out=fill(out)
 assert np.all(out[al<=0,3]==0)
 levels.append(out)
raw=b''.join(x.tobytes() for x in levels);z=zstandard.ZstdCompressor(level=12).compress(raw)
assert zstandard.ZstdDecompressor().decompress(z)==raw
path=O/'r332-pine-4k-crop-alpha-aware-full-mips.bin';path.write_bytes(z)
r={'schema':'vc-r332-native-exact-pine-alpha-aware-derivative/1','original':{'path':str(src.relative_to(B)),'sha256':sha(src.read_bytes()),'actual_pixels':[w,h],'original_full_texture':'Poly Haven pine_tree_01 CC0 4096 source crop at native pixels, not rescaled 2K','source_url':'https://polyhaven.com/a/pine_tree_01','license':'https://polyhaven.com/license'},'method':'Top visible RGBA and every original alpha byte unchanged. Only alpha0 RGB bleed from nearest real source texel. Premultiplied linear-light box lower mip RGB with independent bounded .5..4 coverage alpha scale at existing cutoff .19 / byte49; source-zero lower alpha never manufactured. No resize of top or new geometry, no AI or fake HD; lower mip reductions only.','source_top_sha256':sha(a.tobytes()),'candidate_top_sha256':sha(top.tobytes()),'top_alpha_sha256':sha(alpha.tobytes()),'actual_source_alpha_zero_pixels':int(zero.sum()),'actual_source_alpha_zero_near_black_fraction':float(np.mean(np.max(a[zero,:3],axis=1)<20)),'source_top_alpha_coverage_at_existing_49':float(target),'actual_top_visible_rgba_unchanged':True,'actual_top_alpha_unchanged':True,'source_file':path.name,'compressed_sha256':sha(z),'compressed_bytes':len(z),'raw_sha256':sha(raw),'raw_bytes':len(raw),'lower_mip_count':len(levels)-1,'per_level_metrics':metrics,'actual_runtime_raster_verified':False}
(O/'R332-PINE-ALPHA-MIP-PROVENANCE.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:r[k] for k in ['compressed_sha256','compressed_bytes','raw_sha256','raw_bytes','lower_mip_count','actual_source_alpha_zero_pixels','source_top_alpha_coverage_at_existing_49']},indent=2))
for x in metrics[2:8]:print(x)
