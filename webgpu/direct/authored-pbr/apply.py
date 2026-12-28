#!/usr/bin/env python3
"""Apply explicit color contract to three exact current runtime adapters privately."""
from pathlib import Path
import argparse,json,hashlib
HERE=Path(__file__).resolve().parent
BASE='e1aa51ec58a1a82c4934b8ba8b46db786c417f1e69ed8b2d4a4c81b82602987e'
PINS={
'runtime/mature-house-frontage-dormer.mjs':('5b852e70d12009fba34e0db8f37bfe903d3b6691bc5648914480b5b5d97221d7',"g.setIndex(r.indices);g.computeBoundingBox();","ensureAuthoredVertexColor(g,mats.get(k));g.setIndex(r.indices);g.computeBoundingBox();"),
'runtime/r285-market-exchange-clerestory.mjs':('1b6151bae372f8b0caa156e7d2f5bc6ecea37cb5d76fc3880ec885b1916eb07c',"return{k,g:geom(v),mat};","const g=geom(v);ensureAuthoredVertexColor(g,mat);return{k,g,mat};"),
'runtime/mature-garrison-frontage-precinct.mjs':('8d0d77cb5c3819e655c9036f6de7b778ee68c0d469db8a903f1ba73a66cf1a25',"g.setIndex(r.indices);g.computeBoundingBox();","ensureAuthoredVertexColor(g,m);g.setIndex(r.indices);g.computeBoundingBox();"),
}
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def apply(root):
 manifest=root/'manifest.json';package=root/'package';raw=manifest.read_bytes()
 if rec(raw)['sha256']!=BASE:raise ValueError('not exact pinned icon candidate')
 m=json.loads(raw);actual={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
 if len(actual)!=862 or actual!=set(m['files']):raise ValueError('package closure mismatch')
 for name,expected in m['files'].items():
  if rec((package/name).read_bytes())!=expected:raise ValueError('input mismatch '+name)
 fragment=(HERE/'vertex-color.fragment.mjs').read_text();updates={}
 for name,(pin,old,new) in PINS.items():
  b=(package/name).read_bytes()
  if rec(b)['sha256']!=pin:raise ValueError('pin mismatch '+name)
  s=b.decode()
  if s.count(old)!=1 or 'ensureAuthoredVertexColor' in s:raise ValueError('unexpected adapter '+name)
  updates[name]=(s.replace(old,new,1)+'\n'+fragment).encode()
 for name,data in updates.items():
  target=package/name;temp=target.with_suffix('.candidate');temp.write_bytes(data);temp.replace(target);m['files'][name]=rec(data)
 m['payload_bytes']=sum(r['bytes'] for r in m['files'].values());m.update(private=True,public=False,publish=False,
 source_candidate='VC-cloud-direct-authored-pbr-color-v1',candidate_provenance={'base_manifest_sha256':BASE,'changed_files':sorted(updates),'native_and_old_proof_untouched':True,'WebGPU_runtime_admission':False,'no_battlefield_claim':True})
 temp=manifest.with_suffix('.candidate');temp.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n');temp.replace(manifest)
 return {'manifest_sha256':rec(manifest.read_bytes())['sha256'],'changed':{n:m['files'][n] for n in updates}}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);print(json.dumps(apply(p.parse_args().root),indent=2))
