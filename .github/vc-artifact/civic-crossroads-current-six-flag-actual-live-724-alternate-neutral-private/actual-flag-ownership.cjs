'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function pageRead({kind,flagId=null,actorId=null}){
 const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,g=document.querySelector('canvas.vc-world'),r=g?.getBoundingClientRect();
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),m=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);
 if(!q.started||q.loading||q.fatal||q.actualNativeFallback||!s?.active||s.lineage!==3||s.seat!==0||s.paused||!s.input_allowed||s.hud.lifecycle_state!=='battle'||s.hud.pending||d?.session!==s.session||d.sequence!==s.sequence||e?.sequence!==s.sequence||e.actual_backend!=='webgpu'||!Array.isArray(e.missing)||e.missing.length!==0||!eq(s.view,d.view)||!r||r.width<=0||r.height<=0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257)return null;
 const t=s.terrain,v=s.view,[vx,vy,vw,vh]=v.logical_rect,idx=c=>Math.abs(c[0])<t.radius&&Math.abs(c[1])<t.radius?(c[1]+t.radius)*t.width+c[0]+t.radius:-1,current=c=>{const i=idx(c);return i>=0&&!!t.current[i]&&!!t.explored[i]&&[1,2,3].includes(t.known[i])},project=p=>{const delta=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((a,x,i)=>a+x*delta[i],0),h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;return [vx+vw*(.5+dot(v.basis[0])/w),vy+vh*(.5-dot(v.basis[1])/h)]},css=p=>{const l=project(p);return [Math.round(r.x+(l[0]-vx)*r.width/vw),Math.round(r.y+(l[1]-vy)*r.height/vh)]},logical=p=>[vx+(p[0]-r.x)*vw/r.width,vy+(p[1]-r.y)*vh/r.height],okWorld=p=>{const l=logical(p);return document.elementFromPoint(...p)===g&&l[0]>=vx&&l[0]<vx+vw&&l[1]>=vy&&l[1]<vy+vh&&![...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(x=>l[0]>=x[0]&&l[0]<x[0]+x[2]&&l[1]>=x[1]&&l[1]<x[1]+x[3])};
 const candidates=s.flags.filter(f=>(flagId===null||f.id===flagId)&&current(f.cell)&&eq(d.flags.find(x=>x.id===f.id),f));
 const scout=kind.startsWith('scout-'),owned=kind.startsWith('owned-');const f=scout?null:owned?candidates.find(x=>x.owner===1&&x.owner_team===0):kind==='observe'?candidates[0]:candidates.find(x=>x.owner===-1&&x.owner_team===-1);
 const ar=f?e.staticRows?.find(x=>x.id==='flag:'+f.id):null;
 if(!scout&&(!f||!ar||ar.actual_owner!==f.owner||ar.actual_owner_team!==f.owner_team||ar.actual_marker_shape!==f.marker_shape||!ar.actual_source_asset_sha256))return null;
 const actorPool=s.actors.filter(a=>(actorId===null||a.id===actorId)&&a.seat===0&&a.hp>0&&(scout?a.kind==='spear':a.kind!=='worker')&&current(a.cell)&&e.actors?.some(x=>x.id===a.id)&&eq(d.actors.find(x=>x.id===a.id),a));
 const visiblePick=a=>{const p=css([a.world[0],a.world[1]+.52,a.world[2]]);return okWorld(p)&&!s.actors.some(b=>b.id!==a.id&&Math.hypot(...project([b.world[0],b.world[1]+.52,b.world[2]]).map((n,i)=>n-logical(p)[i]))<12)};
 const actor=(kind==='select'||kind==='scout-select'?actorPool.filter(visiblePick):actorPool)[0];
 const base={kind,session:s.session,sequence:s.sequence,tick:s.tick,view:v,canvasRect:[r.x,r.y,r.width,r.height],flag:f,art:ar,actor:owned?null:actor??null,selected:s.hud.selected,bank:s.hud.bank,requestCount:q.requests.length,passiveCount:q.passive.length,anchor:Date.now()};
 if(kind==='observe'||kind==='scout-observe')return base;
 if(kind==='owned-observe'){
  const rad=f.marker_shape==='central'?1.3:.85;
  const corners=[];for(const x of [-rad,rad])for(const y of [1.6,3.2])for(const z of [-rad,rad])corners.push(css([f.world[0]+x,f.world[1]+y,f.world[2]+z]));
  return corners.every(okWorld)?{...base,actualConservativeVisiblePennant:true}:null;
 }
 if(!actor&&kind!=='owned-pan')return null;
 let p,destination=null;
 if(kind==='select'||kind==='scout-select'){p=css([actor.world[0],actor.world[1]+.52,actor.world[2]]);if(!okWorld(p)||s.actors.some(a=>a.id!==actor.id&&Math.hypot(...project([a.world[0],a.world[1]+.52,a.world[2]]).map((x,i)=>x-logical(p)[i]))<12))return null;}
 else if(kind==='scout-move'||kind==='scout-pan'){
  if(!eq(s.hud.selected,[actor.id]))return null;
  // Traverse only existing currently visible grass, using a public map-center direction, never a hidden flag.
  // Native still owns actual authoritative movement/obstacles; this is a conservative visible candidate search.
  const queue=[{c:actor.cell,n:0}],seen=new Set([actor.cell.join(',')]),rows=[];
  const occupied=[...s.stocks,...s.keeps,...s.sites,...s.flags,...s.actors.filter(a=>a.id!==actor.id)];
  const room=c=>!occupied.some(a=>m(a.cell,c)<=2);
  const scoutTargets=s.flags.filter(f=>f.owner===-1&&f.owner_team===-1&&current(f.cell)&&m(actor.cell,f.cell)<=18&&eq(d.flags.find(x=>x.id===f.id),f)).sort((a,b)=>m(actor.cell,a.cell)-m(actor.cell,b.cell)||a.id-b.id);
  const scoutTarget=scoutTargets[0]??null,goal=scoutTarget?.cell??[0,0],initial=m(actor.cell,goal);base.scoutTarget=scoutTarget;
  for(let i=0;i<queue.length;i++){const {c,n}=queue[i],inward=initial-m(c,goal);
   if(n>=4&&n<=12&&inward>=4&&room(c)){const xy=css([c[0]*t.cell_m,0,c[1]*t.cell_m]);rows.push({c,xy,n,inward,onScreen:okWorld(xy)});}
   if(n===12)continue;
   for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=[c[0]+dx,c[1]+dz],k=a.join(',');if(seen.has(k)||!current(a)||t.known[idx(a)]!==1)continue;seen.add(k);if(n>1&&!room(a))continue;queue.push({c:a,n:n+1});}
  }
  rows.sort((a,b)=>b.inward-a.inward||b.n-a.n||a.c[0]-b.c[0]||a.c[1]-b.c[1]);
  if(kind==='scout-move'){const a=rows.find(x=>x.onScreen);if(!a)return null;p=a.xy;destination=a.c;}
  else {if(!rows.length)return null;const a=document.querySelector('.vc-map canvas'),box=a?.getBoundingClientRect(),dest=rows[0].c;if(!box)return null;
   const cp=[Math.round(box.x+(dest[0]+t.radius+.5)*box.width/t.width),Math.round(box.y+(dest[1]+t.radius+.5)*box.height/t.width)],choices=[];
   for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){const xy=[cp[0]+dx,cp[1]+dy],c=[Math.floor((xy[0]-box.x)*t.width/box.width)-t.radius,Math.floor((xy[1]-box.y)*t.width/box.height)-t.radius];if(m(c,dest)<=4&&current(c)&&document.elementFromPoint(...xy)===a)choices.push({xy,c,dist:m(c,dest)});}
   choices.sort((a,b)=>a.dist-b.dist||a.xy[0]-b.xy[0]||a.xy[1]-b.xy[1]);if(!choices.length)return null;p=choices[0].xy;destination=choices[0].c;
  }
 }
 else if(kind==='pan'||kind==='owned-pan'){const a=document.querySelector('.vc-map canvas'),box=a?.getBoundingClientRect();if(!box)return null;const center=[Math.round(box.x+(f.cell[0]+t.radius+.5)*box.width/t.width),Math.round(box.y+(f.cell[1]+t.radius+.5)*box.height/t.width)],choices=[];for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){const xy=[center[0]+dx,center[1]+dy],cell=[Math.floor((xy[0]-box.x)*t.width/box.width)-t.radius,Math.floor((xy[1]-box.y)*t.width/box.height)-t.radius];if(m(cell,f.cell)<=4&&current(cell)&&document.elementFromPoint(...xy)===a)choices.push({xy,cell,dist:m(cell,f.cell)})}choices.sort((a,b)=>a.dist-b.dist||a.xy[0]-b.xy[0]||a.xy[1]-b.xy[1]);if(!choices.length)return null;p=choices[0].xy;destination=choices[0].cell;}
 else if(kind==='move'){if(!eq(s.hud.selected,[actor.id]))return null;let rows=[];for(let z=-4;z<=4;z++)for(let x=-4;x<=4;x++){const c=[f.cell[0]+x,f.cell[1]+z],dist=m(c,f.cell);if(dist<3||dist>4||!current(c)||![1].includes(t.known[idx(c)]))continue;if([...s.stocks,...s.flags,...s.keeps,...s.sites,...s.actors].some(a=>m(a.cell,c)<=2))continue;const xy=css([c[0]*t.cell_m,0,c[1]*t.cell_m]);if(okWorld(xy))rows.push({c,xy,dist:m(c,actor.cell)});}rows.sort((a,b)=>a.dist-b.dist||a.c[0]-b.c[0]||a.c[1]-b.c[1]);if(!rows.length)return null;p=rows[0].xy;destination=rows[0].c;}
 else if(kind==='claim'){if(!eq(s.hud.selected,[actor.id])||m(actor.cell,f.cell)>4||s.hud.bank[0]<15||s.hud.bank[1]<25||s.actors.some(a=>a.seat>=2&&a.kind!=='worker'&&m(a.cell,f.cell)<=4))return null;p=css(f.world);if(!okWorld(p)||s.actors.some(a=>Math.hypot(...project([a.world[0],a.world[1]+.52,a.world[2]]).map((x,i)=>x-logical(p)[i]))<12))return null;}
 else throw Error('unknown flag plan');
 return {...base,css:p,logical:kind.endsWith('pan')?null:logical(p),destination};
}
async function read(page,args){return page.evaluate(pageRead,args)}
async function waitPlan(page,args,timeout=45000){const h=await page.waitForFunction(pageRead,args,{timeout,polling:100});return h.jsonValue()}
async function tap(page,cdp,p,receipt,save){
 const args={kind:p.kind,flagId:p.flag?.id??null,actorId:p.actor?.id??null};
 // Install observation only; no model, bridge, camera, queue, or input manipulation.
 await page.evaluate(({fn,args,p})=>{const read=(0,eval)('('+fn+')'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const match=a=>!!a&&a.session===p.session&&same(a.css,p.css)&&same(a.destination,p.destination)&&same(a.scoutTarget,p.scoutTarget)&&same(a.flag,p.flag)&&same(a.actor?.cell,p.actor?.cell)&&same(a.view,p.view)&&same(a.selected,p.selected)&&a.requestCount===p.requestCount;
 const prev=window.__vcFlagReadWitness;if(prev)for(const k of ['pointerdown','pointerup'])window.removeEventListener(k,prev.listener,true);
 const w={events:[],refresh(){const x=read(args);w.plan=match(x)?{...x,anchor:Date.now()}:null;return w.plan},listener(ev){const x=read(args);w.events.push({type:ev.type,trusted:ev.isTrusted,pointerType:ev.pointerType,primary:ev.isPrimary,pointerId:ev.pointerId,point:[ev.clientX,ev.clientY],at:Date.now(),current:match(x),sequence:x?.sequence,requestCount:x?.requestCount});}};window.__vcFlagReadWitness=w;for(const k of ['pointerdown','pointerup'])window.addEventListener(k,w.listener,true);},{fn:pageRead.toString(),args,p});
 let result,waitError=null;
 try{
  [result]=await Promise.all([cdp.send('Runtime.evaluate',{expression:'window.__vcFlagReadWitness.refresh()',returnByValue:true}),cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.css[0],y:p.css[1],id:1,radiusX:1,radiusY:1,force:1}]}),cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})]);
  assert(result.result.value&&!result.exceptionDetails,'actual queued flag plan changed');
  await page.waitForFunction(p=>{const q=window.ValleyCrownRenderStatus.read(),r=q.requests.slice(p.requestCount).find(x=>x.type===(p.kind.endsWith('pan')?'minimap-pan-bounded':'tap')&&(p.kind.endsWith('pan')||Math.hypot(...x.at.map((n,i)=>n-p.logical[i]))<2));return !!r&&q.replies.some(x=>x.request_id===r.request_id&&x.accepted&&x.session===p.session);},p,{timeout:45000,polling:100});
 }catch(e){waitError=String(e);}
 const actual=await page.evaluate(p=>{const q=window.ValleyCrownRenderStatus.read(),w=window.__vcFlagReadWitness;for(const k of ['pointerdown','pointerup'])window.removeEventListener(k,w.listener,true);window.__vcFlagReadWitness=null;const requests=q.requests.slice(p.requestCount);return {plan:w.plan,events:w.events,requests,replies:q.replies.filter(x=>requests.some(r=>r.request_id===x.request_id)),passive:q.passive.slice(p.passiveCount)}},p);
 receipt.raw.push({planned:p,actual,waitError});save();
 assert(!waitError&&actual.plan&&actual.requests.length===1&&actual.replies.length===1,'actual trusted flag gesture missing or duplicated');const rr=actual.requests[0],reply=actual.replies[0];
 assert(rr.type===(p.kind.endsWith('pan')?'minimap-pan-bounded':'tap')&&reply.accepted&&reply.session===p.session&&reply.reason==='routed_native_input');assert(actual.events.length===2);assert.deepEqual(actual.events.map(x=>x.type),['pointerdown','pointerup']);
 assert(actual.events.every(x=>x.trusted&&x.pointerType==='touch'&&x.primary&&x.current&&x.requestCount===p.requestCount&&x.pointerId===actual.events[0].pointerId&&Math.hypot(...x.point.map((a,i)=>a-p.css[i]))<=2&&x.at>=actual.plan.anchor&&x.at-actual.plan.anchor<=10000));
 if(!p.kind.endsWith('pan')){assert.deepEqual(actual.passive.map(x=>x.type),['pointerdown','pointerup']);assert(actual.passive.every(x=>x.trusted&&x.pointerType==='touch'&&x.session===p.session&&x.sequence===x.shownSequence));}
 return reply;
}
async function capture(page,p,name,out,receipt=null,save=()=>{}){const args={kind:'observe',flagId:p.flag.id,actorId:p.actor?.id??null},file=path.join(out,name),pre=await waitPlan(page,args);assert(eq(pre.flag,p.flag)&&eq(pre.view,p.view)&&eq(pre.art,p.art));assert(!fs.existsSync(file));const b=await page.screenshot({scale:'device',timeout:90000});fs.writeFileSync(file,b,{flag:'wx'});const row={file,name,sha256:sha(b),bytes:b.length,pre,post:null,samePacket:false,exactCapture:false};if(receipt){receipt.captureAttempts??=[];receipt.captureAttempts.push(row);save()}const post=await waitPlan(page,args);row.post=post;if(receipt)save();assert(eq(pre.flag,post.flag)&&eq(pre.view,post.view)&&eq(pre.art,post.art)&&eq(pre.canvasRect,post.canvasRect));row.samePacket=pre.sequence===post.sequence;row.exactCapture=true;if(receipt)save();return row;}
async function currentSelectionDiagnostics(page){return page.evaluate(()=>{const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,g=document.querySelector('canvas.vc-world'),r=g?.getBoundingClientRect(),t=s.terrain,v=s.view,[x,y,w,h]=v.logical_rect;const project=p=>{const d=p.map((n,i)=>n-v.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0),H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;return[x+w*(.5+dot(v.basis[0])/W),y+h*(.5-dot(v.basis[1])/H)]};const css=p=>[Math.round(r.x+(p[0]-x)*r.width/w),Math.round(r.y+(p[1]-y)*r.height/h)];const rows=s.actors.filter(a=>a.seat===0).map(a=>{const i=(a.cell[1]+t.radius)*t.width+a.cell[0]+t.radius,l=project([a.world[0],a.world[1]+.52,a.world[2]]),p=css(l);return {id:a.id,kind:a.kind,hp:a.hp,cell:a.cell,world:a.world,mode:a.mode,current:t.current[i],explored:t.explored[i],known:t.known[i],displayedExact:JSON.stringify(d?.actors?.find(x=>x.id===a.id))===JSON.stringify(a),rendered:e?.actors?.some(x=>x.id===a.id),logical:l,css:p,hitCanvas:document.elementFromPoint(...p)===g,blocked:[...s.hud.commands.map(z=>z.rect),...s.hud.world_input_exclusions].some(z=>l[0]>=z[0]&&l[0]<z[0]+z[2]&&l[1]>=z[1]&&l[1]<z[1]+z[3]),otherActorLogicalMin:Math.min(1e9,...s.actors.filter(b=>b.id!==a.id).map(b=>Math.hypot(...project([b.world[0],b.world[1]+.52,b.world[2]]).map((n,i)=>n-l[i]))))}});return{tick:s.tick,session:s.session,sequence:s.sequence,displayedSequence:d.sequence,evidenceSequence:e.sequence,flags:s.flags,view:v,actors:rows}})}
async function prepareActualFlagContact({page,cdp,receipt,save,out}){
 receipt.raw??=[];receipt.scout={diagnostics:[],legs:[],observedNeutral:[],skippedDistantNeutral:[],contactPanAttempts:[]};receipt.scout.diagnostics.push(await currentSelectionDiagnostics(page));save();
 let p=await waitPlan(page,{kind:'scout-select'},120000);receipt.scout.initialPlan=p;save();await tap(page,cdp,p,receipt,save);
 const actorId=p.actor.id;await page.waitForFunction(id=>{const q=window.ValleyCrownRenderStatus.read();return q.native?.hud?.selected?.join()===String(id)&&q.displayed?.hud?.selected?.join()===String(id)},actorId,{timeout:45000});
 const m=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);
 async function actualContact(){
  const q=await page.evaluate(()=>window.ValleyCrownRenderStatus.read()),a=q.native.actors.find(x=>x.id===actorId);if(!a||a.hp<=0)throw Error('HOLD actual scout lost');
  const neutral=q.native.flags.filter(f=>f.owner===-1&&f.owner_team===-1);
  for(const f of neutral){const n={id:f.id,cell:f.cell,owner:f.owner,tick:q.native.tick,scout:a.cell,distance:m(a.cell,f.cell)};receipt.scout.observedNeutral.push(n);if(n.distance>18)receipt.scout.skippedDistantNeutral.push(n);}
  save();
  for(const f of neutral.filter(f=>m(a.cell,f.cell)<=4)){
   const args={flagId:f.id,actorId};let legal=await read(page,{...args,kind:'claim'});
   for(let j=0;j<3&&!legal;j++){
    const pan=await read(page,{...args,kind:'pan'});if(!pan)break;receipt.scout.contactPanAttempts.push(pan);save();await tap(page,cdp,pan,receipt,save);await new Promise(r=>setTimeout(r,500));legal=await read(page,{...args,kind:'claim'});
   }
   if(legal){receipt.firstNeutralPlan=legal;save();return args;}
  }return null;
 }
 for(let leg=0;leg<8;leg++){
  receipt.scout.diagnostics.push(await currentSelectionDiagnostics(page));save();const contact=await actualContact();if(contact)return contact;
  let move=await read(page,{kind:'scout-move',actorId});
  if(!move){for(let j=0;j<3&&!move;j++){const pan=await waitPlan(page,{kind:'scout-pan',actorId});await tap(page,cdp,pan,receipt,save);await new Promise(r=>setTimeout(r,500));move=await read(page,{kind:'scout-move',actorId});}}
  assert(move,'HOLD no ordinary visible grass scout target toward real near neutral or public map center');
  const witness={from:move.actor.cell,to:move.destination,actualTarget:move.scoutTarget??null,planned:move,actualArrived:false};receipt.scout.legs.push(witness);save();await tap(page,cdp,move,receipt,save);
  const reached=await page.waitForFunction(({id,to,from})=>{const q=window.ValleyCrownRenderStatus.read(),n=q.native,d=q.displayed,a=n?.actors.find(x=>x.id===id);if(!a||a.seat!==0||a.hp<=0||d?.sequence!==n.sequence||q.evidence?.sequence!==n.sequence)return false;const m=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]);if(m(a.cell,from)<3||m(a.cell,to)>2||a.mode!=='idle'||n.hud.status!=='已落移動指令。')return false;return {cell:a.cell,tick:n.tick,sequence:n.sequence,nativeStatus:n.hud.status,actualAtTarget:true};},{id:actorId,to:move.destination,from:move.actor.cell},{timeout:180000,polling:100}).then(x=>x.jsonValue());
  witness.reached=reached;witness.actualArrived=true;save();
 }
 const final=await actualContact();if(final)return final;throw Error('HOLD no currently visible, actually contacted neutral flag after eight lawful physical scout legs');
}
async function captureActualAllyFlag({page,cdp,receipt,out,save}){
 const q=await page.evaluate(()=>window.ValleyCrownRenderStatus.read());
 const f=q.native.flags.find(x=>x.id===1&&x.owner===1&&x.owner_team===0);if(!f)return {qualified:false,hold:'prior ally flag1 no longer genuinely current'};
 const args={flagId:f.id};let n=await read(page,{...args,kind:'owned-observe'});
 for(let i=0;i<3&&!n;i++){const pan=await read(page,{...args,kind:'owned-pan'});if(!pan)return {qualified:false,hold:'no actual authorized minimap pan to current ally flag'};await tap(page,cdp,pan,receipt,save);await new Promise(r=>setTimeout(r,500));n=await read(page,{...args,kind:'owned-observe'});}
 if(!n)return {qualified:false,hold:'current ally flag cannot be fully projected on unobscured actual world'};
 const shot=await capture(page,n,'actual-current-ally-flag1.png',out,receipt,save);
 return {qualified:false,actualOwnedSourceFrame:shot,noHumanClaim:true,noBeforeAfterPair:true,awaitingPixelAudit:true};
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
module.exports={pageRead,read,waitPlan,tap,capture,prepareActualFlagContact,runActualFlagOwnership,currentSelectionDiagnostics,captureActualAllyFlag};
