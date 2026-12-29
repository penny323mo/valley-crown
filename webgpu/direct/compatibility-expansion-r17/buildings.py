"""R17 native paid market: two open covered trade aisles with original PBR materials.
Actual 4P Timber completed 21 cells only; source canopy/goods/authority unchanged.
"""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R17 exact architecture anchor '+a[:100])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r16-town-pilot.mjs','./compatibility-r17-town-pilot.mjs')

# Two broad roofs turn the formerly exposed front stall into a distinctive
# three-part medieval covered exchange. No replacement native site or stock.
AISLES=r'''
export function buildR17MarketAisles(){
 const mats=['stone','oak','wood','shingle'], rows=Object.fromEntries(mats.map(k=>[k,{positions:[],normals:[],uv:[],indices:[]}]));
 const stats={actualR17CoveredAisles:2,actualR17CoveredRoofAreaMetres2:0,actualR17RoofCourses:0,actualR17PhysicalRoofTiles:0,actualR17StonePierBases:0,actualR17OpenFrontBays:2,actualR17AncillaryCapacityAdded:0,actualR17CentralClothLaneWidthMetres:1.04};
 const check=(q,m)=>{if(!q)throw Error('R17 covered trade aisle '+m)};
 const minus=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 function tri(k,a,b,c,out){
  let n=cross(minus(b,a),minus(c,a));if(n.reduce((v,x,i)=>v+x*out[i],0)<0){[b,c]=[c,b];n=n.map(v=>-v);}
  const l=Math.hypot(...n);check(l>1e-10,'physical facet');n=n.map(v=>v/l);
  const r=rows[k],off=r.positions.length/3,ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),scale=k==='shingle'?1.25:k==='stone'?.76:k==='oak'?1.06:.88;
  for(const p of[a,b,c]){check(p.every(Number.isFinite)&&Math.abs(p[0])<=1.25&&p[2]>=-.075&&p[2]<=1.84&&p[1]>=.19&&p[1]<=2.96,'fit strictly inside native market21 envelope');r.positions.push(...p);r.normals.push(...n);r.uv.push(...(ax===1?[p[0]*scale,p[2]*scale]:ax===0?[p[2]*scale,p[1]*scale]:[p[0]*scale,p[1]*scale]));}
  r.indices.push(off,off+1,off+2);
 }
 const q=(k,a,b,c,d,n)=>{tri(k,a,b,c,n);tri(k,a,c,d,n)};
 function solid(k,p){
  const mid=p.reduce((v,a)=>v.map((x,i)=>x+a[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]){
   const a=ids.map(i=>p[i]),fc=a.reduce((v,b)=>v.map((x,i)=>x+b[i]/4),[0,0,0]);q(k,...a,minus(fc,mid));
  }
 }
 function box(k,x0,x1,y0,y1,z0,z1){check(x0<x1&&y0<y1&&z0<z1,'positive authored solid');solid(k,[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]]);}
 function signedBox(k,sign,x0,x1,y0,y1,z0,z1){box(k,Math.min(sign*x0,sign*x1),Math.max(sign*x0,sign*x1),y0,y1,z0,z1);}
 function brace(k,a,b,w,d){
  const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy),u=-dy/len*w/2,v=dx/len*w/2;
  const at=(p,s,z)=>[p[0]+u*s,p[1]+v*s,p[2]+z*d/2];
  solid(k,[at(a,-1,-1),at(b,-1,-1),at(b,1,-1),at(a,1,-1),at(a,-1,1),at(b,-1,1),at(b,1,1),at(a,1,1)]);
 }
 // Two flanking pitched aisle roofs, over front trade bays, extend the
 // previous rear clerestory silhouette into the street while leaving the
 // centre 1.04m canvas lane uncovered from above. Original stall canopy and
 // genuine retained bread/barrel/basket source geometry do not move.
 const inner=.52,outer=1.235,Z0=.018,Z1=1.78,HI=2.855,LO=2.165;
 for(const s of[-1,1]){
  const normal=[s*(HI-LO),outer-inner,0];
  const at=(t,z,up=0)=>[s*(inner+(outer-inner)*t),HI+(LO-HI)*t+up,z];
  // Connected, visibly thick roof planes, exposed fascia in timber. The
  // rear edge touches the earlier hall's front roof (z=.085).
  q('shingle',at(0,Z0),at(1,Z0),at(1,Z1),at(0,Z1),normal);
  q('wood',at(0,Z0,-.068),at(0,Z1,-.068),at(1,Z1,-.068),at(1,Z0,-.068),[0,-1,0]);
  for(const [t,n] of [[0,[-s,0,0]],[1,[s,0,0]]])q('oak',at(t,Z0,-.068),at(t,Z1,-.068),at(t,Z1),at(t,Z0),n);
  for(const [z,n]of[[Z0,[0,0,-1]],[Z1,[0,0,1]]])q('oak',at(0,z,-.068),at(0,z),at(1,z),at(1,z,-.068),n);
  // Genuine staggered, overlapping courses rather than a flat triangular
  // decal. Pitched front roofs remain inside actual 21-cell cross.
  const N=6,M=8;
  for(let i=0;i<N;i++){
   const t0=i/N,t1=Math.min(.996,(i+1.05)/N),dz=(Z1-Z0)/M;
   stats.actualR17RoofCourses++;
   for(let j=-1;j<M;j++){
    const z0=Math.max(Z0+.004,Z0+(j+(i%2)*.5)*dz+.004),z1=Math.min(Z1-.004,Z0+(j+1+(i%2)*.5)*dz-.004);if(z1-z0<.035)continue;
    q('shingle',at(t0,z0,.014),at(t1,z0,.026),at(t1,z1,.026),at(t0,z1,.014),normal);
    q('shingle',at(t1,z0,.002),at(t1,z1,.002),at(t1,z1,.026),at(t1,z0,.026),[s,.12,0]);
    stats.actualR17PhysicalRoofTiles++;
   }
  }
  // Real oak load-bearing posts and raised stone plinths on the existing
  // platform, physically supporting the inner and outer roof edges. Keep
  // front corridor centre open; never introduce a new gameplay collision.
  for(const z of [.24,1.67])for(const [x,top]of[[.59,2.73],[1.145,2.18]]){
   signedBox('stone',s,x-.09,x+.09,.20,.40,z-.08,z+.08);
   signedBox('oak',s,x-.043,x+.043,.4,top,z-.043,z+.043);
   stats.actualR17StonePierBases++;
  }
  for(const [x,y]of[[.59,2.73],[1.145,2.18]]){
   signedBox('oak',s,x-.049,x+.049,y-.10,y, Z0+.05,Z1-.04);
  }
  // Sloping roof trusses span both existing posts. Front/between/back
  // leave an inviting tall open bay, with a lower visible canopy in centre.
  for(const z of [.24,.94,1.67]){
   brace('oak',[s*.59,2.64,z],[s*1.145,2.10,z],.075,.078);
  }
  for(const z of [.24,1.67]){
   brace('oak',[s*.59,2.12,z],[s*.91,2.32,z],.064,.068);
   brace('oak',[s*1.145,1.69,z],[s*.91,2.30,z],.064,.068);
  }
 }
 stats.actualR17CoveredRoofAreaMetres2=2*(outer-inner)*(Z1-Z0);
 const triangles=Object.values(rows).reduce((n,r)=>n+r.indices.length/3,0);
 check(triangles===840&&stats.actualR17PhysicalRoofTiles===102&&stats.actualR17StonePierBases===8,'bounded complete covered architecture');
 return {rows,triangles,stats};
}
'''

def transform_market(s):
 s=once(s,'export function openTradeArchitectureGeometry(){',AISLES+'\nexport function openTradeArchitectureGeometry(){')
 s=once(s,'let total=0;for(const r of Object.values(rows)){r.triangles=r.indices.length/3;total+=r.triangles;}return{rows,triangles:total,authored_delta:total-4242,actualMarketClerestory:out.actualMarketClerestory};', '''const aisle=buildR17MarketAisles();
 for(const [kind,r] of Object.entries(aisle.rows)){const d=rows[kind],off=d.positions.length/3;d.positions.push(...r.positions);d.normals.push(...r.normals);d.uv.push(...r.uv);d.indices.push(...r.indices.map(i=>i+off));}
 let total=0;for(const r of Object.values(rows)){r.triangles=r.indices.length/3;total+=r.triangles;}
 return{rows,triangles:total,authored_delta:total-4242,actualMarketClerestory:out.actualMarketClerestory,actualR17CoveredMarketAisles:{...aisle.stats,actualAddedTriangles:aisle.triangles,actualPriorAuthoredTriangles:4530,actualOriginalSourcePBRMaterialObjectsUnchanged:true,actualNativeFootprintUnchanged:true,actualCentralOriginalCanopyGoodsUnchanged:true,actualNoNewMaterialDraws:true}};
''')
 s=once(s,'authored.triangles!==4530||authored.authored_delta!==288||total!==6210','authored.triangles!==5370||authored.authored_delta!==1128||authored.actualR17CoveredMarketAisles.actualAddedTriangles!==840||total!==7050')
 s=once(s,'actualMarketClerestory:authored.actualMarketClerestory,','actualMarketClerestory:authored.actualMarketClerestory,actualR17CoveredMarketAisles:authored.actualR17CoveredMarketAisles,')
 return s

def transform_town(s):
 s=once(s,"localPaidMarket?'./compatibility-r5-market-exchange-host-r6.mjs'","localPaidMarket?'./compatibility-r17-market-exchange.mjs'")
 s=once(s,"triangles(node)!==(candidateCoherentSettlementArt||localPaidMarket?6210:5002)","triangles(node)!==(localPaidMarket?7050:candidateCoherentSettlementArt?6210:5002)||localPaidMarket&&composed?.evidence?.actualR17CoveredMarketAisles?.actualAddedTriangles!==840")
 s=once(s,"o.tested===(candidateCoherentSettlementArt||localPaidMarket?6210:5002)","o.tested===(localPaidMarket?7050:candidateCoherentSettlementArt?6210:5002)")
 return s

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r17-town-pilot.mjs':transform_town((d/'compatibility-r16-town-pilot.mjs').read_text()).encode(),
         'runtime/compatibility-r17-market-exchange.mjs':transform_market((d/'compatibility-r5-market-exchange-host-r6.mjs').read_text()).encode()}
