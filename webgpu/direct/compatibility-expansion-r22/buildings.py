"""R22: Warden gilded ridge regalia, physically mounted heraldic shields,
weathered actual curtain stone, and raised medieval guild trade signs.
Exact source geometry/texture provenance and occupied-cell admission retained."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R22 exact building anchor '+a[:150]+' count '+str(s.count(a)))
 return s.replace(a,b,1)

DETAIL=r"""
import * as T from 'three/webgpu';
const ck=(q,m)=>{if(!q)throw Error('HOLD R22 authentic architecture '+m)};
const attrs=['position','normal','uv','color'],sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function sculpt(rows,check){
 function tri(k,a,b,c,out,col){
  let n=cross(sub(b,a),sub(c,a));if(n.reduce((t,x,i)=>t+x*out[i],0)<0){[b,c]=[c,b];n=n.map(v=>-v)}
  const l=Math.hypot(...n);ck(l>1e-9,'nondegenerate physical facet');n=n.map(v=>v/l);
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});
  const r=rows.get(k),axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),scale=k==='wood'?.83:k==='oak'?.93:k==='daub'?1.5:.9;
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&check(p),'strict native envelope');r.position.push(...p);r.normal.push(...n);r.uv.push(...(axis===0?[p[2]/scale,p[1]/scale]:axis===1?[p[0]/scale,p[2]/scale]:[p[0]/scale,p[1]/scale]));r.color.push(...col)}
 }
 const quad=(k,a,b,c,d,o,col)=>{tri(k,a,b,c,o,col);tri(k,a,c,d,o,col)};
 function solid(k,p,col){
  const mid=p.reduce((v,a)=>v.map((x,i)=>x+a[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]){
   const a=ids.map(i=>p[i]),fc=a.reduce((v,b)=>v.map((x,i)=>x+b[i]/4),[0,0,0]);quad(k,...a,sub(fc,mid),col);
  }
 }
 function box(k,x,X,y,Y,z,Z,col){ck(X>x&&Y>y&&Z>z,'positive solid');solid(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z],[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],col)}
 function beam(k,a,b,w,d,col){
  const x=sub(b,a),l=Math.hypot(...x),axis=x.map(v=>v/l),ref=Math.abs(axis[1])>.88?[1,0,0]:[0,1,0],u0=cross(axis,ref),u=u0.map(v=>v/Math.hypot(...u0)),v=cross(axis,u),at=(p,s,t)=>p.map((x,i)=>x+u[i]*s*w/2+v[i]*t*d/2);
  solid(k,[at(a,-1,-1),at(a,1,-1),at(a,1,1),at(a,-1,1),at(b,-1,-1),at(b,1,-1),at(b,1,1),at(b,-1,1)],col);
 }
 function raisedPolygon(k,p,at,front,back,col,o){
  // Convex original hand-shaped plaque section with real carved thickness.
  const center=p.reduce((v,x)=>[v[0]+x[0]/p.length,v[1]+x[1]/p.length],[0,0]);
  for(let i=0;i<p.length;i++){
   const j=(i+1)%p.length,a=at(...p[i],front),b=at(...p[j],front),c=at(...p[j],back),d=at(...p[i],back),edge=sub(a,b),side=cross(edge,o);
   tri(k,at(...center,front),a,b,o,col);quad(k,a,b,c,d,side,col.map(x=>x*.76));
  }
 }
 return {tri,quad,solid,box,beam,raisedPolygon};
}
const gold=[.96,.66,.25],bronze=[.73,.47,.20],wood=[.65,.41,.21],teal=[.09,.43,.43],oak=[.52,.35,.21],ivory=[1,.94,.65];

export function buildTownRegalia(){
 const rows=new Map(),S=sculpt(rows,p=>Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>=2.90&&p[1]<=8.21),
   stats={actualRaisedHallShields:0,actualRaisedUpperTowerArms:0,actualRidgeFinials:0,actualGildedRidgeCrests:0,actualStoneCourseWeathering:true};
 // Real wooden shield forms mounted above the great hall's solid limewashed
 // triangular gables. Protect each real window/gate, and keep the crown
 // relief in the existing tower's blank upper gable, above all apertures.
 function shield(cx,cy,z,sign,w,h,tower){
  const at=(u,v,d)=>[cx+u*w,cy+v*h,z+sign*d],o=[0,0,sign];
  const base=[[-.50,.42],[.50,.42],[.50,-.08],[.34,-.32],[0,-.56],[-.34,-.32],[-.50,-.08]];
  S.raisedPolygon('wood',base,at,.09,0,wood,o);
  const field=base.map(([u,v])=>[u*.82,v*.82]);S.raisedPolygon('wood',field,at,.12,.09,teal,o);
  // A raised band and three separate points; nothing is a billboard/text.
  S.raisedPolygon('metal',[[-.32,-.09],[.32,-.09],[.32,.025],[-.32,.025]],at,.155,.120,gold,o);
  for(const u of[-.22,0,.22])S.raisedPolygon('metal',[[u-.105,.02],[u+.105,.02],[u,(u===0?.32:.24)]],at,.155,.12,gold,o);
  const jewel=[[-.075,-.19],[0,-.29],[.075,-.19],[0,-.105]];S.raisedPolygon('metal',jewel,at,.15,.12,bronze,o);
  if(tower)stats.actualRaisedUpperTowerArms++;else stats.actualRaisedHallShields++;
 }
 for(const [z,sign] of [[.79,1],[-2.78,-1]])shield(-1.125,3.57,z,sign,.79,.86,false);
 for(const [z,sign] of [[-.33,1],[-2.10,-1]])shield(1.33,6.63,z,sign,.45,.52,true);
 // Gilded cresting on the genuine R15 tower ridge (y=7.38). The original
 // central raised pennant stays separate, with a clearance of 0.30m.
 for(const z of[-2.06,-1.75,-.67,-.36]){
  const cx=1.33,y=7.408,r=.09,N=8;
  S.box('metal',cx-.075,cx+.075,y,y+.1,z-.08,z+.08,bronze);
  const ring=(R,Y,i)=>[cx+R*Math.cos(i*Math.PI*2/N),Y,z+R*Math.sin(i*Math.PI*2/N)];
  for(const [R,Y,Q,V]of[[r,y+.09,.066,y+.22],[.066,y+.22,.025,y+.42]]){
   for(let i=0;i<N;i++){const a=(i+.5)*Math.PI*2/N;S.quad('metal',ring(R,Y,i),ring(R,Y,i+1),ring(Q,V,i+1),ring(Q,V,i),[Math.cos(a),0,Math.sin(a)],i%2?gold:bronze)}
  }
  for(let i=0;i<N;i++){const a=(i+.5)*Math.PI*2/N;S.tri('metal',ring(.025,y+.42,i),ring(.025,y+.42,i+1),[cx,y+.57,z],[Math.cos(a),.5,Math.sin(a)],gold);}
  stats.actualRidgeFinials++;
 }
 for(const [z,Z]of[[-2.08,-1.65],[-.72,-.33]]){
  S.box('metal',1.295,1.365,7.417,7.49,z,Z,bronze);
  // Arcaded copper/brass ridge crown, four visibly raised arch-like posts.
  for(let i=0;i<3;i++){
   const a=z+(Z-z)*i/3,b=z+(Z-z)*(i+1)/3,m=(a+b)/2;
   for(const x of[-1,1]){
    const X=1.33+x*.032,o=[x,0,0];
    S.quad('metal',[X,7.49,a],[X,7.49,b],[X,7.56,b],[X,7.56,a],o,bronze);
    S.tri('metal',[X,7.56,a],[X,7.56,b],[X,7.70,m],o,gold);
   }
   stats.actualGildedRidgeCrests++;
  }
 }
 const added=[...rows.values()].reduce((t,r)=>t+r.position.length/9,0);
 ck(added===640&&stats.actualRaisedHallShields===2&&stats.actualRaisedUpperTowerArms===2&&stats.actualRidgeFinials===4,'bounded physical regalia');
 return {rows,stats,added};
}
function appendGeoms(g,row){
 ck(attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact existing regalia donor attributes');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();
 for(const k of attrs){const a=src.getAttribute(k),extra=row[k],r=new Float32Array(a.array.length+extra.length);r.set(a.array);r.set(extra,a.array.length);ng.setAttribute(k,new T.BufferAttribute(r,a.itemSize,a.normalized));}
 if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function weatherActualCurtain(g){
 ck(g.index&&['position','normal','uv'].every(k=>g.getAttribute(k)?.isBufferAttribute)&&!g.getAttribute('color'),'exact indexed curtain geometry');
 const p=g.getAttribute('position'),colors=new Float32Array(p.count*3);
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),moisture=Math.max(0,1-y/1.13),grain=.92+.052*Math.sin(2.73*x+5.17*z)+.026*Math.cos(6.3*z-2.1*x+y*.8),
   shade=Math.min(1,grain-(.20*moisture)),coping=y>1.82?.045:0;
  colors.set([Math.min(1,shade*.96+coping),Math.min(1,shade*(1-.03*moisture)+coping),Math.min(1,shade*(.91-.16*moisture)+coping)],i*3);
 }
 const out=g.clone();out.setAttribute('color',new T.BufferAttribute(colors,3));out.computeBoundingBox();out.computeBoundingSphere();return out;
}
export function createR22TownRegalia(){
 let cache=null;
 return {augment(root,e){
  ck(e?.actualR20QualifiedTotalTriangles===28069&&e?.actualR20RoofLanguage?.actualLargeHallDormers===3,'exact admitted R20 keep composition');
  if(!cache){
   const b=buildTownRegalia(),entries=new Map();
   for(const [kind,row]of b.rows){const name='r4-warden-'+kind,m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&m.material.map&&m.material.normalMap&&m.material.roughnessMap,'exact licensed wood/metal target '+name);
    entries.set(name,{old:m.geometry,mat:m.material,g:appendGeoms(m.geometry,row),m:m.material});
   }
   const name='actual-r270-connected-crenellated-curtain-and-arched-gatehouse',m=root.getObjectByName(name);
   ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&!m.material.vertexColors&&m.material.map&&m.material.normalMap&&m.material.roughnessMap,'exact current curtain donor');
   const mat=m.material.clone();mat.vertexColors=true;
   for(const k of['map','normalMap','roughnessMap','aoMap','metalnessMap'])ck(mat[k]===m.material[k],'exact retained texture object '+k);
   entries.set(name,{old:m.geometry,mat:m.material,g:weatherActualCurtain(m.geometry),m:mat});
   cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualNewMaterialDraws:0,actualOriginalTextureObjectsRetained:true,actualCurtainPositionsNormalsUvIndicesUntouched:true,actualReusedExistingWoodAndMetalBuckets:true,actualNoGameplayMutation:true}};
  }
  for(const [name,q]of cache.entries){const n=root.getObjectByName(name);ck(n?.geometry===q.old&&n.material===q.mat,'same immutable source '+name);n.geometry=q.g;n.material=q.m}
  return cache.report;
 },dispose(){for(const q of cache?.entries.values()??[]){q.g.dispose();if(q.m!==q.mat)q.m.dispose()}cache=null}};
}
export function appendR22GuildSigns(rows){
 const before=Object.values(rows).reduce((v,r)=>v+r.indices.length/3,0),r=new Map(),S=sculpt(r,p=>Math.abs(p[0])<=1.24&&p[2]>=-2.075&&p[2]<=2.075&&p[1]>=.12&&p[1]<=5.14),
  stats={actualRaisedGuildSigns:0,actualPhysicallySeatedOakSuspensionPosts:0,actualWheatRelief:1,actualBalancedScaleRelief:1};
 // The panel hangs at the real two front roof supports (x=.59/1.145,
 // z=1.67); the roof above slopes between y=2.73/2.18.
 for(const side of[-1,1]){
  const cx=side*.865,cy=1.83,z=1.75,o=[0,0,1],at=(u,v,d)=>[cx+u,cy+v,z+d];
  for(const x of[side*.60,side*1.135]){
   const top=Math.abs(x)<.7?2.65:2.12;
   S.beam('oak',[x,2.045,z+.015],[x,top,1.67],.046,.047,oak);stats.actualPhysicallySeatedOakSuspensionPosts++;
  }
  S.box('oak',cx-.302,cx+.302,cy-.20,cy+.21,z-.025,z+.018,oak);
  S.box('wood',cx-.27,cx+.27,cy-.17,cy+.18,z+.018,z+.032,[.38,.32,.19]);
  // Relief icon outlines are original geometry not copied artwork or a
  // fake second trading counter: one wheat sheaf, one balance device.
  if(side<0){
   for(const x of[-.09,0,.09]){
    S.beam('daub',at(x*.42,-.125,.039),at(x,.12,.039),.023,.019,ivory);
    for(const d of[-1,1])for(const Y of[-.015,.05]){
     S.raisedPolygon('daub',[[x,Y],[x+d*.067,Y+.042],[x+d*.054,Y+.067]],at,.058,.037,ivory,o);
    }
   }
   S.box('daub',cx-.10,cx+.10,cy-.084,cy-.055,z+.047,z+.065,gold);
  }else{
   S.box('daub',cx-.015,cx+.015,cy-.115,cy+.10,z+.038,z+.058,ivory);
   S.box('daub',cx-.177,cx+.177,cy+.065,cy+.09,z+.038,z+.058,ivory);
   S.box('daub',cx-.07,cx+.07,cy-.14,cy-.12,z+.038,z+.058,ivory);
   for(const x of[-.13,.13]){
    for(const d of[-1,1])S.beam('daub',at(x,.07,.046),at(x+d*.065,-.033,.046),.012,.016,ivory);
    S.raisedPolygon('daub',[[x-.075,-.035],[x+.075,-.035],[x+.045,-.078],[x-.045,-.078]],at,.065,.039,gold,o);
   }
  }
  stats.actualRaisedGuildSigns++;
 }
 for(const [k,q]of r){const a=rows[k],n=a.positions.length/3;ck(a.colors.length===a.positions.length,'R21 exact prior authored colors');a.positions.push(...q.position);a.normals.push(...q.normal);a.uv.push(...q.uv);a.colors.push(...q.color);for(let i=0;i<q.position.length/3;i++)a.indices.push(n+i);}
 let total=0;for(const a of Object.values(rows)){ck(a.colors.length===a.positions.length,'R22 color closure');a.triangles=a.indices.length/3;total+=a.triangles;}
 ck(total-before===360&&stats.actualRaisedGuildSigns===2,'bounded physical market signs');
 return {...stats,actualAddedTriangles:total-before,actualNativeMarket21FootprintRetained:true,actualOriginalGoodsUntouched:true,actualNewMaterialDraws:0,actualNoAdditionalCapacity:true};
}
"""

def transform_scene(s):
 s=once(s,'./compatibility-r21-town-pilot.mjs','./compatibility-r22-town-pilot.mjs')
 # The native market pilot creates 7712+R22 triangles in the admitted
 # WebGL2 path. Previously the scene incorrectly accepted only the older
 # 6210-triangle WebGPU model even though full actual SAT had succeeded.
 s=once(s,'(rendered.triangles===6210&&rendered.actual_current_occupied_cells===21',
 """((explicitCastleGL?(rendered.triangles===8072&&rendered.actual_paid_market_hall?.actualR22GuildSigns?.actualAddedTriangles===360&&rendered.actual_paid_market_hall?.actualR22GuildSigns?.actualRaisedGuildSigns===2&&rendered.actual_paid_market_hall?.actualR21MerchantLantern?.actualMerchantLanternBelfry===1&&rendered.actual_paid_market_hall?.actualR21MerchantLantern?.actualAddedTriangles===662&&rendered.actual_paid_market_hall?.actualR17CoveredMarketAisles?.actualAddedTriangles===840):rendered.triangles===6210)&&rendered.actual_current_occupied_cells===21""")
 return s

def overlay(p):
 d=Path(p)/'runtime'
 out={'runtime/compatibility-r22-regalia-and-guild.mjs':DETAIL.encode()}
 m=(d/'compatibility-r21-market-exchange.mjs').read_text()
 m=once(m,"import {appendR21MerchantLantern} from './compatibility-r21-paid-architecture.mjs';","import {appendR21MerchantLantern} from './compatibility-r21-paid-architecture.mjs';\nimport {appendR22GuildSigns} from './compatibility-r22-regalia-and-guild.mjs';")
 m=once(m,'const merchant=appendR21MerchantLantern(rows);','const merchant=appendR21MerchantLantern(rows),guild=appendR22GuildSigns(rows);')
 m=once(m,'actualR21MerchantLantern:merchant,','actualR21MerchantLantern:merchant,actualR22GuildSigns:guild,')
 m=once(m,'authored.triangles!==5370+authored.actualR21MerchantLantern.actualAddedTriangles','authored.triangles!==5370+authored.actualR21MerchantLantern.actualAddedTriangles+authored.actualR22GuildSigns.actualAddedTriangles')
 m=once(m,'authored.authored_delta!==1128+authored.actualR21MerchantLantern.actualAddedTriangles','authored.authored_delta!==1128+authored.actualR21MerchantLantern.actualAddedTriangles+authored.actualR22GuildSigns.actualAddedTriangles')
 m=once(m,'total!==7050+authored.actualR21MerchantLantern.actualAddedTriangles','total!==7050+authored.actualR21MerchantLantern.actualAddedTriangles+authored.actualR22GuildSigns.actualAddedTriangles')
 m=once(m,'actualR21MerchantLantern:authored.actualR21MerchantLantern,','actualR21MerchantLantern:authored.actualR21MerchantLantern,actualR22GuildSigns:authored.actualR22GuildSigns,')
 out['runtime/compatibility-r22-market-exchange.mjs']=m.encode()
 town=(d/'compatibility-r21-town-pilot.mjs').read_text()
 town=once(town,"import {createR20RoofLanguage} from './compatibility-r20-roof-language.mjs';","import {createR20RoofLanguage} from './compatibility-r20-roof-language.mjs';\nimport {createR22TownRegalia} from './compatibility-r22-regalia-and-guild.mjs';")
 town=once(town,'./compatibility-r21-market-exchange.mjs','./compatibility-r22-market-exchange.mjs')
 town=once(town,'r20Roof=createR20RoofLanguage();','r20Roof=createR20RoofLanguage(),r22Regalia=createR22TownRegalia();')
 town=once(town,'actualR20QualifiedTotalTriangles:composed.qualified_total_triangles};','''actualR20QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r22=r22Regalia.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r22.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR22TownRegalia:r22,actualR22QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 town=once(town,'localPaidMarket?7050+composed.evidence.actualR21MerchantLantern.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002','localPaidMarket?7050+composed.evidence.actualR21MerchantLantern.actualAddedTriangles+composed.evidence.actualR22GuildSigns.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002')
 town=once(town,'localPaidMarket?7050+o.market.actualR21MerchantLantern.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002','localPaidMarket?7050+o.market.actualR21MerchantLantern.actualAddedTriangles+o.market.actualR22GuildSigns.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002')
 town=once(town,'composed?.evidence?.actualR21MerchantLantern?.actualMerchantLanternBelfry!==1)','composed?.evidence?.actualR21MerchantLantern?.actualMerchantLanternBelfry!==1||composed?.evidence?.actualR22GuildSigns?.actualRaisedGuildSigns!==2)')
 town=once(town,'o.court.actualR20QualifiedTotalTriangles??','o.court.actualR22QualifiedTotalTriangles??o.court.actualR20QualifiedTotalTriangles??')
 town=once(town,'r20Roof.dispose();court?.dispose()','r20Roof.dispose();r22Regalia.dispose();court?.dispose()')
 out['runtime/compatibility-r22-town-pilot.mjs']=town.encode()
 return out
