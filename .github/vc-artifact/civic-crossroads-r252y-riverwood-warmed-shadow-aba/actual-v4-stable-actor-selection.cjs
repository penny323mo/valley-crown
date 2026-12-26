"use strict";
const assert=require("node:assert/strict");
async function selectRealStableActor({page,context,save,receipt}){
 const cdp=await context.newCDPSession(page);
 try{
 const target=await page.evaluate(()=>{const q=window.__R252d,g=q.game,s=q.client.snapshot,d=g.displayedSnapshot,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
 if(!s.active||s.lineage!==4||!s.input_allowed||s.paused||s.hud.selected.length||d?.session!==s.session||d.sequence!==s.sequence||g.nativeFallback||g.evidence.sequence!==s.sequence)throw Error("Actual stable current v4 no-selection state unavailable");
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),project=(m,a)=>q.project(m.view,[a.world[0],a.world[1]+.52,a.world[2]]),logical=p=>[vx+(p[0]-r.left)*vw/r.width,vy+(p[1]-r.top)*vh/r.height];
 const blocked=(snap,p)=>[...snap.hud.commands.map(c=>c.rect),...snap.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
 const candidates=[];for(const a of s.actors){if(a.seat!==s.seat||!["spear","bow"].includes(a.kind)||a.mode!=="idle"||!g.evidence.actors.some(z=>z.id===a.id))continue;
 const old=d.actors.find(x=>x.id===a.id);if(!old||old.mode!=="idle"||dist(a.world,old.world)>.025)continue;
 const native=project(s,a),p=[Math.round(r.left+(native[0]-vx)*r.width/vw),Math.round(r.top+(native[1]-vy)*r.height/vh)],at=logical(p),margin=Math.min(...s.actors.filter(x=>x.id!==a.id).map(x=>dist(project(s,x),at)));
 if(dist(native,at)>2||margin<12||blocked(s,at)||document.elementFromPoint(...p)!==g.canvas)continue;
 candidates.push({id:a.id,kind:a.kind,world:a.world,p,logical:at,margin,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,requestCount:q.requests.length,anchor:Date.now()});}
 candidates.sort((a,b)=>b.margin-a.margin||a.id-b.id);if(!candidates.length)throw Error("HOLD actual stable current military actor not visible/hittable; no guessed point");const plan=candidates[0],trace={events:[],plan};
 let pid=null,deny=false;
 const watch=e=>{if(e.pointerType!=="touch")return;const snap=q.client.snapshot,shown=g.displayedSnapshot,at=logical([e.clientX,e.clientY]),rr=g.canvas.getBoundingClientRect(),rows=snap.actors.map(a=>({id:a.id,kind:a.kind,seat:a.seat,mode:a.mode,world:a.world,distance:dist(project(snap,a),at)})).sort((a,b)=>a.distance-b.distance),first=rows[0],age=Date.now()-plan.anchor;
 const good=e.isTrusted&&age>=0&&age<=10000&&snap.session===plan.session&&shown?.session===snap.session&&shown.sequence===snap.sequence&&snap.input_allowed&&!snap.paused&&snap.hud.lifecycle_state==="battle"&&g.evidence.sequence===snap.sequence&&q.requests.length===plan.requestCount&&JSON.stringify(snap.view)===JSON.stringify(plan.view)&&rr.left===r.left&&rr.top===r.top&&rr.width===r.width&&rr.height===r.height&&first?.id===plan.id&&first.seat===0&&first.kind===plan.kind&&first.mode==="idle"&&dist(first.world,plan.world)<=.025&&first.distance<=2&&(rows[1]?.distance??Infinity)>=12&&!blocked(snap,at)&&document.elementFromPoint(e.clientX,e.clientY)===g.canvas&&dist([e.clientX,e.clientY],plan.p)<=2;
 if(e.type==="pointerdown")pid=e.pointerId;else if(pid!==e.pointerId)deny=true;
 deny=deny||!good;trace.events.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,age,good,blocked:deny,actualNativeSequence:snap.sequence,actualDisplayedSequence:shown?.sequence,session:snap.session,tick:snap.tick,at,first,runnerUp:rows[1]??null});
 if(deny){e.preventDefault();e.stopImmediatePropagation();}if(e.type==="pointerup"||e.type==="pointercancel")for(const t of ["pointerdown","pointerup","pointercancel"])document.removeEventListener(t,watch,true);
 };window.__vcV4StableSelection=trace;for(const t of ["pointerdown","pointerup","pointercancel"])document.addEventListener(t,watch,true);return plan;});
 await Promise.all([cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:target.p[0],y:target.p[1],id:1,radiusX:1,radiusY:1,force:1}]}),cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);
 let error=null;try{await page.waitForFunction(t=>{const q=window.__R252d;return q.requests.slice(t.requestCount).some(x=>x.type==="tap"&&q.replies.some(y=>y.request_id===x.request_id))},target,{timeout:30000});}catch(e){error=String(e);}
 const actual=await page.evaluate(t=>{const q=window.__R252d;return {events:window.__vcV4StableSelection?.events??[],requests:q.requests.slice(t.requestCount),replies:q.replies.filter(y=>q.requests.slice(t.requestCount).some(x=>x.request_id===y.request_id)),current:{session:q.client.snapshot.session,tick:q.client.snapshot.tick,selected:q.client.snapshot.hud.selected,shown:q.game.displayedSnapshot.hud.selected},errors:q.errors};},target);
 receipt.actual_v4_stable_selection={target,actual,error};save();assert(!error&&actual.events.length===2&&actual.events.map(x=>x.type).join(",")==="pointerdown,pointerup"&&actual.events.every(x=>x.trusted&&x.good&&!x.blocked&&x.age<=10000&&x.actualNativeSequence===x.actualDisplayedSequence)&&actual.requests.length===1&&actual.requests[0].type==="tap"&&actual.replies.length===1&&actual.replies[0].accepted===true&&actual.replies[0].snapshot.hud.selected.join(",")===String(target.id)&&actual.current.selected.join(",")===String(target.id)&&actual.current.session===target.session,"actual stable own military selected by exact trusted real native routed tap");
 return target;
 }finally{await cdp.detach();}
}
module.exports={selectRealStableActor};
