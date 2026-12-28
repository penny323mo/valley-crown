"""R5 actual completed-town housing and local paid market exchange.
No native changes; exact current native complete mask, source pins and full SAT retained.
"""
from pathlib import Path

HOUSE_EXTRA=r'''
 // Distinct visible street frontage: projecting carved timber jetty brackets,
 // dressed stone window sills, solid shutter rail-and-plank detail, and a
 // segmented ridge cap. All use the existing six material buckets and remain
 // within the previously supported native 3x3 square footprint.
 for(const sign of [-1,1]){
  const z=sign*.965;
  for(const x of [-.94,.94]){brace('oak',[x,1.11,z],[x,1.38,z+sign*.065],.085,.075,'side');box('oak',x-.055,x+.055,1.33,1.40,z-.04,z+.04);}
  for(const [a,b] of [[-.76,-.28],[.28,.76]]){
   const l=Math.min(z,z+sign*.08),h=Math.max(z,z+sign*.08);
   box('stone',a-.065,b+.065,1.510,1.555,l,h);
   for(const c of [a-.067,b+.043])for(const y of [1.69,1.90,2.08])box('oak',c-.013,c+.013,y,y+.032,l,h);
  }
  // The weathered end-gable cladding is tied to the real roof pitch.
  for(const y of [2.49,2.60,2.71]){const w=1.02*(3.02-y)/(.66);box('wood',-w,w,y,y+.036,z-.025,z+.025);}
 }
 // Real iron-dark banding without a new material or selectable prop.
 for(const y of [.37,.83])box('dark',-.38,.18,y,y+.024,.814,.831);
 for(const i of [0,1,2,3,4,5,6,7]){const z=-1.08+i*.27;box('shingle',-.075,.075,3.135,3.175,z,z+.252);}
'''
# Added triangles: two faces * [2 support braces (12 each) +2 brackets (12 each)
# +2 stone sills(12) +12 shutter rails(12)+3 claddings(12)] +2 door bands +8 caps.
# All original geometry and materials retained. Exact total verified below.
HOUSE_ADD=624
HOUSE_TOTAL=3980+HOUSE_ADD

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R5 house/market source anchor: '+a[:100])
    return s.replace(a,b,1)

def transform_house_geometry(s):
    return once(s,' let tris=0;for(const [k,r]of Object.entries(rows))',HOUSE_EXTRA+'\n let tris=0;for(const [k,r]of Object.entries(rows))')

def transform_house_factory(s):
    s=once(s,"'./mature-house-frontage-geometry-dormer.mjs'","'./compatibility-r5-house-geometry.mjs'")
    s=once(s,'data.triangles!==3980',f'data.triangles!=={HOUSE_TOTAL}')
    s=once(s,' return {materialContext:{actual_material_donor_sha256:', ''' // Restrained historically plausible material varieties, assigned deterministically
 // from the *actual native paid site ID*. Shared house donor materials remain
 // untouched for all other buildings. Material clones keep their exact PBR maps.
 const paletteRows=[['weathered oak and cool slate',0xd9dbe0,0xe6d8c3,0xbeb0a1],['warm roof and pale limewash',0xf3b896,0xf1e5cc,0xe1caaa],['charcoal roof and honeyed plaster',0xb2ada4,0xe7c7a2,0xcdab89]];
 const housePalettes=paletteRows.map(([name,roof,daub,wood])=>({name,mats:new Map([['shingle',roof],['daub',daub],['wood',wood]].map(([k,tint])=>{const m=mats.get(k).clone();m.color.multiply(new T.Color(tint));return [k,m]}))}));
 return {materialContext:{actual_material_donor_sha256:''')
    s=once(s,"  for(const x of meshes){const m=new T.Mesh(x.g,x.mat);", "  const palette=housePalettes[row.id%housePalettes.length];if(!palette)fail('actual native house ID required');\n  for(const x of meshes){const m=new T.Mesh(x.g,palette.mats.get(x.kind)??x.mat);")
    s=once(s,"original_authored_triangles:data.triangles,","original_authored_triangles:data.triangles,actualR5HouseFrontage:{palette:palette.name,actualAdditionalTriangles:data.triangles-3980,actualJettyBrackets:4,actualGableTimberCourses:6,actualStoneSills:4,actualShutterRails:24,actualRidgeCaps:8,actualOriginalMaterialMapsRetained:true,actualSixMaterialBucketsUnchanged:true},")
    s=once(s,'dispose(){for(const x of meshes)x.g.dispose();stone.dispose();','dispose(){for(const palette of housePalettes)for(const m of palette.mats.values())m.dispose();for(const x of meshes)x.g.dispose();stone.dispose();')
    return s

def transform_market_factory(s):
    return once(s,"renderer.backend?.isWebGPUBackend!==true||materialContext", "(renderer.backend?.isWebGLBackend!==true||![\"127.0.0.1\",\"localhost\"].includes(location.hostname))||materialContext")

def transform_pilot(s):
    s=once(s,"'./compatibility-house-frontage.mjs'","'./compatibility-r5-house-frontage.mjs'")
    # Existing WebGPU market remains immutable outside the local compatibility
    # route. On local GL only, use the pinned complete clerestory market factory.
    s=once(s," const marketMass=candidateTradeHall?(await import(candidateCoherentSettlementArt?'./r285-market-exchange-clerestory.mjs':'./r285-market-exchange.mjs')).createActualOpenTradeMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get('market')}):null;", ''' const localPaidMarket=candidateMatureHouse&&candidatePaidMass&&candidateOriginalWardenHall&&renderer.backend?.isWebGLBackend===true&&['127.0.0.1','localhost'].includes(location.hostname);
 let marketMass=null,marketInitFailure=null;
 if(candidateTradeHall||localPaidMarket){try{marketMass=(await import(localPaidMarket?'./compatibility-r5-market-exchange.mjs':candidateCoherentSettlementArt?'./r285-market-exchange-clerestory.mjs':'./r285-market-exchange.mjs')).createActualOpenTradeMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get('market')});}catch(e){if(!localPaidMarket)throw e;marketInitFailure=String(e)}};
''')
    s=once(s,"const marketGate=candidateTradeHall&&row.kind==='market'", "const marketGate=(candidateTradeHall||localPaidMarket)&&row.kind==='market'")
    s=once(s,"    if(marketGate&&marketGate.state!=='admit')", "    if(marketGate&&localPaidMarket&&!marketMass)throw Error('HOLD exact local market source unavailable: '+marketInitFailure);\n    if(marketGate&&marketGate.state!=='admit')")
    s=once(s,"triangles(node)!==3980",f"triangles(node)!=={HOUSE_TOTAL}")
    s=once(s,"actualSourceTriangles:3980",f"actualSourceTriangles:{HOUSE_TOTAL}")
    s=once(s,"if(candidateTradeHall&&row.kind==='market')","if((candidateTradeHall||localPaidMarket)&&row.kind==='market')")
    a="(candidateCoherentSettlementArt?6210:5002)"
    if s.count(a)!=2:raise ValueError("R5 market triangle anchors")
    s=s.replace(a,"(candidateCoherentSettlementArt||localPaidMarket?6210:5002)")
    s=once(s,"(candidateMatureHouse?3980:10982)",f"(candidateMatureHouse?{HOUSE_TOTAL}:10982)")
    s=once(s,"rendered,held,model_mutation:false", "rendered,held,actualR5LocalPaidMarket:{eligible:localPaidMarket,loaded:!!marketMass,error:marketInitFailure,actualCompletedCurrentMask21Only:true},model_mutation:false")
    return s

def transform_scene(s):
    s=once(s,'"./compatibility-r4-town-pilot.mjs"','"./compatibility-r5-town-pilot.mjs"')
    s=once(s,"if(candidateTradeHall&&kind==='site'&&a.kind==='market'&&a.team===0&&a.done===true)", "if((candidateTradeHall||explicitCastleGL)&&kind==='site'&&a.kind==='market'&&a.team===0&&a.done===true)")
    s=once(s,"(candidateCoherentSettlementArt?(rendered.triangles===6210", "((candidateCoherentSettlementArt||explicitCastleGL)?(rendered.triangles===6210")
    return s

def overlay(p):
    p=Path(p);r=p/'runtime'
    return {"runtime/compatibility-r5-town-pilot.mjs":transform_pilot((r/'compatibility-r4-town-pilot.mjs').read_text()).encode(),"runtime/compatibility-r5-house-frontage.mjs":transform_house_factory((r/'compatibility-house-frontage.mjs').read_text()).encode(),"runtime/compatibility-r5-house-geometry.mjs":transform_house_geometry((r/'mature-house-frontage-geometry-dormer.mjs').read_text()).encode(),"runtime/compatibility-r5-market-exchange.mjs":transform_market_factory((r/'r285-market-exchange-clerestory.mjs').read_text()).encode()}
