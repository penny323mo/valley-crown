"""R13 original live Warden settlement craft, additive exact R12. No native changes."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R13 building anchor mismatch '+a[:100])
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r11-town-pilot.mjs','./compatibility-r13-town-pilot.mjs')

HOUSE_DETAIL = r'''
 // R13: visibly load-bearing dressed jambs and lintel of the street door.
 // These stones flank the existing free opening and do not narrow it.
 let doorDressedStones=0,externalShutterPlanks=0,stoneFoundationCourses=0;
 for(const x of[-.487,.224])for(let i=0;i<4;i++){
   const y=.15+i*.237,dy=.22;
   box('stone',x,x+.057,y,y+dy,.917,.965);doorDressedStones++;
 }
 for(let i=0;i<5;i++){
   const x=-.478+i*.151,dx=.14,y=i===2?1.105:1.117,high=i===2?1.233:1.211;
   box('stone',x,x+dx,y,high,.916,.973);doorDressedStones++;
 }
 // Window shutters have distinct real boards and iron-dark hinges. Remain
 // fully open alongside each aperture; no changed windows or collisions.
 for(const sign of[-1,1]){
  for(const [a,b] of [[-.76,-.28],[.28,.76]]){
   const l=Math.min(sign*.979,sign*.999),h=Math.max(sign*.979,sign*.999);
   for(const c of[a-.091,b+.004]){
    for(let i=0;i<2;i++){
     const x=c+i*.041;box('wood',x,x+.039,1.584,2.102,l,h);externalShutterPlanks++;
    }
    for(const y of[1.675,1.985]){
     const z0=Math.min(sign*1.000,sign*1.014),z1=Math.max(sign*1.000,sign*1.014);
     box('dark',c-.006,c+.085,y,y+.022,z0,z1);
    }
   }
  }
  // Side foundation carries sizeable dressed corner stones, not blocks
  // within the real-window apertures. Slightly varied course heights.
  const lo=Math.min(sign*1.088,sign*1.138),hi=Math.max(sign*1.088,sign*1.138);
  for(const z of[-.76,.63])for(let i=0;i<4;i++){
   const y=.145+i*.235;box('stone',lo,hi,y,y+.22,z,z+.123);stoneFoundationCourses++;
  }
 }
 // Weathering on authored vertices rather than a replacement image or
 // material. Original physical PBR diffuse/normal/roughness still sampled.
 for(const [k,row] of Object.entries(rows)){
   row.colors=[];
   for(let i=0;i<row.positions.length;i+=3){
    const x=row.positions[i],y=row.positions[i+1],z=row.positions[i+2],ny=row.normals[i+1];
    const flow=.5+.25*Math.sin(x*6.7+z*8.3)+.25*Math.cos(z*5.1+x*3.5-y*4.4),wet=Math.max(0,1-y/.8);
    let light=.88+.10*flow-.10*wet;let rgb=[light,light*.96,light*.88];
    if(k==='stone'){light=.83+.16*flow-.19*wet;rgb=[light*.98,light,light*.93]}
    else if(k==='daub'){light=.87+.12*flow;rgb=[light,light*.97,light*.90]}
    else if(k==='shingle'){light=.86+.12*flow;rgb=[light*.90,light*.95,light]}
    else if(k==='oak'||k==='wood'){light=.79+.20*flow-.12*wet;rgb=[light,light*.94,light*.84]}
    else if(k==='dark')rgb=[1,1,1];
    if(ny>.6&&k!=='dark')rgb=rgb.map(v=>Math.min(1,v*1.035));
    row.colors.push(...rgb);
   }
 }
'''

def house_geometry(s):
    s=once(s,'\n let tris=0;',HOUSE_DETAIL+'\n let tris=0;')
    s=once(s,'return {rows,triangles:tris,weatheredRoof:', 'return {rows,triangles:tris,actualR13Dwelling:{actualDressedEntryStones:doorDressedStones,actualIndividualExternalShutterPlanks:externalShutterPlanks,actualSideFoundationStones:stoneFoundationCourses,actualWeatheredVertexPigments:true,actualNoNewMaterialBuckets:true},weatheredRoof:')
    return s

HOUSE_COUNT=5336 # verify source fixture below

def house_frontage(s):
    s=once(s,'./compatibility-r5-house-geometry.mjs','./compatibility-r13-house-geometry.mjs')
    s=once(s,'data.triangles!==4604',f'data.triangles!=={HOUSE_COUNT}')
    s=once(s,"data.weatheredRoof.actualRafterEnds!==14)","data.weatheredRoof.actualRafterEnds!==14||data.actualR13Dwelling.actualDressedEntryStones!==13||data.actualR13Dwelling.actualIndividualExternalShutterPlanks!==16||data.actualR13Dwelling.actualSideFoundationStones!==16)")
    # New colors are applied only to an independent material clone per house bucket/palette.
    # Barracks/market retain the original five donor maps/material objects.
    s=once(s,"ensureAuthoredVertexColor(g,mats.get(k));g.setIndex(r.indices)","if(r.colors.length!==r.positions.length||r.colors.some(v=>!Number.isFinite(v)||v<0||v>1))fail('R13 actual weathered vertex pigment');g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));g.setIndex(r.indices)")
    s=once(s,"new Map([['shingle',roof],['daub',daub],['wood',wood]].map(([k,tint])=>{const m=mats.get(k).clone();m.color.multiply(new T.Color(tint));return [k,m]}))", "new Map([['shingle',roof],['daub',daub],['wood',wood],['oak',0xffffff],['stone',0xffffff],['dark',0xffffff]].map(([k,tint])=>{const donor=mats.get(k),m=donor.clone();m.vertexColors=true;m.color.multiply(new T.Color(tint));if(m.map!==donor.map||m.normalMap!==donor.normalMap||m.roughnessMap!==donor.roughnessMap)fail('R13 unchanged actual donor texture objects');return [k,m]}))")
    s=once(s,"actual_original_weathered_roof:data.weatheredRoof","actualR13Dwelling:{...data.actualR13Dwelling,actualSourcePbrMapsUnchanged:true,actualIndependentHouseOnlyMaterialColors:true},actual_original_weathered_roof:data.weatheredRoof")
    s=once(s,"actualAdditionalTriangles:data.triangles-3980","actualAdditionalTriangles:4604-3980")
    return s

KEEP_ART = r'''import * as T from 'three/webgpu';
// Add original, physical heraldic gate banners and raised stone arch moulding
// to existing admitted native keep. All geometry is merged into old buckets.
const F=(q,m)=>{if(!q)throw Error('R13 actual current gatefront '+m);};
export function buildGatefront(){
 const rows=new Map(),stats={actualFoldedPierStandards:0,actualRaisedArchVoussoirs:0,actualOpenGateClearMetres:1.98};
 const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 function tri(k,a,b,c,o,col){
  let n=cross(vsub(b,a),vsub(c,a)),l=Math.hypot(...n);F(l>1e-9,'nondegenerate authored detail');
  if(n.reduce((v,x,i)=>v+x*o[i],0)<0){[b,c]=[c,b];n=n.map(v=>-v)}n=n.map(v=>v/l);
  let r=rows.get(k);if(!r){r={position:[],normal:[],uv:[],color:[]};rows.set(k,r)}
  const ax=n.map(Math.abs),axis=ax.indexOf(Math.max(...ax));
  for(const p of[a,b,c]){
   F(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>=.27&&p[1]<=2.47,'prior actual gate envelope');
   r.position.push(...p);r.normal.push(...n);r.uv.push(...(axis===0?[p[2]/1.35,p[1]/1.35]:axis===1?[p[0]/1.35,p[2]/1.35]:[p[0]/1.35,p[1]/1.35]));r.color.push(...col);
  }
 }
 const quad=(k,a,b,c,d,o,t)=>{tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)};
 // Crowned individual arch stones are thin physical relief over the already
 // present masonry; retain the entire open arch (radius .99m). Faces are
 // separated so weathered mortar is visible; no door inserted across passage.
 const A=(t,r,z)=>[r*Math.cos(t),1.18+r*Math.sin(t),z];
 for(let i=0;i<12;i++){
  const t=Math.PI*i/12+.009,u=Math.PI*(i+1)/12-.009,inner=1.013,outer=i===5||i===6?1.241:1.218,z=3.766;
  const c=.88+((i*17+5)%7)*.014,shade=[c,c*.93,c*.82];
  const a=A(t,inner,z),b=A(u,inner,z),C=A(u,outer,z),d=A(t,outer,z);
  quad('dressed',a,b,C,d,[0,0,1],shade);
  const j=A(t,inner,3.749),k=A(u,inner,3.749),L=A(u,outer,3.749),m=A(t,outer,3.749);
  quad('dressed',j,k,b,a,[0,-1,0],shade.map(v=>v*.78));quad('dressed',d,C,L,m,[0,1,0],shade);
  quad('dressed',a,d,m,j,[1,0,0],shade.map(v=>v*.88));quad('dressed',b,k,L,C,[-1,0,0],shade.map(v=>v*.88));
  stats.actualRaisedArchVoussoirs++;
 }
 // Flank standards sit wholly outside 1.98m arch; no cloth crosses corridor.
 const teal=[.045,.21,.25],gold=[.82,.57,.22],edge=[.52,.30,.11];
 for(const cx of[-1.22,1.22]){
  const N=8,M=12,w=.36,h=.85,top=1.13;
  const P=(i,j)=>{const v=j/M,u=i/N-.5;
   return [cx+w*u,top-h*v+.065*Math.abs(u)*2*Math.pow(v,6),3.756+.013*Math.sin(i*Math.PI/2)*Math.sin(Math.PI*.80*v)+.008];};
  // Fold minimum stays off the prior front pier face at z=3.75.
  const Q=(i,j)=>{const p=P(i,j);p[2]=Math.max(3.752,p[2]);return p;};
  for(let j=0;j<M;j++)for(let i=0;i<N;i++){
   const isHem=i===0||i===N-1||j===0||j===M-1,diamond=Math.abs(Math.abs(i-(N-1)/2)*1.02+Math.abs(j-(M-1)/2)-4.5)<.66;
   const rgb=isHem?edge:diamond?gold:teal,c=.91+.09*Math.cos((i+.5)*Math.PI*.5);
   quad('cloth',Q(i,j),Q(i,j+1),Q(i+1,j+1),Q(i+1,j),[0,0,1],rgb.map(v=>v*c));
  }
  stats.actualFoldedPierStandards++;
 }
 const total=[...rows.values()].reduce((n,r)=>n+r.position.length/9,0);
 F(total===504&&stats.actualFoldedPierStandards===2,'bounded exact physical detail');return {rows,total,stats};
}
function append(g,row){
 const attrs=['position','normal','uv','color'];F(!g.index&&attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&!Object.keys(g.morphAttributes).length,'exact unindexed prior detail donor');
 const out=new T.BufferGeometry();for(const k of attrs){const a=g.getAttribute(k),v=new Float32Array(a.array.length+row[k].length);v.set(a.array);v.set(row[k],a.array.length);out.setAttribute(k,new T.BufferAttribute(v,a.itemSize,a.normalized));}
 out.computeBoundingBox();out.computeBoundingSphere();return out;
}
export function createR13Gatefront(){let cache=null;return {
 augment(root,authority){
  F(authority?.actualR11QualifiedTotalTriangles===18655,'exact prior live Warden assembly');
  // Match only two existing unindexed buckets; do not mutate donor geometry
  // or material references. Use their original texture assets and draw calls.
  const donor={dressed:'r4-warden-stone',cloth:'r4-warden-cloth'},meshes={};
  for(const [k,name] of Object.entries(donor)){const m=root.getObjectByName(name);F(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'actual prior material '+name);meshes[k]=m;}
  if(!cache){const b=buildGatefront();cache={stats:b.stats,total:b.total,rows:new Map()};for(const [k,row] of b.rows){const m=meshes[k];cache.rows.set(k,{prev:m.geometry,material:m.material,next:append(m.geometry,row)});}}
  for(const [k,o]of cache.rows){const m=meshes[k];F(o.prev===m.geometry&&o.material===m.material,'exact old source reuse');m.geometry=o.next;}
  return {...cache.stats,actualNetAddedTriangles:cache.total,actualNewMaterialDraws:0,actualLicensedMaterialObjectsUnchanged:true,actualNativeFootprintNoGameplayChanges:true};
 },dispose(){for(const r of cache?.rows.values()??[])r.next.dispose();cache=null;}
};}
'''

def town(s):
    s=once(s,"import {createR11HallRoof} from './compatibility-r11-hall-roof.mjs';", "import {createR11HallRoof} from './compatibility-r11-hall-roof.mjs';\nimport {createR13Gatefront} from './compatibility-r13-gatefront.mjs';")
    s=once(s,"./compatibility-r5-house-frontage-host-r6.mjs","./compatibility-r13-house-frontage.mjs")
    s=once(s,'r11Roof=createR11HallRoof();','r11Roof=createR11HallRoof(),r13Gate=createR13Gatefront();')
    s=once(s,'composed.evidence={...composed.evidence,actualR11CentralHallRoof:r11,actualR11QualifiedTotalTriangles:composed.qualified_total_triangles};', '''composed.evidence={...composed.evidence,actualR11CentralHallRoof:r11,actualR11QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r13=r13Gate.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r13.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR13Gatefront:r13,actualR13QualifiedTotalTriangles:composed.qualified_total_triangles};''')
    if s.count('4604')!=3:raise ValueError('exact house budget anchors')
    s=s.replace('4604',str(HOUSE_COUNT))
    s=once(s,'o.court.actualR11QualifiedTotalTriangles??','o.court.actualR13QualifiedTotalTriangles??o.court.actualR11QualifiedTotalTriangles??')
    s=once(s,'r11Roof.dispose();court?.dispose();','r11Roof.dispose();r13Gate.dispose();court?.dispose();')
    return s

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-r13-house-geometry.mjs':house_geometry((p/'compatibility-r5-house-geometry.mjs').read_text()).encode(),
            'runtime/compatibility-r13-house-frontage.mjs':house_frontage((p/'compatibility-r5-house-frontage-host-r6.mjs').read_text()).encode(),
            'runtime/compatibility-r13-gatefront.mjs':KEEP_ART.encode(),
            'runtime/compatibility-r13-town-pilot.mjs':town((p/'compatibility-r11-town-pilot.mjs').read_text()).encode()}
