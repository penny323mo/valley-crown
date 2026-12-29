#!/usr/bin/env python3
"""Exact R19 base; additive R20 cloud host-equivalent candidate, no public deployment."""
from pathlib import Path
import argparse,hashlib,json
import buildings,terrain,roles,placement,ui,startup
BASE='80426c17d91c43b8491038c9ad760f40431837e27ebda8d717ec93095ecab077'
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
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R19 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r19-launch.js','vc-compat-expansion-r20-launch.js'),'vc-compatibility-r19-host.js','vc-compatibility-r20-host.js'),'html',ui)
 def launch(s):return transforms(once(once(s,'compatibility-expansion-r19-integrate.mjs','compatibility-expansion-r20-integrate.mjs'),'actual-r19-startup-stage','actual-r20-startup-stage'),'launch',startup)
 def integrate(s):return transforms(once(once(s,'./compatibility-expansion-r19-scene.mjs','./compatibility-expansion-r20-scene.mjs'),'./compatibility-expansion-r19-console.mjs','./compatibility-expansion-r20-console.mjs'),'integrate',placement,startup)
 def scene(s):return transforms(once(s,'./compatibility-expansion-r19-terrain.mjs','./compatibility-expansion-r20-terrain.mjs'),'scene',terrain,buildings,roles,placement,startup)
 def console(s):return transforms(s,'console',placement,ui)
 def ground(s):return transforms(s,'terrain',terrain,startup)
 def host(s):return once(once(once(s,'compatibility-expansion-r19.html','compatibility-expansion-r20.html'),'vc-compatibility-r19-host.js','vc-compatibility-r20-host.js'),'vc-r19-host-qualification/1','vc-r20-host-qualification/1')
 clone('compatibility-expansion-r19.html','compatibility-expansion-r20.html',html)
 clone('vc-compat-expansion-r19-launch.js','vc-compat-expansion-r20-launch.js',launch)
 clone('vc-compatibility-r19-host.js','vc-compatibility-r20-host.js',host)
 clone('runtime/compatibility-expansion-r19-integrate.mjs','runtime/compatibility-expansion-r20-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r19-scene.mjs','runtime/compatibility-expansion-r20-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r19-console.mjs','runtime/compatibility-expansion-r20-console.mjs',console)
 clone('runtime/compatibility-expansion-r19-terrain.mjs','runtime/compatibility-expansion-r20-terrain.mjs',ground)
 for mod in (terrain,buildings,roles,placement,ui,startup):
  for n,b in getattr(mod,"overlay",lambda p:{})(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v20',expansion_r20_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
