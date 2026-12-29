#!/usr/bin/env python3
"""Exact R22 base; additive R23 cloud host-equivalent candidate, no public deployment."""
from pathlib import Path
import argparse,hashlib,json
import buildings,terrain,roles,placement,ui,startup
BASE='6c02b019d6af863161f21a3bfc0f9e7669acb47ebc1c95b6614534c34ff88751'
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
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R22 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r22-launch.js','vc-compat-expansion-r23-launch.js'),'vc-compatibility-r22-host.js','vc-compatibility-r23-host.js'),'html',ui)
 def launch(s):return transforms(once(once(s,'compatibility-expansion-r22-integrate.mjs','compatibility-expansion-r23-integrate.mjs'),'actual-r22-startup-stage','actual-r23-startup-stage'),'launch',startup)
 def integrate(s):return transforms(once(once(s,'./compatibility-expansion-r22-scene.mjs','./compatibility-expansion-r23-scene.mjs'),'./compatibility-expansion-r22-console.mjs','./compatibility-expansion-r23-console.mjs'),'integrate',placement,startup)
 def scene(s):return transforms(once(s,'./compatibility-expansion-r22-terrain.mjs','./compatibility-expansion-r23-terrain.mjs'),'scene',terrain,buildings,roles,placement,startup)
 def console(s):return transforms(s,'console',placement,ui)
 def ground(s):return transforms(s,'terrain',terrain,startup)
 def host(s):return once(once(once(s,'compatibility-expansion-r22.html','compatibility-expansion-r23.html'),'vc-compatibility-r22-host.js','vc-compatibility-r23-host.js'),'vc-r22-host-qualification/1','vc-r23-host-qualification/1')
 clone('compatibility-expansion-r22.html','compatibility-expansion-r23.html',html)
 clone('vc-compat-expansion-r22-launch.js','vc-compat-expansion-r23-launch.js',launch)
 clone('vc-compatibility-r22-host.js','vc-compatibility-r23-host.js',host)
 clone('runtime/compatibility-expansion-r22-integrate.mjs','runtime/compatibility-expansion-r23-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r22-scene.mjs','runtime/compatibility-expansion-r23-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r22-console.mjs','runtime/compatibility-expansion-r23-console.mjs',console)
 clone('runtime/compatibility-expansion-r22-terrain.mjs','runtime/compatibility-expansion-r23-terrain.mjs',ground)
 for mod in (terrain,buildings,roles,placement,ui,startup):
  for n,b in getattr(mod,"overlay",lambda p:{})(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v23',expansion_r23_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
