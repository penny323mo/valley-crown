/** Detached logic fixture only: no native command, browser, screenshot or
 * proof of a physical pointer event. Mock trusted marker tests policy states
 * in isolation, not the DOM's actual security guarantee. */
import assert from 'node:assert/strict';
import {createSixInteraction} from './compatibility-parallel-interaction-r68-native-first.mjs';
let t=1000,c=null,sent=0;
const handlers=new Map(),canvas={isConnected:true,style:{visibility:'hidden',pointerEvents:'none'},addEventListener(k,v){handlers.set(k,v)},removeEventListener(k,v){if(handlers.get(k)===v)handlers.delete(k)},getBoundingClientRect(){return {width:1168,height:540,left:0,top:0}},hasPointerCapture(){return false}};
const trigger={id:'vc-r46-parallel-preview'},view={logical_rect:[0,0,1168,540],position:[0,37,0],basis:[[1,0,0],[0,0,1],[0,1,0]],orthographic_size:31,keep_aspect:1,near:.05,far:360};
const i=createSixInteraction({getContext:()=>c,getCallback:()=>()=>{sent++},now:()=>t});
i.bind(canvas);
assert.equal(i.requestOpen({isTrusted:false,currentTarget:trigger},{epoch:1,session:7,canvas,trigger}),false);
assert.equal(i.requestOpen({isTrusted:true,currentTarget:trigger},{epoch:1,session:7,canvas,trigger}),true);
assert.equal(i.read().enabled,false);assert.equal(i.canPresent(),false);assert.equal(i.read().previewOpenIntent.session,7);
i.observe();assert.equal(i.read().enabled,false);assert.ok(i.read().previewOpenIntent);
function frame(seq=1){
 const stamp={session:7,sequence:seq,tick:seq};
 c={epoch:1,startingSession:7,canvas,a:{...stamp,active:true,native:{input_allowed:true,paused:false,winner:-1},view},r:{...stamp,actualFrame:true,interactiveScope:true,actualCamera:view},at:t,surface:{...stamp,pending:'',rally:false,exclusions:[]}};
}
frame();assert.equal(i.canPresent(),true);assert.equal(i.read().available,false);i.observe();assert.equal(i.read().enabled,false);
canvas.style.visibility='visible';canvas.style.pointerEvents='auto';i.observe();assert.equal(i.read().enabled,true);assert.equal(i.read().ready,true);
c.r.actualFrame=false;canvas.style.visibility='hidden';canvas.style.pointerEvents='none';i.observe();assert.equal(i.read().enabled,false);assert.equal(i.read().ready,false);assert.ok(i.read().previewOpenIntent);assert.equal(i.canPresent(),false);
frame(2);assert.equal(i.canPresent(),true);canvas.style.visibility='visible';canvas.style.pointerEvents='auto';i.observe();assert.equal(i.read().ready,true);
t+=701;i.observe();assert.equal(i.read().ready,false);assert.ok(i.read().previewOpenIntent);
frame(3);c.surface.pending='housing';i.observe();assert.equal(i.canPresent(),false);assert.equal(i.read().ready,false);
frame(4);i.observe();assert.equal(i.read().ready,true);
c.a.session=8;i.observe();assert.equal(i.read().previewOpenIntent,null);assert.equal(i.read().ready,false);assert.equal(sent,0);
i.unbind();assert.equal(handlers.size,0);assert.equal(i.read().sent,0);
console.log('detached trusted-open ownership/freshness suspension and revocation policy PASS; no actual native input or browser');
