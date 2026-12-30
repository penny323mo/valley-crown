"""Create deterministic 1K linear-data maps from real 2K originals. No upscaling."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
ROOT=Path(__file__).parent
src=json.loads((ROOT/'official-source-manifest.json').read_text())
derived=ROOT/'derived-1k'; derived.mkdir(exist_ok=True)
rows={}
for x in src['assets']:
 p=ROOT/x['local_file'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==x['sha256'] and len(b)==x['bytes']
 role=x['role'];color=role.endswith('_diff');sub={k:x[k] for k in ['role','source_asset','creator','official_asset','license','license_url','original_url']}
 full={'file':'hd-material-r54/'+p.name,'local_file':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':x['sha256'],'width':2048,'height':2048,'color':color,'encoding':'image/jpeg','officialSha256':x['sha256'],'sourceDimensions':[2048,2048],'derived':False,**sub}; balanced=full
 if not color:
  raw=np.asarray(Image.open(p),dtype=np.float32)/255;assert raw.shape==(2048,2048,3)
  if role.endswith('_normal'):
   v=raw*2-1;v=v.reshape(1024,2,1024,2,3).mean(axis=(1,3));norm=np.linalg.norm(v,axis=-1,keepdims=True);v=np.divide(v,norm,out=np.zeros_like(v),where=norm>1e-8);v[norm[:,:,0]<=1e-8]=[0,0,1];out=(v+1)*.5;recipe='decode OpenGL tangent vectors, equal-area 2x2 average, normalize, re-encode lossless PNG'
  elif role.endswith('_arm'):
   out=raw.reshape(1024,2,1024,2,3).mean(axis=(1,3));recipe='linear-channel area average 2x2, lossless PNG; R ambient occlusion, G roughness, B metallic'
  else:raise ValueError(role)
  encoded=np.rint(np.clip(out,0,1)*255).astype('uint8');name=p.stem.replace('_2k','_derived_1k')+'.png'; dest=derived/name;Image.fromarray(encoded).save(dest,format='PNG',optimize=True)
  rb=dest.read_bytes();assert Image.open(dest).size==(1024,1024)
  balanced={**full,'file':'hd-material-r54/'+dest.name,'local_file':str(dest.relative_to(ROOT)),'bytes':len(rb),'sha256':hashlib.sha256(rb).hexdigest(),'width':1024,'height':1024,'encoding':'image/png','derived':True,'recipe':recipe}
 rows[role]={'full':full,'balanced':balanced}
cols={'wall':['fort_wall_diff','fort_wall_normal','fort_wall_arm'],'ground':['meadow_diff','earth_diff','meadow_normal','earth_normal']}
profiles={}
for k,roles in cols.items():
 for preset in ['balanced','full']:
  pins=[rows[role][preset] for role in roles]; profiles[k+':'+preset]={'pins':pins,'bytes':sum(i['bytes'] for i in pins),'rgba8_mip_estimate_bytes':sum(round(i['width']*i['height']*4*4/3) for i in pins)}
manifest={'schema':'vc-r54-hd-original-material-source/1','scope':'Official 2K original photo-derived CC0 JPEGs plus reproducible true-resolution 1K normal/ARM derivatives; no runtime/visual claim','profiles':profiles,'original_bytes':src['total_bytes'],'total_unique_local_bytes':sum(p.stat().st_size for folder in [ROOT/'official-2k',derived] for p in folder.iterdir())}
assert manifest['total_unique_local_bytes']<80_000_000
(ROOT/'hd-source-manifest-r54.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
# Runtime module pins omit local filesystem path, retain immutable physical dimensions and source ancestry.
runtime={k:[{n:v for n,v in p.items() if n!='local_file'} for p in x['pins']] for k,x in profiles.items()}
(ROOT/'hd-runtime-pins-r54.mjs').write_text('/* Generated from exact official/derived material bytes by build_manifest.py. */\nexport const HD_RUNTIME_PINS=Object.freeze('+json.dumps(runtime,ensure_ascii=False,separators=(',',':'))+');\n')
print('official original bytes',src['total_bytes'],'all unique local bytes',manifest['total_unique_local_bytes'])
for k,x in profiles.items():print(k,x['bytes'],x['rgba8_mip_estimate_bytes'], [(p['role'],p['width']) for p in x['pins']])
