/** Diagnostic only: evaluate unchanged actual contextual classifier against
 * exact current native authority and actual committed visible projection.
 * No pointer event, command, callback, mutation, snapping or override.
 * Candidate is a physical canvas point, not native admission. */
import {cellIndex,physicalCenter,fractionalCell} from './actual-topology.mjs';
import {current} from './compatibility-parallel-authority-r46.mjs';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
const offsets=[[0,0],[3,0],[-3,0],[0,3],[0,-3],[6,0],[-6,0],[0,6],[0,-6],[6,6],[-6,6],[6,-6],[-6,-6],[10,0],[-10,0],[0,10],[0,-10]];
export function diagnoseCurrentAim({c,request,now,fresh,project,ground,classifyTap,wireSemantic}){
 const answer=(reason,extra={})=>({candidate:null,reason,...extra});
 if(!c||!fresh(c,now()))return answer('no exact current visible native scope');
 const a=c.a,r=c.r,b=c.canvas.getBoundingClientRect(),[x,y,w,h]=a.view.logical_rect,doc=c.canvas.ownerDocument;
 if(!doc?.elementFromPoint||!request||!['select','ground'].includes(request.phase))return answer('invalid read-only diagnostic intent');
 const stats={attempts:0,canvasObscured:0,classifierHeld:0,semanticWireHeld:0,eligibleOwnedUnloadedWorkers:0};
 const eligibleWorker=row=>row.seat===0&&row.kind==='worker'&&row.mode!=='build'&&row.cargo_amount===0&&r.rendered.some(q=>q.id==='actor:'+row.id)&&current(a.terrain,row.cell)&&Array.isArray(row.world)&&row.world.length===3&&row.world.every(Number.isFinite);
 const point=p=>[Math.round(b.left+(p[0]-x)*b.width/w),Math.round(b.top+(p[1]-y)*b.height/h)];
 const logical=p=>[x+(p[0]-b.left)*w/b.width,y+(p[1]-b.top)*h/b.height];
 const test=(p,kind,actor,cell=null)=>{
  if(!fresh(c,now()))return null;
  const screen=point(p),lp=logical(screen);stats.attempts++;
  if(doc.elementFromPoint(...screen)!==c.canvas){stats.canvasObscured++;return null;}
  const intent=classifyTap(c,lp);
  if(!intent||intent.expected?.kind!==kind||(kind==='select'?intent.expected.actor!==actor.id:!same(intent.expected.cell,cell)||!same(intent.expected.actors,[actor.id]))){stats.classifierHeld++;return null;}
  // Pure serialization check only; no semantic request is sent or exposed.
  if(!wireSemantic(c,intent,intent.expected,1,ground)){stats.semanticWireHeld++;return null;}
  if(!fresh(c,now()))return null;
  return {session:a.session,sequence:a.sequence,tick:a.tick,sourceAgeMs:now()-c.at,camera:structuredClone(a.view),actorId:actor.id,point:screen,logical:lp,world:actor.world.slice(),mode:actor.mode,cargo:actor.cargo_amount,actualClassifierKind:intent.expected.kind,actualCurrentClassifierApproved:true,diagnosticOnly:true};
 };
 const actors=a.rows.actors.filter(eligibleWorker).sort((u,v)=>u.id-v.id);stats.eligibleOwnedUnloadedWorkers=actors.length;
 if(request.phase==='select'){
  if(a.native.selected.length)return answer('selection already present; no new diagnostic aim',stats);
  for(const actor of actors){
   const center=project(a.view,[actor.world[0],actor.world[1]+.52,actor.world[2]]);
   for(const [dx,dy] of offsets){if(stats.attempts>=96||!fresh(c,now()))return answer('bounded exact current classifier search held',stats);
    const candidate=test([center[0]+dx,center[1]+dy],'select',actor);
    if(candidate)return {candidate,reason:'actual classifier says same current owned unloaded worker; native still validates physical action',stats};}
  }
  return answer('no physical current point approved by actual classifier',stats);
 }
 const actor=actors.find(u=>u.id===request.actorId),prev=request.previous;
 if(!actor||!same(a.native.selected,[actor.id])||!prev||!Array.isArray(prev.world)||prev.world.length!==3||!prev.world.every(Number.isFinite)||prev.tick>=a.tick)return answer('exact current selected unloaded worker or distinct earlier pose unavailable',stats);
 const start=actor.world,dx=start[0]-prev.world[0],dz=start[2]-prev.world[2],motion=Math.hypot(dx,dz),[cq,cr]=fractionalCell(a.terrain,start[0],start[2]);
 const cells=[];
 for(let dr=-10;dr<=10;dr++)for(let dq=-10;dq<=10;dq++){
  const cell=[Math.round(cq)+dq,Math.round(cr)+dr],i=cellIndex(a.terrain,...cell);if(i<0||!current(a.terrain,cell)||a.terrain.known[i]!==1)continue;
  const [X,Z]=physicalCenter(a.terrain,...cell),d=Math.hypot(X-start[0],Z-start[2]);if(d<2.5||d>7)continue;
  if(motion>.3&&((X-start[0])*dx+(Z-start[2])*dz)/(d*motion)>.1)continue;
  cells.push({cell,target:[X,0,Z],score:Math.abs(d-4.5)});
 }
 cells.sort((a,b)=>a.score-b.score||a.cell[0]-b.cell[0]||a.cell[1]-b.cell[1]);
 for(const {cell,target} of cells){
  if(stats.attempts>=80||!fresh(c,now()))return answer('bounded exact current ground-classifier search held',stats);
  const candidate=test(project(a.view,target),'context-ground',actor,cell);
  if(candidate)return {candidate:{...candidate,cell,target,priorWorld:prev.world.slice(),priorTick:prev.tick,priorMotion:motion},reason:'actual classifier says exact same current ground cell and selected worker; native validates occupancy and order',stats};
 }
 return answer('no physical current open ground point approved by actual classifier',stats);
}
