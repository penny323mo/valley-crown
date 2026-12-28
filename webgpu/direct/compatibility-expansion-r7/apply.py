#!/usr/bin/env python3
"""Exact R6 base; additive R7 cloud host-equivalent candidate (no public deployment)."""
from pathlib import Path
import argparse,hashlib,json
import settlement,terrain,units,maps,workers,campaign
BASE='c0af5940b3b03f40b8a9a451e50a83eae5072637fd79c2d005dd427e0d871ac2'
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a)
 return s.replace(a,b,1)
def transforms(s,kind,*mods):
 for mod in mods:
  f=getattr(mod,'transform_'+kind,None)
  if f:s=f(s)
 return s
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R6 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r6-launch.js','vc-compat-expansion-r7-launch.js'),'vc-compatibility-r6-host.js','vc-compatibility-r7-host.js'),'html',workers,campaign)
 def launch(s):return transforms(once(s,'compatibility-expansion-r6-integrate.mjs','compatibility-expansion-r7-integrate.mjs'),'launch',maps,workers,campaign)
 def integrate(s):return once(once(s,'./compatibility-expansion-r6-scene.mjs','./compatibility-expansion-r7-scene.mjs'),'./compatibility-expansion-r6-console.mjs','./compatibility-expansion-r7-console.mjs')
 def scene(s):return transforms(once(s,'./compatibility-expansion-r6-terrain.mjs','./compatibility-expansion-r7-terrain.mjs'),'scene',maps,terrain,settlement,units)
 def console(s):return transforms(s,'console',maps,workers,campaign)
 def ground(s):return transforms(s,'terrain',maps,terrain)
 def host(s):return once(once(once(s,'compatibility-expansion-r6.html','compatibility-expansion-r7.html'),'vc-compatibility-r6-host.js','vc-compatibility-r7-host.js'),'vc-r6-host-qualification/1','vc-r7-host-qualification/1')
 clone('compatibility-expansion-r6.html','compatibility-expansion-r7.html',html)
 clone('vc-compat-expansion-r6-launch.js','vc-compat-expansion-r7-launch.js',launch)
 clone('vc-compatibility-r6-host.js','vc-compatibility-r7-host.js',host)
 clone('runtime/compatibility-expansion-r6-integrate.mjs','runtime/compatibility-expansion-r7-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r6-scene.mjs','runtime/compatibility-expansion-r7-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r6-console.mjs','runtime/compatibility-expansion-r7-console.mjs',console)
 clone('runtime/compatibility-expansion-r6-terrain.mjs','runtime/compatibility-expansion-r7-terrain.mjs',ground)
 for mod in (maps,terrain,settlement,units,workers,campaign):
  for n,b in mod.overlay(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v7',expansion_r7_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
