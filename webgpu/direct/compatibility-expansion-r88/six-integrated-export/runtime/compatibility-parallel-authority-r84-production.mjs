/** R39 separate, opt-in native six-player presentation contract.
 * No 4P gate changes, no simulation/model writes, no synthetic fog or map. */
import {domain,cellIndex,physicalCenter,uniqueCell,cellPolygon,decode} from './actual-topology.mjs';
import {buildR20KnownGeometry} from './compatibility-r20-native-ground-cache.mjs';
export const SIX_PROFILE='vc-r46-parallel-fronts-six/1';
export const SIX_GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';
export const SIX_MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';
const N=337*337,M=.85,ROOT=Math.sqrt(3),BASIS=[[M,0],[M/2,M*ROOT/2]];
const integer=Number.isSafeInteger,finite=Number.isFinite;
const need=(x,m)=>{if(!x)throw Error('HOLD_R46_PARALLEL '+m)};
const vec=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(finite);
const same=(a,b)=>vec(a,b.length)&&a.every((x,i)=>Math.abs(x-b[i])<1e-5);
const key=c=>c.join(',');
const code=k=>[1,2,3].includes(k);
function cell(t,c){return vec(c,2)&&c.every(integer)&&domain(t,...c)}
export function current(t,c){if(!cell(t,c))return false;let i=cellIndex(t,...c);return !!t.current[i]&&!!t.explored[i]&&code(t.known[i]);}
function full(t,cs,c){return Array.isArray(cs)&&cs.length>0&&cs.length<=256&&cs.every(x=>current(t,x))&&new Set(cs.map(key)).size===cs.length&&cs.some(x=>same(x,c));}
function exactMask(a,b){return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&new Set(a.map(key)).size===a.length&&new Set(b.map(key)).size===b.length&&a.every(x=>b.some(y=>same(x,y)));}
// Require actual full physical native stock mask. Captured neutral rows
// may acquire a player owner, therefore do not infer neutral provenance
// from ownership; neutral/unowned must be radius-one, owned starts may
// be radius-one or radius-two. Never synthesize or inflate missing masks.
export function exactPhysicalStockMask(t,cs,c,owner){
 if(!full(t,cs,c)||![7,19].includes(cs.length)||owner===-1&&cs.length!==7)return false;
 const radius=cs.length===7?1:2;
 return cs.every(([q,r])=>Math.max(Math.abs(q-c[0]),Math.abs(r-c[1]),Math.abs(q-c[0]+r-c[1]))<=radius);
}
function currentRoad(s,t){
 const raw=s.settlement_authority;
 need(raw?.schema==='vc-r183-settlement-authority/1'&&raw.eligible===true&&b64OK(raw.road_current_b64),'exact current road source');
 need(raw.road_encoding?.none_or_not_current===0&&raw.road_encoding?.actual_current_reserved_artery===1,'native road encoding');
 const bytes=decode(raw.road_current_b64);need(bytes.length===N,'exact native road length');
 let count=0,highlands=0,currentHighlands=0;
 for(let i=0;i<N;i++){
  const q=bytes[i];
  need(q===0||q===1&&t.current[i]&&t.explored[i]&&t.known[i]===1,'road outside current native plain');
  if(q)count++;
  if(t.explored[i]&&t.known[i]===3){highlands++;if(t.current[i])currentHighlands++}
 }
 return {bytes,b64:raw.road_current_b64,count,highlands,currentHighlands};
}
function staticPosition(row,t){let p=physicalCenter(t,...row.cell);return same(row.world,[p[0],0,p[1]]);}
function rejectHidden(row){return ['goal','path','bank','target','model','save','cooldown'].every(k=>!(k in row));}
function owner(x){return integer(x)&&x>=-1&&x<6;}
function team(x){return x===0||x===1;}
const b64OK=s=>typeof s==='string'&&s.length===Math.ceil(N/3)*4&&/^[A-Za-z0-9+/]+={0,2}$/.test(s);
export function validateSixTerrain(t){
 need(t?.hex===true&&t.radius===168&&t.width===337&&Math.abs(t.cell_m-M)<1e-6,'exact native axial width/radius/basis');
 const a=[t.current_b64,t.explored_b64,t.known_terrain_b64];need(a.every(b64OK),'exact fog base64 dimensions');
 const [cur,exp,known]=a.map(decode);need([cur,exp,known].every(v=>v.length===N),'exact 337^2 fog bytes');
 let currentCells=0,knownCells=0;
 for(let r=-168;r<=168;r++)for(let q=-168;q<=168;q++){
  let i=(r+168)*337+q+168,c=cur[i],e=exp[i],k=known[i],inside=domain(t,q,r);
  if(!inside){need(!c&&!e&&k===255,'off-map cell disclosed');continue;}
  need((k===0||code(k))&&(!c||e&&code(k))&&(e?code(k):k===0),'hidden/current/explored mismatch');
  if(c)currentCells++;if(e)knownCells++;
 }
 return {...t,current:cur,explored:exp,known,currentCells,knownCells};
}
function validateView(v){
 need(vec(v?.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&vec(v.position,3)&&vec(v.focus,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(a=>vec(a,3))&&finite(v.orthographic_size)&&v.orthographic_size>0&&[0,1].includes(v.keep_aspect)&&finite(v.near)&&finite(v.far)&&v.far>v.near,'native camera');
 const dot=(a,b)=>a.reduce((p,x,i)=>p+x*b[i],0);
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)need(Math.abs(dot(v.basis[i],v.basis[j])-(i===j?1:0))<1e-4,'orthonormal native camera');
}
function envelope(s){
 need(s?.schema==='vc-crossroads-render/1'&&typeof s.active==='boolean'&&integer(s.session)&&s.session>=0&&integer(s.sequence)&&s.sequence>0,'wire envelope');
 if(!s.active){need(s.session===0,'inactive session');return false;}
 let a=s.six_authority;
 need(s.session>0&&s.lineage===46&&s.seat===0&&integer(s.tick)&&s.tick>=0&&typeof s.paused==='boolean'&&typeof s.input_allowed==='boolean'&&integer(s.winner),'private six active match');
 need(a?.profile===SIX_PROFILE&&a.native_direct_scene===true&&a.native_current_only_art===true&&a.host_native_draw_lease===false&&a.count===6&&a.geometry===SIX_GEOMETRY&&a.model===SIX_MODEL&&a.save_mode==='fresh_only_codec_unqualified'&&a.coordinate_space==='axial_qr'&&Array.isArray(a.cell_basis_world_xz)&&a.cell_basis_world_xz.length===2&&a.cell_basis_world_xz.every((x,i)=>same(x,BASIS[i])),'exact native six geometry identity');
 return true;
}
export function createSixAuthority(){
 let cached=null,last=null;
 function clear(){cached=null;last=null;}
 function validate(s){
  if(!envelope(s)){clear();return {active:false,session:0,sequence:s.sequence};}
  // No retained stale rows from earlier sessions or sequences.
  need(!last||s.session>last.session||s.session===last.session&&s.sequence>last.sequence&&s.tick>=last.tick,'stale session/sequence/tick');
  validateView(s.view);const f=s.terrain;
  const exact=f?.hex===true&&f.width===337&&f.radius===168&&Math.abs(f.cell_m-M)<1e-6;
  need(exact,'wrong terrain domain');
  const fb=[f.current_b64,f.explored_b64,f.known_terrain_b64];
  const t=cached&&cached.session===s.session&&fb.every((v,i)=>v===cached.fog[i])?cached.terrain:validateSixTerrain(f);
  const withheld=[],rows={actors:[],sites:[],stocks:[],keeps:[],flags:[]};
  // Current-only explicit display rows: allied entries may be legal native
  // knowledge but are never promoted to visible presentation in this route.
  for(const [kind,accepted] of Object.entries(rows)){
   const list=s[kind];need(Array.isArray(list)&&list.length<=2048,'entity list '+kind);const ids=new Set();
   for(const r of list){
    need(r&&integer(r.id)&&r.id>=0&&!ids.has(r.id)&&cell(t,r.cell)&&vec(r.world,3)&&rejectHidden(r),'entity '+kind);ids.add(r.id);
    if(kind==='actors'){
     need(typeof r.kind==='string'&&owner(r.seat)&&r.seat>=0&&team(r.team)&&typeof r.selected==='boolean'&&(!r.selected||r.seat===0)&&finite(r.yaw),'actor identity');
     if(r.seat!==0&&r.team===1)need(!('mode'in r)&&!('hp'in r)&&!('cargo_amount'in r),'enemy private row');
    }else{
     need(staticPosition(r,t),'static native world/cell identity');
     if(kind==='sites')need(typeof r.kind==='string'&&owner(r.owner)&&r.owner>=0&&team(r.team)&&typeof r.done==='boolean'&&Array.isArray(r.footprint)&&r.footprint.length<=256,'site identity');
     if(kind==='keeps')need(r.id<6&&team(r.team)&&typeof r.alive==='boolean','keep identity');
     if(kind==='stocks')need([0,1,2].includes(r.kind)&&owner(r.owner)&&integer(r.left)&&r.left>0,'stock identity');
     if(kind==='flags')need(owner(r.owner)&&[-1,0,1].includes(r.owner_team)&&['central','outer'].includes(r.marker_shape),'flag identity');
    }
    need(current(t,r.cell),'entity outside exact native current sight');
    if(kind==='actors'){
     const pc=uniqueCell(t,r.world[0],r.world[2]);
     if(!pc||!current(t,pc)){withheld.push({id:r.id,kind,reason:'actual rendered actor transform outside current physical sight'});continue;}
    }
    accepted.push(r);
   }
  }
  const h=s.hud;need(h&&Array.isArray(h.bank)&&h.bank.length===3&&h.bank.every(x=>integer(x)&&x>=0)&&Array.isArray(h.selected)&&new Set(h.selected).size===h.selected.length&&h.selected.every(id=>s.actors.some(a=>a.id===id&&a.seat===0&&a.selected)),'own native HUD');
  const masks=new Map(),storehouseProofs=new Map(),productionProofs=new Map();
  // Scope model-sourced occupancy only. Optional source art is withheld, never
  // fabricated from count, bounds, or a sight-only centre.
  const sa=s.settlement_authority;
  if(sa?.schema==='vc-r183-settlement-authority/1'&&sa.eligible===true){
   need(Array.isArray(sa.rows)&&sa.rows.length<=512,'settlement source rows');
   for(const r of sa.rows){
    const isKeep=r.kind==='town_center',id=(isKeep?'keep:':'site:')+r.id,native=(isKeep?rows.keeps:rows.sites).find(x=>x.id===r.id);
    if(!native||!r.complete||(isKeep?!native.alive:!native.done||native.kind!==r.kind)||r.key!==id||r.team!==native.team||!same(r.cell,native.cell)||!same(r.pose?.world,native.world)||!finite(r.pose?.yaw)||!finite(native.yaw)||Math.abs(r.pose.yaw-native.yaw)>1e-5||!full(t,r.cells,native.cell)||(!isKeep&&!exactMask(r.cells,native.footprint))){withheld.push({kind:'settlement_authority',id:r.id,reason:'not full same current native source'});continue;}
    if(['barracks','stable'].includes(r.kind)&&r.production_profile!==undefined){
     if(sa.production_profile!=='vc-r84-six-paid-production-art/1'||r.production_profile!==sa.production_profile||r.owner!==0||native.owner!==0||r.actual_native_authentic_paid_factory!==true||r.actual_native_factory_role!==r.kind||r.cells.length!==(r.kind==='barracks'?19:31)){withheld.push({kind:'settlement_authority',id:r.id,reason:'not exact own completed authentic production source'});continue;}productionProofs.set(id,r);
    }
    if(r.kind==='storehouse'){
     if(sa.storehouse_profile!=='vc-r83-six-paid-storehouse-art/1'||r.storehouse_profile!==sa.storehouse_profile||r.owner!==0||native.owner!==r.owner||r.actual_factory_mesh!==true||r.actual_triangles!==2428){withheld.push({kind:'settlement_authority',id:r.id,reason:'unqualified actual paid storehouse source'});continue;}
     storehouseProofs.set(id,r);
    }
    need(!masks.has(id),'duplicate source occupancy');masks.set(id,r.cells);
   }
  }
  for(const [field,kinds] of [['stock_art_current',[1]],['nonwood_stock_art_current',[0,2]]]){
   const p=s[field];if(!p||!Array.isArray(p.rows))continue;
   const expected=field==='stock_art_current'?'vc-r188-current-stock-art/1':'vc-r210-current-nonwood-stock-art/1';
   // Woodland schema has separately pinned native variants; require explicit
   // exact schema, not just arbitrary mask object from bridge caller.
   if(p.schema!==expected)continue;
   for(const r of p.rows){const id='stock:'+r.id,n=rows.stocks.find(x=>x.id===r.id);
    if(!n||!kinds.includes(r.kind)||r.kind!==n.kind||r.left!==n.left||r.owner!==n.owner||!same(r.cell,n.cell)||!same(r.world,n.world)||!exactPhysicalStockMask(t,r.cells,n.cell,n.owner)){withheld.push({kind:field,id:r.id,reason:'not full same native stock mask'});continue;}
    need(!masks.has(id),'duplicate source occupancy');masks.set(id,r.cells);
   }
  }
  const occupancy=new Set();for(const cells of masks.values())for(const c of cells){need(!occupancy.has(key(c)),'overlapping native source masks');occupancy.add(key(c));}
  const road=currentRoad(s,t);
  cached={session:s.session,fog:fb,terrain:t};last={session:s.session,sequence:s.sequence,tick:s.tick};
  return {active:true,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,terrain:t,road,rows,masks,storehouseProofs,productionProofs,withheld,native:{paused:s.paused,input_allowed:s.input_allowed,winner:s.winner,bank:h.bank.slice(),selected:h.selected.slice()},proof:{production_profile:sa?.production_profile??null,storehouse_profile:sa?.storehouse_profile??null,profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,saveMode:'fresh_only_codec_unqualified',nativeCurrentRoadCells:road.count,nativeKnownHighlandCells:road.highlands,nativeCurrentHighlandCells:road.currentHighlands,actualMapCount:6,exactFogBytes:N,currentCells:t.currentCells,knownCells:t.knownCells,physicalCellBasis:BASIS,unknownGeometry:false,currentOnlyEntities:true,sourceArtNotInvented:true,nativeMutation:false,public:false}};
 }
 return {validate,clear};
}
export function sixGroundBuffers(a){
 need(a?.active&&a.proof?.profile===SIX_PROFILE,'validated six source');
 const g=buildR20KnownGeometry(a.terrain);
 need(g.triangles===a.terrain.knownCells*6&&g.currentCells===a.terrain.currentCells&&g.unknownGeometry===false,'actual axial fan totals');
 return g;
}
// Conservative bounding rectangle support. Every point in the actual world
// axis-aligned model bounds must be covered by its native current hex mask.
// Sutherland-Hodgman clip rectangle by each convex physical hex; positive
// area must be fully covered, not simply test center or corners.
function area(p){if(p.length<3)return 0;return Math.abs(p.reduce((n,a,i)=>{let b=p[(i+1)%p.length];return n+a[0]*b[1]-a[1]*b[0]},0))*.5;}
function clip(poly,edgeA,edgeB){
 const cross=p=>(edgeB[0]-edgeA[0])*(p[1]-edgeA[1])-(edgeB[1]-edgeA[1])*(p[0]-edgeA[0]);
 let out=[];for(let i=0;i<poly.length;i++){let a=poly[i],b=poly[(i+1)%poly.length],u=cross(a),v=cross(b),inside=u<=1e-9,other=v<=1e-9;if(inside)out.push(a);if(inside!==other){let f=u/(u-v);out.push([a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])]);}}return out;
}
export function fullStaticBounds(t,mask,bounds){
 if(!Array.isArray(mask)||!mask.length||!mask.every(c=>current(t,c))||new Set(mask.map(key)).size!==mask.length||!vec(bounds,4))return false;
 let [x,z,X,Z]=bounds;if(!(X>x&&Z>z))return false;
 const rect=[[x,z],[X,z],[X,Z],[x,Z]],want=area(rect);let covered=0;
 for(const c of mask){const hex=cellPolygon(t,...c);let p=rect;for(let i=0;i<hex.length&&p.length;i++)p=clip(p,hex[i],hex[(i+1)%hex.length]);covered+=area(p);}
 return Math.abs(covered-want)<=Math.max(1e-7,want*1e-7);
}
