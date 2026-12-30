#!/usr/bin/env python3
"""Build private additive R40 from an exact manifest-closed R39 package."""
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
BASE='d34aaffa5756e4051cba83a599a3dadacc558aa5f5df5f0fbfaf9bccac042451'
def bytes_rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def file_rec(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'exact source {a[:100]}: {s.count(a)}')
 return s.replace(a,b,1)
def load(p):
 spec=importlib.util.spec_from_file_location('r40_'+p.parent.name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def apply(base,dest,mods):
 b=Path(base);d=Path(dest);src=b/'package';p=d/'package'
 raw=(b/'manifest.json').read_bytes();assert bytes_rec(raw)['sha256']==BASE
 manifest=json.loads(raw);files=manifest['files'];assert set(files)=={f.relative_to(src).as_posix() for f in src.rglob('*') if f.is_file()}
 for path,r in files.items():
  if file_rec(src/path)!=r:raise ValueError('base closure mismatch '+path)
 native='deployment-r32-76da90a818d737ac.pck';assert files[native]['sha256']=='76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe'
 adds={}
 def transform(s,kind):
  for m in mods:
   f=getattr(m,'transform_'+kind,None)
   if f:s=f(s)
  return s
 def clone(old,new,kind,repls=()):
  s=transform((src/old).read_text(),kind)
  for a,v in repls:s=once(s,a,v)
  adds[new]=s.encode()
 clone('vc-static-config-r39.js','vc-static-config-r40.js','config')
 clone('compatibility-expansion-r39.html','compatibility-expansion-r40.html','html',[
 ('vc-static-config-r39.js','vc-static-config-r40.js'),('vc-compatibility-r39-host.js','vc-compatibility-r40-host.js'),('vc-compat-expansion-r39-launch.js','vc-compat-expansion-r40-launch.js')])
 clone('vc-compatibility-r39-host.js','vc-compatibility-r40-host.js','host',[
 ('compatibility-expansion-r39.html','compatibility-expansion-r40.html'),('vc-compatibility-r39-host.js','vc-compatibility-r40-host.js'),('vc-r39-host-qualification/1','vc-r40-host-qualification/1')])
 clone('vc-compat-expansion-r39-launch.js','vc-compat-expansion-r40-launch.js','launch',[
 ('compatibility-expansion-r39-integrate.mjs','compatibility-expansion-r40-integrate.mjs'),('R29_BUILD="r39"','R29_BUILD="r40"')])
 clone('runtime/compatibility-expansion-r39-integrate.mjs','runtime/compatibility-expansion-r40-integrate.mjs','integrate',[
 ('./compatibility-expansion-r39-scene.mjs','./compatibility-expansion-r40-scene.mjs'),('./compatibility-expansion-r39-console.mjs','./compatibility-expansion-r40-console.mjs')])
 clone('runtime/compatibility-expansion-r39-scene.mjs','runtime/compatibility-expansion-r40-scene.mjs','scene')
 clone('runtime/compatibility-expansion-r39-console.mjs','runtime/compatibility-expansion-r40-console.mjs','console')
 for m in mods:
  for n,bs in getattr(m,'overlay',lambda p:{})(src).items():
   if n in adds or n in files:raise ValueError('overlay conflicts '+n)
   adds[n]=bs
 assert not set(adds)&set(files)
 d.mkdir(parents=True,exist_ok=False);p.mkdir()
 for path in files:
  o=p/path;o.parent.mkdir(parents=True,exist_ok=True);os.link(src/path,o)
 for path,bs in adds.items():
  o=p/path;o.parent.mkdir(parents=True,exist_ok=True);o.write_bytes(bs);files[path]=bytes_rec(bs)
 manifest.update(private=True,public=False,publish=False,source_candidate='VC-cloud-host-equivalent-webgl2-expansion-v40',expansion_r40_provenance={'base_manifest_sha256':BASE,'additions':sorted(adds),'prior_routes_exact':True,'current_native_pack':files[native],'modules':[m.__name__ for m in mods],'scope':'4P Timber; exact private native candidate, no public host admission'})
 manifest['payload_bytes']=sum(x['bytes'] for x in files.values());manifest['file_count']=len(files)
 mf=d/'manifest.json';mf.write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':file_rec(mf),'added':{n:files[n] for n in sorted(adds)}},indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base');a.add_argument('dest');a.add_argument('modules',nargs='+');v=a.parse_args();apply(v.base,v.dest,[load(Path(p)) for p in v.modules])
