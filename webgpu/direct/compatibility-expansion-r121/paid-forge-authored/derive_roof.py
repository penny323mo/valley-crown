import zipfile,hashlib,io,json
from pathlib import Path
from PIL import Image
import numpy as np
r=Path(__file__).parent;out=r/'assets/roof';out.mkdir(exist_ok=True)
zpath=r.parent.parent/'vc-r106-prep/high-resolution-material-audit/WoodSiding012_2K-JPG.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(zpath.read_bytes())=='225b16078c8f0682b15d720abf7164463115da3ad7f7bbf67fcf02bd31c94cef'
z=zipfile.ZipFile(zpath);assert z.testzip() is None
prefix='WoodSiding012_2K-JPG_'
pins={'Color':'393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1','NormalGL':'0649be06406cd8c9b9bce048a3456569a510681afbca2b19dca1122f9aa0d01d','AmbientOcclusion':'0542944905e335fbf9205a153a21e20d19b35b332c185d58de268816a9e7e8e3','Roughness':'b19b1dea2e4295dcb133110c276bbe4455a42be12e0cbda05efb99a9bd8c286e'}
raw={k:z.read(prefix+k+'.jpg') for k in pins}
for k,b in raw.items():assert sha(b)==pins[k] and Image.open(io.BytesIO(b)).size==(2048,2048)
norm=Image.open(io.BytesIO(raw['NormalGL'])).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
n=np.asarray(norm).astype(np.float64)/127.5-1.;n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-10)
norm=Image.fromarray(np.uint8(np.clip(np.rint((n+1)*127.5),0,255)),'RGB')
ao=Image.open(io.BytesIO(raw['AmbientOcclusion'])).resize((1024,1024),Image.Resampling.LANCZOS);rough=Image.open(io.BytesIO(raw['Roughness'])).resize((1024,1024),Image.Resampling.LANCZOS)
assert ao.mode==rough.mode=='L'
arm=Image.merge('RGB',(ao,rough,Image.new('L',(1024,1024),0)))
def png(i):
 x=io.BytesIO();i.save(x,format='PNG',compress_level=9);return x.getvalue()
arm_bytes=png(arm);actual=np.asarray(Image.open(io.BytesIO(arm_bytes)));assert np.array_equal(actual[:,:,0],np.asarray(ao)) and np.array_equal(actual[:,:,1],np.asarray(rough)) and not actual[:,:,2].any()
outputs={'shingle_diff':(prefix+'Color.jpg.bin',raw['Color'],2048),'shingle_normal':(prefix+'NormalGL_r121_1k.png.bin',png(norm),1024),'shingle_arm':(prefix+'ARM_r121_1k.png.bin',arm_bytes,1024)}
rec={'schema':'vc-r121-forge-wood-shingle-map-derivative/1','official_source':'https://ambientcg.com/view?id=WoodSiding012','license':'CC0-1.0','source_archive_sha256':sha(zpath.read_bytes()),'original_2k_source_hashes':pins,'source_diffuse_original_untouched':True,'normal_downsample':'Lanczos 2048 to1024 then per-vector renormalization, lossless PNG','arm_downsample':'Lanczos each original decoded AO/roughness 2048 to1024 then lossless RGB R/G and B0 wood physically non-metal','source_full_2k_archive_retained':True,'not_a_photoscan':True,'no_upscale_or_synthetic_normal':True,'outputs':{}}
for k,(f,b,size) in outputs.items():
 (out/f).write_bytes(b);rec['outputs'][k]={'file':f,'bytes':len(b),'sha':sha(b),'size':size}
(r/'roof-source-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec['outputs'],indent=2))
