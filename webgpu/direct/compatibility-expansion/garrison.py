"""Local additive integration helper for exact paid garrison research.
Accept the housing overlay scene + launch text after their own recipe.
Clones two canonical source modules under explicit separate names. No
canonical route or authority edits.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'exact anchor mismatch: {a[:140]} ({s.count(a)})')
    return s.replace(a,b,1)

def garrison_sources(package: Path):
    runtime=package/'runtime'
    pilot=(runtime/'current-barracks-pilot.mjs').read_text()
    source=(runtime/'mature-garrison-frontage-precinct.mjs').read_text()
    for old,new in [('renderer.backend?.isWebGPUBackend!==true','(renderer.backend?.isWebGLBackend!==true||!["127.0.0.1","localhost"].includes(location.hostname))')]:
        if pilot.count(old)!=2: raise ValueError('pilot backend anchor drift')
        pilot=pilot.replace(old,new)
        source=once(source,old,new)
    if 'ensureAuthoredVertexColor(g,m)' not in source: raise ValueError('authored PBR color patch absent')
    pilot=once(pilot,'./mature-garrison-frontage-precinct.mjs','./compatibility-garrison-frontage-precinct.mjs')
    return {
        'runtime/compatibility-garrison-pilot.mjs':pilot.encode(),
        'runtime/compatibility-garrison-frontage-precinct.mjs':source.encode(),
    }

def scene_patch(s,scope_name):
    """scope_name is the explicit loopback-only castle+housing guard name.
    Its declaration must already require exact paid+house and exclude
    unrelated WebGPU profiles. Extend that guard to require precinct.
    """
    s=once(s,'./current-barracks-pilot.mjs','./compatibility-garrison-pilot.mjs')
    declaration=f' const {scope_name}='
    if s.count(declaration)!=1: raise ValueError('housing scope declaration')
    start=s.index(declaration)
    end=s.index(';',start)
    scope=s[start:end]
    if not all(x in scope for x in ('candidatePaidMass','candidateMatureHouse','expectedBackend==="webgl2"','location.hostname','!candidateTradeHall','!candidateCoherentSettlementArt')):
        raise ValueError('not explicit loopback paid house scope')
    if '!candidateMatureGarrison' in scope: scope=once(scope,'!candidateMatureGarrison','candidateMatureGarrison&&candidateGarrisonPrecinct')
    else: raise ValueError('expected housing-only garrison exclusion')
    s=s[:start]+scope+s[end:]
    s=once(s,'!candidateMatureHouse||!candidatePaidMass||!combinedBarracks||!explicitCombinedWebGPU||expectedBackend!=="webgpu"',f'!candidateMatureHouse||!candidatePaidMass||!combinedBarracks||!{scope_name}')
    s=once(s,'!candidateCoherentSettlementArt||!candidateMatureGarrison||!candidateArchitectureContact||!combinedBarracks||!explicitCombinedWebGPU||expectedBackend!=="webgpu"',f'!candidateMatureGarrison||!candidateArchitectureContact||!combinedBarracks||!{scope_name}')
    # For owned completed garrisons use only exact precinct source in this
    # arm. Never quietly substitute generic current geometry on failure.
    s=once(s,'continue;}if(replaced.has(id)){discard(id);staticRows.push',
        '''continue;}if(candidateGarrisonPrecinct&&kind==="site"&&a.kind==="barracks"&&a.team===0&&a.done&&!barracksIds.has(id)){
     discard(id);
     const fullyCurrent=Array.isArray(a.footprint)&&a.footprint.length===21&&a.footprint.every(c=>visible(s,c));
     if(fullyCurrent&&(cameraVisible(s.view,a.world)||a.footprint.some(c=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,0,c[1]*s.terrain.cell_m]))))missing.push({id,kind:"actual-current-warden-precinct",reason:"HOLD qualified complete paid source absent; no generic fallback"});
     continue;
   }if(replaced.has(id)){discard(id);staticRows.push''')
    return s

def launch_patch(s):
    s=once(s,'candidateMatureHouse:true,','candidateMatureHouse:true,candidateMatureGarrison:true,candidateGarrisonPrecinct:true,')
    return s

def apply(root):
    import hashlib,json
    root=Path(root)
    p=root/'package'; mf=root/'manifest.json'
    raw=mf.read_bytes()
    base='929ea33fde56fdb87c87a66d8baf785a877b384f80e73f5fc69443d5aa7eacf4'
    def rec(b): return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
    if rec(raw)['sha256']!=base: raise ValueError('expected exact house overlay manifest')
    m=json.loads(raw); files=m['files']
    if set(files)!={p.relative_to(root/'package').as_posix() for p in (root/'package').rglob('*') if p.is_file()}: raise ValueError('closure mismatch')
    for f,v in files.items():
        if rec((p/f).read_bytes())!=v: raise ValueError('source mismatch '+f)
    out=garrison_sources(p)
    def clone(src,dest,fn): out[dest]=fn((p/src).read_text()).encode()
    clone('compatibility-house.html','compatibility-garrison.html',lambda s:once(s,'vc-compat-house-launch.js','vc-compat-garrison-launch.js'))
    clone('vc-compat-house-launch.js','vc-compat-garrison-launch.js',lambda s:launch_patch(once(s,'compatibility-house-integrate.mjs','compatibility-garrison-integrate.mjs')))
    clone('runtime/compatibility-house-integrate.mjs','runtime/compatibility-garrison-integrate.mjs',lambda s:once(s,'./compatibility-house-scene.mjs','./compatibility-garrison-scene.mjs'))
    def scene(s):
        s=scene_patch(s,'explicitCastleGL')
        return once(s,'candidatePaidMass:false,candidateMatureGarrison','candidatePaidMass,candidateMatureGarrison')
    clone('runtime/compatibility-house-scene.mjs','runtime/compatibility-garrison-scene.mjs',scene)
    for n,b in out.items():
        f=p/n
        if f.exists(): raise ValueError('existing addition '+n)
        f.write_bytes(b);files[n]=rec(b)
    m.update(private=True,public=False,publish=False,source_candidate='VC-cloud-loopback-webgl2-garrison-research-v1',garrison_provenance={'base_manifest_sha256':base,'additions':sorted(out),'original_routes_unchanged':True,'native_unchanged':True,'exact_castle_house_garrison_only':True})
    m['payload_bytes']=sum(v['bytes'] for v in files.values());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps({'manifest':rec(mf.read_bytes()),'added':{n:files[n] for n in out}},indent=2))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);apply(p.parse_args().root)
