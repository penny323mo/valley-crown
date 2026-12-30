"""Generate explicit mobile-safe auxiliary maps from exact 2K originals."""
import hashlib,json,io
from pathlib import Path
from PIL import Image
import numpy as np
ROOT=Path(__file__).parent; DERIVED=ROOT/'derived-1k'; DERIVED.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'official-source-manifest.json').read_text()); pins={}
for a in manifest['assets']:
 p=ROOT/'official-2k'/Path(a['file']).name
 raw=p.read_bytes(); assert len(raw)==a['bytes'] and hashlib.sha256(raw).hexdigest()==a['sha256']
 full=dict(a,width=2048,height=2048,officialSha256=a['sha256'],sourceDimensions=[2048,2048])
 pins.setdefault(a['band']+':full',[]).append(full)
 if a['role']=='diff':
  pins.setdefault(a['band']+':balanced',[]).append(full);continue
 im=Image.open(io.BytesIO(raw)).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
 if a['role']=='normal':
  v=np.asarray(im,dtype=np.float32)/127.5-1
  n=np.linalg.norm(v,axis=2,keepdims=True);v=v/np.maximum(n,1e-6);v[n[:,:,0]<1e-6]=[0,0,1]
  im=Image.fromarray(np.clip(np.rint((v+1)*127.5),0,255).astype(np.uint8),'RGB')
 name=p.stem.replace('_2k','_r67_1k')+'.jpg'; q=DERIVED/name
 im.save(q,'JPEG',quality=96,subsampling=0,optimize=True)
 data=q.read_bytes()
 pins.setdefault(a['band']+':balanced',[]).append(dict(full,file='architecture-r67/'+name,dimensions=[1024,1024],width=1024,height=1024,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),derived=True,derivation='Lanczos; tangent normal renormalized' if a['role']=='normal' else 'Lanczos ARM channels; JPEG quality 96 4:4:4'))
for rows in pins.values():assert [p['role'] for p in rows]==['diff','normal','arm']
(ROOT/'architecture-plaster-pins-r67.mjs').write_text('export const PLASTER_PINS=Object.freeze('+json.dumps(pins,separators=(',',':'))+');\n')
(ROOT/'runtime-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
print([(k,sum(x['bytes'] for x in v),sum(round(x['width']*x['height']*4*4/3) for x in v)) for k,v in pins.items()])
