/** Detached R40 exact-latest synchronous scene work and immutable bounded asset queue. */
const stamp=a=>a?{session:a.session,sequence:a.sequence,tick:a.tick}:null;
const newer=(a,b)=>!b||a.session>b.session||a.session===b.session&&a.sequence>b.sequence;
const clock=()=>performance.now();
const hook=(f,...args)=>{try{f?.(...args)}catch(_){}};

export function createSixWorkPump({draw,invalidate,onPhase,onFault,enqueue=queueMicrotask,now=clock}){
 let latest=null,rendered=null,attempted=null,scheduled=false,disposed=false,failed=false,revision=0;
 let stage='waiting-snapshot',fault=null;
 const counts={snapshotsAccepted:0,staleRejected:0,superseded:0,drawStarted:0,drawCompleted:0,refreshRequested:0,invalidations:0};
 function diag(){return {stage,newest:stamp(latest),attempted:stamp(attempted),rendered:stamp(rendered),revision,...counts,fault:structuredClone(fault)};}
 function phase(s){stage=s;hook(onPhase,diag());}
 function invalidateFrame(reason){counts.invalidations++;hook(invalidate,reason);}
 function run(){
  scheduled=false;if(!latest||disposed||failed)return;
  const a=latest;attempted=a;counts.drawStarted++;phase('draw');const at=now();
  try{
   // draw must be synchronous. No awaiting asset preparation or admitting
   // newer native packets while applying the exact current snapshot.
   const value=draw(a);
   if(value?.then)throw Error('synchronous draw required');
   if(disposed||latest!==a)throw Error('current packet changed during synchronous draw');
   rendered=a;revision++;counts.drawCompleted++;phase('presented');
   return value;
  }catch(e){
   failed=true;fault={message:String(e),attempted:stamp(a),elapsedMs:now()-at};
   invalidateFrame('draw-fault');phase('draw-fault');hook(onFault,fault);return null;
  }
 }
 function schedule(){if(scheduled||disposed||failed||!latest)return;scheduled=true;enqueue(run);}
 return {
  submit(a){
   if(disposed)return false;
   if(!a?.active){this.clear();return false;}
   if(!newer(a,latest)){counts.staleRejected++;return false;}
   if(latest&&latest!==rendered)counts.superseded++;
   if(latest&&a.session!==latest.session){rendered=null;attempted=null;failed=false;fault=null;}
   latest=a;counts.snapshotsAccepted++;invalidateFrame('new-current-packet');
   if(!failed){phase('queued-current');schedule();}return true;
  },
  refresh(){
   if(!latest||disposed||failed)return;
   counts.refreshRequested++;invalidateFrame('asset-ready-redraw');schedule();
  },
  clear(){latest=null;attempted=null;rendered=null;failed=false;fault=null;invalidateFrame('native-inactive');phase('waiting-snapshot');},
  dispose(){disposed=true;latest=null;invalidateFrame('dispose');phase('disposed');},
  read:diag,
 };
}

export function createSixAssetPool({limit=3,onSettled,onPhase,disposeValue,onIdle,now=clock}={}){
 if(!Number.isInteger(limit)||limit<1||limit>8)throw Error('invalid asset concurrency');
 const entries=new Map();let active=0,disposed=false;
 const stats={requests:0,deduplicated:0,started:0,ready:0,failed:0,peakActive:0};
 function summary(){return {limit,active,queued:[...entries.values()].filter(e=>e.state==='queued').length,...stats,
  rows:[...entries.values()].map(({key,state,elapsedMs,error})=>({key,state,elapsedMs:elapsedMs??null,error:error??null}))};}
 function changed(){hook(onPhase,summary());}
 function start(){
  while(!disposed&&active<limit){
   const e=[...entries.values()].find(x=>x.state==='queued');if(!e)break;
   e.state='loading';active++;stats.started++;stats.peakActive=Math.max(stats.peakActive,active);const t=now();changed();
   Promise.resolve().then(e.load).then(v=>{
    if(disposed){hook(disposeValue,v,e.key);return;}
    e.state='ready';e.value=v;stats.ready++;
   },err=>{
    if(!disposed){e.state='failed';e.error=String(err);stats.failed++;}
   }).finally(()=>{
    e.elapsedMs=now()-t;active--;if(!disposed){changed();hook(onSettled,e.key,e.state);start();}if(!active)hook(onIdle);
   });
  }
 }
 return {
  request(key,load){
   stats.requests++;if(disposed)return {state:'disposed'};
   let e=entries.get(key);if(e){stats.deduplicated++;return e;}
   e={key,state:'queued',load};entries.set(key,e);start();return e;
  },
  read:summary,
  dispose(){if(disposed)return;disposed=true;for(const e of entries.values())if(e.state==='ready')hook(disposeValue,e.value,e.key);entries.clear();if(!active)hook(onIdle);},
 };
}
