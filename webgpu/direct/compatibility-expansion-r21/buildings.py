"""R21 paid trades architecture: genuine merchant belfry and roofing, plus
fortified garrison chimney and weathered stone gate cornice. No new entities,
material buckets, capacities, paid rules or authority changes."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R21 exact building anchor '+a[:150])
 return s.replace(a,b,1)

DETAIL=r"""
const check=(q,m)=>{if(!q)throw Error('HOLD R21 paid architecture '+m)};
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
// Generate bevelled structural prisms, actual closed masonry and thick roof
// surfaces inside already-authorized central rectangles. All reuse the
// exact current donor PBR material/UV family; no material or texture added.
function emitter(rows,isMarket){
 function tri(k,a,b,c,out,pig){
  let n=cross(sub(b,a),sub(c,a));if(n.reduce((v,x,i)=>v+x*out[i],0)<0){[b,c]=[c,b];n=n.map(x=>-x);}
  const L=Math.hypot(...n);check(L>1e-9,'nondegenerate facet');n=n.map(x=>x/L);
  const r=rows[k],o=r.positions.length/3,ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='stone'?.76:k==='ashlar'?.56:k==='shingle'?1.25:k==='oak'?1.06:.88;
  if(!r.colors)r.colors=new Array(r.positions.length).fill(1);
  check(r.colors.length===r.positions.length,'color closure');
  for(const p of[a,b,c]){
   check(p.every(Number.isFinite)&&Math.abs(p[0])<=1.24&&p[2]>=-2.075&&p[2]<=2.075&&p[1]>=.12&&p[1]<=5.14,'fitted central strip envelope');
   r.positions.push(...p);r.normals.push(...n);r.uv.push(...(ax===1?[p[0]*rep,p[2]*rep]:ax===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));r.colors.push(...pig);
  }r.indices.push(o,o+1,o+2);
 }
 const q=(k,a,b,c,d,n,p)=>{tri(k,a,b,c,n,p);tri(k,a,c,d,n,p)};
 function solid(k,p,pig){
  const mid=p.reduce((v,a)=>v.map((x,i)=>x+a[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]){
   const a=ids.map(i=>p[i]),fc=a.reduce((v,b)=>v.map((x,i)=>x+b[i]/4),[0,0,0]);q(k,...a,sub(fc,mid),pig);
  }
 }
 function box(k,x,X,y,Y,z,Z,pig){
  check(X>x&&Y>y&&Z>z,'positive solid');
  solid(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z],[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],pig);
 }
 function beam(k,p,v,w,d,pig){
  const x=sub(v,p),L=Math.hypot(...x),a=x.map(t=>t/L),ref=Math.abs(a[1])>.88?[1,0,0]:[0,1,0],u=cross(a,ref),U=Math.hypot(...u),b=u.map(t=>t/U),c=cross(a,b);
  const at=(p,s,t)=>p.map((x,i)=>x+b[i]*s*w/2+c[i]*t*d/2);
  solid(k,[at(p,-1,-1),at(p,1,-1),at(p,1,1),at(p,-1,1),at(v,-1,-1),at(v,1,-1),at(v,1,1),at(v,-1,1)],pig);
 }
 // Real pitched roof with continuous thickness and staggered terracotta
 // overlapping plates. Pinned shingle UV texture retains visible grain.
 function roof(x,e,peak,z,Z,pig){
  let tiles=0;
  for(const side of[-1,1]){
   const at=(t,j,h=0)=>[side*x*(1-t),e+(peak-e)*t+h,j],n=[side*(peak-e),x,0];
   q('shingle',at(0,z),at(0,Z),at(1,Z),at(1,z),n,pig);
   q('wood',at(0,z,-.07),at(1,z,-.07),at(1,Z,-.07),at(0,Z,-.07),[0,-1,0],[.68,.49,.30]);
   for(const [j,sgn]of[[z,-1],[Z,1]])q('oak',at(0,j,-.07),at(0,j),at(1,j),at(1,j,-.07),[0,0,sgn],[.53,.37,.23]);
   q('oak',at(0,z,-.07),at(0,Z,-.07),at(0,Z),at(0,z),[side,0,0],[.55,.38,.22]);
   for(let i=0;i<4;i++)for(let j=-1;j<6;j++){
    const step=(Z-z)/5,L=Math.max(z+.006,z+step*(j+(i%2)*.5)+.006),R=Math.min(Z-.006,z+step*(j+1+(i%2)*.5)-.006);if(R-L<.025)continue;
    const a=i/4,b=Math.min(.99,(i+1.1)/4),c=.83+((i*17+j*31+101)%13)*.012,p=pig.map(x=>x*c);
    q('shingle',at(a,L,.025),at(a,R,.025),at(b,R,.010),at(b,L,.010),n,p);
    q('shingle',at(a,L,.006),at(a,R,.006),at(a,R,.025),at(a,L,.025),[side,-.12,0],p.map(x=>x*.73));tiles++;
   }
  }box('shingle',-.035,.035,peak-.017,peak+.04,z,Z,pig);return tiles;
 }
 return {tri,q,solid,box,beam,roof};
}
export function appendR21MerchantLantern(rows){
 const before=Object.values(rows).reduce((v,r)=>v+r.indices.length/3,0);
 // Distinct warmer kiln-fired shingle, mottled limestone and honeyed dark oak
 // in local linear vertex multipliers. Keep exact original donated maps/UVs.
 // All original Tevy cloth, bread, basket and barrel are untouched.
 for(const [k,r]of Object.entries(rows)){
  r.colors=[];
  for(let i=0;i<r.positions.length;i+=3){
   const [x,y,z]=r.positions.slice(i,i+3),grain=.5+.3*Math.sin(7.3*x+3.8*z)+.2*Math.cos(6.1*z-y*4.8),dry=.85+.13*grain-.16*Math.max(0,1-y/.70);
   const p=k==='shingle'?[Math.min(1,1.02*dry),dry*.72,dry*.48]:k==='oak'||k==='wood'?[Math.min(1,dry),dry*.76,dry*.49]:k==='stone'?[dry*.94,dry*.94,dry*.86]:k==='daub'?[Math.min(1,dry+.09),Math.min(1,dry*.97+.05),dry*.78]:[.91,.9,.88];
   r.colors.push(...p);
  }
 }
 const {tri,q,box,beam,roof}=emitter(rows,true),oak=[.61,.42,.25],wood=[.74,.54,.34],daub=[.94,.86,.67],stone=[.9,.88,.80],tile=[.98,.68,.44],dark=[.42,.39,.32];
 // The lantern sits on and straddles the existing 3.76m rear central roof
 // ridge; two masonry cheeks follow the existing slope rather than floating.
 const c=-1.17,z=c-.34,Z=c+.34,w=.35,roofY=x=>3.76-(Math.abs(x)/.65)*.53,e=4.55,peak=5.06;
 for(const side of[-1,1]){
  const x=side*w,b=roofY(x)-.035;
  q('daub',[x,b,z],[x,b,Z],[x,3.99,Z],[x,3.99,z],[side,0,0],daub);
  box('oak',Math.min(x-side*.043,x+side*.043),Math.max(x-side*.043,x+side*.043),b,4.04,z,Z,oak);
  for(const t of[z+.035,Z-.035])box('oak',x-.047,x+.047,3.97,e,t-.047,t+.047,oak);
  box('oak',x-.050,x+.05,e-.11,e,z-.025,Z+.025,oak);
  // Raised open belfry windows, with broad supporting knee braces, visible
  // against light/shade without billboards or new emissive textures.
  for(const [t,j]of[[z+.08,z+.26],[Z-.08,Z-.26]])beam('oak',[x,4.22,t],[x,4.48,j],.07,.07,oak);
 }
 for(const [t,sgn]of[[z,-1],[Z,1]]){
  // Close the triangular saddle down to the actual extant roof plane.
  const base=roofY(w)-.035;
  q('daub',[-w,base,t],[w,base,t],[w,3.99,t],[-w,3.99,t],[0,0,sgn],daub);
  box('oak',-w-.035,w+.035,3.97,4.06,t-.04,t+.04,oak);
  box('oak',-w-.045,w+.045,4.44,e,t-.04,t+.04,oak);
  tri('daub',[-w,e,t],[w,e,t],[0,peak-.06,t],[0,0,sgn],daub);
  beam('oak',[-w,e,t],[0,peak-.06,t],.065,.065,oak);beam('oak',[w,e,t],[0,peak-.06,t],.065,.065,oak);
  for(const a of[-1,1])beam('oak',[a*.31,4.15,t],[a*.13,4.44,t],.065,.065,oak);
 }
 box('wood',-.36,.36,4.01,4.08,z,Z,wood);
 // Hanging cast bell in a timber yoke, noninteractive architectural prop.
 // The 12 faceted rings are three radii at the skirt, waist and crown,
 // shaded using existing dark PBR material; no extra material draw.
 box('oak',-.38,.38,4.42,4.50,c-.045,c+.045,oak);
 const rings=[[.18,4.11],[.145,4.16],[.093,4.35],[.052,4.42]],N=12,at=([r,y],i)=>[Math.cos(i*Math.PI*2/N)*r,y,c+Math.sin(i*Math.PI*2/N)*r];
 for(let k=0;k<rings.length-1;k++)for(let i=0;i<N;i++){
  const a=(i+.5)*Math.PI*2/N;q('dark',at(rings[k],i),at(rings[k],i+1),at(rings[k+1],i+1),at(rings[k+1],i),[Math.cos(a),.1,Math.sin(a)],dark);
 }
 for(let i=0;i<N;i++)tri('dark',[0,4.13,c],at(rings[0],i+1),at(rings[0],i),[0,-1,0],dark);
 const tiles=roof(.44,e,peak,z-.09,Z+.09,tile);
 // Pair of substantial wooden merchant shutters framing true recessed side
 // loft windows; kept open and at either edge so the original aperture
 // remains visible. Rear and both long sides have understandable structure.
 let shutters=0;
 for(const s of[-1,1]){
  const x=s*1.107,outer=s*1.224;
  for(const center of[-1.56,-.63]){
   for(const k of[-1,1]){
    const zz=center+k*.245,zz2=zz+k*.105;
    const p=[[x,1.76,zz],[outer,1.76,zz2],[outer,2.18,zz2],[x,2.18,zz]];
    q('wood',...p,[s,0,0],wood);q('oak',p[3],p[2],[p[2][0],2.14,p[2][2]],[p[3][0],2.14,p[3][2]],[s,0,0],oak);
    q('oak',p[0],p[1],[p[1][0],1.80,p[1][2]],[p[0][0],1.80,p[0][2]],[s,0,0],oak);
    shutters++;
   }
  }
 }
 let total=0;for(const r of Object.values(rows)){check(r.colors.length===r.positions.length,'all market pigments complete');r.triangles=r.indices.length/3;total+=r.triangles;}
 check(total>before&&total-before<1000,'bounded merchant detail');
 return {actualAddedTriangles:total-before,actualMerchantLanternBelfry:1,actualMerchantLanternRoofTiles:tiles,actualRealCastBellRings:rings.length,actualOpenSideBays:4,actualOuterLoftShutters:shutters,actualPeakM:5.10,actualPinnedMaterialReuse:true,actualRetainedOriginalClothAndGoodsUnchanged:true,actualNoNewMaterialDraws:true,actualNoNewEntityOrCapacity:true,actualNativeAge2BuildingOnly:true};
}
export function appendR21GarrisonMasonry(rows){
 const before=Object.values(rows).reduce((v,r)=>v+r.indices.length/3,0),{tri,q,box,solid}=emitter(rows,false),ash=[.94,.91,.82],stone=[.82,.80,.74],dark=[.42,.40,.34];
 // Substantial double-flue chimney attached to the rear drill hall, below
 // the ridge monitor. It is seated down inside the real masonry walls and
 // above the source roof, not a detached cube on top.
 const x=-.91,X=-.54,z=-1.83,Z=-1.25,b=1.88;
 box('stone',x,X,b,3.90,z,Z,stone);
 for(const [y,Y,pad]of[[2.22,2.35,.035],[3.78,3.93,.048],[3.97,4.09,.075]])box('ashlar',x-pad,X+pad,y,Y,z-pad,Z+pad,ash);
 // Distinct tall clay flue pots, each open dark rim over a hollow throat.
 for(const c of[-1.69,-1.39]){
  const cx=(x+X)/2,R=.115,r=.072,y=4.09,Y=4.46,N=10,pt=(a,h,i)=>[cx+a*Math.cos(i*Math.PI*2/N),h,c+a*Math.sin(i*Math.PI*2/N)];
  for(let i=0;i<N;i++){
   const a=(i+.5)*Math.PI*2/N,n=[Math.cos(a),0,Math.sin(a)];
   q('ashlar',pt(R,y,i),pt(R,y,i+1),pt(R,Y,i+1),pt(R,Y,i),n,[.82,.58,.39]);
   q('ashlar',pt(R,Y,i),pt(R,Y,i+1),pt(r,Y,i+1),pt(r,Y,i),[0,1,0],[.91,.69,.49]);
   q('ashlar',pt(r,Y-.13,i),pt(r,Y-.13,i+1),pt(r,Y,i+1),pt(r,Y,i),n.map(x=>-x),[.59,.41,.27]);
   tri('dark',[cx,Y-.13,c],pt(r,Y-.13,i),pt(r,Y-.13,i+1),[0,1,0],dark);
  }
 }
 // Projecting dressed-stone cornice and slanted load-bearing corbels above
 // main arch. No new volume near the actual .84m gate opening (top y1.54).
 let corbels=0;
 for(const c of[-.46,-.23,0,.23,.46]){
  const x=c-.068,X=c+.068,z=1.956,Z=2.06;
  // Shoulder slopes outward and upward above original arch crown, leaving
  // all original approach and windows intact.
  solid('ashlar',[[x,1.63,z],[X,1.63,z],[X,1.73,Z],[x,1.73,Z],[x,1.80,z],[X,1.80,z],[X,1.80,Z],[x,1.80,Z]],ash);
  corbels++;
 }
 for(let i=0;i<6;i++)box('ashlar',-.55+i*.184,-.371+i*.184,1.80,1.896,1.947,2.068,ash);
 // True inset profile and graded re-used slate; keep main military roof
 // slate blue-gray rather than merchant's warm copper/terracotta timbers.
 for(let i=0;i<rows.shingle.colors.length;i+=3){
  const c=rows.shingle.colors.slice(i,i+3),v=(c[0]+c[1]+c[2])/3;
  rows.shingle.colors.splice(i,3,v*.65,v*.82,Math.min(1,v*1.04));
 }
 let total=0;for(const [k,r]of Object.entries(rows)){check(!r.colors||r.colors.length===r.positions.length,'garrison pigment closure '+k);r.triangles=r.indices.length/3;total+=r.triangles;}
 check(total>before&&total-before<600,'bounded flue/gate architecture');
 return {actualAddedTriangles:total-before,actualAttachedMasonryChimneys:1,actualHollowClayFluePots:2,actualStoneGateCorniceCorbels:corbels,actualOriginalGateOpening:.84,actualOriginalClearLane:1.08,actualNoNewMaterialDraws:true,actualNativeFootprintUnchanged:true,actualCommercialTerracottaVersusMilitarySlate:true};
}
"""

def transform_scene(s):
 s=once(s,'./compatibility-r20-town-pilot.mjs','./compatibility-r21-town-pilot.mjs')
 return once(s,'./compatibility-r12-garrison-pilot.mjs','./compatibility-r21-garrison-pilot.mjs')

def overlay(p):
 d=Path(p)/'runtime'
 out={'runtime/compatibility-r21-paid-architecture.mjs':DETAIL.encode()}
 market=(d/'compatibility-r17-market-exchange.mjs').read_text()
 market=once(market,"import {matureMarketGeometry} from './r285-market-geometry-clerestory.mjs';","import {matureMarketGeometry} from './r285-market-geometry-clerestory.mjs';\nimport {appendR21MerchantLantern} from './compatibility-r21-paid-architecture.mjs';")
 market=once(market,"let total=0;for(const r of Object.values(rows))","const merchant=appendR21MerchantLantern(rows);\n let total=0;for(const r of Object.values(rows))")
 market=once(market,"actualR17CoveredMarketAisles:{...aisle.stats","actualR21MerchantLantern:merchant,actualR17CoveredMarketAisles:{...aisle.stats")
 # Keep original donor material untouched; per-market clone only if required
 # to enable authored vertex colors, retaining all source map references.
 market=once(market,"const authored=openTradeArchitectureGeometry(),parts=Object.entries(authored.rows).map(([k,v])=>{const mat=materialContext.materials.get(k);if(!mat?.isMeshStandardMaterial)fail('exact shared original PBR '+k);const g=geom(v);ensureAuthoredVertexColor(g,mat);return{k,g,mat};});",
 "const authored=openTradeArchitectureGeometry(),marketPigmented=[];\n const parts=Object.entries(authored.rows).map(([k,v])=>{const donor=materialContext.materials.get(k);if(!donor?.isMeshStandardMaterial)fail('exact shared original PBR '+k);const mat=donor.vertexColors?donor:donor.clone();if(mat!==donor){mat.vertexColors=true;marketPigmented.push(mat);if(mat.map!==donor.map||mat.normalMap!==donor.normalMap||mat.roughnessMap!==donor.roughnessMap)fail('R21 exact original licensed map objects');}const g=geom(v);ensureAuthoredVertexColor(g,mat);return{k,g,mat};});")
 market=once(market,'authored.triangles!==5370||authored.authored_delta!==1128','authored.triangles!==5370+authored.actualR21MerchantLantern.actualAddedTriangles||authored.authored_delta!==1128+authored.actualR21MerchantLantern.actualAddedTriangles')
 market=once(market,'total!==7050','total!==7050+authored.actualR21MerchantLantern.actualAddedTriangles')
 market=once(market,'actualR17CoveredMarketAisles:authored.actualR17CoveredMarketAisles,','actualR17CoveredMarketAisles:authored.actualR17CoveredMarketAisles,actualR21MerchantLantern:authored.actualR21MerchantLantern,')
 market=once(market,'actual_market_clerestory_peak:3.76','actual_market_clerestory_peak:3.76,actual_market_merchant_lantern_peak:5.10')
 market=once(market,'dispose(){for(const x of parts)x.g.dispose();}', 'dispose(){for(const x of parts)x.g.dispose();for(const m of marketPigmented)m.dispose();}')
 out['runtime/compatibility-r21-market-exchange.mjs']=market.encode()
 town=(d/'compatibility-r20-town-pilot.mjs').read_text()
 town=once(town,'./compatibility-r17-market-exchange.mjs','./compatibility-r21-market-exchange.mjs')
 town=town.replace('localPaidMarket?7050:candidateCoherentSettlementArt?6210:5002','localPaidMarket?7050+composed.evidence.actualR21MerchantLantern.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002',1)
 town=once(town,'o.tested===(localPaidMarket?7050:candidateCoherentSettlementArt?6210:5002)','o.tested===(localPaidMarket?7050+o.market.actualR21MerchantLantern.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002)')
 town=once(town,'localPaidMarket&&composed?.evidence?.actualR17CoveredMarketAisles?.actualAddedTriangles!==840','localPaidMarket&&(composed?.evidence?.actualR17CoveredMarketAisles?.actualAddedTriangles!==840||composed?.evidence?.actualR21MerchantLantern?.actualMerchantLanternBelfry!==1)')
 out['runtime/compatibility-r21-town-pilot.mjs']=town.encode()
 old=(d/'compatibility-r12-garrison-geometry.mjs').read_text()
 old=once(old,'export const GARRISON_FRONTAGE=',"import {appendR21GarrisonMasonry} from './compatibility-r21-paid-architecture.mjs';\nexport const GARRISON_FRONTAGE=")
 old=once(old,'if(roofRow.colors.length!==roofRow.positions.length)','const r21=appendR21GarrisonMasonry(rows);\n if(roofRow.colors.length!==roofRow.positions.length)')
 old=once(old,'actualR12SourceTextureAndTerrainFootprintPreserved:true','actualR21GarrisonMasonry:r21,actualR12SourceTextureAndTerrainFootprintPreserved:true')
 out['runtime/compatibility-r21-garrison-geometry.mjs']=old.encode()
 front=(d/'compatibility-r12-garrison-frontage.mjs').read_text()
 front=once(front,'./compatibility-r12-garrison-geometry.mjs','./compatibility-r21-garrison-geometry.mjs')
 front=once(front,'data.triangles!==5854','data.triangles!==5854+data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles')
 front=once(front,'new_triangles:5854','new_triangles:total')
 out['runtime/compatibility-r21-garrison-frontage.mjs']=front.encode()
 pilot=(d/'compatibility-r12-garrison-pilot.mjs').read_text()
 pilot=once(pilot,'./compatibility-r12-garrison-frontage.mjs','./compatibility-r21-garrison-frontage.mjs')
 pilot=once(pilot,'o.triangles!==5854','o.triangles!==5854+g?.actualR21GarrisonMasonry?.actualAddedTriangles||g?.actualR21GarrisonMasonry?.actualAttachedMasonryChimneys!==1')
 out['runtime/compatibility-r21-garrison-pilot.mjs']=pilot.encode()
 return out
