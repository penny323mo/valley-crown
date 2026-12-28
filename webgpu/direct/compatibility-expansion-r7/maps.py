"""Native square/axial ground geometry and current source-packet contract.
R7 uses the new geometry in the existing 4P scene. 2/6 are source-only;
no title, launch, authority, host or production approval gate is relaxed.
"""
from pathlib import Path

MODULE='runtime/compatibility-native-ground-r7.mjs'
JS=r'''import {MAPS,actualTerrain,buildKnownGeometry,cellIndex,strictInterior,decode} from "./actual-topology.mjs";
const SHA="3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978";
const hold=m=>{throw Error("HOLD native ground: "+m);};
const need=(x,m)=>{if(!x)hold(m);};
const integer=Number.isSafeInteger;
export function exactMapCount(s){
 const t=s?.terrain;const n=Number(Object.entries(MAPS).find(([,m])=>t?.width===m.width&&t.radius===m.radius&&t.hex===m.hex)?.[0]);
 need([2,4,6].includes(n),"unknown native map geometry");return n;
}
// Validate the genuine R190 bounded current-only terrain crop on the two
// distinct grids before its art can be accepted. No shader or terrain
// implementation may infer data at rejected hex texels.
export function validateNativeGroundArt(s,count=exactMapCount(s)){
 const t=actualTerrain(s,count),p=s.terrain_art_current;
 need(p?.schema==="vc-current-terrain-art/1"&&p.eligible===true&&p.source_shader_sha===SHA&&p.gate_downsample_2x2_within_current_cell===true&&Math.abs(p.cell_m-t.cell_m)<1e-6,"native current crop provenance");
 const [ox,oz]=p.origin??[],[w,h]=p.size??[];need([ox,oz,w,h].every(integer)&&w>0&&h>0&&w<=112&&h<=112&&80*w*h<=1000000&&ox>=-t.radius&&oz>=-t.radius&&ox+w<=t.radius+1&&oz+h<=t.radius+1,"native current crop bounds");
 const [d,a,r,c]=[p.design_b64,p.authority_b64,p.road_b64,p.court_b64].map(x=>{need(typeof x==="string","missing exact crop bytes");return decode(x);});
 need(d.length===w*h*4&&a.length===d.length&&r.length===w*h*36&&c.length===r.length,"exact crop lengths");
 const counts=[0,0,0,0];let rejected3=0,rejected6=0;
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
  const i=(z*w+x)*4,A=a.subarray(i,i+4),source=cellIndex(t,ox+x,oz+z),visible=source>=0&&!!t.current[source]&&!!t.explored[source]&&[1,2,3].includes(t.known[source]);
  need([...A].every(v=>v===0||v===255),"binary cell authority");
  const current=A[0]===255;need(!current||visible,"crop discloses noncurrent cell");
  if(!current)need(!A[1]&&!A[2]&&!A[3]&&!d.subarray(i,i+4).some(Boolean),"noncurrent design bytes");
  else for(let k=0;k<4;k++)counts[k]+=A[k]===255?1:0;
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){
   const j=((z*3+dz)*w*3+x*3+dx)*4,inside3=!t.hex||strictInterior(t,(dx+.5)/3-.5,(dz+.5)/3-.5);
   if(current&&!inside3)rejected3++;
   // Actual source six-sample texture gate uses a 2x2 downsample;
   // all 4 constituent source UVs must remain inside the same native hex.
   const inside6=!t.hex||[0,1].every(y=>[0,1].every(x=>strictInterior(t,(dx*2+x+.5)/6-.5,(dz*2+y+.5)/6-.5)));
   if(current&&inside3&&A[3]&&!inside6)rejected6++;
   need(current&&A[1]&&inside3||!r.subarray(j,j+4).some(Boolean),"road exceeds current authorized physical cell");
   need(current&&A[2]&&inside3||!(c[j]||c[j+1]),"paid court exceeds current authorized physical cell");
   need(current&&A[3]&&inside3&&inside6||!(c[j+2]||c[j+3]),"gate downsample exceeds current authorized physical cell");
  }
 }
 need(counts[0]>0&&[p.current_count,p.reserved_count,p.paid_count,p.gate_count].every((x,i)=>x===counts[i]),"native current crop counts");
 if(count!==4)need(p.hex_rejected_3x_current_samples===rejected3&&p.hex_rejected_6x_downsample_groups===rejected6,"native hex strict-interior rejection counts");
 return {actual_map_count:count,hex:t.hex,coordinate_space:t.hex?"axial_qr":"square_xz",counts,rejected3,rejected6,crop:[ox,oz,w,h],strictCurrentOnly:true};
}
// Mesh geometry comes solely from the native known terrain packet. Square
// native coordinates are unchanged; an eventual qualified axial route uses
// a true six-triangle fan, never a square stand-in. The vcCell attribute
// carries exact integer cell identity over each triangle for a later shader.
export function buildNativeGround(s,count=exactMapCount(s)){
 const t=actualTerrain(s,count),a=s.settlement_authority;
 need(a?.schema==="vc-r183-settlement-authority/1"&&a.eligible===true,"current settlement authority");
 if(count!==4)validateNativeGroundArt(s,count);
 const g=buildKnownGeometry(t),trianglesPerCell=t.hex?6:2,groupCells=Array(6).fill(0);
 for(const x of g.groups){need(x.count% (3*trianglesPerCell)===0,"whole native cell draw groups");groupCells[x.materialIndex]=x.count/(3*trianglesPerCell);}
 need(g.triangles===g.knownCells*trianglesPerCell&&groupCells.reduce((a,b)=>a+b,0)===g.knownCells&&groupCells.slice(0,3).reduce((a,b)=>a+b,0)===g.currentCells,"native known/current geometry totals");
 return {...g,groupCells,actualMapCount:count,coordinateSpace:t.hex?"axial_qr":"square_xz",actualPhysicalNativeBasis:true,actualRendererQualified:count===4,visualOnly:true};
}
export function makeNativeGroundGeometry(T,s,count=exactMapCount(s)){
 const g=buildNativeGround(s,count),geometry=new T.BufferGeometry();
 for(const [name,buf,n] of [["position",g.position,3],["normal",g.normal,3],["uv",g.uv,2],["vcCell",g.vcCell,2]])geometry.setAttribute(name,new T.BufferAttribute(buf,n));
 geometry.setIndex(new T.BufferAttribute(g.index,1));for(const a of g.groups)geometry.addGroup(a.start,a.count,a.materialIndex);
 return {geometry,knownCells:g.knownCells,triangles:g.triangles,unknownRendered:false,flatLogicalGround:true,nativeMapGeometry:{actualMapCount:g.actualMapCount,coordinateSpace:g.coordinateSpace,nativeCurrentCells:g.currentCells,nativeKnownCells:g.knownCells,nativeExactCellAttribute:true,actualRendererQualified:g.actualRendererQualified,unknownGeometry:false,public:false},groupCells:g.groupCells};
}
'''
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('exact native map anchor '+a[:80])
 return s.replace(a,b,1)
def transform_scene(s):
 # No current scope or eligibility gate touched. R7 integrates the new
 # exact 4P mesh replacement and leaves future count routes fail-closed.
 s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {makeNativeGroundGeometry} from "./compatibility-native-ground-r7.mjs";')
 start=' function rebuildTerrain(s){'
 end=' let terrainInfo=null;'
 if s.count(start)!=1 or s.count(end)!=1:raise ValueError('native terrain rebuild exact anchors')
 a=s.index(start);b=s.index(end,a)
 old=s[a:b]
 if 'positions.length/12' not in old or 'actualExploredTerrainMemory' not in old:raise ValueError('original native mesh mismatch')
 # Preserve actual explored-memory receipt fields for other qualified lanes.
 fragment=old[old.index('...(exploredMemoryScope?'):old.rindex('};')]
 fragment=fragment.replace('groups[3].length/6,groups[4].length/6,groups[5].length/6','groupCells[3],groupCells[4],groupCells[5]').replace('groups[0].length/6,groups[1].length/6,groups[2].length/6','groupCells[0],groupCells[1],groupCells[2]')
 new=''' function rebuildTerrain(s){
  const {geometry,groupCells,...proof}=makeNativeGroundGeometry(T,s);
  terrain.geometry.dispose();terrain.geometry=geometry;
  return {...proof,'''+fragment+'''};
 }
'''
 return s[:a]+new+s[b:]
def overlay(p):
 p=Path(p)
 if not (p/'runtime/actual-topology.mjs').is_file():raise ValueError('exact native topology source absent')
 return {MODULE:JS.encode()}
