#!/usr/bin/env python3
"""Exact R2 base additive cloud-only R3 overlay; no native or prior route changes."""
from pathlib import Path
import hashlib,json,argparse
import architecture,touch,map_support,ui,characters,terrain as terrain_art
BASE='7b0555170d6ae3b12be4de5b8bd1e05f5927fb51d4a2e67147ba7e634848002c'
def record(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected exact source '+a)
 return s.replace(a,b,1)
def apply(root):
 root=Path(root);p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes();m=json.loads(raw);files=m['files']
 if record(raw)['sha256']!=BASE:raise ValueError('require exact R2 manifest')
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for path,rec in files.items():
  if record((p/path).read_bytes())!=rec:raise ValueError('source mismatch '+path)
 out={}
 def clone(src,dst,fn):out[dst]=fn((p/src).read_text()).encode()
 def html(s):
  s=once(s,'vc-compat-expansion-r2-launch.js','vc-compat-expansion-r3-launch.js')
  return ui.transform_html(once(once(s,'href="index.icon.png"','href="vc-r3-icon-128.png"'),'href="index.apple-touch-icon.png"','href="vc-r3-icon-180.png"'))
 def launch(s):return architecture.transform_launch(once(s,'compatibility-expansion-r2-integrate.mjs','compatibility-expansion-r3-integrate.mjs'))
 def integrate(s):return once(once(s,'./compatibility-expansion-r2-scene.mjs','./compatibility-expansion-r3-scene.mjs'),'./compatibility-expansion-r2-console.mjs','./compatibility-expansion-r3-console.mjs')
 def scene(s):
  s=once(s,'./compatibility-expansion-r2-terrain.mjs','./compatibility-expansion-r3-terrain.mjs')
  # Warm directional sun and cooler skylight give masonry, roofs and grass distinct readable planes.
  # Same actual native view, same shadow bounds, no extra geometry/visibility.
  s=once(s,'new T.HemisphereLight(0xe2e4cd,0x6b6553,1.0)','new T.HemisphereLight(0xc0d5ea,0x71654f,.84)')
  return characters.transform(architecture.transform_scene(once(s,'new T.DirectionalLight(0xfff3db,2)','new T.DirectionalLight(0xffe4ba,2.5)')))
 def console(s):return map_support.transform_console(touch.transform(s))
 def terrain(s):return terrain_art.transform(s)
 clone('compatibility-expansion-r2.html','compatibility-expansion-r3.html',html)
 clone('vc-compat-expansion-r2-launch.js','vc-compat-expansion-r3-launch.js',launch)
 clone('runtime/compatibility-expansion-r2-integrate.mjs','runtime/compatibility-expansion-r3-integrate.mjs',integrate)
 clone('runtime/compatibility-expansion-r2-scene.mjs','runtime/compatibility-expansion-r3-scene.mjs',scene)
 clone('runtime/compatibility-expansion-r2-console.mjs','runtime/compatibility-expansion-r3-console.mjs',console)
 clone('runtime/compatibility-expansion-r2-terrain.mjs','runtime/compatibility-expansion-r3-terrain.mjs',terrain)
 icon_dir=Path(__file__).resolve().parent.parent/'app-icon'
 for size in [128,180]:out[f'vc-r3-icon-{size}.png']=(icon_dir/f'icon-{size}.png').read_bytes()
 out.update(architecture.overlay(p));out.update(touch.overlay(p));out.update(terrain_art.overlay(p));out.update(map_support.overlay(p));out.update(ui.overlay(p));out.update(characters.overlay(p))
 for n,b in out.items():
  if (p/n).exists():raise ValueError('already exists '+n)
 for n,b in out.items():
  (p/n).parent.mkdir(parents=True,exist_ok=True);(p/n).write_bytes(b);files[n]=record(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-expansion-research-v3',expansion_r3_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'native_unchanged':True,'previous_routes_unchanged':True,'scope':'4P Timber actual current-only'})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':record(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);apply(ap.parse_args().root)
