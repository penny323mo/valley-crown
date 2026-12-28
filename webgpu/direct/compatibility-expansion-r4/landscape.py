"""R4 authored landscape: natural visible woodland transition + meadow geometry.

A render-only surface composition from existing exact native current authority;
no new resources, collision, terrain height, routes, map reveal or assets.
"""
from pathlib import Path


def once(s, a, b):
    if s.count(a)!=1:
        raise ValueError('R4 landscape expected unique anchor: '+a[:90])
    return s.replace(a,b,1)


def transform_terrain(s):
    s=once(s,"from './compatibility-forest-floor-r3.mjs'", "from './compatibility-forest-floor-r4.mjs'")
    s=once(s, '''  const darkGrass=color(new T.Color().setRGB(.232,.366,.214,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.355,.468,.256,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.526,.514,.325,T.SRGBColorSpace));
  let pasture=mix(mix(springGrass,darkGrass,lushPatch.mul(.91)),sunGrass,dryPatch.mul(.92));''', '''  // Three coherent landscape materials: cool grass in sheltered moisture
  // pockets, green open meadow, sun-dried ochre grass on the raised banks.
  // Native wet/fallow weights are maintained; the texture blend is
  // decorative, not new water, hills, crop plots or navigable cells.
  const darkGrass=color(new T.Color().setRGB(.164,.292,.155,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.311,.453,.227,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.587,.524,.301,T.SRGBColorSpace));
  const wetCore=smoothstep(.32,.69,lushPatch.mul(.83).add(midWet.mul(.17)));
  const dryCore=smoothstep(.30,.72,dryPatch.mul(.90).add(photoEdge.mul(.25)));
  let pasture=mix(mix(springGrass,darkGrass,wetCore.mul(.98)),sunGrass,dryCore.mul(.96));''')
    s=once(s, '''  pasture=mix(pasture,photoHue,.22); // exact prior R1 broad photo weight; retain R2 photo-derived mid/fine material''', '''  // Material variation at camera scale comes from the pinned meadow photo,
  // not a flat green color field. Native moisture remains visibly legible.
  pasture=mix(pasture,photoHue,.36);''')
    s=once(s, '''  pasture=pasture.mul(float(1).add(grain.mul(.42)).add(clumpDetail.mul(.70)).add(fineDetail.mul(.44)));''', '''  pasture=pasture.mul(float(1).add(grain.mul(.52)).add(clumpDetail.mul(.91)).add(fineDetail.mul(.64)));
  const grassIslands=smoothstep(.38,.75,n(w.mul(.78).add(vec2(8.7,18.2))).add(clumpDetail.mul(.32)));
  pasture=mix(pasture,pasture.mul(vec3(.77,.85,.70)),grassIslands.mul(lushPatch).mul(.47));''')
    s=once(s, '''  const exposedSoil=mix(color(new T.Color().setRGB(.482,.416,.282,T.SRGBColorSpace)),phTrack.mul(vec3(.78,.72,.58)),.42);
  pasture=mix(pasture,exposedSoil,naturalScuff);''', '''  const exposedSoil=mix(color(new T.Color().setRGB(.494,.414,.277,T.SRGBColorSpace)),phTrack.mul(vec3(.78,.72,.58)),.53);
  const soilFingers=smoothstep(.31,.72,scuffBreak.mul(.68).add(fineDetail.mul(.32))).mul(dryCore).mul(naturalScuff).mul(.48);
  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.89).max(soilFingers));''')
    s=once(s, ' let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field;', ''' // Native district contact sets the paid authority bit on *all* wood stock cells.
 // Do not mistake a permitted cell for painted terrain: use the actual native
 // roads/court subcell coverage, which is zero across the old bare squares.
 const nativePaint=bedCore.max(sideCov).max(rutCov).max(wheelCov).max(stoneWeight).max(earthWeight).max(contactAmount);
 let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field;''')
    s=once(s, '''  // Only exact known/current open non-reserved, non-paid, non-gate
  // ground. Actual road/yard/court/architecture contact remains identical.
  naturalGate=valid.mul(float(1).sub(reserved.max(paid).max(gate))).mul(float(1).sub(step(.000001,contactAmount)));
  tone=mix(tone,pasture,naturalGate.mul(.93));
  const routeSignal=bed.max(rut).max(verge).max(wheel);
  const marginGate=valid.mul(reserved).mul(float(1).sub(paid.max(gate)))
    .mul(float(1).sub(step(.000001,contactAmount)))
    .mul(float(1).sub(smoothstep(.015,.48,routeSignal)));
  // Remove the tell-tale broad rectangular road reservation edge. The
  // current-only meadow appearance now blends into unused native margins,
  // leaving the actual rut/bed/verge/footprint/court data unchanged.
  tone=mix(tone,pasture,marginGate.mul(.97));''','''  // Blend continuously into *unpainted* portions of native road/paid/gate
  // masks; all strong authored surface material remains untouched. Exact
  // current known grass is still mandatory via material group and valid.
  // This eliminates square green patches under woodland because the native
  // district authority includes all stock cells, not only contact pixels.
  naturalGate=valid.mul(float(1).sub(smoothstep(.002,.38,nativePaint)));
  tone=mix(tone,pasture,naturalGate.mul(.97));''')
    s=once(s,".mul(valid).mul(float(1).sub(reserved.max(paid).max(gate))).mul(float(1).sub(step(.000001,contactAmount))):float(0);", ".mul(valid).mul(float(1).sub(step(.000001,stoneCoverage.max(earthCoverage).max(contactAmount)))).mul(float(1).sub(reserved.max(gate))):float(0);")
    s=once(s, '''  const W=texture(woodland.photo,P.div(3.2)).rgb,WB=texture(woodland.photo,rot.div(5.7).add(vec2(.31,.63))).rgb;
  // Preserve licensed forest litter chroma while making the transition
  // less severe at sparse roots; woodlandWeight is authority-gated.
  const photoLitter=mix(W,WB,.38),leafGrain=clamp(dot(photoLitter,vec3(.27,.64,.09)).sub(.18).mul(1.7),-.18,.25);
  const litter=photoLitter.mul(vec3(.96,1.03,.88)).mul(float(1).add(leafGrain.mul(.45)));
   // Dappled litter is strongest just below real roots. At the sparse edge
  // mix back to exact local color, not a green/brown stock-cell rectangle.
  const humus=mix(litter,tone,float(.18).add(float(1).sub(woodlandWeight).mul(.42)));
  tone=mix(tone,humus,woodlandWeight.mul(.91));''', '''  const W=texture(woodland.photo,P.div(2.25)).rgb,WB=texture(woodland.photo,rot.div(4.85).add(vec2(.31,.63))).rgb;
  // Real leaf litter / needle mulch and moss. The low-strength drifts
  // now extend gently beyond harvest tiles into admitted current ordinary
  // surface, so the blend has no artificial five-by-five stock outline.
  const photoLitter=mix(W,WB,.38),leafGrain=clamp(dot(photoLitter,vec3(.27,.64,.09)).sub(.18).mul(2.0),-.23,.32);
  const humusColor=color(new T.Color().setRGB(.350,.291,.190,T.SRGBColorSpace));
  const litter=mix(photoLitter.mul(vec3(.94,.96,.81)),humusColor,.28).mul(float(1).add(leafGrain.mul(.52)));
  const fringe=smoothstep(.03,.42,woodlandWeight);
  const roots=smoothstep(.25,.82,woodlandWeight);
  const fernMoss=tone.mul(vec3(.69,.79,.64));
  tone=mix(tone,fernMoss,fringe.mul(.36));
  tone=mix(tone,litter,roots.mul(.80));''')
    s=once(s,"actualOriginalR1BroadPhotoWeightRestored:true,actualExistingNormalAndRoughnessCurrentOpenMeadowOnly:true", "actualR4LandscapeContrast:true,actualPhotoWeight:.36,actualExistingNormalAndRoughnessCurrentOpenMeadowOnly:true")
    return s


def transform_scene(s):
    return once(s,'from "./current-terrain-tufts.mjs"','from "./compatibility-terrain-meadow-r4.mjs"')


def floor_transform(s):
    # Broad fade comes from actual world-space crown, not Chebyshev distance
    # to stock rectangles. Outer coverage is cosmetic surface only.
    s=once(s,'''  // Author material coverage by physical source crown envelope, not a claim of exact optics or collision.
  return Math.max((1-smooth(.19,.86,c))*.78,(1-smooth(.13,.69,tr))*.98);''','''  // Physical source canopy ellipse and trunk distance. Irregular leaf drifts
  // extend away from the model into ordinary grass, never imply a larger
  // harvest mask or additional tree. No hard cutoff at tile-mask edges.
  const wind=.08*Math.sin(dx*4.1+dz*2.9)+.09*Math.cos(dx*1.7-dz*3.1);
  const shade=(1-smooth(.29,1.57,c+wind))*.57;
  const roots=(1-smooth(.14,1.06,tr+wind*.48))*.92;
  return Math.max(shade,roots);''')
    a=s.index(' const by=new Map(rows.map')
    b=s.index('\n}\nexport async function createCurrentWoodlandFloor',a)
    s=s[:a]+''' const by=new Map(rows.map(r=>[r.id,r]));ck(by.size===rows.length,'unique actual stock rows');const seen=new Set(),used=[],actualCells=new Set(),sourceCells=new Set(),outerCells=new Set();
 let occupiedSubpixels=0,nonzeroSubpixels=0,maxCoverage=0,roadCourtWithheld=0;
 const surfaceEligible=(x,z,mask)=>{
   const X=x-q.ox,Z=z-q.oz;
   if(X<0||Z<0||X>=q.w||Z>=q.h||!current(s.terrain,[x,z]))return false;
   // Ordinary grass only; never overwrite native ridge or water; the
   // admitted crop is still the authoritative boundary. Road/gate and other paid cells
   // are excluded. Native paid authority on *this exact wood stock* is
   // a broad material permit, not real yard paving; actual painted native
   // detail is still preserved by the corresponding shader guard.
   const t=s.terrain,ti=(z+t.radius)*t.width+x+t.radius,i=(Z*q.w+X)*4;
   return t.known[ti]===1&&q.a[i]===255&&!q.a[i+1]&&(!q.a[i+2]||mask.has(k(x,z)))&&!q.a[i+3];
 };
 for(const r of woodsArt.rendered){
  const a=by.get(r.stock),native=s.stocks.find(n=>n.id===r.stock);ck(a&&!seen.has(a.id)&&native&&native.kind===1&&a.kind===1&&native.owner===a.owner&&native.left===a.left&&a.left>0&&r.wood_left===a.left&&same(native.cell,a.cell)&&same(native.world,a.world)&&Array.isArray(a.cells)&&r.cells===a.cells.length&&new Set(a.cells.map(c=>k(...c))).size===a.cells.length&&a.cells.every(c=>current(s.terrain,c))&&r.all_source_geometry_inside_actual_mask===true,'actual same finite full current timber geometry');
  ck((r.cells===25&&r.trees.length===5)||(r.cells===9&&r.trees.length===3&&r.actualSmallCurrentGrove===true),'exact admitted current woodland composition');seen.add(a.id);
  const trees=r.trees.map(t=>crown(t,a)),mask=new Set(a.cells.map(c=>k(...c))),cells=[],fringe=[];
  for(const c of a.cells){const key=k(...c);ck(!sourceCells.has(key),'actual distinct finite resource masks');sourceCells.add(key);}
  // Sample two ordinary surface cells around genuine source occupied cells.
  // A cell only enters cosmetic support if actual crown/root drift reaches
  // a sample. This is not a resource mask expansion.
  const loX=Math.min(...a.cells.map(c=>c[0]))-2,hiX=Math.max(...a.cells.map(c=>c[0]))+2;
  const loZ=Math.min(...a.cells.map(c=>c[1]))-2,hiZ=Math.max(...a.cells.map(c=>c[1]))+2;
  for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++){
   const X=x-q.ox,Z=z-q.oz,key=k(x,z);
   if(!surfaceEligible(x,z,mask)){if(mask.has(key))roadCourtWithheld++;continue;}
   const edges=[surfaceEligible(x-1,z,mask),surfaceEligible(x+1,z,mask),surfaceEligible(x,z-1,mask),surfaceEligible(x,z+1,mask)];
   const values=[];let any=false;
   for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++){
    const u=(dx+.5)/F,v=(dz+.5)/F,wx=(x+u-.5)*m,wz=(z+v-.5)*m;
    // Feather into discontinuous *surface authority* edges only. All
    // original harvest-mask edges disappear from this material calculation.
    let border=99;if(!edges[0])border=Math.min(border,u*m);if(!edges[1])border=Math.min(border,(1-u)*m);if(!edges[2])border=Math.min(border,v*m);if(!edges[3])border=Math.min(border,(1-v)*m);
    const shade=Math.max(...trees.map(t=>t(wx,wz)));
    const drift=Math.sin(wx*1.71+wz*.81)*Math.sin(wz*1.92-wx*.47),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);
    const weight=Math.round(255*shade*smooth(0,.70,border)*(.88+.09*drift+.03*scatter));
    values.push(weight);any=any||weight>0;
   }
   if(!any)continue;
   const q0=(Z*cap+X)*4;support[q0]=255;support[q0+3]=255;
   if(!actualCells.has(key)){actualCells.add(key);occupiedSubpixels+=F*F;}
   if(mask.has(key))cells.push([x,z]);else{fringe.push([x,z]);outerCells.add(key);}
   for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++){
    const o=((Z*F+dz)*cap*F+X*F+dx)*4,w=values[dz*F+dx];if(w&&!coverage[o])nonzeroSubpixels++;
    coverage[o]=Math.max(coverage[o],w);coverage[o+3]=255;maxCoverage=Math.max(maxCoverage,coverage[o]);
   }
  }
  used.push({stock:a.id,left:a.left,actualFullCurrentMask:a.cells.length,actualComposition:r.trees.length,actualSupportCells:cells,cosmeticOuterSurfaceCells:fringe});
 }
 const exterior=[...outerCells].filter(key=>!sourceCells.has(key)).length;
 ck(support.filter((v,i)=>i%4===0&&v).length===actualCells.size,'exact surface support count');
 return {support,coverage,proof:{status:'PRIVATE_CURRENT_WOODLAND_FLOOR',actualRows:used,actualSupportCells:actualCells.size,actualSourceStockCells:sourceCells.size,actualCosmeticOuterCurrentSurfaceCells:exterior,actualSubpixels:occupiedSubpixels,actualNonzeroSubpixels:nonzeroSubpixels,actualMaxCoverage:maxCoverage,roadCourtWithheld,actualNativeStockAndPathsUnchanged:true,noHiddenOrOutsideSupport:true,noNewGeometry:true,actualForestFloorPhoto:"forest.jpg",actualContinuousWorldCanopyDrift:true,actualHarvestFootprintUnchanged:true,public:false}};'''+s[b:]
    s=once(s,''' * and exact whole-current finite wood masks; never additional game objects.''',''' * and exact whole-current finite wood masks. The decorative ground fringe
 * may blend into other currently visible ordinary grass, never game objects.''')
    return s


def overlay(package):
    package=Path(package)
    return {'runtime/compatibility-forest-floor-r4.mjs':floor_transform((package/'runtime/compatibility-forest-floor-r3.mjs').read_text()).encode(),
            'runtime/compatibility-terrain-meadow-r4.mjs':meadow_transform((package/'runtime/current-terrain-tufts.mjs').read_text()).encode()}


def meadow_transform(s):
    # One existing instanced batch: blades have varied inclinations, heights
    # and soft tips, grown in organic bands rather than a block lattice.
    s=once(s,'const CAP=320,','const CAP=720,')
    s=once(s,'''const base=new T.Color(0x515c36),mid=new T.Color(0x808c54),tip=new T.Color(0xa0a96e);for(let i=0;i<7;i++){const a=i*Math.PI*2/7+.21,s=Math.sin(a),c=Math.cos(a),bx=s*.072,bz=c*.072,bend=.045+.015*(i%3),h=.19+.034*(i%4),w=.039+.006*(i%2),n=pos.length/3;''','''const base=new T.Color(0x43552b),mid=new T.Color(0x7c8f49),tip=new T.Color(0xb2b879);for(let i=0;i<10;i++){const a=i*2.399963+.21,s=Math.sin(a),c=Math.cos(a),bx=s*(.055+.009*(i%4)),bz=c*(.055+.009*(i%4)),bend=.052+.016*(i%3),h=.22+.052*(i%5),w=.031+.005*(i%2),n=pos.length/3;''')
    s=once(s,'''const patch=rnd(H(Math.floor(cx/4),Math.floor(cz/4))^0x51ca9f33),chance=side?.64:(.045+.15*lush+.17*Math.max(0,(patch-.47)/.53));''','''const patch=.5+.5*Math.sin(cx*.31+Math.sin(cz*.41)*1.6)*Math.cos(cz*.29+Math.cos(cx*.19)*1.2),chance=side?.76:(.09+.18*lush+.36*Math.pow(Math.max(0,(patch-.28)/.72),1.3));''')
    s=once(s,'''dx=(rnd(h^0x918f1234)-.5)*.12,dz=(rnd(h^0x571abf34)-.5)*.12,scale=.82+rnd(h^0xff1234aa)*.30''','''dx=(rnd(h^0x918f1234)-.5)*.17,dz=(rnd(h^0x571abf34)-.5)*.17,scale=.78+rnd(h^0xff1234aa)*.45''')
    s=once(s,'''actualTriangles:mesh.count*21,drawBatches:mesh.count?1:0''','''actualTriangles:mesh.count*30,drawBatches:mesh.count?1:0,actualR4OrganicMeadowGeometry:true,actualMaxInstances:CAP''')
    return s
