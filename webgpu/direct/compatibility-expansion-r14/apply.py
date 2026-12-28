#!/usr/bin/env python3
"""Exact R13 base; additive R14 cloud host-equivalent candidate, no public deployment."""
from pathlib import Path
import argparse,hashlib,json
import buildings,terrain,roles,placement,ui,startup
BASE='bc0f2cbebf495b5929fd175a9f934407da4f1171ccfd9c3680b6581b610d3e4d'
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
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R13 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r13-launch.js','vc-compat-expansion-r14-launch.js'),'vc-compatibility-r13-host.js','vc-compatibility-r14-host.js'),'html',ui)
 def launch(s):return transforms(once(once(s,'compatibility-expansion-r13-integrate.mjs','compatibility-expansion-r14-integrate.mjs'),'actual-r13-startup-stage','actual-r14-startup-stage'),'launch',startup)
 def integrate(s):return transforms(once(once(s,'./compatibility-expansion-r13-scene.mjs','./compatibility-expansion-r14-scene.mjs'),'./compatibility-expansion-r13-console.mjs','./compatibility-expansion-r14-console.mjs'),'integrate',placement,startup)
 def scene(s):return transforms(once(s,'./compatibility-expansion-r13-terrain.mjs','./compatibility-expansion-r14-terrain.mjs'),'scene',terrain,buildings,roles,placement,startup)
 def console(s):return transforms(s,'console',placement,ui)
 def ground(s):return transforms(s,'terrain',terrain,startup)
 def host(s):return once(once(once(s,'compatibility-expansion-r13.html','compatibility-expansion-r14.html'),'vc-compatibility-r13-host.js','vc-compatibility-r14-host.js'),'vc-r13-host-qualification/1','vc-r14-host-qualification/1')
 clone('compatibility-expansion-r13.html','compatibility-expansion-r14.html',html)
 clone('vc-compat-expansion-r13-launch.js','vc-compat-expansion-r14-launch.js',launch)
 clone('vc-compatibility-r13-host.js','vc-compatibility-r14-host.js',host)
 clone('runtime/compatibility-expansion-r13-integrate.mjs','runtime/compatibility-expansion-r14-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r13-scene.mjs','runtime/compatibility-expansion-r14-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r13-console.mjs','runtime/compatibility-expansion-r14-console.mjs',console)
 clone('runtime/compatibility-expansion-r13-terrain.mjs','runtime/compatibility-expansion-r14-terrain.mjs',ground)
 for mod in (terrain,buildings,roles,placement,ui,startup):
  for n,b in getattr(mod,"overlay",lambda p:{})(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v14',expansion_r14_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
