/* Read-only aim from current actual native pose, actual camera, visible minimap.
 * No host interception, callback, synthetic event, or mutation. The native R53
 * exact classifier remains final arbiter; no candidate is a native admission. */
({phase,actorId,previous})=>{
 const h=window.ValleyCrownParallelPresentation.read(),r=h.renderer,i=h.interaction,hu=h.actualR55MobileHud;
 const c=document.getElementById('vc-r46-parallel-render'),map=document.querySelector('#vc-r55-civic-hud canvas');
 const exact=(x,y)=>x&&y&&x.session===y.session&&x.sequence===y.sequence&&x.tick===y.tick;
 const empty={candidate:null,reason:'current exact renderer/HUD not ready'};
 if(!h.actualThreeInteractiveScope||!r?.diagnostics?.progressive?.baselineCommitted||r.missing?.length!==0||!r?.actualFrame||!exact(r,h)||!exact(hu?.actualNativeStamp,h)||!i.enabled||!i.ready||i.pending||!c||!map||map.width!==192||map.height!==166||hu.hidden||!h.previewOpen)return empty;
 if(performance.now()-h.lastPacketAt>400)return {...empty,reason:'source packet not fresh enough for physical handoff'};
 if(r.withheld?.some(w=>w.kind==='actors')||r.missing?.some(w=>String(w.id||w).startsWith('actor:')))return {...empty,reason:'actor render incomplete'};
 const rows=r.rendered,view=r.actualCamera,b=c.getBoundingClientRect(),[x,y,w,z]=view.logical_rect;
 if(!(b.width>0&&b.height>0)||Math.abs(b.width/b.height-w/z)>.02)return empty;
 const dot=(a,b)=>a.reduce((s,n,k)=>s+n*b[k],0),dist=(a,b)=>Math.hypot(...a.map((n,k)=>n-b[k]));
 const hh=view.keep_aspect===1?view.orthographic_size:view.orthographic_size/(w/z),ww=hh*w/z;
 const project=p=>{const d=p.map((n,k)=>n-view.position[k]);return [x+w*(.5+dot(view.basis[0],d)/ww),y+z*(.5-dot(view.basis[1],d)/hh)]};
 const css=p=>[Math.round(b.x+(p[0]-x)*b.width/w),Math.round(b.y+(p[1]-y)*b.height/z)];
 const logical=p=>[x+(p[0]-b.x)*w/b.width,y+(p[1]-b.y)*z/b.height];
 const hittable=p=>p[0]>=b.x+12&&p[0]<b.right-12&&p[1]>=b.y+12&&p[1]<b.bottom-12&&document.elementFromPoint(...p)===c;
 const isActor=q=>q.id.startsWith('actor:');
 const point=q=>project(isActor(q)?[q.actualWorld[0],q.actualWorld[1]+.52,q.actualWorld[2]]:q.actualWorld);
 const margin=(p,filter)=>Math.min(10000,...rows.filter(filter).map(q=>dist(p,point(q))));
 const validWorker=q=>q.key==='actor:worker:0'&&q.actualNativePose&&q.centerOnScreen&&q.actualWorld?.every(Number.isFinite)&&/^actor:[0-9]+$/.test(q.id)&&q.actualR55WorkerLinen?.actualNativeClip==='Idle';
 const ownSelection=hu.selection;
 const mctx=map.getContext('2d'),pixels=mctx.getImageData(0,0,map.width,map.height).data,scale=Math.min(map.width/(168*.85*2),map.height/(168*.85*Math.sqrt(3)));
 const meadow=world=>{const a=Math.floor(map.width/2+scale*world[0]),b=Math.floor(map.height/2+scale*world[2]); if(a<0||a>=map.width||b<0||b>=map.height)return false;const k=4*(b*map.width+a);return [102,127,70,255].every((v,j)=>pixels[k+j]===v);};
 const pack={session:h.session,sequence:h.sequence,tick:h.tick,sourceAgeMs:performance.now()-h.lastPacketAt,camera:view,selection:ownSelection};
 const candidates=[];
 if(phase==='select'){
  if(ownSelection?.selected!==0)return {...empty,reason:'native opening neither zero selection nor known state'};
  for(const q of rows.filter(validWorker)){
   const p=css(point(q)),l=logical(p),other=margin(l,v=>isActor(v)&&v.id!==q.id),st=margin(l,v=>!isActor(v));
   if(!hittable(p)||other<30||st<100||dist(l,point(q))>1.5)continue;
   candidates.push({...pack,actorId:Number(q.id.split(':')[1]),point:p,logical:l,world:q.actualWorld,clip:q.actualR55WorkerLinen?.actualNativeClip??null,otherActorMargin:other,staticCenterMargin:st,score:Math.min(st/2,other)});
  }
 }else if(phase==='ground'){
  const q=rows.find(v=>v.id==='actor:'+actorId&&validWorker(v));
  if(!q||ownSelection?.selected!==1||ownSelection?.visibleCount!==1||!ownSelection.groups?.some(v=>v.label==='村民'&&v.count===1)||i.lastReply?.selected?.[0]!==actorId)return {...empty,reason:'exact own selected worker not retained visibly'};
  const base=q.actualWorld,prior=previous?.world;
  const dx=prior?base[0]-prior[0]:0,dz=prior?base[2]-prior[2]:0,priorMotion=Math.hypot(dx,dz);
  if(!prior||previous.tick>=h.tick)return {...empty,reason:'need distinct earlier visible pose before command'};
  // Use exact physical axial cell centres in a bounded 2.5–7m ring. A visible
  // minimap meadow sample is only coarse evidence; native checks exact cell.
  const cellr=Math.round(base[2]/(.85*Math.sqrt(3)/2)),cellq=Math.round(base[0]/.85-.5*cellr);
  for(let dr=-10;dr<=10;dr++)for(let dq=-10;dq<=10;dq++){
   const cell=[cellq+dq,cellr+dr];if(Math.max(Math.abs(cell[0]),Math.abs(cell[1]),Math.abs(cell[0]+cell[1]))>=168)continue;
   const target=[.85*(cell[0]+.5*cell[1]),0,.85*Math.sqrt(3)/2*cell[1]],d=Math.hypot(target[0]-base[0],target[2]-base[2]);
   if(d<2.5||d>7||!meadow(target))continue;
   // Do not credit already ongoing motion as commanded movement.
   if(priorMotion>.3&&((target[0]-base[0])*dx+(target[2]-base[2])*dz)/(d*priorMotion)>.1)continue;
   const p=css(project(target)),l=logical(p),other=margin(l,isActor),st=margin(l,v=>!isActor(v));
   if(!hittable(p)||other<30||st<100)continue;
   candidates.push({...pack,actorId,point:p,logical:l,world:base,target,cell,priorWorld:prior,priorTick:previous.tick,priorMotion,otherActorMargin:other,staticCenterMargin:st,coarseVisibleMeadow:true,score:Math.min(st/2,other)-Math.abs(4.5-d)});
  }
 }else return empty;
 candidates.sort((a,b)=>b.score-a.score||a.actorId-b.actorId);
 return {candidate:candidates[0]??null,reason:candidates.length?'conservative aim, native exact classifier still required':'no unambiguous coarse visible aim',count:candidates.length,stamp:{session:h.session,sequence:h.sequence,tick:h.tick}};
}
