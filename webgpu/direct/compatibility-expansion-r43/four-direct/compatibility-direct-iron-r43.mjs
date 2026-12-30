/** Narrow 4P touch presentation routing: exact rendered opaque iron body
 * and same visible native own stock; native worldTap remains sole authority. */
import {project,ground} from './console-contract.mjs';
import {uniqueCell} from './actual-topology.mjs';
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
import {resourceOrderTarget} from './compatibility-resource-orders-r43.mjs';
const finite=Number.isFinite,integer=Number.isSafeInteger,pt=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const viewKey=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const cellDist=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]));
const inside=(v,p)=>pt(p,2)&&pt(v?.logical_rect,4)&&p[0]>=v.logical_rect[0]&&p[0]<v.logical_rect[0]+v.logical_rect[2]&&p[1]>=v.logical_rect[1]&&p[1]<v.logical_rect[1]+v.logical_rect[3];
const cssDistance=(v,r,a,b)=>Math.hypot((a[0]-b[0])*r.width/v.logical_rect[2],(a[1]-b[1])*r.height/v.logical_rect[3]);
const samePoint=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((x,i)=>Math.abs(x-b[i])<1e-5);
const actualFrame=(s,e)=>e?.session===s?.session&&e.sequence===s.sequence&&e.tick===s.tick&&e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&e.actual_backend==='webgl2'&&e.missing?.length===0;
function visibleMesh(o,root){while(o){if(o.visible===false)return false;if(o===root)return true;o=o.parent;}return false;}
function opaqueHit(h){const m=Array.isArray(h.object.material)?h.object.material[h.face?.materialIndex]:h.object.material;return !!m&&m.visible!==false&&m.transparent===false&&m.alphaTest===0&&m.opacity===1&&!m.alphaMap&&h.faceIndex>=0;}
// Only called by actual trusted event or read-only private probe. No render,
// heartbeat, matrix update, visibility mutation or game-state write.
export function raycastCurrentIron(T,group,cam,s,e,at){
 try{
  if(!actualFrame(s,e)||!group?.visible||!inside(s.view,at)||e.currentNonwoodArt?.status!=='PRIVATE_CURRENT_NONWOOD_ART')return null;
  const rows=e.currentNonwoodArt.rendered;
  if(!Array.isArray(rows)||rows.length>24||group.children.length!==rows.length)return null;
  const [x,y,w,height]=s.view.logical_rect,rc=new T.Raycaster();
  rc.setFromCamera(new T.Vector2((at[0]-x)/w*2-1,1-(at[1]-y)/height*2),cam);
  const hits=[];
  for(const root of group.children){
   const row=rows.filter(q=>samePoint(q.actual_center,root.position.toArray()));
   if(row.length!==1)return null;const r=row[0];
   if(!r.actual_full_triangle_sat||!pt(r.actual_world_bounds?.[0],3)||!pt(r.actual_world_bounds?.[1],3)||!root.visible)return null;
   // exact rendered world bounds broadphase only; never grant a box hit.
   const bb=new T.Box3(new T.Vector3(...r.actual_world_bounds[0]),new T.Vector3(...r.actual_world_bounds[1]));
   if(!rc.ray.intersectsBox(bb))continue;
   const surfaces=rc.intersectObject(root,true).filter(h=>visibleMesh(h.object,root)&&Number.isFinite(h.distance)&&h.distance>=cam.near&&h.point.y>=0&&h.distance<=cam.far);
   if(surfaces.length)hits.push({r,h:surfaces[0]});
  }
  // Refuse any other actual nonwood intersection, even farther away.
  if(hits.length!==1)return null;const {r,h}=hits[0];
  if(r.id!=='stock:'+r.stock||r.kind!==2||r.actual_owner!==s.seat||r.actual_left<=0||!opaqueHit(h))return null;
  const stock=s.stocks.filter(q=>q.id===r.stock&&q.owner===s.seat&&q.kind===2&&q.left===r.actual_left&&samePoint(q.world,r.actual_center)&&mapCellCurrent(s.terrain,q.cell));
  if(stock.length!==1||e.staticRows.filter(q=>q.id===r.id&&q.kind==='actual-r210-current-nonwood').length!==1)return null;
  const worldGround=ground(s.view,at),nativeGroundCell=pt(worldGround,3)?uniqueCell(s.terrain,worldGround[0],worldGround[2]):null;
  return {schema:'vc-r43-actual-iron-ray/1',native_ground_cell:nativeGroundCell,native_center_lattice_distance:nativeGroundCell?cellDist(nativeGroundCell,stock[0].cell):null,session:s.session,sequence:s.sequence,tick:s.tick,stock_id:r.stock,stock_cell:[...stock[0].cell],point:[...at],hit_world:h.point.toArray(),distance:h.distance,face_index:h.faceIndex,opaque_geometry:true,actual_stock_art_id:r.id};
 }catch{return null;}
}
function prism(v,p,lo,hi,height,margin=4){
 const a=[];for(const x of [lo[0],hi[0]])for(const z of [lo[1],hi[1]])for(const y of [0,height])a.push(project(v,[x,y,z]));
 return p[0]>=Math.min(...a.map(q=>q[0]))-margin&&p[0]<=Math.max(...a.map(q=>q[0]))+margin&&p[1]>=Math.min(...a.map(q=>q[1]))-margin&&p[1]<=Math.max(...a.map(q=>q[1]))+margin;
}
function unobstructed(s,at,id){
 const v=s.view,t=s.terrain,w=ground(v,at),cell=pt(w,3)?uniqueCell(t,w[0],w[2]):null;
 if(!cell||!mapCellCurrent(t,cell)||!inside(v,at))return null;
 const near=(q,n)=>cellDist(q.cell,cell)<=n;
 const block=(q,r,h)=>prism(v,at,[q.world[0]-r,q.world[2]-r],[q.world[0]+r,q.world[2]+r],h);
 // Native actor has priority before gathering. Include hostile rows with
 // intentionally absent HP and any model in the conservative physical halo.
 for(const a of s.actors){if(finite(a.hp)&&a.hp<=0)continue;if(!pt(a.world,3)||dist(project(v,[a.world[0],a.world[1]+.52,a.world[2]]),at)<25)return null;}
 for(const q of s.keeps){if(q.alive===false)continue;if(!pt(q.world,3)||!pt(q.cell,2)||near(q,6)||block(q,4.5*t.cell_m+.45,10))return null;}
 for(const q of s.sites){if(!pt(q.world,3)||!pt(q.cell,2))return null;const f=q.footprint?.length?q.footprint:[q.cell];if(!f.every(c=>pt(c,2)))return null;const r=t.cell_m*.5+.35,lo=[Math.min(...f.map(c=>c[0]))*t.cell_m-r,Math.min(...f.map(c=>c[1]))*t.cell_m-r],hi=[Math.max(...f.map(c=>c[0]))*t.cell_m+r,Math.max(...f.map(c=>c[1]))*t.cell_m+r];if(f.some(c=>cellDist(c,cell)<=1)||prism(v,at,lo,hi,12))return null;}
 for(const q of s.flags??[]){if(!pt(q.world,3)||!pt(q.cell,2)||near(q,2)||dist(project(v,q.world),at)<=18||block(q,1,5))return null;}
 for(const q of s.stocks){if(q.id===id||q.left<=0)continue;if(!pt(q.world,3)||!pt(q.cell,2)||near(q,2)||block(q,t.cell_m*(q.kind===1?2.8:2.5),q.kind===1?9:5))return null;}
 return cell;
}
function frameTarget(shown,live,e,ray,at,rect,hit,blocked){
 if(!actualFrame(shown,e)||!ray||ray.schema!=='vc-r43-actual-iron-ray/1'||ray.opaque_geometry!==true||ray.session!==shown.session||ray.sequence!==shown.sequence||ray.tick!==shown.tick||!eq(ray.point,at)||viewKey(shown.view)!==viewKey(live.view)||blocked(at))return null;
 const target=resourceOrderTarget(shown,live,e,rect,hit,2,ray.stock_id);
 if(!target||!eq(target.cell,ray.stock_cell)||blocked(target.at))return null;
 const a=unobstructed(shown,at,target.stock_id),b=unobstructed(live,at,target.stock_id),c=unobstructed(shown,target.at,target.stock_id),d=unobstructed(live,target.at,target.stock_id);
 if(!a||!b||!eq(a,b)||!c||!d||!eq(c,target.cell)||!eq(d,target.cell))return null;
 const xy=[rect.left+(at[0]-live.view.logical_rect[0])*rect.width/live.view.logical_rect[2],rect.top+(at[1]-live.view.logical_rect[1])*rect.height/live.view.logical_rect[3]];
 if(!hit(xy))return null;
 return {target,raw_cell:a,ray};
}
function quickScope(s){return s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&s.hud.facility===-1&&!s.hud.pending&&s.hud.rally!==true&&Array.isArray(s.hud.selected)&&s.hud.selected.length>0&&s.hud.selected.length<=96&&s.hud.selected.every(id=>s.actors.some(a=>a.id===id&&a.seat===s.seat&&a.kind==='worker'&&a.hp>0&&!['build','depot_build','repair'].includes(a.mode)))&&s.actors.some(a=>s.hud.selected.includes(a.id)&&a.has_cargo===false);}
export function captureDirectIron(shown,live,e,at,rect,stamp,probe,hit,blocked){
 try{if(!quickScope(shown)||!quickScope(live))return null;const r=frameTarget(shown,live,e,probe(shown,at),at,rect,hit,blocked);if(!r||!finite(stamp))return null;return {session:live.session,sequence:live.sequence,tick:live.tick,shown_sequence:shown.sequence,stamp,view:viewKey(live.view),stock_id:r.target.stock_id,cell:r.target.cell,selected_ids:r.target.selected_ids,at:[...at],raw_cell:r.raw_cell,ray:r.ray};}catch{return null;}
}
export function resolveDirectIron(intent,shown,live,e,at,rect,stamp,probe,hit,blocked){
 try{
  if(!intent||!quickScope(shown)||!quickScope(live)||live.session!==intent.session||live.sequence<intent.sequence||live.tick<intent.tick||live.tick-intent.tick>8||stamp<intent.stamp||stamp-intent.stamp>650||viewKey(live.view)!==intent.view||cssDistance(live.view,rect,at,intent.at)>7)return null;
  const r=frameTarget(shown,live,e,probe(shown,at),at,rect,hit,blocked);
  if(!r||r.target.stock_id!==intent.stock_id||!eq(r.target.cell,intent.cell)||!eq(r.target.selected_ids,intent.selected_ids))return null;
  // If raw already lands in native own stock range, preserve exact input.
  // Otherwise the actual same opaque mesh at both edges may route center.
  const correction=cellDist(r.raw_cell,r.target.cell)>=3,dispatch=correction?r.target.at:at;
  const baseline=live.own_logistics_current,ids=new Set(r.target.selected_ids);
  const logistics=baseline?.schema==='vc-r272-current-own-iron-logistics/1'&&baseline.session===live.session&&baseline.tick===live.tick?{schema:baseline.schema,session:baseline.session,tick:baseline.tick,sequence:live.sequence,workers:structuredClone(baseline.workers.filter(x=>ids.has(x.worker))),events:structuredClone(baseline.events.filter(x=>ids.has(x.worker)))}:null;
  const stockWitness=s=>{const x=s.stocks.find(q=>q.id===r.target.stock_id);return {id:x.id,kind:x.kind,owner:x.owner,left:x.left,cell:[...x.cell],current:mapCellCurrent(s.terrain,x.cell)};};
  const workerWitness=s=>s.actors.filter(a=>ids.has(a.id)).map(a=>({id:a.id,kind:a.kind,seat:a.seat,cell:[...a.cell],current:mapCellCurrent(s.terrain,a.cell),has_cargo:a.has_cargo,amount:a.cargo_amount,material:a.cargo_material,mode:a.mode})).sort((a,b)=>a.id-b.id);
  return {at:[...dispatch],directIron:{shown_stock:stockWitness(shown),live_stock:stockWitness(live),shown_workers:workerWitness(shown),live_workers:workerWitness(live),camera:JSON.parse(viewKey(live.view)),shown_tick:shown.tick,schema:'vc-r43-direct-native-iron/1',trusted_pointer_edges:true,stock_id:r.target.stock_id,cell:r.target.cell,selected_ids:r.target.selected_ids,eligible_empty_ids:r.target.eligible_empty_ids,worker_before:r.target.worker_before,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,raw_at:[...at],raw_cell:r.raw_cell,dispatch_at:[...dispatch],coordinate_corrected:correction,down_ray:intent.ray,up_ray:r.ray,live_logistics:logistics,native_world_tap_only:true,target_verified:false,assignment_verified:false,arrival_verified:false,deposit_verified:false}};
 }catch{return null;}
}
