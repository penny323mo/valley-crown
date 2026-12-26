/** Private current 4P Timber Ash scene binding; qualified native geometry/material
 * source only. No generic Ash keep/site fallback, no model/fog/camera edits. */
import * as T from 'three/webgpu';
import {loadActualAshCompleted,mountActualAshCompleted,configureActualAshShadowLayer} from './actual-ash-completed-loader.mjs';
import {validateActualAshSettlement} from './ash-current-settlement-authority.mjs';
const K=new Set(['housing','barracks','market']);
const STAGE=new Set(['housing','barracks','stable','market','storehouse']);
const F=(v,m)=>{if(!v)throw Error('HOLD actual live Ash '+m)};
const scope=s=>s?.active===true&&s.lineage===3&&s.seat===0&&s.terrain?.hex===false&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-8;
const vec=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const visible=(t,c)=>{if(!vec(c)||Math.max(Math.abs(c[0]),Math.abs(c[1]))>=t.radius)return false;const i=(c[1]+t.radius)*t.width+c[0]+t.radius;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
const square81=c=>Array.from({length:81},(_,i)=>[c[0]+i%9-4,c[1]+Math.floor(i/9)-4]);
const nearPoint=(v,p)=>{const [,,w,h]=v.logical_rect,d=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((a,x,i)=>a+x*d[i],0),ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;return Math.abs(dot(v.basis[0]))<=height*ratio/2+2&&Math.abs(dot(v.basis[1]))<=height/2+2;};
const key=(kind,a)=>kind+':'+a.id;
const rawMask=(kind,a)=>kind==='keep'&&vec(a.cell)?square81(a.cell):kind==='site'&&Array.isArray(a.footprint)?a.footprint:null;
function full(t,cs){return Array.isArray(cs)&&cs.length>0&&new Set(cs.map(c=>c.join(','))).size===cs.length&&cs.every(c=>visible(t,c));}
function nearRaw(s,a,cs,h=6){
 return nearPoint(s.view,a.world)||Array.isArray(cs)&&cs.some(c=>vec(c)&&[0,h*.5,h].some(y=>nearPoint(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
}
function pureEvidence(row,m,src){
 const p=src.roles[row.kind].pin;
 return {id:row.key,kind:row.kind,owner:row.kind==='town_center'?row.id:row.owner,team:1,actualSourceGeometrySha256:p.g,actualBodyTriangles:m.counts.body,actualNativeSecondaryShadowTriangles:m.counts.secondary,actualGroundEffectTriangles:m.counts.ground,actualBodyCastTriangles:m.counts.bodyCast,actualCurrentOccupiedCells:row.cells.length,actualSameNativePose:row.pose,actualFullCurrentMask:true,actualFullPhysicalSAT:m.currentFullPhysicalSAT,actualNativeShadowGeometryPreserved:m.actualNativeShadowGeometryPreserved,actualGroundClippedToOccupiedCurrent:m.actualGroundClippedToOccupiedCurrent,actualNoGenericFallback:true};
}
export async function createActualLiveAshPilot({renderer,base,camera,shadowLights,entityGroup,enabled=false}){
 F(enabled===true&&renderer?.backend?.isWebGPUBackend===true&&camera?.isCamera&&entityGroup?.isGroup&&Array.isArray(shadowLights)&&shadowLights.length,'explicit live WebGPU exact source scope');
 const src=await loadActualAshCompleted({base,renderer});F(src.actualSource===true,'actual native Ash source bundle');
 const layer=configureActualAshShadowLayer(camera,shadowLights),group=new T.Group();group.name='actual-current-ash-authority-only';entityGroup.add(group);
 const live=new Map(),rawDecision=new Map();let session=null,sequence=-1,disposed=false,evidence=null;
 const drop=id=>{const r=live.get(id);if(r){r.mount.dispose();live.delete(id);}};
 const reset=()=>{for(const id of [...live.keys()])drop(id);rawDecision.clear();session=null;sequence=-1;group.visible=false;evidence=null;};
 function sync(s){
  F(!disposed,'not disposed');if(!scope(s)){reset();return {status:'HOLD_ASH_NATIVE_SCOPE',rendered:[],withheld:[],missing:[],actualNoGenericFallback:true,public:false};}
  if(session!==s.session){reset();session=s.session;}if(s.sequence<=sequence)return evidence??{status:'HOLD_ASH_STALE',rendered:[],withheld:[],missing:[]};sequence=s.sequence;rawDecision.clear();group.visible=true;
  let auth;try{auth=validateActualAshSettlement(s,true);}catch(e){for(const id of [...live.keys()])drop(id);group.visible=false;evidence={status:'HOLD_ASH_AUTHORITY_INVALID',reason:String(e),rendered:[],withheld:[],missing:[{id:'ash-authority',kind:'actual-native-ash-authority',reason:String(e)}],actualNoGenericFallback:true,public:false};return evidence;}
  const keep=new Set(),rendered=[],withheld=[],missing=[];
  for(const row of auth.rows){
   const p=src.roles[row.kind]?.pin;F(p,'qualified source kind');
   const a=(row.kind==='town_center'?s.keeps:s.sites).find(x=>x.id===row.id),id=row.key;F(a,'same raw source row');
   if(!nearRaw(s,a,row.cells)){drop(id);rawDecision.set(id,{handled:true,reason:'actual_full_current_source_offcamera',near:false});withheld.push({id,reason:'actual_full_current_source_offcamera',fullCurrent:true});continue;}
   const sig=JSON.stringify([s.session,row.kind,row.id,row.owner??row.id,row.cell,row.cells,row.pose]);let r=live.get(id);
   if(r&&r.sig!==sig){drop(id);r=null;}
   if(!r){try{const mount=mountActualAshCompleted(src,s,row,{camera,shadowLights,enabled:true});F(mount.counts.body===p.body&&mount.counts.secondary===p.shadow&&mount.counts.ground===p.ground&&mount.currentFullPhysicalSAT,'exact mounted native triangle/footprint closure');group.add(mount.node);r={mount,sig};live.set(id,r);}catch(e){drop(id);const m={id,kind:'actual-current-ash-completed-source',reason:String(e)};missing.push(m);rawDecision.set(id,{handled:true,missing:m});continue;}}
   keep.add(id);const fact=pureEvidence(row,r.mount,src);rendered.push(fact);rawDecision.set(id,{handled:true,rendered:fact});
  }
  // Authority intentionally omits partially current masks. Never leave old
  // geometry or secondary shadow mounted, never substitute generic meshes.
  for(const w of auth.withheld){drop(w.id);const [kind,id0]=w.id.split(':'),a=(kind==='keep'?s.keeps:s.sites).find(x=>x.id===+id0);const cs=a?rawMask(kind,a):null,near=a?nearRaw(s,a,cs):false;
   if(w.raw_full_current&&near){const m={id:w.id,kind:'actual-current-ash-completed-source',reason:'actual full current native source authority absent'};missing.push(m);rawDecision.set(w.id,{handled:true,missing:m});}
   else{const r={id:w.id,reason:w.reason,fullCurrent:w.raw_full_current,near};withheld.push(r);rawDecision.set(w.id,{handled:true,reason:r.reason,near});}}
  for(const id of [...live.keys()])if(!keep.has(id))drop(id);
  evidence={status:missing.length?'HOLD_ASH_CURRENT_SOURCE_MISSING':'PRIVATE_ACTUAL_LIVE_ASH_CURRENT_SOURCE',actualNativeAuthority:true,actualNoGenericFallback:true,actualCurrentSourceOnly:true,actualNoModelMutation:true,actualNativeShadowLayer:layer.actualSeparateNativeShadowLayer,actualLiveMountedIds:[...live.keys()],rendered,withheld,missing,public:false};return evidence;
 }
 // Called for every raw Ash keep/site before generic renderer branch.
 // Qualified existing stage/stable/warehouse may delegate only explicitly;
 // no unsupported or partial Ash site may fall through to generic templates.
 function classify(s,kind,a,{actualNativeStage=false,actualStableComplete=false,actualWarehouseComplete=false}={}){
  if(!['keep','site'].includes(kind)||a.team!==1)return null;
  const id=key(kind,a),cs=rawMask(kind,a),isFull=full(s.terrain,cs),near=nearRaw(s,a,cs);
  if(kind==='keep'&&!a.alive)return {handled:true,reason:'actual_destroyed_ash_keep'};
  if(kind==='keep'||a.done&&K.has(a.kind)){
   if(rawDecision.has(id))return rawDecision.get(id);
   if(!isFull)return {handled:true,reason:'native_full_mask_not_current',near};
   return {handled:true,missing:near?{id,kind:'actual-current-ash-completed-source',reason:'full current source decision unavailable'}:null};
  }
  if(!Array.isArray(cs)||!cs.length)return {handled:true,missing:near?{id,kind:'actual-ash-source-mask-unavailable',reason:'native current raw site footprint absent'}:null};
  if(!isFull)return {handled:true,reason:'native_full_mask_not_current',near};
  if(!a.done&&STAGE.has(a.kind)&&actualNativeStage===true)return {handled:false,delegate:'actual-native-construction-v2'};
  if(a.done&&a.kind==='stable'&&actualStableComplete===true)return {handled:false,delegate:'actual-stable-completed-source'};
  if(a.done&&a.kind==='storehouse'&&actualWarehouseComplete===true)return {handled:false,delegate:'actual-warehouse-completed-source'};
  return {handled:true,missing:near?{id,kind:'actual-ash-site-source-unqualified',reason:'no independently admitted exact current site source',actualKind:a.kind,actualDone:a.done}:null};
 }
 return {sync,classify,reset,dispose(){if(disposed)return;reset();group.removeFromParent();src.dispose();disposed=true;},get evidence(){return evidence;}};
}
