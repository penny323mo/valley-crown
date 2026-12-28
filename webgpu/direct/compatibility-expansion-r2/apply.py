#!/usr/bin/env python3
"""R2 additive private actual renderer overlay; never edits the base files."""
from pathlib import Path
import hashlib,json,argparse
import resources,vegetation,tactical_map,command_ui,military,construction_port
BASE='bd8155672b776b60aa2ffaacaa60cdf048dc96eaa09c113e84a19450584096bf'
def record(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('unexpected exact source: '+a[:100])
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json'
 raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R1 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):
  out[dst]=fn((p/src).read_text()).encode()
 def html(s):
  s=once(s,'vc-compat-expansion-launch.js','vc-compat-expansion-r2-launch.js')
  return once(s,'<link rel="stylesheet" href="runtime/premium-current-console.css">','<link rel="stylesheet" href="runtime/premium-current-console.css">\n<link rel="stylesheet" href="runtime/compatibility-command-r2.css">')
 def launch(s): return construction_port.transform_launch(resources.patch_launch(once(s,'compatibility-expansion-integrate.mjs','compatibility-expansion-r2-integrate.mjs')))
 def integrate(s):
  s=once(s,'./compatibility-expansion-scene.mjs','./compatibility-expansion-r2-scene.mjs')
  return once(s,'./compatibility-resource-console.mjs','./compatibility-expansion-r2-console.mjs')
 def scene(s):
  s=once(s,'./compatibility-expansion-terrain.mjs','./compatibility-expansion-r2-terrain.mjs')
  return construction_port.transform_scene(military.transform(vegetation.patch_scene(resources.patch_scene(s))))
 def console(s):return tactical_map.transform(command_ui.transform(s))
 clone('compatibility-expansion.html','compatibility-expansion-r2.html',html)
 clone('vc-compat-expansion-launch.js','vc-compat-expansion-r2-launch.js',launch)
 clone('runtime/compatibility-expansion-integrate.mjs','runtime/compatibility-expansion-r2-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-scene.mjs','runtime/compatibility-expansion-r2-scene.mjs',scene)
 clone('runtime/compatibility-expansion-terrain.mjs','runtime/compatibility-expansion-r2-terrain.mjs',vegetation.patch_terrain)
 clone('runtime/compatibility-resource-console.mjs','runtime/compatibility-expansion-r2-console.mjs',console)
 out['runtime/compatibility-forest-floor.mjs']=vegetation.woodland_module(p).encode()
 out.update(resources.overlay(p))
 out.update(construction_port.overlay(p))
 out["runtime/compatibility-command-r2.css"]=command_ui.stylesheet()
 for n,b in out.items():
  f=p/n
  if f.exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-expansion-research-v2',expansion_r2_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
