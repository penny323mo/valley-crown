#!/usr/bin/env python3
"""Isolated, loopback-only explicit WebGL2 castle research arm.
No mutation of original package or production WebGPU gates."""
import argparse,hashlib,json
from pathlib import Path
BASE='bcaedf50a24e9b5972a257cc86c5f35d662db4203296d4af76e040ed459e2e9a'
def rec(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected anchor: '+a[:90])
 return s.replace(a,b,1)
def apply(root):
 p=root/'package';mf=root/'manifest.json';raw=mf.read_bytes()
 if rec(raw)['sha256']!=BASE:raise ValueError('exact compatibility base required')
 m=json.loads(raw);files=m['files']
 if set(files)!={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}:raise ValueError('closure mismatch')
 for f,v in files.items():
  if rec((p/f).read_bytes())!=v:raise ValueError('source mismatch '+f)
 out={}
 def clone(src,dest,fn):
  out[dest]=fn((p/src).read_text()).encode()
 clone('compatibility.html','compatibility-castle.html',lambda s:once(s,'vc-compat-launch.js','vc-compat-castle-launch.js'))
 def launch(s):
  s=once(s,'compatibility-integrate.mjs','compatibility-castle-integrate.mjs')
  return once(s,'drawLease,safeViewportRecovery:true,placementPreview:true,premiumCurrent:true,onEvidence:', 'candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateOriginalWardenHall:true,drawLease,safeViewportRecovery:true,placementPreview:true,premiumCurrent:true,onEvidence:')
 clone('vc-compat-launch.js','vc-compat-castle-launch.js',launch)
 clone('runtime/compatibility-integrate.mjs','runtime/compatibility-castle-integrate.mjs',lambda s:once(s,'./dynamic-battle-scene.mjs','./compatibility-castle-scene.mjs'))
 def scene(s):
  s=once(s,'./tevy-pilot.mjs','./compatibility-castle-pilot.mjs')
  s=once(s,'./current-terrain-pbr-r193.mjs','./compatibility-castle-terrain.mjs')
  # This isolated arm admits only the complete castle bundle on actual WebGL2.
  # Existing other candidate gates remain WebGPU-only.
  anchor=' const canopy=explicitCombinedWebGPU||'
  s=once(s,anchor,''' const explicitCastleGL=artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"&&expectedBackend==="webgl2"&&["127.0.0.1","localhost"].includes(location.hostname)&&candidateKeepCourt&&candidateFortifiedCourt&&candidateArchitectureContact&&candidateMatureFortress&&candidateMainKeepDetail&&candidateOriginalWardenHall&&!candidatePaidMass&&!candidateNonwood&&!candidateMatureHouse&&!candidateTradeHall&&!candidateMatureGarrison&&!candidateCoherentSettlementArt;
 if(!explicitCastleGL)throw Error("HOLD exact loopback WebGL2 castle scope");
 const canopy=explicitCombinedWebGPU||''')
  for a in ['!candidateFortifiedCourt||!candidateArchitectureContact||!explicitCombinedWebGPU||expectedBackend!=="webgpu"','!candidateFortifiedCourt||!explicitCombinedWebGPU||expectedBackend!=="webgpu"','!candidateKeepCourt||!explicitCombinedWebGPU||expectedBackend!=="webgpu"']:
   # one specific castle check each; no general relaxation
   prefix,end=a.rsplit('||!explicitCombinedWebGPU||expectedBackend!=="webgpu"',1)
   s=once(s,a,prefix+'||!explicitCastleGL')
  s=once(s,'(candidateNonwood||candidatePaidMass||candidateKeepCourt)&&(!explicitCombinedWebGPU||expectedBackend!=="webgpu")','(candidateNonwood||candidatePaidMass||candidateKeepCourt)&&!explicitCastleGL')
  for name in ("KeepCourt","FortifiedCourt","MatureFortress"):
   s=once(s,"actualExplicitWebGPU"+name+"Candidate:true","actualExplicitWebGL2"+name+"Candidate:true")
  return s
 clone('runtime/dynamic-battle-scene.mjs','runtime/compatibility-castle-scene.mjs',scene)
 def pilot(s):
  s=once(s,'./mature-fortress-court.mjs','./mature-fortress-court-bartizan.mjs')
  s=once(s,'!candidateKeepCourt||!barracksBase||renderer.backend?.isWebGPUBackend!==true','!candidateKeepCourt||!barracksBase||renderer.backend?.isWebGLBackend!==true')
  s=once(s,'!candidateFortifiedCourt||renderer.backend?.isWebGPUBackend!==true','!candidateFortifiedCourt||renderer.backend?.isWebGLBackend!==true')
  s=once(s,'(candidateCoherentSettlementArt?8824:8292)','8824')
  return s
 clone('runtime/tevy-pilot.mjs','runtime/compatibility-castle-pilot.mjs',pilot)
 clone('runtime/current-terrain-pbr-r193.mjs','runtime/compatibility-castle-terrain.mjs',lambda s:once(s,'./current-architecture-contact.mjs','./compatibility-castle-contact.mjs'))
 clone('runtime/current-architecture-contact.mjs','runtime/compatibility-castle-contact.mjs',lambda s:once(s,"renderer.backend?.isWebGPUBackend!==true","renderer.backend?.isWebGLBackend!==true||!['127.0.0.1','localhost'].includes(location.hostname)"))
 for n,b in out.items():
  f=p/n
  if f.exists():raise ValueError('existing addition '+n)
  f.write_bytes(b);files[n]=rec(b)
 m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-castle-research-v1',castle_provenance={'base_manifest_sha256':BASE,'additions':sorted(out),'original_routes_unchanged':True,'native_unchanged':True,'exact_castle_only':True})
 m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'manifest':rec(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);apply(p.parse_args().root)
