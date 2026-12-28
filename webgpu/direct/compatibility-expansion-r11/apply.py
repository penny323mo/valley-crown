#!/usr/bin/env python3
"""Exact R10 base; additive R11 cloud host-equivalent candidate, no public deployment."""
from pathlib import Path
import argparse,hashlib,json
import buildings,terrain,roles,placement,ui,startup
BASE='2a517b1e778274f713b61b72dc0a84a3877832a85ea0a8d98d2a01bd720c87f8'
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
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R10 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r10-launch.js','vc-compat-expansion-r11-launch.js'),'vc-compatibility-r10-host.js','vc-compatibility-r11-host.js'),'html',ui)
 def launch(s):return transforms(once(once(s,'compatibility-expansion-r10-integrate.mjs','compatibility-expansion-r11-integrate.mjs'),'actual-r10-startup-stage','actual-r11-startup-stage'),'launch',startup)
 def integrate(s):return transforms(once(once(s,'./compatibility-expansion-r10-scene.mjs','./compatibility-expansion-r11-scene.mjs'),'./compatibility-expansion-r10-console.mjs','./compatibility-expansion-r11-console.mjs'),'integrate',placement,startup)
 def scene(s):return transforms(once(s,'./compatibility-expansion-r10-terrain.mjs','./compatibility-expansion-r11-terrain.mjs'),'scene',terrain,buildings,roles,placement,startup)
 def console(s):return transforms(s,'console',placement,ui)
 def ground(s):return transforms(s,'terrain',terrain,startup)
 def host(s):return once(once(once(s,'compatibility-expansion-r10.html','compatibility-expansion-r11.html'),'vc-compatibility-r10-host.js','vc-compatibility-r11-host.js'),'vc-r10-host-qualification/1','vc-r11-host-qualification/1')
 clone('compatibility-expansion-r10.html','compatibility-expansion-r11.html',html)
 clone('vc-compat-expansion-r10-launch.js','vc-compat-expansion-r11-launch.js',launch)
 clone('vc-compatibility-r10-host.js','vc-compatibility-r11-host.js',host)
 clone('runtime/compatibility-expansion-r10-integrate.mjs','runtime/compatibility-expansion-r11-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r10-scene.mjs','runtime/compatibility-expansion-r11-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r10-console.mjs','runtime/compatibility-expansion-r11-console.mjs',console)
 clone('runtime/compatibility-expansion-r10-terrain.mjs','runtime/compatibility-expansion-r11-terrain.mjs',ground)
 for mod in (terrain,buildings,roles,placement,ui,startup):
  for n,b in getattr(mod,"overlay",lambda p:{})(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   if n=='runtime/compatibility-forest-floor-r11.mjs':b=transforms(b.decode(),'forest_floor',startup).encode()
   out[n]=b
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v11',expansion_r11_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
