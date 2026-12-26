/** Explicit new 2/6 renderer scope only. No old 4P path or simulation changes. */
import {MAPS,domain,cellIndex,fractionalCell,actualTerrain,buildKnownGeometry} from './actual-topology.mjs';
import {authorizedMask,aabbSupported} from './actual-footprint-fit.mjs';
export function countAwareScope(s,n){
 const g=MAPS[n],t=s?.terrain,a=s?.terrain_art_current;
 if(![2,6].includes(n)||!g||!s?.active||s.lineage!==3||s.seat!==0||!t||t.hex!==g.hex||t.radius!==g.radius||t.width!==g.width||Math.abs(t.cell_m-.85)>1e-6||!a?.eligible||a.actual_map_count!==n||a.actual_map_radius!==g.radius||a.actual_map_width!==g.width||a.hex!==g.hex||a.coordinate_space!==(g.hex?'axial_qr':'square_xz')||a.hex_subcell_strict_interior!==g.hex)return false;
 const basis=g.hex?[[.85,0],[.425,.85*Math.sqrt(3)*.5]]:[[.85,0],[0,.85]];
 return Array.isArray(a.cell_basis_world_xz)&&a.cell_basis_world_xz.length===2&&a.cell_basis_world_xz.every((v,i)=>Array.isArray(v)&&v.length===2&&v.every((x,j)=>Number.isFinite(x)&&Math.abs(x-basis[i][j])<1e-6))&&[t.current,t.explored,t.known].every(x=>x?.length===g.width*g.width);
}
export function countAwareVisible(s,c){
 const t=s.terrain,i=cellIndex(t,c[0],c[1]);return i>=0&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
export function countAwareGeometry(s,n){if(!countAwareScope(s,n))throw Error('HOLD actual explicit terrain scope');return buildKnownGeometry(actualTerrain(s,n));}
/** For mapped paid/keep/wood footprint rows require exact current declared
 * physical cells, never enlarge an actual ownership mask. The legacy static
 * fallback has no mask in some rows: use bounded full physical current cells
 * solely as presentation support, not a new build or ownership permission. */
export function currentAabbSupport(s,kind,entity,min,max){
 if(![...min,...max].every(Number.isFinite)||min.some((x,i)=>x>=max[i]))return false;
 const t=s.terrain,id=entity.id;
 try{
  const sr=(kind==='keep'||kind==='site')?s.settlement_authority?.rows?.find(r=>r.key===kind+':'+id):kind==='stock'&&entity.kind===1?s.stock_art_current?.rows?.find(r=>r.id===id):null;
  if(sr){
   if(!Array.isArray(sr.cells)||!Array.isArray(sr.cell)||sr.cell[0]!==entity.cell[0]||sr.cell[1]!==entity.cell[1])return false;
   return aabbSupported(t,authorizedMask(t,sr.cells),min,max);
  }
  if(kind==='stock'&&entity.kind===1)return false; // no art without real full finite wood mask
  if(Array.isArray(entity.footprint)&&entity.footprint.length)return aabbSupported(t,authorizedMask(t,entity.footprint),min,max);
  // Legacy non-replaced statics are genuine source art but no authoritative
  // full mask is exported for several types. Bound the actual physical AABB
  // and reject every overlap with any off-map or noncurrent cell.
  const [x,z]=min,[X,Z]=max,F=[[x,z],[x,Z],[X,z],[X,Z]].map(([a,b])=>fractionalCell(t,a,b));
  const q0=Math.floor(Math.min(...F.map(p=>p[0])))-1,q1=Math.ceil(Math.max(...F.map(p=>p[0])))+1,r0=Math.floor(Math.min(...F.map(p=>p[1])))-1,r1=Math.ceil(Math.max(...F.map(p=>p[1])))+1;
  if((q1-q0+1)*(r1-r0+1)>4096)return false;const cells=[];
  for(let r=r0;r<=r1;r++)for(let q=q0;q<=q1;q++)if(domain(t,q,r)&&countAwareVisible(s,[q,r]))cells.push([q,r]);
  if(!cells.length)return false;return aabbSupported(t,authorizedMask(t,cells),min,max);
 }catch{return false;}
}

/** Validate the exact acknowledged replacement IDs before hiding old assets.
 * Actual pilot geometry independently requires its own all-triangle fit proof. */
export function pilotRowsCurrent(s,art,kind){
 if(!Array.isArray(art?.rendered)||!['settlement','woods'].includes(kind))return false;
 const rows=kind==='woods'?s.stock_art_current?.rows:s.settlement_authority?.rows;
 const keys=new Set();if(!Array.isArray(rows))return false;
 try{for(const a of art.rendered){const row=rows.find(r=>(kind==='woods'?'stock:'+r.id:r.key)===a.id);if(!row||keys.has(a.id)||!countAwareVisible(s,row.cell)||!authorizedMask(s.terrain,row.cells).size)return false;keys.add(a.id);if(kind==='woods'){const actual=s.stocks.find(x=>x.id===row.id);if(!actual||actual.kind!==1||actual.left!==row.left||row.left<=0)return false;}else if(!row.complete)return false;}}catch{return false;}return true;
}
