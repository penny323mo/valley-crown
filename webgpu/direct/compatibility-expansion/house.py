#!/usr/bin/env python3
"""Private additive completed-house research route. Base: exact castle compatibility."""
import argparse, hashlib, json
from pathlib import Path
BASE='3855b7f34fe92aed91c74b3174dda7fad7527971d7e4d0168319518b03b17717'
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'unexpected anchor {a!r} ({s.count(a)})')
 return s.replace(a,b,1)
def apply(root):
 p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes()
 if rec(raw)['sha256']!=BASE:raise ValueError('exact castle compatibility base required')
 m=json.loads(raw);files=m['files']
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for f,v in files.items():
  if rec((p/f).read_bytes())!=v:raise ValueError('source mismatch '+f)
 out={}
 def clone(src,dest,fn):out[dest]=fn((p/src).read_text()).encode()
 clone('compatibility-castle.html','compatibility-house.html',lambda s:once(s,'vc-compat-castle-launch.js','vc-compat-house-launch.js'))
 def launch(s):
  s=once(s,'compatibility-castle-integrate.mjs','compatibility-house-integrate.mjs')
  return once(s,'candidateOriginalWardenHall:true,drawLease','candidateOriginalWardenHall:true,candidatePaidMass:true,candidateMatureHouse:true,drawLease')
 clone('vc-compat-castle-launch.js','vc-compat-house-launch.js',launch)
 clone('runtime/compatibility-castle-integrate.mjs','runtime/compatibility-house-integrate.mjs',lambda s:once(s,'./compatibility-castle-scene.mjs','./compatibility-house-scene.mjs'))
 def scene(s):
  s=once(s,'./compatibility-castle-pilot.mjs','./compatibility-house-pilot.mjs')
  s=once(s,'&&!candidatePaidMass&&!candidateNonwood&&!candidateMatureHouse','&&candidatePaidMass&&!candidateNonwood&&candidateMatureHouse')
  s=once(s,'candidateMatureHouse&&(!candidatePaidMass||!explicitCombinedWebGPU||expectedBackend!=="webgpu")','candidateMatureHouse&&(!candidatePaidMass||!explicitCastleGL)')
  # Do not change the earlier admitted barracks presentation just to qualify the house.
  s=once(s,'?1.15:1,candidatePaidMass,candidateMatureGarrison','?1.15:1,candidatePaidMass:false,candidateMatureGarrison')
  s=once(s,'actualExplicitWebGPUPaidMassCandidate:true','actualExplicitWebGL2PaidHouseMassCandidate:true')
  return s
 clone('runtime/compatibility-castle-scene.mjs','runtime/compatibility-house-scene.mjs',scene)
 def pilot(s):
  s=once(s,"./mature-house-frontage.mjs","./compatibility-house-frontage.mjs")
  s=once(s,'candidateMatureHouse&&(!candidatePaidMass||renderer.backend?.isWebGPUBackend!==true)','candidateMatureHouse&&(!candidatePaidMass||renderer.backend?.isWebGLBackend!==true||!["127.0.0.1","localhost"].includes(location.hostname))')
  s=once(s,'const houseFactory=candidateCoherentSettlementArt?(await import("./mature-house-frontage-dormer.mjs")).createMatureHouseFrontage:createMatureHouseFrontage;', 'const houseFactory=createMatureHouseFrontage;')
  # The prebucketed source and final reported SAT must test exact dormer triangles.
  if s.count('(candidateCoherentSettlementArt?3980:2014)')!=3:raise ValueError('unexpected house triangle count anchors')
  return s.replace('(candidateCoherentSettlementArt?3980:2014)','3980')
 clone('runtime/compatibility-castle-pilot.mjs','runtime/compatibility-house-pilot.mjs',pilot)
 def house(s):
  return once(s,'renderer.backend?.isWebGPUBackend!==true||template?.actual_source_sha!==DONOR','renderer.backend?.isWebGLBackend!==true||!["127.0.0.1","localhost"].includes(location.hostname)||template?.actual_source_sha!==DONOR')
 clone('runtime/mature-house-frontage-dormer.mjs','runtime/compatibility-house-frontage.mjs',house)
 for n,b in out.items():
  f=p/n
  if f.exists():raise ValueError('existing addition '+n)
  f.write_bytes(b);files[n]=rec(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-castle-house-research-v1',house_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'original_routes_unchanged':True,'native_unchanged':True,'exact_castle_plus_completed_house_only':True})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':rec(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);apply(p.parse_args().root)
