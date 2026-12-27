// Observational browser-only native WebGL getter counting. No data read,
// command, framebuffer mutation, error suppression or timing substitution.
// Install before engine load only on an isolated signed diagnostic context.
"use strict";
function installNativeReadbackObservation(){
 const data=new Map();const bound=4096;let dropped=0;
 const P=window.WebGL2RenderingContext?.prototype;
 if(!P)throw Error("actual native WebGL2 diagnostic unavailable");
 function size(v){return ArrayBuffer.isView(v)?v.byteLength:(typeof v==="number"?v:null);}
 function record(gl,name,args,elapsed,failed){
  let canvas=gl.canvas,identity={kind:canvas?.constructor?.name??"unknown",id:canvas?.id??null,width:canvas?.width??null,height:canvas?.height??null};
  // Counts only, never copied GPU payload. Getter argument identities are
  // primitive shape metadata; readPixels x/y do not reveal scene values.
  const argsShape=name==="getBufferSubData"?[Number(args[0]),Number(args[1]),size(args[2]),args[3]??null,args[4]??null]:name==="readPixels"?[...args.slice(0,6).map(Number),size(args[6]),args[7]??null]:[Number(args[0])];
  const key=JSON.stringify([name,identity,argsShape]);
  if(!data.has(key)){if(data.size>=bound){dropped++;return;}data.set(key,{name,identity,argsShape,calls:0,wallMs:0,maxMs:0,throws:0});}
  const row=data.get(key);row.calls++;row.wallMs+=elapsed;row.maxMs=Math.max(row.maxMs,elapsed);if(failed)row.throws++;
 }
 // Wrapping inherited methods on WebGL2 prototype preserves the original
 // exact WebGL2 receiver and all arguments, return values and thrown errors.
 for(const name of ["getBufferSubData","readPixels","getParameter"]){
  const original=P[name];if(typeof original!=="function")throw Error("missing actual WebGL2 "+name);
  const own=Object.getOwnPropertyDescriptor(P,name);
  const wrapped=function(...args){const start=performance.now();let failed=true;try{const r=Reflect.apply(original,this,args);failed=false;return r;}finally{try{record(this,name,args,performance.now()-start,failed);}catch{dropped++;}}};
  Object.defineProperty(P,name,{value:wrapped,writable:own?.writable??true,configurable:own?.configurable??true,enumerable:own?.enumerable??false});
 }
 // Genuine foreground callback wall gaps, never renderer capped simulation
 // delta or an inferred GPU duration. Hidden intervals reset the chain.
 const frames=[],frameLimit=32768;let previous=null,frameDropped=0,visibilityResets=0,discardedThrough=-Infinity;
 document.addEventListener("visibilitychange",()=>{previous=null;visibilityResets++;},{passive:true});
 function frame(rafTimestamp){
  const wall=performance.now();
  if(document.visibilityState==="visible"){
   if(previous){
    const row={start:previous.wall,end:wall,gapMs:wall-previous.wall,rafTimestampGapMs:rafTimestamp-previous.rafTimestamp,visibility:"visible"};
    if(frames.length===frameLimit){discardedThrough=frames[0].end;frames.shift();frameDropped++;}
    frames.push(row);
   }
   previous={wall,rafTimestamp};
  }else previous=null;
  requestAnimationFrame(frame);
 }
 requestAnimationFrame(frame);
 Object.defineProperty(window,"ValleyCrownNativeReadbackObservation",{value:Object.freeze({read:()=>({schema:"vc-actual-webgl-getter-shape-counts/1",observationalOnly:true,instrumentationOverheadIncluded:true,at:performance.now(),dropped,rows:Array.from(data.values(),r=>JSON.parse(JSON.stringify(r)))}),readFrameGaps:(start,end)=>({schema:"vc-actual-foreground-raf-wall-gaps/1",actualCallbackWallClock:true,notCappedSimulationDelta:true,notGPUFrameTime:true,observationalOverheadIncluded:true,windowStart:start,windowEnd:end,completeWindow:discardedThrough<start,frameDropped,visibilityResets,rows:frames.filter(x=>x.start>=start&&x.end<=end).map(x=>({...x}))})}),writable:false,configurable:false});
}
async function installOnContext(context){await context.addInitScript(installNativeReadbackObservation);}
function collectNativeMarker(m,rows){const raw=m.text(),p="VC_NATIVE_READBACK_DIAG ";if(!raw.startsWith(p))return false;const row=JSON.parse(raw.slice(p.length));if(row.schema!=="vc-native-readback-call-counts/1"||!Number.isSafeInteger(row.tick)||!Number.isSafeInteger(row.session))throw Error("unexpected actual native diagnostic row");for(const name of ["texture","district","outpost","stage","ridge"]){if(!Number.isSafeInteger(row[name]?.calls)||!Number.isSafeInteger(row[name]?.usec))throw Error("invalid actual source counter "+name);}rows.push(row);return true;}
function diff(before,after){
 if(before?.schema!=="vc-actual-webgl-getter-shape-counts/1"||after?.schema!==before.schema||before.dropped!==0||after.dropped!==0||after.at<before.at)throw Error("HOLD actual WebGL observational continuity");
 const key=r=>JSON.stringify([r.name,r.identity,r.argsShape]);const prior=new Map(before.rows.map(r=>[key(r),r]));
 const rows=after.rows.map(r=>{const p=prior.get(key(r))??{calls:0,wallMs:0,throws:0};const d={name:r.name,identity:r.identity,argsShape:r.argsShape,calls:r.calls-p.calls,wallMs:r.wallMs-p.wallMs,throws:r.throws-p.throws};if(d.calls<0||d.wallMs<0||d.throws<0)throw Error("HOLD counters regress");return d;}).filter(x=>x.calls>0);
 return {schema:"vc-actual-webgl-getter-shape-window/1",beforeAt:before.at,afterAt:after.at,rows,actualObservationalOverheadIncluded:true,actualNotGpuTimestamp:true};
}
module.exports={installOnContext,collectNativeMarker,diff};
