/** Narrow raw-point contextual lane for exact new native six-player map.
 * An intent is only a safe routing hint. Native point() retains action order,
 * affordability, selection, target reachability and actual result authority.
 * No target-ID command, no remapping/snapping, no fabricated ground or entity. */
import {cellIndex,uniqueCell,cellPolygon} from './actual-topology.mjs';
import {current,exactPhysicalStockMask} from './compatibility-parallel-authority-r46.mjs';
import {exactHudScope} from './compatibility-parallel-command-hud-r48.mjs';
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const directRadius=v=>Math.max(3,Math.min(8,v.logical_rect[3]/v.orthographic_size*.8));
const cameraKey=v=>v&&JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]);
const attackSiteKinds=new Set(['housing','farm','woodlot','siege_workshop','market','watchtower','barracks','stable']);
const nativeActorPoint=row=>[row.world[0],row.world[1]+.52,row.world[2]];
const key=(kind,id)=>kind+':'+id;
const flatKinds=['sites','keeps','stocks','flags'];
const singular={sites:'site',keeps:'keep',stocks:'stock',flags:'flag'};
const validPt=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
const within=(p,x,y,X,Y,margin=0)=>p[0]>=x-margin&&p[0]<=X+margin&&p[1]>=y-margin&&p[1]<=Y+margin;
const hexDistance=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]),Math.abs(a[0]-b[0]+a[1]-b[1]));
export function classifyNativeContextTap(ctx,p,{project,ground,blocked}){
 const a=ctx?.a,r=ctx?.r,surface=ctx?.surface;
 if(!exactHudScope(a)||!r?.actualFrame||!surface||surface.pending||surface.rally||!a.native?.input_allowed||a.native.paused||a.native.winner>=0||!validPt(p)||blocked(ctx,p))return null;
 if(![r,surface].every(o=>o.session===a.session&&o.sequence===a.sequence&&o.tick===a.tick)||!r.actualCamera||cameraKey(a.view)!==cameraKey(r.actualCamera))return null;
 const g=ground(a.view,p),cell=g&&uniqueCell(a.terrain,g[0],g[2]);
 if(!cell||!current(a.terrain,cell))return null;
 // A current actor with withheld physical transform has unknown hit position.
 if(a.withheld?.some(w=>w.kind==='actors'))return null;
 const drawn=id=>r.rendered?.some(q=>q.id===id)===true;
 const actors=a.rows.actors.map(row=>({row,id:key('actor',row.id),d:dist(project(a.view,nativeActorPoint(row)),p)})).filter(x=>x.d<22);
 const staticNear=[];
 for(const kind of flatKinds)for(const row of a.rows[kind]){
  if(kind==='keeps'&&!row.alive||kind==='stocks'&&row.left<=0)continue;
  const id=key(singular[kind],row.id),mask=a.masks.get(id);
  // Complete masks only yield admissible direct static hits. Missing art or
  // footprint still blocks its neighborhood using a conservative native halo.
  const corners=mask?.flatMap(c=>cellPolygon(a.terrain,...c).map(([x,z])=>project(a.view,[x,0,z])))??[];
  const near=corners.length?within(p,Math.min(...corners.map(q=>q[0])),Math.min(...corners.map(q=>q[1])),Math.max(...corners.map(q=>q[0])),Math.max(...corners.map(q=>q[1])),45):dist(project(a.view,row.world),p)<=85;
  if(near)staticNear.push({kind,row,id,mask,exact:!!mask&&mask.some(c=>eq(c,cell))});
 }
 const ids=a.native.selected;
 const selected=ids?.map(id=>a.rows.actors.find(x=>x.id===id&&x.seat===0&&x.selected===true))??[];
 if(!Array.isArray(ids)||selected.some(x=>!x||!drawn(key('actor',x.id))))return null;
 const ownTeam=selected[0]?.team??a.rows.keeps.find(x=>x.id===0&&x.alive)?.team;
 const one=(kind,details)=>({type:'world_tap_px',at:p.slice(),expected:{kind,actors:ids.slice(),...details}});
 const strict=directRadius(a.view);
 // Native nearest actor compares model position+0.52 exactly, not Three roots.
 // The wider no-selection allowance is native open ground only; all competing
 // native actors within the 22px native nearest search circle must be absent.
 if(actors.length===1&&staticNear.length===0){
  const hit=actors[0],u=hit.row;
  if(drawn(hit.id)&&u.seat===0&&hit.d<=(ids.length?strict:14))return one('select',{actor:u.id});
  if(drawn(hit.id)&&selected.length&&selected.every(x=>x.kind!=='worker')&&ownTeam!=null&&u.team!==ownTeam&&hit.d<=Math.min(6,strict))return one('context-attack-unit',{target:u.id});
 }
 // Resource direct tap: exact current owned stock and raw clicked physical
 // cell in its native admitted mask; must be the unique closest owned native
 // stock in the game's strict <3-cell gather search. No neutral/allied stock.
 // A nearby friendly actor only blocks if the native direct pick could win;
 // enemy/allied non-own candidates or competing structures hold the command.
 if(selected.length&&selected.every(x=>x.kind==='worker')&&actors.every(x=>x.row.seat===0&&x.d>strict+2)&&staticNear.length===1){
  const x=staticNear[0],s=x.row;
  if(x.kind==='stocks'&&x.exact&&drawn(x.id)&&s.owner===0&&[0,1,2].includes(s.kind)&&s.left>0&&exactPhysicalStockMask(a.terrain,x.mask,s.cell,s.owner)){
   const d=hexDistance(cell,s.cell),nearest=a.rows.stocks.filter(y=>y.owner===0&&y.left>0&&hexDistance(cell,y.cell)<=d);
   if(d<3&&nearest.length===1&&nearest[0].id===s.id)return one('context-gather',{target:s.id,material:s.kind,cell:cell.slice()});
  }
 }
 // Owned center/production selection supported only without any selected unit.
 // Exact raw footprint-centre + visible admitted static source; no synthetic
 // selected facility or repair when a selected worker could take priority.
 if(ids.length===0&&actors.length===0&&staticNear.length===1){
  const x=staticNear[0],s=x.row;
  if(x.exact&&drawn(x.id)&&eq(cell,s.cell)&&x.mask.every(c=>current(a.terrain,c))){
   if(x.kind==='keeps'&&s.id===0&&s.alive)return one('context-own-keep',{target:s.id,cell:cell.slice()});
   if(x.kind==='sites'&&s.owner===0&&s.done)return one('context-own-site',{target:s.id,cell:cell.slice()});
  }
 }
 // Static enemy keep/site attacks require current full mask and military only,
 // no actor search contender, and exact center rather than assumed roof fit.
 if(selected.length&&selected.every(x=>x.kind!=='worker')&&actors.length===0&&staticNear.length===1){
  const x=staticNear[0],s=x.row;
  if(x.exact&&drawn(x.id)&&ownTeam!=null&&s.team!==ownTeam&&eq(cell,s.cell)&&x.mask.every(c=>current(a.terrain,c))){
   if(x.kind==='keeps'&&s.alive)return one('context-attack-keep',{target:s.id,cell:cell.slice()});
   if(x.kind==='sites'&&s.done&&attackSiteKinds.has(s.kind))return one('context-attack-site',{target:s.id,cell:cell.slice()});
  }
 }
 // Native alone verifies actual free path; reject known water/ridge and any
 // competing visible object. Selection/target identity must survive release.
 if(!actors.length&&!staticNear.length&&ids.length&&a.terrain.known[cellIndex(a.terrain,...cell)]===1)return one('context-ground',{cell:cell.slice()});
 return null;
}
export function sameTapIntent(a,b){
 if(!a||!b||a.type!=='world_tap_px'||b.type!=='world_tap_px')return false;
 const x=a.expected,y=b.expected;
 return !!x&&!!y&&x.kind===y.kind&&x.actor===y.actor&&x.target===y.target&&x.material===y.material&&eq(x.actors,y.actors)&&(x.cell===undefined&&y.cell===undefined||eq(x.cell,y.cell));
}
// Exact acknowledged HUD command which actually armed native placement/rally.
// No synthetic placement action, no automatic payment, no second request.
// Reveal existing native canvas (it never lost native draw ownership).
export function nativePlacementHandoff(ack,a,surface){
 return !!ack&&ack.accepted===true&&Number.isSafeInteger(ack.request_id)&&ack.request_id>0&&ack.expected?.kind==='native-command'&&a?.active===true&&surface&&[ack,surface].every(q=>q.session===a.session&&q.sequence===a.sequence&&q.tick===a.tick)&&((typeof surface.pending==='string'&&surface.pending.length>0)||surface.rally===true);
}
