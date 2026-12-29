"""R21 exact sparse native shoreline update. Avoid unnecessary native-neighbour
walks and repeated GPU writes on dry/current-only view changes; retain the
prior R19 color/material algorithm and exact R20 geometry/visibility authority.
Nothing changes simulation, movement, camera, fog, route admission or hosting.
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R21 shore anchor "+str(s.count(a))+": "+a[:100])
    return s.replace(a,b,1)

MOD=r'''
import {attachR12ShoreDepth as prior} from './compatibility-native-water-r19.mjs';
const SHORE=1.7,BANK=2.125;
const need=(v,m)=>{if(!v)throw Error("HOLD R21 current native shore "+m)};
function groupOf(g,n){const rows=g.groups.filter(x=>x.materialIndex===n);need(rows.length<=1,"material group");return rows[0];}
function currentType(t,q,r){
 if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return 0;
 const i=(r+t.radius)*t.width+q+t.radius;
 return t.current[i]>0&&t.explored[i]>0?t.known[i]:0;
}
function readGroup(g,t,c,p,kind,visit){
 const row=groupOf(g,kind-1),ix=g.index;
 if(!row)return 0;
 need(row.count%6===0&&row.start>=0&&row.start+row.count<=ix.count,"canonical square range");
 let cells=0,prev=-1;
 for(let j=row.start;j<row.start+row.count;j+=6){
  const i=ix.getX(j);
  need(Number.isSafeInteger(i)&&i%4===0&&i>prev&&i+3<p.count&&ix.getX(j+1)===i+1&&ix.getX(j+2)===i+2&&ix.getX(j+3)===i&&ix.getX(j+4)===i+2&&ix.getX(j+5)===i+3,"canonical square index");
  prev=i;
  const q=c.getX(i),r=c.getY(i);
  need(Number.isSafeInteger(q)&&Number.isSafeInteger(r)&&currentType(t,q,r)===kind,"current native cell");
  for(let v=1;v<4;v++)need(c.getX(i+v)===q&&c.getY(i+v)===r,"canonical vertex cell");
  visit(i,q,r);cells++;
 }
 return cells;
}
function near(t,q,r,target){
 const out=[],m=t.cell_m;
 for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){
  const k=currentType(t,q+dx,r+dy);
  if(target===2?k===2:k===1||k===3)out.push([(q+dx)*m,(r+dy)*m]);
 }
 return out;
}
function dist(t,x,z,candidates,cap){
 let d=cap,m=t.cell_m;
 for(const [a,b] of candidates){
  d=Math.min(d,Math.hypot(Math.max(0,Math.abs(x-a)-m*.5),Math.max(0,Math.abs(z-b)-m*.5)));
 }
 return d;
}
function assign(T,g,name,data){
 const old=g.getAttribute(name);
 if(old&&old.array instanceof Float32Array&&old.itemSize===1&&old.count===data.length){
  let changed=false;for(let i=0;i<data.length;i++){if(old.array[i]!==data[i]){changed=true;break;}}
  if(changed){old.array.set(data);old.needsUpdate=true;}
  return changed?data.byteLength:0;
 }
 g.setAttribute(name,new T.BufferAttribute(data,1));return data.byteLength;
}
// Build a conservative *candidate mask* from currently visible real water
// cells. The unchanged ±3 native neighbourhood and exact physical distance
// are still evaluated for every candidate grass vertex. A far grass cell
// returns the original capped distance exactly, not an approximation.
export function createR21ShoreUpdater(T){
 const dryByGeometry=new WeakSet();
 let updates=0,retainedBytes=0;
 return {apply(g,s){
  const t=s.terrain,p=g.getAttribute('position'),c=g.getAttribute('vcCell'),ix=g.index;
  if(t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>=1e-6||c?.count!==p.count||!ix||![t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width))return prior(g,s);
  const count=p.count,water=groupOf(g,1),dry=!water,isDryReuse=dry&&dryByGeometry.has(g)&&g.getAttribute('vcShoreDepth')?.count===count&&g.getAttribute('vcBankDistance')?.count===count;
  let values=null,bank=null;
  if(!isDryReuse){values=new Float32Array(count);values.fill(SHORE);bank=new Float32Array(count);bank.fill(BANK);}
  const mask=dry?null:new Uint8Array(t.width*t.width),idx=(q,r)=>(r+t.radius)*t.width+q+t.radius;
  let waterVertices=0,shallowVertices=0,shoreVertices=0,bankVertices=0,wetBankVertices=0,bankContactVertices=0,landSearches=0,waterSearches=0,farGrass=0;
  readGroup(g,t,c,p,2,(i,q,r)=>{
   const land=near(t,q,r,"land");waterSearches++;
   for(let dz=-3;dz<=3;dz++)for(let dx=-3;dx<=3;dx++){
    const x=q+dx,z=r+dz;
    if(Math.max(Math.abs(x),Math.abs(z))<t.radius)mask[idx(x,z)]=1;
   }
   for(let j=0;j<4;j++){
    const v=i+j,d=dist(t,p.getX(v),p.getZ(v),land,SHORE);values[v]=d;
    waterVertices++;shallowVertices+=Number(d<SHORE-.001);shoreVertices+=Number(d<.001);
   }
  });
  readGroup(g,t,c,p,1,(i,q,r)=>{
   bankVertices+=4;
   if(dry||!mask[idx(q,r)]){farGrass++;return;}
   const rows=near(t,q,r,2);landSearches++;
   for(let j=0;j<4;j++){
    const v=i+j,d=dist(t,p.getX(v),p.getZ(v),rows,BANK);bank[v]=d;
    wetBankVertices+=Number(d<BANK-.001);bankContactVertices+=Number(d<.001);
   }
  });
  const written=isDryReuse?0:assign(T,g,'vcShoreDepth',values)+assign(T,g,'vcBankDistance',bank);
  if(dry)dryByGeometry.add(g);else dryByGeometry.delete(g);
  updates++;retainedBytes+=count*8-written;
  return {actualR19BankGrassVertices:bankVertices,actualR19WetBankVertices:wetBankVertices,actualR19BankContactVertices:bankContactVertices,actualR19BankDepthMetres:BANK,actualR19CurrentWaterOnly:true,actualR19NoLandGeometryDisplacement:true,actualCurrentWaterVertices:waterVertices,actualShallowWaterVertices:shallowVertices,actualContactShoreVertices:shoreVertices,actualNearestCurrentLandOnly:true,actualNativeTerrainGeometryUnchanged:true,actualNoAdditionalSamplerOrDraw:true,actualUnknownShoreExcluded:true,public:false,
   actualR21SparseNativeShore:{actualDryCurrentView:dry,actualDryAttributeReuse:isDryReuse,actualWaterCellNeighbourWalks:waterSearches,actualNearGrassCellNeighbourWalks:landSearches,actualFarGrassNeighbourWalksSkipped:farGrass,actualShoreAttributePayloadChangedBytes:written,actualCumulativeUnchangedAttributePayloadBytes:retainedBytes,actualAttributeUpdates:updates,exactNativeRadiusAndDistance:true,measuredGpuTransfer:false}};
 }};
}
'''

def transform_scene(s):
    s=once(s,'import {createR20GroundCache,retainR20ShoreAttributes} from "./compatibility-r20-native-ground-cache.mjs";','import {createR20GroundCache} from "./compatibility-r20-native-ground-cache.mjs";\nimport {createR21ShoreUpdater} from "./compatibility-r21-sparse-shore.mjs";')
    s=once(s,'import {createR12CurrentWaterMaterial,attachR12ShoreDepth} from "./compatibility-native-water-r19.mjs";','import {createR12CurrentWaterMaterial} from "./compatibility-native-water-r19.mjs";')
    s=once(s,'const r20Ground=createR20GroundCache(T);','const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T);')
    s=once(s,"  const saved={vcShoreDepth:geometry.getAttribute('vcShoreDepth'),vcBankDistance:geometry.getAttribute('vcBankDistance')};\n  const shore=attachR12ShoreDepth(geometry,s);retainR20ShoreAttributes(geometry,saved);","  const shore=r21Shore.apply(geometry,s);")
    return s
def overlay(p):
    return {'runtime/compatibility-r21-sparse-shore.mjs':MOD.encode()}
