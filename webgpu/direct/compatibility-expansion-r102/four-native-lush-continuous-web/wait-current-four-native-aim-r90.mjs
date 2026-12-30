/** Private, read-only witness of actual native aim publication; no input.
 * A browser controller may perform exactly one real trusted touchscreen
 * press on a returned current point. Native DOWN/UP still independently
 * classify and accept/reject; this is not a native command/gesture. */
export function waitCurrentFourNativeAim(target=window,{timeoutMs=25000,maxAgeMs=120,minStableMs=250}={}){
 if(!target?.document||!Number.isFinite(timeoutMs)||timeoutMs<100||timeoutMs>30000||!Number.isFinite(maxAgeMs)||maxAgeMs<0||maxAgeMs>150||!Number.isFinite(minStableMs)||minStableMs<250)throw Error('invalid private actual aim witness');
 const start=target.performance.now(),counts={},samples=[];let last=null,done=false,timer=null;
 return new Promise(resolve=>{
  const finish=(candidate,reason)=>{if(done)return;done=true;if(timer!=null)target.clearTimeout(timer);target.removeEventListener('valley-crown-r90-four-native-aim',observe);resolve({candidate,reason,counts,samples,lastPublication:last,readOnly:true,elapsedMs:target.performance.now()-start});};
  const observe=event=>{
   const p=event?.detail??target.ValleyCrownR90FourNativeAim,t=target.performance.now();let reason='native-not-ready';
   if(p?.schema==='vc-r90-four-native-light-current-aim/1'&&p.observation_only&&p.private&&!p.public&&p===target.ValleyCrownR90FourNativeAim){
    const age=t-p.published_browser_ms,c=target.document.getElementById('canvas'),r=c?.getBoundingClientRect(),s=c?target.getComputedStyle(c):null;
    last={sequence:p.sequence,full_readback_sequence:p.full_readback_sequence,tick:p.tick,model_instance:p.model_instance,ageMs:age,active:!!p.active,ready:!!p.ready,workers:p.workers?.map(w=>({id:w.id,stable_ms:w.stable_ms,cargo:w.cargo,mode:w.mode}))??[]};
    if(!p.active||!p.ready||p.picked?.length)reason='native-not-ready';else if(!Number.isFinite(age)||age<0||age>maxAgeMs)reason='publication-stale';else if(!c||!r||r.width<=0||r.height<=0||s.display==='none'||s.visibility==='hidden'||c.hidden)reason='canvas-obscured';else {
     reason='no-current-stable-worker';const workers=(p.workers??[]).filter(w=>w.id===w.actual_native_direct_id&&w.cargo===0&&w.mode!=='build'&&w.stable_ms>=minStableMs&&w.actual_tick===p.tick).sort((a,b)=>(a.id!==1)-(b.id!==1)||b.stable_ms-a.stable_ms||a.id-b.id);
     for(const w of workers){const x=r.left+w.point[0]*r.width/p.viewport[0],y=r.top+w.point[1]*r.height/p.viewport[1];if(target.document.elementFromPoint(x,y)!==c){reason='canvas-hit-blocked';continue;}const scope=target.ValleyCrownR102NativeScope?.();if(!scope?.fresh||!scope.active||scope.lease!=='native'||scope.transition!=='native'){reason='native-scope-not-current';continue;}const candidate={actualNativeSession:scope.session,actualNativeModel:scope.model,ageMs:age,id:w.id,logical:w.point.slice(),point:[x,y],sequence:p.sequence,full_readback_sequence:p.full_readback_sequence,tick:p.tick,model_instance:p.model_instance,stableMs:w.stable_ms,publishedBrowserMs:p.published_browser_ms,observedBrowserMs:t,actualNativeDirectCandidate:true,readOnly:true};return finish(candidate,'actual current native stable worker');}
    }
   }else reason='no-actual-publication';counts[reason]=(counts[reason]??0)+1;const sample={reason,at:t-start,publication:last};if(samples.length<10||samples.at(-1)?.reason!==reason||counts[reason]%10===0){samples.push(sample);if(samples.length>40)samples.splice(10,1);}
  };
  target.addEventListener('valley-crown-r90-four-native-aim',observe);timer=target.setTimeout(()=>finish(null,'bounded actual current aim witness ended without eligible point'),timeoutMs);observe(null);
 });
}
