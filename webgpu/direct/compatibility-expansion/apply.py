#!/usr/bin/env python3
"""One exact isolated local castle + paid housing + garrison + meadow + unit + map overlay."""
from pathlib import Path
import argparse,hashlib,json
import house,garrison,meadow,units,map_readability
BASE='b2b8396e7f315e15392e68877faf82c2295dbd41a8e460cdc5e96ca8e50253b5'
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected anchor '+a[:90])
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json'
 # Apply the exact independently developed additive overlays in order.
 house.apply(root);garrison.apply(root)
 raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if rec(raw)['sha256']!=BASE:raise ValueError('not exact garrison base')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for f,v in files.items():
  if rec((p/f).read_bytes())!=v:raise ValueError('source mismatch '+f)
 out=map_readability.overlay(p)
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 clone('compatibility-garrison.html','compatibility-expansion.html',lambda s:once(s,'vc-compat-garrison-launch.js','vc-compat-expansion-launch.js'))
 clone('vc-compat-garrison-launch.js','vc-compat-expansion-launch.js',lambda s:once(s,'compatibility-garrison-integrate.mjs','compatibility-expansion-integrate.mjs'))
 def integrate(s):
  s=once(s,'./compatibility-garrison-scene.mjs','./compatibility-expansion-scene.mjs')
  return once(s,'./compatibility-console.mjs','./compatibility-resource-console.mjs')
 clone('runtime/compatibility-garrison-integrate.mjs','runtime/compatibility-expansion-integrate.mjs',integrate)
 def scene(s):
  s=once(s,'./compatibility-castle-terrain.mjs','./compatibility-expansion-terrain.mjs')
  return units.transform(meadow.patch_scene(s))
 clone('runtime/compatibility-garrison-scene.mjs','runtime/compatibility-expansion-scene.mjs',scene)
 clone('runtime/compatibility-castle-terrain.mjs','runtime/compatibility-expansion-terrain.mjs',meadow.patch_terrain)
 for n,b in out.items():
  f=p/n
  if f.exists():raise ValueError('existing addition '+n)
  f.write_bytes(b);files[n]=rec(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-expansion-research-v1',expansion_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'original_routes_unchanged':True,'native_unchanged':True,'scope':'4P Timber actual current-only'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':rec(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);apply(p.parse_args().root)
