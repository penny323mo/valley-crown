from pathlib import Path
from PIL import Image
import hashlib,json,numpy as np
d=Path(__file__).parent
rows=[]
for band,source,prefix,author,physical in [('clay','clay_roof_tiles_02','official','Amal Kumar',2.5),('dressed','medieval_blocks_03','dressed-official','Rob Tuytel',2.0)]:
 j=json.loads((d/(prefix+'-files.json')).read_text());info=json.loads((d/(prefix+'-info.json')).read_text())
 assert info['dimensions']==[int(physical*1000)]*2 and info['authors'].get(author)
 for role,key in [('diff','Diffuse'),('normal','nor_gl'),('arm','arm')]:
  r=j[key]['2k']['jpg'];p=d/'official-2k'/r['url'].split('/')[-1];raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest()
  assert len(raw)==r['size'] and hashlib.md5(raw).hexdigest()==r['md5'] and Image.open(p).size==(2048,2048)
  item={'band':band,'role':role,'original_url':r['url'],'author':author,'license':'CC0-1.0','page':'https://polyhaven.com/a/'+source,'original_file':p.name,'original_bytes':len(raw),'original_md5':r['md5'],'original_sha256':sha,'original_size':[2048,2048],'physical_repeat_m':physical}
  if role=='diff':
   item.update(file=p.name,bytes=len(raw),sha256=sha,size=2048,derived=False,runtime_rotate_cw90=(band=='clay'))
  else:
   im=Image.open(p).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
   if role=='normal':
    v=np.asarray(im,dtype=np.float32)/127.5-1
    n=np.linalg.norm(v,axis=2,keepdims=True);v=v/np.maximum(n,1e-6);v[n[:,:,0]<1e-6]=[0,0,1]
    if band=='clay':
     # New texture UV (u',v') samples original (v',1-u'). In tangent
     # coordinates vector (nx,ny,nz) -> (-ny,nx,nz), then rotate pixels CW.
     x=v[:,:,0].copy();v[:,:,0]=-v[:,:,1];v[:,:,1]=x
    im=Image.fromarray(np.clip(np.rint((v+1)*127.5),0,255).astype(np.uint8),'RGB')
   if band=='clay':im=im.transpose(Image.Transpose.ROTATE_270)
   fname=p.stem.replace('_2k','_r82_cw90_1k' if band=='clay' else '_r82_1k')+'.jpg';q=d/'derived-1k'/fname
   im.save(q,'JPEG',quality=96,subsampling=0,optimize=True)
   assert Image.open(q).size==(1024,1024)
   data=q.read_bytes();item.update(file=q.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),size=1024,derived=True,runtime_rotate_cw90=False,derivation='Lanczos 2K to 1K; normal vectors renormalized' + ('; tangent XY=(-Y,X), CW90 pixel rotate' if band=='clay' and role=='normal' else '; CW90 pixel rotate' if band=='clay' else '') if role=='normal' else 'Lanczos channelwise ARM 2K to 1K'+('; CW90 pixel rotate' if band=='clay' else ''))
  rows.append(item)
(d/'exact-map-manifest.json').write_text(json.dumps({'schema':'vc-r82-native-architecture-map-source/1','assets':rows,'source_bytes':sum(r['original_bytes'] for r in rows),'balanced_bytes':sum(r['bytes'] for r in rows),'actual_runtime':False},indent=2)+'\n')
for r in rows:print(r['band'],r['role'],r['file'],r['bytes'],r['sha256'])
