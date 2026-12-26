'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function pageRead({kind,flagId=null,actorId=null}){
 const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,g=document.querySelector('canvas.vc-world'),r=g?.getBoundingClientRect();
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),m=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);
 if(!q.started||q.loading||q.fatal||q.actualNativeFallback||!s?.active||s.lineage!==3||s.seat!==0||s.paused||!s.input_allowed||s.hud.lifecycle_state!=='battle'||s.hud.pending||d?.session!==s.session||d.sequence!==s.sequence||e?.sequence!==s.sequence||e.actual_backend!=='webgpu'||!Array.isArray(e.missing)||e.missing.length!==0||!eq(s.view,d.view)||!r||r.width<=0||r.height<=0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257)return null;
 const t=s.terrain,v=s.view,[vx,vy,vw,vh]=v.logical_rect,idx=c=>Math.abs(c[0])<t.radius&&Math.abs(c[1])<t.radius?(c[1]+t.radius)*t.width+c[0]+t.radius:-1,current=c=>{const i=idx(c);return i>=0&&!!t.current[i]&&!!t.explored[i]&&[1,2,3].includes(t.known[i])},project=p=>{const delta=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((a,x,i)=>a+x*delta[i],0),h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;return [vx+vw*(.5+dot(v.basis[0])/w),vy+vh*(.5-dot(v.basis[1])/h)]},css=p=>{const l=project(p);return [Math.round(r.x+(l[0]-vx)*r.width/vw),Math.round(r.y+(l[1]-vy)*r.height/vh)]},logical=p=>[vx+(p[0]-r.x)*vw/r.width,vy+(p[1]-r.y)*vh/r.height],okWorld=p=>{const l=logical(p);return document.elementFromPoint(...p)===g&&l[0]>=vx&&l[0]<vx+vw&&l[1]>=vy&&l[1]<vy+vh&&![...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(x=>l[0]>=x[0]&&l[0]<x[0]+x[2]&&l[1]>=x[1]&&l[1]<x[1]+x[3])};
 const candidates=s.flags.filter(f=>(flagId===null||f.id===flagId)&&current(f.cell)&&eq(d.flags.find(x=>x.id===f.id),f));
 const f=kind==='observe'?candidates[0]:candidates.find(x=>x.owner===-1&&x.owner_team===-1);
 const ar=f?e.staticRows?.find(x=>x.id==='flag:'+f.id):null;
 if(!f||!ar||ar.actual_owner!==f.owner||ar.actual_owner_team!==f.owner_team||ar.actual_marker_shape!==f.marker_shape||!ar.actual_source_asset_sha256)return null;
 const actor=s.actors.find(a=>(actorId===null||a.id===actorId)&&a.seat===0&&a.hp>0&&a.kind!=='worker'&&current(a.cell)&&e.actors?.some(x=>x.id===a.id)&&eq(d.actors.find(x=>x.id===a.id),a));
 const base={kind,session:s.session,sequence:s.sequence,tick:s.tick,view:v,canvasRect:[r.x,r.y,r.width,r.height],flag:f,art:ar,actor:actor??null,selected:s.hud.selected,bank:s.hud.bank,requestCount:q.requests.length,passiveCount:q.passive.length,anchor:Date.now()};
 if(kind==='observe')return base;
 if(!actor)return null;
 let p,destination=null;
 if(kind==='select'){p=css([actor.world[0],actor.world[1]+.52,actor.world[2]]);if(!okWorld(p)||s.actors.some(a=>a.id!==actor.id&&Math.hypot(...project([a.world[0],a.world[1]+.52,a.world[2]]).map((x,i)=>x-logical(p)[i]))<12))return null;}
 else if(kind==='pan'){const a=document.querySelector('.vc-map canvas'),box=a?.getBoundingClientRect();if(!box)return null;const center=[Math.round(box.x+(f.cell[0]+t.radius+.5)*box.width/t.width),Math.round(box.y+(f.cell[1]+t.radius+.5)*box.height/t.width)],choices=[];for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){const xy=[center[0]+dx,center[1]+dy],cell=[Math.floor((xy[0]-box.x)*t.width/box.width)-t.radius,Math.floor((xy[1]-box.y)*t.width/box.height)-t.radius];if(m(cell,f.cell)<=4&&current(cell)&&document.elementFromPoint(...xy)===a)choices.push({xy,cell,dist:m(cell,f.cell)})}choices.sort((a,b)=>a.dist-b.dist||a.xy[0]-b.xy[0]||a.xy[1]-b.xy[1]);if(!choices.length)return null;p=choices[0].xy;destination=choices[0].cell;}
 else if(kind==='move'){if(!eq(s.hud.selected,[actor.id]))return null;let rows=[];for(let z=-4;z<=4;z++)for(let x=-4;x<=4;x++){const c=[f.cell[0]+x,f.cell[1]+z],dist=m(c,f.cell);if(dist<3||dist>4||!current(c)||![1].includes(t.known[idx(c)]))continue;if([...s.stocks,...s.flags,...s.keeps,...s.sites,...s.actors].some(a=>m(a.cell,c)<=2))continue;const xy=css([c[0]*t.cell_m,0,c[1]*t.cell_m]);if(okWorld(xy))rows.push({c,xy,dist:m(c,actor.cell)});}rows.sort((a,b)=>a.dist-b.dist||a.c[0]-b.c[0]||a.c[1]-b.c[1]);if(!rows.length)return null;p=rows[0].xy;destination=rows[0].c;}
 else if(kind==='claim'){if(!eq(s.hud.selected,[actor.id])||m(actor.cell,f.cell)>4||s.hud.bank[0]<15||s.hud.bank[1]<25||s.actors.some(a=>a.seat>=2&&a.kind!=='worker'&&m(a.cell,f.cell)<=4))return null;p=css(f.world);if(!okWorld(p)||s.actors.some(a=>Math.hypot(...project([a.world[0],a.world[1]+.52,a.world[2]]).map((x,i)=>x-logical(p)[i]))<12))return null;}
 else throw Error('unknown flag plan');
 return {...base,css:p,logical:kind==='pan'?null:logical(p),destination};
}
async function read(page,args){return page.evaluate(pageRead,args)}
async function waitPlan(page,args,timeout=45000){const h=await page.waitForFunction(pageRead,args,{timeout,polling:100});return h.jsonValue()}
async function tap(page,cdp,p,receipt,save){
 const args={kind:p.kind,flagId:p.flag.id,actorId:p.actor.id};
 // Install observation only; no model, bridge, camera, queue, or input manipulation.
 await page.evaluate(({fn,args,p})=>{const read=(0,eval)('('+fn+')'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const match=a=>!!a&&a.session===p.session&&same(a.css,p.css)&&same(a.destination,p.destination)&&same(a.flag,p.flag)&&same(a.actor?.cell,p.actor?.cell)&&same(a.view,p.view)&&same(a.selected,p.selected)&&a.requestCount===p.requestCount;
 const prev=window.__vcFlagReadWitness;if(prev)for(const k of ['pointerdown','pointerup'])window.removeEventListener(k,prev.listener,true);
 const w={events:[],refresh(){const x=read(args);w.plan=match(x)?{...x,anchor:Date.now()}:null;return w.plan},listener(ev){const x=read(args);w.events.push({type:ev.type,trusted:ev.isTrusted,pointerType:ev.pointerType,primary:ev.isPrimary,pointerId:ev.pointerId,point:[ev.clientX,ev.clientY],at:Date.now(),current:match(x),sequence:x?.sequence,requestCount:x?.requestCount});}};window.__vcFlagReadWitness=w;for(const k of ['pointerdown','pointerup'])window.addEventListener(k,w.listener,true);},{fn:pageRead.toString(),args,p});
 let result,waitError=null;
 try{
  [result]=await Promise.all([cdp.send('Runtime.evaluate',{expression:'window.__vcFlagReadWitness.refresh()',returnByValue:true}),cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.css[0],y:p.css[1],id:1,radiusX:1,radiusY:1,force:1}]}),cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})]);
  assert(result.result.value&&!result.exceptionDetails,'actual queued flag plan changed');
  await page.waitForFunction(p=>{const q=window.ValleyCrownRenderStatus.read(),r=q.requests.slice(p.requestCount).find(x=>x.type===(p.kind==='pan'?'minimap-pan-bounded':'tap')&&(p.kind==='pan'||Math.hypot(...x.at.map((n,i)=>n-p.logical[i]))<2));return !!r&&q.replies.some(x=>x.request_id===r.request_id&&x.accepted&&x.session===p.session);},p,{timeout:45000,polling:100});
 }catch(e){waitError=String(e);}
 const actual=await page.evaluate(p=>{const q=window.ValleyCrownRenderStatus.read(),w=window.__vcFlagReadWitness;for(const k of ['pointerdown','pointerup'])window.removeEventListener(k,w.listener,true);window.__vcFlagReadWitness=null;const requests=q.requests.slice(p.requestCount);return {plan:w.plan,events:w.events,requests,replies:q.replies.filter(x=>requests.some(r=>r.request_id===x.request_id)),passive:q.passive.slice(p.passiveCount)}},p);
 receipt.raw.push({planned:p,actual,waitError});save();
 assert(!waitError&&actual.plan&&actual.requests.length===1&&actual.replies.length===1,'actual trusted flag gesture missing or duplicated');const rr=actual.requests[0],reply=actual.replies[0];
 assert(rr.type===(p.kind==='pan'?'minimap-pan-bounded':'tap')&&reply.accepted&&reply.session===p.session&&reply.reason==='routed_native_input');assert(actual.events.length===2);assert.deepEqual(actual.events.map(x=>x.type),['pointerdown','pointerup']);
 assert(actual.events.every(x=>x.trusted&&x.pointerType==='touch'&&x.primary&&x.current&&x.requestCount===p.requestCount&&x.pointerId===actual.events[0].pointerId&&Math.hypot(...x.point.map((a,i)=>a-p.css[i]))<=2&&x.at>=actual.plan.anchor&&x.at-actual.plan.anchor<=10000));
 if(p.kind!=='pan'){assert.deepEqual(actual.passive.map(x=>x.type),['pointerdown','pointerup']);assert(actual.passive.every(x=>x.trusted&&x.pointerType==='touch'&&x.session===p.session&&x.sequence===x.shownSequence));}
 return reply;
}
async function capture(page,p,name,out,receipt=null,save=()=>{}){const args={kind:'observe',flagId:p.flag.id,actorId:p.actor?.id??null},file=path.join(out,name),pre=await waitPlan(page,args);assert(eq(pre.flag,p.flag)&&eq(pre.view,p.view)&&eq(pre.art,p.art));assert(!fs.existsSync(file));const b=await page.screenshot({scale:'device',timeout:90000});fs.writeFileSync(file,b,{flag:'wx'});const row={file,name,sha256:sha(b),bytes:b.length,pre,post:null,samePacket:false,exactCapture:false};if(receipt){receipt.captureAttempts??=[];receipt.captureAttempts.push(row);save()}const post=await waitPlan(page,args);row.post=post;if(receipt)save();assert(eq(pre.flag,post.flag)&&eq(pre.view,post.view)&&eq(pre.art,post.art)&&eq(pre.canvasRect,post.canvasRect));row.samePacket=pre.sequence===post.sequence;row.exactCapture=true;if(receipt)save();return row;}
async function prepareActualFlagContact({page,cdp,receipt,save,out}){
 receipt.raw??=[];let p=await waitPlan(page,{kind:'select'});receipt.firstNeutralPlan=p;save();if(out){try{receipt.firstNeutralObservation=await capture(page,p,'actual-first-neutral-observation.png',out,receipt,save)}catch(e){receipt.firstNeutralCaptureHold=String(e)}save();p=await waitPlan(page,{kind:'select',flagId:p.flag.id,actorId:p.actor.id})}await tap(page,cdp,p,receipt,save);
 const args={flagId:p.flag.id,actorId:p.actor.id};
 await page.waitForFunction(a=>{const q=window.ValleyCrownRenderStatus.read();return q.native?.hud?.selected?.join()===String(a.actorId)&&q.displayed?.hud?.selected?.join()===String(a.actorId)},args,{timeout:45000});
 // At most 3 bounded real minimap inputs, only if current legal ground/claim not already reachable.
 let move=null;for(let i=0;i<=3;i++){const claim=await read(page,{...args,kind:'claim'});if(claim)return args;move=await read(page,{...args,kind:'move'});if(move)break;if(i===3)throw Error('HOLD no actual current legal flag approach');const pan=await waitPlan(page,{...args,kind:'pan'});await tap(page,cdp,pan,receipt,save);await new Promise(r=>setTimeout(r,650));}
 assert(move);await tap(page,cdp,move,receipt,save);await page.waitForFunction(a=>{const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,f=s?.flags.find(x=>x.id===a.flagId),u=s?.actors.find(x=>x.id===a.actorId);return f?.owner===-1&&u?.seat===0&&Math.abs(f.cell[0]-u.cell[0])+Math.abs(f.cell[1]-u.cell[1])<=4&&d?.sequence===s.sequence;},args,{timeout:180000,polling:100});return args;
}
async function runActualFlagOwnership({page,cdp,proof,receipt,out,save}){
 receipt.raw??=[];receipt.actualOwnClaim=false;receipt.visualQualified=false;
 const args=await prepareActualFlagContact({page,cdp,receipt,save,out});
 const base=await proof.archive('flag-before');receipt.beforeArchive=base;save();assert(!base.typed.ownFlags.some(x=>x.index===args.flagId));
 const claim=await waitPlan(page,{...args,kind:'claim'});receipt.before=await capture(page,claim,'actual-neutral-flag.png',out,receipt,save);save();
 const p=await waitPlan(page,{...args,kind:'claim'});assert(eq(p.flag,receipt.before.pre.flag)&&eq(p.view,receipt.before.pre.view));
 await tap(page,cdp,p,receipt,save);
 const owned=await page.waitForFunction(a=>{const q=window.ValleyCrownRenderStatus.read(),n=q.native,d=q.displayed,f=n?.flags.find(x=>x.id===a.flagId),g=d?.flags.find(x=>x.id===a.flagId),art=q.evidence?.staticRows?.find(x=>x.id==='flag:'+a.flagId);return f?.owner===0&&f.owner_team===0&&g?.owner===0&&n.hud.status==='隊伍已佔領據點。'&&n.sequence===d.sequence&&q.evidence.sequence===n.sequence&&art?.actual_owner===0&&art.actual_owner_team===0;},args,{timeout:45000,polling:100});assert(owned);
 const o=await waitPlan(page,{...args,kind:'observe'});assert(o.flag.owner===0&&o.flag.owner_team===0&&eq(o.view,receipt.before.pre.view));
 receipt.after=await capture(page,o,'actual-owned-flag.png',out,receipt,save);save();const end=await proof.archive('flag-after',{resume:false});receipt.afterArchive=end;save();
 const newly=end.typed.ownFlags.filter(f=>!base.typed.ownFlags.some(x=>x.index===f.index));assert.equal(newly.length,1);assert.equal(newly[0].index,args.flagId);assert.equal(newly[0].owner,0);assert.deepEqual(newly[0].pos,p.flag.cell);
 const spend=base.typed.player0Bank.map((x,i)=>x+end.typed.deposited[i]-base.typed.deposited[i]-end.typed.player0Bank[i]);assert.deepEqual(spend,[15,25,0]);receipt.actualOwnClaim=true;receipt.actualPrice=spend;save();return receipt;
}
module.exports={pageRead,read,waitPlan,tap,capture,prepareActualFlagContact,runActualFlagOwnership};
