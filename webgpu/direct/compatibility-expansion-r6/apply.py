#!/usr/bin/env python3
"""Exact R5 base; additive R6 host-equivalent candidate. No public deployment."""
from pathlib import Path
import argparse,hashlib,json
import controls,landscape,maps,buildings,strategy,host
BASE='b3fcefc28f265eab8da2ad44822e48ddcc1a559941551a759cc2cc1c1fcf8af8'
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a)
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R5 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return strategy.transform_html(once(s,'vc-compat-expansion-r5-launch.js','vc-compat-expansion-r6-launch.js'))
 def launch(s):return once(s,'compatibility-expansion-r5-integrate.mjs','compatibility-expansion-r6-integrate.mjs')
 def integrate(s):return once(once(s,'./compatibility-expansion-r5-scene.mjs','./compatibility-expansion-r6-scene.mjs'),'./compatibility-expansion-r5-console.mjs','./compatibility-expansion-r6-console.mjs')
 def scene(s):return buildings.transform_scene(landscape.transform_scene(once(s,'./compatibility-expansion-r5-terrain.mjs','./compatibility-expansion-r6-terrain.mjs')))
 def console(s):return strategy.transform_console(maps.transform_console(controls.transform_console(s)))
 def terrain(s):return landscape.transform_terrain(s)
 clone('compatibility-expansion-r5.html','compatibility-expansion-r6.html',html)
 clone('vc-compat-expansion-r5-launch.js','vc-compat-expansion-r6-launch.js',launch)
 clone('runtime/compatibility-expansion-r5-integrate.mjs','runtime/compatibility-expansion-r6-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r5-scene.mjs','runtime/compatibility-expansion-r6-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r5-console.mjs','runtime/compatibility-expansion-r6-console.mjs',console)
 clone('runtime/compatibility-expansion-r5-terrain.mjs','runtime/compatibility-expansion-r6-terrain.mjs',terrain)
 for mod in (controls,landscape,maps,buildings,strategy):
  for n,b in mod.overlay(p).items():
   if n in out:raise ValueError('duplicate overlay '+n)
   out[n]=b
 host.integrate_overlay(p,out)
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-research-v6',expansion_r6_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only; local HTTPS qualification, no public host admission'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
