#!/usr/bin/env python3
"""Exact R26 base; additive R28 cloud host-equivalent candidate, no public deployment."""
from pathlib import Path
import argparse,hashlib,json
import render,progression,commands,construction,atlas,entry,render_low,diagnostic
BASE='e1927dde2231f4f86a9bcc84441bb489d5b83e741172d1dbca615341a17f321a'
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
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R26 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return transforms(once(once(s,'vc-compat-expansion-r26-launch.js','vc-compat-expansion-r28-launch.js'),'vc-compatibility-r26-host.js','vc-compatibility-r28-host.js'),'html',progression,commands,construction,atlas,entry)
 def launch(s):return transforms(once(once(s,'compatibility-expansion-r26-integrate.mjs','compatibility-expansion-r28-integrate.mjs'),'actual-r26-startup-stage','actual-r28-startup-stage'),'launch',render,entry,diagnostic)
 def integrate(s):return transforms(once(once(s,'./compatibility-expansion-r26-scene.mjs','./compatibility-expansion-r28-scene.mjs'),'./compatibility-expansion-r26-console.mjs','./compatibility-expansion-r28-console.mjs'),'integrate',render)
 def scene(s):return transforms(once(s,'./compatibility-expansion-r26-terrain.mjs','./compatibility-expansion-r28-terrain.mjs'),'scene',render,render_low)
 def console(s):return transforms(s,'console',construction,commands,progression,atlas)
 def ground(s):return transforms(s,'terrain',render)
 def host(s):return once(once(once(s,'compatibility-expansion-r26.html','compatibility-expansion-r28.html'),'vc-compatibility-r26-host.js','vc-compatibility-r28-host.js'),'vc-r26-host-qualification/1','vc-r28-host-qualification/1')
 clone('compatibility-expansion-r26.html','compatibility-expansion-r28.html',html)
 clone('vc-compat-expansion-r26-launch.js','vc-compat-expansion-r28-launch.js',launch)
 clone('vc-compatibility-r26-host.js','vc-compatibility-r28-host.js',host)
 clone('runtime/compatibility-expansion-r26-integrate.mjs','runtime/compatibility-expansion-r28-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r26-scene.mjs','runtime/compatibility-expansion-r28-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r26-console.mjs','runtime/compatibility-expansion-r28-console.mjs',console)
 clone('runtime/compatibility-expansion-r26-terrain.mjs','runtime/compatibility-expansion-r28-terrain.mjs',ground)
 for mod in (render,progression,commands,construction,atlas,entry):
  for n,b in getattr(mod,"overlay",lambda p:{})(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 # R28b derives its new low-cost daylight from the exact R28 output.
 out['runtime/compatibility-software-quality-r28b.mjs']=render_low.QUALITY.encode()
 out['runtime/compatibility-daylight-r28b.mjs']=render_low.daylight(out['runtime/compatibility-daylight-r28.mjs'].decode()).encode()
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v28',expansion_r28_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; 2/6 geometry source adapters not qualified; no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
