/** Read-only browser witness. It requests no pointer, no mutation, no command.
 * A real browser controller must perform its ONE trusted physical tap only
 * after receiving a current candidate; the exact native gate still decides.
 * Do not call the heavyweight full-render receipt during this aim window. */
export async function waitForR87ActualAim(target,request,{timeoutMs=22000,intervalMs=180}={}){
 if(!target?.ValleyCrownParallelPresentation?.previewAim||!['select','ground'].includes(request?.phase)||!Number.isFinite(timeoutMs)||timeoutMs<100||timeoutMs>30000||intervalMs<100)throw Error('invalid current aim witness');
 const start=target.performance.now(),counts={},samples=[];
 let last=null,seen=0,at=-Infinity;
 return await new Promise(resolve=>{
  let done=false,frame=null,timer=null;
  const finish=(result)=>{if(done)return;done=true;if(frame!=null)target.cancelAnimationFrame(frame);if(timer!=null)target.clearTimeout(timer);resolve({result,counts,samples,elapsedMs:target.performance.now()-start,readOnly:true});};
  const tick=()=>{
   const t=target.performance.now();if(t-start>=timeoutMs)return finish(last??{candidate:null,reason:'bounded no current aim sample'});
   if(t-at>=intervalMs){at=t;try{last=target.ValleyCrownParallelPresentation.previewAim(request)}catch(e){return finish({candidate:null,reason:'diagnostic exception',error:String(e)})};const reason=last?.gateReason??last?.reason??'none';counts[reason]=(counts[reason]??0)+1;seen++;
    const sample={reason,at:t-start,stamp:last?.gate?.native??null,projection:last?.gate?.projection??null,surface:last?.gate?.surface??null,packetAgeMs:last?.gate?.packetAgeMs??null,gate:last?.gate??null,stats:last?.stats??null};
    if(samples.length<8||reason!==samples.at(-1)?.reason||seen%10===0){samples.push(sample);if(samples.length>36)samples.splice(8,1);}
    const c=last?.candidate;if(c?.actualCurrentClassifierApproved===true&&c?.diagnosticOnly===true)return finish(last);
   }
   frame=target.requestAnimationFrame(tick);
  };
  timer=target.setTimeout(()=>finish(last??{candidate:null,reason:'bounded deadline without current frame'}),timeoutMs+500);frame=target.requestAnimationFrame(tick);
 });
}
