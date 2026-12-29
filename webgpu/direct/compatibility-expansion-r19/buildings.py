"""R19 fortress curtain works: complete architectural replacement of five
existing curtain lengths, not an overlay on the old silhouette. Native occupied
cells, original gate passage, towers, current complete authority and PBR stone
object remain unchanged."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R19 architecture exact anchor '+a[:120])
 return s.replace(a,b,1)
def transform_scene(s):
 return once(s,'./compatibility-r18-town-pilot.mjs','./compatibility-r19-town-pilot.mjs')
CURTAIN=r'''
import * as T from "three/webgpu";
import {matureFortressGeometry} from './mature-fortress-geometry.mjs';
const ck=(ok,msg)=>{if(!ok)throw Error('R19 mature curtain works: '+msg)};
const AX=3.48,INNER=3.232,BASE_GATE=1.425;
const WALLS=[['rear','x',-1,-INNER,INNER],['left','z',-1,-INNER,INNER],['right','z',1,-INNER,INNER],['front-left','x',1,-INNER,-BASE_GATE],['front-right','x',1,BASE_GATE,INNER]];
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
export function buildCurtainWorks(){
 const positions=[],normals=[],uv=[],indices=[],stats={actualWallLengths:5,actualWallWalkMetres:0,actualRecessedArrowLights:0,actualOuterButtresses:0,actualBattlementMerlons:0,actualSteppedFoundationCourses:0,actualOuterMachicolationCorbels:0,actualPriorCurtainPeak:1.88,actualNewCurtainPeak:2.34,actualUnchangedGateApertureMetres:1.98};
 function tri(a,b,c,out){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'nondegenerate authored face');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(x=>-x);}n=n.map(x=>x/l);
  const axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs)));
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>=0&&p[1]<=2.34,'strict inside 81-cell native square and original frontage limit');positions.push(...p);normals.push(...n);uv.push(...(axis===1?[p[0]*.80,p[2]*.80]:axis===0?[p[2]*.80,p[1]*.80]:[p[0]*.80,p[1]*.80]));indices.push(indices.length);}
 }
 const quad=(a,b,c,d,o)=>{tri(a,b,c,o);tri(a,c,d,o);};
 for(const [name,axis,sign,start,end]of WALLS){
  const P=(u,y,v)=>axis==='x'?[u,y,sign*(AX+v)]:[sign*(AX+v),y,u],N=axis==='x'?[0,0,sign]:[sign,0,0],neg=N.map(v=>-v),A=axis==='x'?[1,0,0]:[0,0,1],negA=A.map(v=>-v);
  const face=(a,b,y,Y,v,o=N)=>{if(b-a>1e-7&&Y-y>1e-7)quad(P(a,y,v),P(b,y,v),P(b,Y,v),P(a,Y,v),o);};
  const box=(a,b,y,Y,v,V,{bottom=true,top=true}={})=>{
   ck(b>a&&Y>y&&V>v,'positive stone masonry');
   face(a,b,y,Y,V,N);face(a,b,y,Y,v,neg);
   quad(P(a,y,v),P(a,y,V),P(a,Y,V),P(a,Y,v),negA);quad(P(b,y,V),P(b,y,v),P(b,Y,v),P(b,Y,V),A);
   if(bottom)quad(P(a,y,v),P(b,y,v),P(b,y,V),P(a,y,V),[0,-1,0]);if(top)quad(P(a,Y,v),P(b,Y,v),P(b,Y,V),P(a,Y,V),[0,1,0]);
  };
  const belt=(a,b,y,u,v,Y,U,V)=>{
   quad(P(a,y,v),P(b,y,v),P(b,Y,V),P(a,Y,V),N);quad(P(a,Y,U),P(b,Y,U),P(b,y,u),P(a,y,u),neg);
   quad(P(a,y,u),P(a,y,v),P(a,Y,V),P(a,Y,U),negA);quad(P(b,y,v),P(b,y,u),P(b,Y,U),P(b,Y,V),A);
  };
  const len=end-start,bays=Math.floor(len/.63),d=len/bays,walk=1.85;
  stats.actualWallWalkMetres+=len;
  // Continuous weathered masonry plinth with splayed foundations and massive
  // basal string course. Keep the courtyard-side extent no wider than R16.
  box(start,end,0,.12,-.19,.194,{bottom:true,top:false});
  belt(start,end,.12,-.19,.194,.23,-.16,.160);
  box(start,end,.23,.29,-.16,.16,{bottom:false,top:false});stats.actualSteppedFoundationCourses+=3;
  // Actual exterior wall is built around openings: individual back surfaces
  // and jambs have depth, not a painted black spot over an opaque plane.
  let cursor=start;
  for(let i=0;i<bays;i++){
   const mid=start+(i+.5)*d,l=mid-.065,r=mid+.065,bot=1.10,spring=1.43,top=1.51,v=.16,depth=.09;
   face(cursor,l,.29,1.58,v);face(l,r,.29,bot,v);
   const arc=Array.from({length:7},(_,i)=>{const theta=Math.PI*(1-i/6);return [mid+.065*Math.cos(theta),spring+(top-spring)*Math.sin(theta)];});
   for(let j=0;j<6;j++){const [u,y]=arc[j],[U,Y]=arc[j+1];quad(P(u,y,v),P(U,Y,v),P(U,1.58,v),P(u,1.58,v),N);quad(P(u,y,v),P(u,y,depth),P(U,Y,depth),P(U,Y,v),[0,-1,0]);tri(P(mid,spring,depth),P(u,y,depth),P(U,Y,depth),N);}
   face(l,r,bot,spring,depth);
   quad(P(l,bot,v),P(l,spring,v),P(l,spring,depth),P(l,bot,depth),A);quad(P(r,bot,depth),P(r,spring,depth),P(r,spring,v),P(r,bot,v),negA);quad(P(l,bot,depth),P(r,bot,depth),P(r,bot,v),P(l,bot,v),[0,1,0]);
   box(l-.02,r+.02,bot-.037,bot-.001,.158,.193,{bottom:true,top:true});cursor=r;stats.actualRecessedArrowLights++;
  }
  face(cursor,end,.29,1.58,.16);
  face(start,end,.29,1.58,-.16,neg);
  quad(P(start,.29,-.16),P(start,.29,.16),P(start,1.58,.16),P(start,1.58,-.16),negA);quad(P(end,.29,.16),P(end,.29,-.16),P(end,1.58,-.16),P(end,1.58,.16),A);
  // Exterior machicolation supported on a corbel cornice and continuous upper
  // gallery floor. Lower wall remains connected to its original towers.
  belt(start,end,1.58,-.16,.16,1.66,-.176,.211);
  belt(start,end,1.66,-.176,.211,1.74,-.18,.216);
  box(start,end,1.74,walk,-.18,.216,{bottom:false,top:true});
  // The wall walk is flanked by stone outer parapet and smaller inner curb.
  box(start,end,walk,2.045,.08,.20,{bottom:false});
  box(start,end,walk,1.995,-.18,-.12,{bottom:false});
  for(let i=0;i<bays;i++){
   const q=start+(i+.5)*d,w=d*.26,a=q-w,b=q+w;
   // Real stone crenellation blocks and a slightly projective dressed coping.
   box(a,b,2.045,2.285,.087,.20,{bottom:false,top:false});
   box(a-.022,b+.022,2.285,2.34,.072,.218,{bottom:false,top:true});
   stats.actualBattlementMerlons++;
   const a0=q-.072,b0=q+.072;
   belt(a0,b0,1.44,.155,.162,1.52,.155,.192);
   belt(a0,b0,1.52,.155,.192,1.66,.155,.219);
   stats.actualOuterMachicolationCorbels++;
  }
  // Tapered load-bearing exterior buttresses break the old long flat planes.
  // Two on each short front wing, four on each long wall. None enter the
  // central 1.98m arch or change the footprint.
  const count=len>3?4:2;
  for(let i=0;i<count;i++){
   const q=start+len*(i+.5)/count,w=.115;
   box(q-w,q+w,0,.19,.155,.289,{bottom:true,top:false});
   belt(q-w,q+w,.19,.155,.289,.36,.155,.27);
   box(q-w,q+w,.36,.88,.156,.27,{bottom:false,top:false});
   belt(q-w,q+w,.88,.156,.27,1.05,.156,.23);
   box(q-w,q+w,1.05,1.28,.156,.23,{bottom:false,top:false});
   belt(q-w,q+w,1.28,.156,.23,1.42,.156,.162);
   quad(P(q-w,1.42,.156),P(q+w,1.42,.156),P(q+w,1.42,.162),P(q-w,1.42,.162),[0,1,0]);stats.actualOuterButtresses++;
  }
 }
 stats.actualWallWalkMetres=+stats.actualWallWalkMetres.toFixed(3);
 const triangles=indices.length/3;ck(triangles===4224&&stats.actualOuterButtresses===16&&stats.actualBattlementMerlons===34&&stats.actualRecessedArrowLights===34,'bounded complete five-wall reconstruction');
 return {positions,normals,uv,indices,triangles,stats};
}
// Exact source triangle selection after the R16 removal of corner caps;
// reconstruct the old index sequence, rejecting any unrelated changes.
export function replaceCurtains(g){
 const src=matureFortressGeometry().stone,attrs=['position','normal','uv'];
 ck(g.index?.count/3===1238&&src.triangles===1422&&attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===3&&!Object.keys(g.morphAttributes).length,'exact R16 original court mesh');
 const p=g.attributes.position;ck(p.count===src.positions.length/3,'exact vertex count');
 for(let i=0;i<p.count;i++)ck(Math.abs(p.getX(i)-src.positions[i*3])<1e-6&&Math.abs(p.getY(i)-src.positions[i*3+1])<1e-6&&Math.abs(p.getZ(i)-src.positions[i*3+2])<1e-6,'exact source point identity');
 let cursor=0,sourceTri=0,removedOldCaps=0,removed=0,wall=0;const idx=[];
 for(const part of src.parts){
  const target=part.name.includes('curtain');if(target)wall++;
  for(let t=sourceTri;t<sourceTri+part.triangles;t++){
   const v=src.indices.slice(t*3,t*3+3);
   if(part.name.startsWith('attached-corner-turret-')&&v.every(n=>src.positions[n*3+1]>=2.36-1e-6)){removedOldCaps++;continue;}
   for(const i of v)ck(g.index.getX(cursor++)===i,'exact R16 untouched index order');
   if(target){removed++;continue;}
   idx.push(...v);
  }
  sourceTri+=part.triangles;
 }
 ck(cursor===g.index.count&&removedOldCaps===184&&wall===5&&sourceTri===1422,'five source-part removals, original corner and gate identity');
 const art=buildCurtainWorks(),next=new T.BufferGeometry(),extra={position:art.positions,normal:art.normals,uv:art.uv};
 for(const k of attrs){const a=g.getAttribute(k),v=new Float32Array(a.array.length+extra[k].length);v.set(a.array);v.set(extra[k],a.array.length);next.setAttribute(k,new T.Float32BufferAttribute(v,a.itemSize,a.normalized));}
 const base=p.count;for(const i of art.indices)idx.push(base+i);next.setIndex(idx);next.computeBoundingBox();next.computeBoundingSphere();
 return {geometry:next,report:{...art.stats,actualOldCurtainRemovedTriangles:removed,actualNewCurtainTriangles:art.triangles,actualNetTriangles:art.triangles-removed,actualNoNewMaterialDraws:true,actualOriginalPBRMaterialObjectsUnchanged:true,actualOriginalGateAndCornerTrianglesUnchanged:true,actualNativeFootprintNoGameplayChanges:true}};
}
export function createR19CurtainWorks(){let cache=null;return {replace(root,e){
 ck(e?.actualR16QualifiedTotalTriangles===23389,'exact admitted current Warden R16 keep');
 const node=root.getObjectByName('actual-r270-connected-crenellated-curtain-and-arched-gatehouse');
 ck(node?.isMesh&&node.material?.isMeshStandardMaterial&&node.material.map&&node.material.normalMap&&node.material.roughnessMap&&!node.material.vertexColors,'exact dressed masonry PBR');
 if(!cache){const b=replaceCurtains(node.geometry);cache={old:node.geometry,material:node.material,...b};}
 ck(cache.old===node.geometry&&cache.material===node.material,'exact original immutable source reuse');node.geometry=cache.geometry;return {...cache.report};
},dispose(){cache?.geometry.dispose();cache=null;}};}
'''
def transform_town(s):
 s=once(s,"import {createR16CornerTowers} from './compatibility-r16-corner-towers.mjs';","import {createR16CornerTowers} from './compatibility-r16-corner-towers.mjs';\nimport {createR19CurtainWorks} from './compatibility-r19-curtain-works.mjs';")
 s=once(s,"r16Corners=createR16CornerTowers();","r16Corners=createR16CornerTowers(),r19Curtain=createR19CurtainWorks();")
 s=once(s,"composed.evidence={...composed.evidence,actualR16CornerTowers:r16,actualR16QualifiedTotalTriangles:composed.qualified_total_triangles};","composed.evidence={...composed.evidence,actualR16CornerTowers:r16,actualR16QualifiedTotalTriangles:composed.qualified_total_triangles};\n       const r19=r19Curtain.replace(composed.node,composed.evidence);\n       composed.qualified_total_triangles+=r19.actualNetTriangles;\n       composed.evidence={...composed.evidence,actualR19CurtainWorks:r19,actualR19QualifiedTotalTriangles:composed.qualified_total_triangles};")
 s=once(s,"o.court.actualR16QualifiedTotalTriangles??","o.court.actualR19QualifiedTotalTriangles??o.court.actualR16QualifiedTotalTriangles??")
 s=once(s,"r16Corners.dispose();","r16Corners.dispose();r19Curtain.dispose();")
 return s
def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r19-curtain-works.mjs':CURTAIN.encode(),'runtime/compatibility-r19-town-pilot.mjs':transform_town((d/'compatibility-r18-town-pilot.mjs').read_text()).encode()}
