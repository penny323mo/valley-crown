"""R16 replace four crenellated outer corner crowns with medieval roofed watchtowers.
Exact R15 only; current keep placement, collision, fog and PBR donors unchanged.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R16 exact architecture anchor '+a[:80])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r15-town-pilot.mjs','./compatibility-r16-town-pilot.mjs')

def transform_town(s):
 s=once(s,"import {createR15CrownTower} from './compatibility-r15-crown-tower.mjs';", "import {createR15CrownTower} from './compatibility-r15-crown-tower.mjs';\nimport {createR16CornerTowers} from './compatibility-r16-corner-towers.mjs';")
 s=once(s,'r15Tower=createR15CrownTower();','r15Tower=createR15CrownTower(),r16Corners=createR16CornerTowers();')
 s=once(s,'composed.evidence={...composed.evidence,actualR15CrownTower:r15,actualR15QualifiedTotalTriangles:composed.qualified_total_triangles};','''composed.evidence={...composed.evidence,actualR15CrownTower:r15,actualR15QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r16=r16Corners.replace(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r16.actualNetTriangles;
       composed.evidence={...composed.evidence,actualR16CornerTowers:r16,actualR16QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 s=once(s,'o.court.actualR15QualifiedTotalTriangles??','o.court.actualR16QualifiedTotalTriangles??o.court.actualR15QualifiedTotalTriangles??')
 s=once(s,'r15Tower.dispose();court?.dispose();','r15Tower.dispose();r16Corners.dispose();court?.dispose();')
 return s

ART=r'''import * as T from 'three/webgpu';
import {matureFortressGeometry} from './mature-fortress-geometry.mjs';
// Roofed octagonal stone watchtowers replace all four bare battlements of the
// original medieval outer enclosure. No larger footprint, no new native entity,
// no added material draws. A real connected stone shaft, arched openings and
// layered slate roof continue the existing low masonry corner towers.
const ck=(b,m)=>{if(!b)throw Error('R16 actual corner watchtowers: '+m)};
const axis=3.48,low=2.36,wallTop=3.20,eave=3.27,peak=4.30;
const colors={stone:[.92,.88,.82],roof:[.79,.84,.89],dressed:[.98,.94,.86],recess:[.13,.15,.16],lead:[.80,.81,.79]};
const points=[[-.78,-1],[.78,-1],[1,-.78],[1,.78],[.78,1],[-.78,1],[-1,.78],[-1,-.78]];
const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
export function buildCornerTowers(){
 const rows=new Map(),stats={actualCornerTowers:0,actualArchedCornerTowerOpenings:0,actualRoofCourses:0,actualSlateTiles:0,actualRidgeCaps:0,actualCorniceCourses:0,actualOriginalCornerTopMetres:2.65,actualNewRoofPeakMetres:peak+.065};
 function tri(k,a,b,c,out,col=colors[k]){
  const n=new T.Vector3(...b).sub(new T.Vector3(...a)).cross(new T.Vector3(...c).sub(new T.Vector3(...a)));ck(n.lengthSq()>1e-12,'nondegenerate surface');
  if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  const ax=n.toArray().map(Math.abs),i=ax.indexOf(Math.max(...ax)),scale=k==='roof'?1.1:k==='stone'?1.25:k==='dressed'?1.35:.9;
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const r=rows.get(k);
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78+1e-6&&Math.abs(p[2])<=3.78+1e-6&&p[1]>=2.28-1e-6&&p[1]<=peak+.066,'within exact 81-cell court footprint');r.position.push(...p);r.normal.push(...n.toArray());r.uv.push(...(i===1?[p[0]/scale,p[2]/scale]:i===0?[(n.x>0?-p[2]:p[2])/scale,p[1]/scale]:[(n.z>0?p[0]:-p[0])/scale,p[1]/scale]));r.color.push(...col);}
 }
 const quad=(k,a,b,c,d,o,t)=>{tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)};
 for(const cx of[-axis,axis])for(const cz of[-axis,axis]){
  const ring=(y,r)=>points.map(([x,z])=>[cx+x*r,y,cz+z*r]);
  function wallring(k,a,b,t){const A=ring(...a),B=ring(...b);for(let i=0;i<8;i++){const j=(i+1)%8,o=[A[i][0]+A[j][0]-2*cx,0,A[i][2]+A[j][2]-2*cz];quad(k,A[i],A[j],B[j],B[i],o,t)}stats.actualCorniceCourses++;}
  // Existing lower corner shaft stops at 2.36 m. A fitted stone coping and
  // upper wall continue vertically without doubling the old battlement faces.
  wallring('dressed',[2.36,.232],[2.42,.258]);
  wallring('stone',[2.42,.258],[2.49,.248]);
  const A=ring(2.49,.248),B=ring(wallTop,.248);
  for(let i=0;i<8;i++){
   const j=(i+1)%8,o=new T.Vector3(A[i][0]+A[j][0]-2*cx,0,A[i][2]+A[j][2]-2*cz).normalize().toArray();
   const P=(u,y,off=0)=>{const v=mix(A[i],A[j],u);return [v[0]+o[0]*off,y,v[2]+o[2]*off]};
   const face=(k,a,b,y,Y,d=0,t=colors[k])=>{if(b-a>1e-7&&Y-y>1e-7)quad(k,P(a,y,d),P(b,y,d),P(b,Y,d),P(a,Y,d),o,t)};
   // Four cardinal faces, real arrow-slit arches with reveals and back wall.
   if(i%2){quad('stone',A[i],A[j],B[j],B[i],o);continue;}
   const l=.34,r=.66,bot=2.68,spring=2.98,h=.08,d=.095,rad=(r-l)/2;
   face('stone',0,l,2.49,wallTop);face('stone',r,1,2.49,wallTop);face('stone',l,r,2.49,bot);face('recess',l,r,bot,spring,-d);
   const arc=Array.from({length:7},(_,k)=>{const t=Math.PI*(1-k/6);return [.5+rad*Math.cos(t),spring+h*Math.sin(t),.5+(rad+.075)*Math.cos(t),spring+(h+.031)*Math.sin(t)]});
   for(let k=0;k<6;k++){
    const [u,y,U,Y]=arc[k],[v,z,V,Z]=arc[k+1];quad('stone',P(u,y),P(v,z),P(v,wallTop),P(u,wallTop),o);quad('dressed',P(u,y,.011),P(v,z,.011),P(V,Z,.011),P(U,Y,.011),o);quad('dressed',P(u,y,.011),P(u,y,-d),P(v,z,-d),P(v,z,.011),[0,-1,0],colors.dressed.map(x=>x*.79));tri('recess',P(.5,spring,-d),P(u,y,-d),P(v,z,-d),o);
   }
   const tangent=[A[j][0]-A[i][0],0,A[j][2]-A[i][2]];
   for(const [u,sign]of[[l,1],[r,-1]]){quad('dressed',P(u,bot),P(u,spring),P(u,spring,-d),P(u,bot,-d),tangent.map(v=>v*sign));face('dressed',Math.min(u,u-sign*.06),Math.max(u,u-sign*.06),bot,spring,.016);}
   quad('dressed',P(l-.025,bot,.023),P(r+.025,bot,.023),P(r+.025,bot,-d),P(l-.025,bot,-d),[0,1,0]);face('dressed',l-.025,r+.025,bot-.035,bot,.023);
   stats.actualArchedCornerTowerOpenings++;
  }
  wallring('dressed',[wallTop,.248],[3.23,.281]);wallring('lead',[3.23,.281],[eave,.281]);
  // Distinct flowing slate roof shape: wider eave, steeper lower shoulder,
  // narrowing through eight radial slopes with overlapping physical courses.
  const profiles=[[eave,.295],[3.43,.253],[3.60,.207],[3.77,.166],[3.94,.120],[4.11,.069],[4.25,.026],[peak,.008]];
  for(let q=0;q<profiles.length-1;q++){
   const L=ring(...profiles[q]),U=ring(...profiles[q+1]);stats.actualRoofCourses++;
   for(let i=0;i<8;i++){
    const j=(i+1)%8,o=[L[i][0]+L[j][0]-2*cx,1,L[i][2]+L[j][2]-2*cz],normal=new T.Vector3(o[0],0,o[2]).normalize().toArray();
    const at=(u,v,off=0)=>{const p=mix(mix(L[i],L[j],u),mix(U[i],U[j],u),v);return [p[0]+off*normal[0],p[1]+off*.6,p[2]+off*normal[2]]};
    quad('roof',at(0,0),at(1,0),at(1,1),at(0,1),o,colors.roof.map(v=>v*.84));
    const N=q<3?3:q<5?2:1;
    for(let tile=0;tile<N;tile++){
     const a=tile/N+.012,b=(tile+1)/N-.012,shade=.86+.14*((i*31+q*13+tile*7+Math.round(cx+cz+9))%17)/16,c=colors.roof.map(v=>v*shade);
     quad('roof',at(a,0,.003),at(b,0,.003),at(b,.91,.001),at(a,.91,.001),o,c);stats.actualSlateTiles++;
    }
   }
  }
  const stem=ring(peak,.008),base=ring(peak+.012,.016),tip=[cx,peak+.065,cz];
  for(let i=0;i<8;i++){const j=(i+1)%8,o=[base[i][0]+base[j][0]-2*cx,.1,base[i][2]+base[j][2]-2*cz];quad('lead',stem[i],stem[j],base[j],base[i],o);tri('lead',base[i],base[j],tip,o);}
  stats.actualRidgeCaps++;stats.actualCornerTowers++;
 }
 const count=[...rows.values()].reduce((v,r)=>v+r.position.length/9,0);ck(stats.actualArchedCornerTowerOpenings===16&&stats.actualSlateTiles>=400&&count<=2900,'complete bounded replacement');return {rows,stats,triangles:count};
}
const attrs=['position','normal','uv','color'];
// The original curtain is generated with indexed positions, normal and UV.
// Remove only each named corner's exact top cap + old merlon geometry, using
// the original source's part ranges and exact vertex identity. Preserve all
// lower walls, gate, and tower shaft triangles byte-identically.
export function replaceOldCornerCaps(g){
 const src=matureFortressGeometry().stone,expected=1422;ck(g.index&&g.index.count/3===expected&&src.triangles===expected,'original curtain source identity');
 ck(['position','normal','uv'].every(n=>g.getAttribute(n)?.isBufferAttribute)&&!g.getAttribute('color'),'original exact attribute layout');
 const ranges=[];let start=0;for(const p of src.parts){if(p.name.startsWith('attached-corner-turret-'))ranges.push([start,start+p.triangles]);start+=p.triangles;}ck(ranges.length===4&&start===expected,'exact corner source part ranges');
 const pos=g.attributes.position,old=g.index,ids=[],removed={cap:0};
 for(let t=0;t<expected;t++){
  const ii=[old.getX(t*3),old.getX(t*3+1),old.getX(t*3+2)];for(let j=0;j<3;j++){const v=ii[j],w=src.indices[t*3+j];ck(Math.abs(pos.getX(v)-src.positions[w*3])<=1e-6&&Math.abs(pos.getY(v)-src.positions[w*3+1])<=1e-6&&Math.abs(pos.getZ(v)-src.positions[w*3+2])<=1e-6,'original exact source position');}
  if(ranges.some(([a,b])=>t>=a&&t<b)&&ii.every(v=>pos.getY(v)>=2.36-1e-6)){removed.cap++;continue;}ids.push(...ii);
 }
 ck(removed.cap===184,'exact old cap and battlement count bounded');const out=g.clone();out.setIndex(ids);out.computeBoundingBox();out.computeBoundingSphere();return {geometry:out,removed:removed.cap};
}
// R15 original donor geometry is nonindexed following its R15 tower
// replacement, while some retained attributes remain indexed. Rebuild a
// compatible unindexed copy safely, preserving every old triangle/attribute.
export function appendRows(g,r){
 ck(attrs.every(n=>g.getAttribute(n)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact PBR donor attributes');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();for(const n of attrs){const a=src.getAttribute(n),arr=new Float32Array(a.array.length+r[n].length);arr.set(a.array);arr.set(r[n],a.array.length);ng.setAttribute(n,new T.Float32BufferAttribute(arr,a.itemSize,a.normalized));}if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR16CornerTowers(){let cache=null;return {replace(root,e){
 ck(e?.actualR15QualifiedTotalTriangles===20789,'exact admitted R15 Warden keep');
 if(!cache){const b=buildCornerTowers(),rows=new Map(),source='actual-r270-connected-crenellated-curtain-and-arched-gatehouse',m=root.getObjectByName(source);ck(m?.isMesh&&m.material?.isMeshStandardMaterial,'existing original court masonry');const replacement=replaceOldCornerCaps(m.geometry);rows.set(source,{old:m.geometry,mat:m.material,next:replacement.geometry});
  for(const [k,r]of b.rows){const name='actual-original-warden-'+k,m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'existing original PBR donor '+k);rows.set(name,{old:m.geometry,mat:m.material,next:appendRows(m.geometry,r)});}
  cache={rows,report:{...b.stats,actualOldCornerBattlementTrianglesRemoved:replacement.removed,actualNewTowerTriangles:b.triangles,actualNetTriangles:b.triangles-replacement.removed,actualNoNewMaterialDraws:true,actualNativeFootprintAndGateUnchanged:true,actualPBRMaterialsUnchanged:true,actualNoNativeEntityAdded:true}};
 }
 for(const [name,row]of cache.rows){const m=root.getObjectByName(name);ck(m?.geometry===row.old&&m.material===row.mat,'same original immutable source '+name);m.geometry=row.next;}return cache.report;
 },dispose(){for(const row of cache?.rows.values()??[])row.next.dispose();cache=null;}};}
'''

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r16-town-pilot.mjs':transform_town((d/'compatibility-r15-town-pilot.mjs').read_text()).encode(),'runtime/compatibility-r16-corner-towers.mjs':ART.encode()}
