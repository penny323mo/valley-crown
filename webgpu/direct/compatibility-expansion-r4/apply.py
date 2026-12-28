#!/usr/bin/env python3
"""Exact R3 base additive private R4 overlay; prior package routes untouched."""
from pathlib import Path
import hashlib,json,argparse
import town,forces,strategy,hud,economy,landscape
BASE='42e4cd99c15816afb1302acc17a1f3738bb2c33879c8631a54076e0f94883934'
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a)
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R3 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return hud.transform_html(economy.transform_html(once(s,'vc-compat-expansion-r3-launch.js','vc-compat-expansion-r4-launch.js')))
 def launch(s):return once(s,'compatibility-expansion-r3-integrate.mjs','compatibility-expansion-r4-integrate.mjs')
 def integrate(s):return once(once(s,'./compatibility-expansion-r3-scene.mjs','./compatibility-expansion-r4-scene.mjs'),'./compatibility-expansion-r3-console.mjs','./compatibility-expansion-r4-console.mjs')
 def scene(s):return forces.transform(town.transform_scene(landscape.transform_scene(once(s,'./compatibility-expansion-r3-terrain.mjs','./compatibility-expansion-r4-terrain.mjs'))))
 def console(s):return economy.transform_console(strategy.transform_console(s))
 def terrain(s):return landscape.transform_terrain(s)
 clone('compatibility-expansion-r3.html','compatibility-expansion-r4.html',html)
 clone('vc-compat-expansion-r3-launch.js','vc-compat-expansion-r4-launch.js',launch)
 clone('runtime/compatibility-expansion-r3-integrate.mjs','runtime/compatibility-expansion-r4-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r3-scene.mjs','runtime/compatibility-expansion-r4-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r3-console.mjs','runtime/compatibility-expansion-r4-console.mjs',console)
 clone('runtime/compatibility-expansion-r3-terrain.mjs','runtime/compatibility-expansion-r4-terrain.mjs',terrain)
 out.update(town.overlay(p));out.update(forces.overlay(p));out.update(strategy.overlay(p));out.update(hud.overlay(p));out.update(economy.overlay(p));out.update(landscape.overlay(p))
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-expansion-research-v4',expansion_r4_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
