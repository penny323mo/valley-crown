#!/usr/bin/env python3
"""Exact R4 base additive unpublished R5 cloud candidate; prior routes untouched."""
from pathlib import Path
import hashlib,json,argparse
import controls,houses,horizon,campaign,roster,resources
BASE='ca10851e55e0d9cbd8c75c557e1d6f04db334ae8b6cc10bebe70722dcff893ca'
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a)
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R4 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):return campaign.transform_html(once(s,'vc-compat-expansion-r4-launch.js','vc-compat-expansion-r5-launch.js'))
 def launch(s):return once(s,'compatibility-expansion-r4-integrate.mjs','compatibility-expansion-r5-integrate.mjs')
 def integrate(s):return once(once(s,'./compatibility-expansion-r4-scene.mjs','./compatibility-expansion-r5-scene.mjs'),'./compatibility-expansion-r4-console.mjs','./compatibility-expansion-r5-console.mjs')
 def scene(s):return resources.transform_scene(horizon.transform_scene(houses.transform_scene(once(s,'./compatibility-expansion-r4-terrain.mjs','./compatibility-expansion-r5-terrain.mjs'))))
 def console(s):return roster.transform_console(campaign.transform_console(controls.transform_console(s)))
 def terrain(s):return s
 clone('compatibility-expansion-r4.html','compatibility-expansion-r5.html',html)
 clone('vc-compat-expansion-r4-launch.js','vc-compat-expansion-r5-launch.js',launch)
 clone('runtime/compatibility-expansion-r4-integrate.mjs','runtime/compatibility-expansion-r5-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r4-scene.mjs','runtime/compatibility-expansion-r5-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r4-console.mjs','runtime/compatibility-expansion-r5-console.mjs',console)
 clone('runtime/compatibility-expansion-r4-terrain.mjs','runtime/compatibility-expansion-r5-terrain.mjs',terrain)
 out.update(controls.overlay(p));out.update(houses.overlay(p));out.update(horizon.overlay(p));out.update(campaign.overlay(p));out.update(roster.overlay(p));out.update(resources.overlay(p))
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-expansion-research-v5',expansion_r5_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
