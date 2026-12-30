/** Private, read-only, one-shot clock capture. No game/authority commands.
 * This module is only imported by the separate explicitly diagnostic route.
 * It does not monkey-patch browser APIs, schedule callbacks, or log packets. */
const SLOT='__vcR46TimingProfile';
const MAX_SPANS=192,MAX_WINDOW_MS=4000;
const labels=new Set(['native.iter','native.wasm-callback','host.receive','host.parse','host.validate','host.set-active','host.raf-refresh','pump.queued','pump.run','pump.phase-draw','pump.draw','pump.phase-presented','scene.geometry','scene.actors-and-fit','scene.contact','scene.render-submit','scene.receipt']);
const number=n=>Number.isSafeInteger(n)&&n>=0?n:null;
function stamp(x){if(!x||typeof x!=='object')return null;const session=number(x.session),sequence=number(x.sequence),tick=number(x.tick);return session===null||sequence===null||tick===null?null:{session,sequence,tick};}
export function installTimingProfile(target=globalThis){
 if(target[SLOT])throw Error('HOLD_R46_TIMING profile already installed');
 const perf=target.performance;let rows=[],armedAt=null,deadline=null,stoppedAt=null,used=false,serial=0,marks=false,reason='not-armed';
 let dropped=0,markFailures=0;const rowById=new Map();
 function at(){return perf.now()}
 function writeMark(row,phase){if(!marks)return;try{perf.mark('vc.r46.'+row.id+'.'+row.label+'.'+phase);}catch(_){markFailures++;}}
 function begin(label,x=null){
  if(armedAt===null||stoppedAt!==null||!labels.has(label))return null;
  const t=at();if(t>=deadline){reason='duration';return null;}
  if(rows.length>=MAX_SPANS){dropped++;reason='span-cap';return null;}
  const row={id:++serial,label,startMs:t,endMs:null,stamp:stamp(x),consumedStamp:null};
  rows.push(row);rowById.set(row.id,row);writeMark(row,'begin');return row.id;
 }
 function tag(id,x){const row=rowById.get(id);if(row&&row.endMs===null)row.stamp=stamp(x);}
 function end(id,consumed=null){
  const row=rowById.get(id);if(!row||row.endMs!==null)return;
  row.endMs=at();row.consumedStamp=stamp(consumed);writeMark(row,'end');
 }
 function arm({durationMs=MAX_WINDOW_MS,userTiming=false}={}){
  if(used||!Number.isFinite(durationMs)||durationMs<1000||durationMs>MAX_WINDOW_MS)return false;
  used=true;armedAt=at();deadline=armedAt+durationMs;marks=userTiming===true;reason='armed';return true;
 }
 function stop(){if(armedAt===null||stoppedAt!==null)return false;stoppedAt=at();if(reason==='armed')reason=stoppedAt>=deadline?'duration':'explicit-stop';return true;}
 function read(){const t=at();return {schema:'vc-r46-timing-profile/1',clock:'performance.now page monotonic ms',clockTimeOriginMs:perf.timeOrigin,used,armedAt,deadline,stoppedAt,readAt:t,withinWindow:armedAt!==null&&stoppedAt===null&&t<deadline&&rows.length<MAX_SPANS,reason:reason==='armed'&&t>=deadline?'duration':reason,maxSpans:MAX_SPANS,dropped,markFailures,userTiming:marks,incomplete:rows.filter(r=>r.endMs===null).length,rows:rows.map(r=>({...r,stamp:r.stamp?{...r.stamp}:null,consumedStamp:r.consumedStamp?{...r.consumedStamp}:null})),nativeMutation:false,physicalDisplayMeasured:false};}
 const api=Object.freeze({begin,tag,end,arm,stop,read});
 Object.defineProperty(target,SLOT,{value:api,writable:false,configurable:false});return api;
}
