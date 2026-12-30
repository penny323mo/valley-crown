/** Standalone 2P core telemetry validator. Native Godot canvas, no replacement
 * renderer, no synthesized terrain, no command or model mutation. */
export const PROFILE='vc-r47-crossroads-duel-two/1', GEOMETRY='v15_civic_crossroads_2p_geometry_v1', MODEL='v17_civic_crossroads_timber_model_2p_v1', PROTOCOL='vc-crossroads-render/1', ART_PROFILE='r47-duel-current-core', SAVE_MODE='fresh_only_codec_unqualified';
const W=197,R=98,N=W*W,M=.85, BASIS=[[M,0],[0,M]], own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const sane=(x,m)=>{if(!x)throw Error('HOLD_R48_DUEL '+m);};
const integer=Number.isSafeInteger, finite=Number.isFinite, obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const vec=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const eq=(a,b,tol=1e-5)=>vec(a,b.length)&&a.every((x,i)=>Math.abs(x-b[i])<tol);
const bool=x=>typeof x==='boolean';
const exactKeys=(o,ks)=>obj(o)&&Object.keys(o).length===ks.length&&ks.every(k=>own(o,k));
const domain=c=>vec(c,2)&&c.every(integer)&&Math.max(Math.abs(c[0]),Math.abs(c[1]))<R;
const idx=c=>(c[1]+R)*W+c[0]+R, key=c=>c.join(',');
const code=k=>k===1||k===2||k===3;
const base64=s=>{sane(typeof s==='string'&&s.length===Math.ceil(N/3)*4&&/^[A-Za-z0-9+/]+={0,2}$/.test(s),'exact fog/road encoding');const b=atob(s);sane(b.length===N&&btoa(b)===s,'canonical bytes');return Uint8Array.from(b,c=>c.charCodeAt(0));};
const current=(t,c)=>domain(c)&&t.cur[idx(c)]!==0&&t.exp[idx(c)]!==0&&code(t.known[idx(c)]);
const staticWorld=r=>eq(r.world,[r.cell[0]*M,0,r.cell[1]*M]);
const privateKeys=['goal','path','bank','target','model','save','cooldown'];
function fog(raw){
 sane(raw?.width===W&&raw.radius===R&&raw.hex===false&&Math.abs(raw.cell_m-M)<1e-6,'exact square domain');
 sane(exactKeys(raw.terrain_codes,['unknown','grass','water','highland','off_map'])&&raw.terrain_codes.unknown===0&&raw.terrain_codes.grass===1&&raw.terrain_codes.water===2&&raw.terrain_codes.highland===3&&raw.terrain_codes.off_map===255,'exact native terrain encoding');
 const cur=base64(raw.current_b64),exp=base64(raw.explored_b64),known=base64(raw.known_terrain_b64);let currentCells=0,knownCells=0,currentHighlands=0,knownHighlands=0;
 for(let i=0;i<N;i++){const q=i%W-R,r=Math.floor(i/W)-R,c=cur[i],e=exp[i],k=known[i];
  if(Math.max(Math.abs(q),Math.abs(r))>=R){sane(!c&&!e&&k===255,'off-map disclosure');continue;}
  sane((k===0||code(k))&&(!c||e&&code(k))&&(e?code(k):k===0),'current/explored terrain mismatch');
  if(c){currentCells++;if(k===3)currentHighlands++;}if(e){knownCells++;if(k===3)knownHighlands++;}
 }
 return {cur,exp,known,currentCells,knownCells,currentHighlands,knownHighlands};
}
function camera(v){
 sane(vec(v?.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&vec(v.position,3)&&vec(v.focus,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(a=>vec(a,3))&&finite(v.orthographic_size)&&v.orthographic_size>0&&[0,1].includes(v.keep_aspect)&&finite(v.near)&&finite(v.far)&&v.near>0&&v.far>v.near,'native camera');
 for(let i=0;i<3;i++)for(let j=0;j<3;j++){const dot=v.basis[i].reduce((p,x,k)=>p+x*v.basis[j][k],0);sane(Math.abs(dot-(i===j?1:0))<1e-4,'orthonormal camera');}
}
function mask(t,cells,center,max=256){
 sane(Array.isArray(cells)&&cells.length>0&&cells.length<=max&&cells.every(c=>current(t,c))&&new Set(cells.map(key)).size===cells.length&&cells.some(c=>eq(c,center)),'complete current native mask');
}
const sameMask=(x,y)=>x.length===y.length&&x.every(c=>y.some(d=>eq(c,d)));
function strictEnvelope(s){
 sane(s?.schema===PROTOCOL&&bool(s.active)&&integer(s.session)&&s.session>=0&&integer(s.sequence)&&s.sequence>0,'native envelope');
 if(!s.active){sane(exactKeys(s,['schema','session','sequence','active'])&&s.session===0,'inactive payload');return false;}
 const a=s.two_authority;
 sane(s.session>0&&s.lineage===47&&s.seat===0&&integer(s.tick)&&s.tick>=0&&bool(s.paused)&&bool(s.input_allowed)&&integer(s.winner)&&[-1,0,1].includes(s.winner),'exact active 2P lineage');
 sane(a?.profile===PROFILE&&a.count===2&&a.geometry===GEOMETRY&&a.model===MODEL&&a.coordinate_space==='square_xz'&&Array.isArray(a.cell_basis_world_xz)&&a.cell_basis_world_xz.length===2&&a.cell_basis_world_xz.every((v,i)=>eq(v,BASIS[i]))&&a.native_direct_scene===true&&a.host_native_draw_lease===false&&a.native_current_only_art===true&&a.renderer_art_scope==='core_fog_road_and_current_models_only'&&a.terrain_pbr_admitted===false&&a.save_mode===SAVE_MODE,'explicit fresh-only duel identity');
 sane(!own(s,'six_authority')&&!own(s,'terrain_art_current')&&!own(s,'native_draw_budget')&&!own(s,'native_viewport_recovery')&&!own(s,'own_logistics_current'),'foreign profile/lease/PBR');
 return true;
}
const validSeat=x=>x===0||x===1, owner=x=>x===-1||validSeat(x);
function validateRows(s,t){
 const maps={};
 for(const kind of ['actors','sites','stocks','keeps','flags']){
  sane(Array.isArray(s[kind])&&s[kind].length<=2048,'native entity rows '+kind); maps[kind]=new Map();
  for(const row of s[kind]){
   sane(obj(row)&&integer(row.id)&&row.id>=0&&!maps[kind].has(row.id)&&current(t,row.cell)&&vec(row.world,3)&&privateKeys.every(k=>!own(row,k)),'exact current '+kind);
   if(kind==='actors'){
    sane(typeof row.kind==='string'&&validSeat(row.seat)&&row.team===row.seat&&finite(row.yaw)&&bool(row.selected)&&(!row.selected||row.seat===0),'actor identity');
    sane(row.seat===0||['hp','mode','cargo_amount'].every(k=>!own(row,k)),'enemy private actor field');
    // Native interpolated world transform is deliberately not converted to a
    // render position. The native packet cell alone is current authority.
   }else{
    sane(staticWorld(row),'native static square cell/world');
    if(own(row,'yaw'))sane(finite(row.yaw),'static yaw');
    if(kind==='sites'){
     sane(typeof row.kind==='string'&&validSeat(row.owner)&&row.team===row.owner&&bool(row.done)&&bool(row.selected)&&(!row.selected||row.owner===0),'site identity');mask(t,row.footprint,row.cell);
    }else if(kind==='stocks')sane([0,1,2].includes(row.kind)&&owner(row.owner)&&integer(row.left)&&row.left>0,'stock identity');
    else if(kind==='keeps')sane(validSeat(row.id)&&row.team===row.id&&bool(row.alive),'keep identity');
    else sane(owner(row.owner)&&row.owner_team===row.owner&&['central','outer'].includes(row.marker_shape),'flag identity');
   }
   maps[kind].set(row.id,row);
  }
 }
 return maps;
}
function authorityMasks(s,t,maps){
 const sa=s.settlement_authority;
 sane(sa?.schema==='vc-r183-settlement-authority/1'&&sa.eligible===true&&sa.no_new_model_geometry===true&&sa.no_paid_workcourt_exported_yet===true&&Array.isArray(sa.rows)&&sa.rows.length<=512,'exact native core settlement source');
 sane(exactKeys(sa.road_encoding,['none_or_not_current','actual_current_reserved_artery'])&&sa.road_encoding.none_or_not_current===0&&sa.road_encoding.actual_current_reserved_artery===1,'exact native road encoding');
 const road=base64(sa.road_current_b64);let roadCells=0;
 for(let i=0;i<N;i++)if(road[i]!==0){sane(road[i]===1&&current(t,[i%W-R,Math.floor(i/W)-R]),'road outside native current');roadCells++;}
 const keys=new Set();
 for(const r of sa.rows){
  const keep=r.kind==='town_center',native=maps[keep?'keeps':'sites'].get(r.id),k=(keep?'keep:':'site:')+r.id;
  sane(native&&r.key===k&&!keys.has(k)&&r.team===0&&r.team===native.team&&r.complete===true&&eq(r.cell,native.cell)&&eq(r.pose?.world,native.world)&&finite(r.pose?.yaw)&&finite(native.yaw)&&Math.abs(r.pose.yaw-native.yaw)<1e-5&&(keep?native.alive:native.done&&native.kind===r.kind),'settlement source identity');
  mask(t,r.cells,native.cell);if(!keep)sane(sameMask(r.cells,native.footprint),'same native site footprint');keys.add(k);
 }
 const counts={wood:0,nonwood:0};
 for(const [field,schema,kinds,max,counter] of [['stock_art_current','vc-r188-current-stock-art/1',[1],256,'wood'],['nonwood_stock_art_current','vc-r210-current-nonwood-stock-art/1',[0,2],25,'nonwood']]){
  const raw=s[field];sane(raw?.schema===schema&&Array.isArray(raw.rows)&&raw.rows.length<=2048,'exact native stock source '+field);
  for(const r of raw.rows){
   const native=maps.stocks.get(r.id),k='stock:'+r.id;
   sane(native&&!keys.has(k)&&kinds.includes(r.kind)&&r.kind===native.kind&&r.owner===native.owner&&r.left===native.left&&eq(r.cell,native.cell)&&eq(r.world,native.world),'same native stock source');
   mask(t,r.cells,native.cell,max);keys.add(k);counts[counter]++;
  }
 }
 return {roadCells,settlementRows:sa.rows.length,woodSourceRows:counts.wood,nonwoodSourceRows:counts.nonwood};
}
export function createDuelAuthority(){
 let last=null,highestSession=0,cached=null;
 function reset(){last=null;highestSession=0;cached=null;}
 function validate(s){
  if(!strictEnvelope(s)){last=null;cached=null;return {active:false,session:0,sequence:s.sequence};}
  sane(last?s.session>last.session||s.session===last.session&&s.sequence>last.sequence&&s.tick>=last.tick:s.session>highestSession,'stale session/sequence/tick');
  camera(s.view);
  const f=s.terrain,fb=[f?.current_b64,f?.explored_b64,f?.known_terrain_b64];
  // Recheck dimension/encoding even when fog byte arrays are memoized.
  sane(f?.width===W&&f.radius===R&&f.hex===false&&Math.abs(f.cell_m-M)<1e-6,'exact square domain');
  const tc=JSON.stringify(f.terrain_codes),t=cached&&cached.session===s.session&&cached.tc===tc&&fb.every((v,i)=>v===cached.fb[i])?cached.t:fog(f);
  const maps=validateRows(s,t),a=authorityMasks(s,t,maps),h=s.hud;
  sane(h&&Array.isArray(h.bank)&&h.bank.length===3&&h.bank.every(x=>integer(x)&&x>=0)&&Array.isArray(h.selected)&&new Set(h.selected).size===h.selected.length&&h.selected.every(i=>maps.actors.get(i)?.selected===true&&maps.actors.get(i).seat===0),'native HUD');
  sane(integer(h.facility)&&(h.facility===-1||maps.sites.get(h.facility)?.selected===true&&maps.sites.get(h.facility).owner===0),'native HUD facility');
  // Only bounded aggregate telemetry, no data model and no forwarding
  // callback/tokens, no source masks retained for a speculative renderer.
  const result={active:true,session:s.session,sequence:s.sequence,tick:s.tick,profile:PROFILE,geometry:GEOMETRY,model:MODEL,saveMode:SAVE_MODE,actualMapCount:2,width:W,radius:R,hex:false,exactFogBytes:N,currentCells:t.currentCells,knownCells:t.knownCells,currentHighlands:t.currentHighlands,knownHighlands:t.knownHighlands,actualRoadCells:a.roadCells,settlementRows:a.settlementRows,woodSourceRows:a.woodSourceRows,nonwoodSourceRows:a.nonwoodSourceRows,actors:maps.actors.size,sites:maps.sites.size,stocks:maps.stocks.size,keeps:maps.keeps.size,flags:maps.flags.size,paused:s.paused,inputAllowed:s.input_allowed,terrainPbrAdmitted:false,rendererCreated:false,nativeDrawLease:false,nativeMutation:false,public:false};
  highestSession=Math.max(highestSession,s.session);last={session:s.session,sequence:s.sequence,tick:s.tick};cached={session:s.session,fb,tc,t};return result;
 }
 return {validate,reset};
}
