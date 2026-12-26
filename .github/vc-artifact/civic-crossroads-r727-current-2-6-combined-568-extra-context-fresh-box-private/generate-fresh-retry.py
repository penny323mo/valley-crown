from pathlib import Path
import hashlib,sys,difflib
p,base,priorFixed,out=map(Path,sys.argv[1:5]);H=lambda b:hashlib.sha256(b).hexdigest()
b=p.read_bytes();a=base.read_bytes();f=priorFixed.read_bytes()
assert H(b)=='a19a9b391f92e0a7017df5688583df2d0e92bedb61bd5065d101c103594f59f4' and H(a)=='89ced00db40099ec4955e9182c1080ba00802b269694cb7253c9839e45335470' and H(f)=='3d5bbdf7040635f1f76b817d89b0f1e4b4df3c7cbf43113092d1d88dd142f7ea'
s=b.decode()
def patch(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
# Exact 2P844 now signed PASS pre-context fix graft; no new product change.
start='  witness={d0,ds,dAt,d1,before};'
end='await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:d1.point[0],y:d1.point[1],radiusX:1,radiusY:1,force:1,id:0}]});'
old=a.decode();new=f.decode();lo=old.index(start);hi=old.index(end,lo)+len(end);ln=new.index('  // Persist full actual diagnostic witness');hn=new.index(end,ln)+len(end)
patch(old[lo:hi],new[ln:hn])
# Handle exact original 568 extra hold: receipt persisted after selection must
# not consume lease; reacquire entire witness inside bounded loop, before any tap.
old='''  let w=null;const deadline=Date.now()+120000;
  while(Date.now()<deadline&&!w){const a=await viewTarget(kind,label);if(!a){await page.waitForTimeout(200);continue}const shot=await grab(),at=Date.now(),b=await viewTarget(kind,label),age=Date.now()-at;if(b&&JSON.stringify(a)===JSON.stringify(b)&&age>=0&&age<=10000)w={a,b,shot,at};else{(rec.actualExtraContext.discards??=[]).push({kind,label,ageMs:age,reason:"stale/incoherent exact pre-touch evidence; no touch"});save();}}
  A(w,"actual fresh exact extra context button "+label);const before=await stableContext(),target=w.b;A(before.requests.length===target.requests&&before.selected.join()===target.selected.join()&&before.facility===target.facility&&Date.now()-w.at<=10000,"actual extra context fresh same authority before one touch");
  const action={kind,label,target,before,rawOnce:{point:target.point,startedAtMs:Date.now(),completedAtMs:null}};rec.actualExtraContext.actions.push(action);save();
  A(Date.now()-w.at>=0&&Date.now()-w.at<=10000,"actual extra context witness still fresh");'''
new='''  let w=null;const deadline=Date.now()+120000;
  while(Date.now()<deadline&&!w){
   const a=await viewTarget(kind,label);if(!a){await page.waitForTimeout(200);continue}
   const shot=await grab(),at=Date.now(),b=await viewTarget(kind,label),before=await stableContext(),age=Date.now()-at;
   if(!b||JSON.stringify(a)!==JSON.stringify(b)||age<0||age>10000||before.requests.length!==b.requests||before.selected.join()!==b.selected.join()||before.facility!==b.facility){(rec.actualExtraContext.discards??=[]).push({kind,label,ageMs:age,reason:"stale/incoherent exact pre-touch evidence; no touch"});save();await page.waitForTimeout(200);continue;}
   const action={kind,label,target:b,before,rawOnce:{point:b.point,authorizedAtMs:Date.now(),startedAtMs:null,completedAtMs:null}};rec.actualExtraContext.actions.push(action);save();const persistedAge=Date.now()-at;
   if(persistedAge<0||persistedAge>10000){A(rec.actualExtraContext.actions.pop()===action);(rec.actualExtraContext.discards??=[]).push({kind,label,ageMs:persistedAge,reason:"actual diagnostic receipt persistence consumed freshness; no touch"});save();await page.waitForTimeout(200);continue;}
   w={a,b,shot,at,before,action};
  }
  A(w,"actual fresh exact persisted extra context button "+label);const {before,action}=w,target=w.b;
  A(before.requests.length===target.requests&&before.selected.join()===target.selected.join()&&before.facility===target.facility&&Date.now()-w.at>=0&&Date.now()-w.at<=10000,"actual extra context persisted witness still fresh before one touch");action.rawOnce.startedAtMs=Date.now();'''
patch(old,new)
old=''' let w=null;const workerDeadline=Date.now()+150000;while(Date.now()<workerDeadline&&!w){const a=await workerTarget();if(!a){await page.waitForTimeout(200);continue}const shot=await grab(),at=Date.now(),b=await workerTarget();if(b&&JSON.stringify(a)===JSON.stringify(b)&&Date.now()-at<=10000)w={a,shot,at};else await page.waitForTimeout(200);}
 A(w,"actual fresh raw own current worker target");const beforeWorker=await stableContext();A(Date.now()-w.at<=10000,"actual own worker selection freshness");rec.actualExtraContext.worker={target:w.a,before:beforeWorker};save();'''
new=''' let w=null;const workerDeadline=Date.now()+150000;
 while(Date.now()<workerDeadline&&!w){
  const a=await workerTarget();if(!a){await page.waitForTimeout(200);continue}const shot=await grab(),at=Date.now(),b=await workerTarget(),before=await stableContext(),last=await workerTarget(),age=Date.now()-at;
  if(!b||!last||JSON.stringify(a)!==JSON.stringify(b)||JSON.stringify(a)!==JSON.stringify(last)||age<0||age>10000){(rec.actualExtraContext.workerDiscards??=[]).push({id:a.id,age,reason:"actual stale or moving current worker pre-touch witness; no touch"});save();await page.waitForTimeout(200);continue;}
  rec.actualExtraContext.worker={target:a,before,rawOnce:{point:a.point,authorizedAtMs:Date.now(),startedAtMs:null,completedAtMs:null}};save();const persistedAge=Date.now()-at;
  if(persistedAge<0||persistedAge>10000){delete rec.actualExtraContext.worker;(rec.actualExtraContext.workerDiscards??=[]).push({id:a.id,age:persistedAge,reason:"actual persisted worker witness stale; no touch"});save();await page.waitForTimeout(200);continue;}
  w={a,shot,at,before};
 }
 A(w,"actual fresh persisted raw own current worker target");const beforeWorker=w.before;A(Date.now()-w.at>=0&&Date.now()-w.at<=10000,"actual persisted own worker selection freshness");rec.actualExtraContext.worker.rawOnce.startedAtMs=Date.now();'''
patch(old,new)
old='''await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});capture("actual-worker-selection-witness",w.shot'''
new='''await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});rec.actualExtraContext.worker.rawOnce.completedAtMs=Date.now();capture("actual-worker-selection-witness",w.shot'''
patch(old,new)
# Worker selection: native rectangle selects only own current visible actor
# centers, never movement/purchase. Use a fixed box with conservative interior
# and exclusion margins in two fresh projected current witnesses.
lo=s.index(' const workerTarget=()=>page.evaluate(');hi=s.index(' c=await waitState(x=>x.selected.length===1',lo)
box=r''' const workerBoxWitness=previous=>page.evaluate(previous=>{
  const q=window.__NativeCountProbe,s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect;
  const empty=(reason,details={})=>({plan:null,reason,details});
  if(!s.input_allowed||s.paused||s.hud.pending||s.sequence!==d.sequence||g.evidence.sequence!==s.sequence||g.nativeFallback)return empty("actual current native/displayed authority not aligned");
  const project=a=>{const p=[a.world[0],a.world[1]+.52,a.world[2]],v=s.view,delta=p.map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*delta[i],0),ratio=vw/vh,h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;return [vx+vw*(.5+dot(v.basis[0])/(h*ratio)),vy+vh*(.5-dot(v.basis[1])/h)]};
  const css=p=>[r.x+(p[0]-vx)*r.width/vw,r.y+(p[1]-vy)*r.height/vh],logical=p=>[vx+(p[0]-r.x)*vw/r.width,vy+(p[1]-r.y)*vh/r.height];
  const ex=[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions],blocked=p=>ex.some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const actors=s.actors.filter(a=>a.seat===s.seat&&g.evidence.actors.some(x=>x.id===a.id)).map(a=>({id:a.id,kind:a.kind,mode:a.mode,point:css(project(a))}));
  const inside=(p,box,m=0)=>p[0]>=box[0]+m&&p[0]<=box[2]-m&&p[1]>=box[1]+m&&p[1]<=box[3]-m;
  const check=(id,box)=>{
   const actor=actors.find(a=>a.id===id&&a.kind==="worker");if(!actor||!inside(actor.point,box,9)||actors.some(a=>a.id!==id&&inside(a.point,box,-5)))return null;
   const [x0,y0,x1,y1]=box,tl=[x0,y0],br=[x1,y1],tr=[x1,y0],bl=[x0,y1],mid=[(x0+x1)/2,(y0+y1)/2],corners=[tl,br,tr,bl,mid];
   if(x0<r.x+4||y0<r.y+4||x1>r.right-4||y1>r.bottom-4||Math.hypot(x1-x0,y1-y0)<12||corners.some(p=>blocked(logical(p))||document.elementFromPoint(...p)!==g.canvas))return null;
   const nr=[...logical(tl),...logical(br)];if(ex.some(c=>nr[0]<c[0]+c[2]&&nr[2]>c[0]&&nr[1]<c[1]+c[3]&&nr[3]>c[1]))return null;
   return {id,box,tl,br,logicalA:logical(tl),logicalB:logical(br),target:actor,actors,view:s.view,session:s.session,model:s.native_viewport_recovery.actual_model_identity,selected:s.hud.selected,margin:Math.min(actor.point[0]-x0,x1-actor.point[0],actor.point[1]-y0,y1-actor.point[1])};
  };
  if(previous){if(previous.session!==s.session||previous.model!==s.native_viewport_recovery.actual_model_identity||JSON.stringify(previous.view)!==JSON.stringify(s.view)||previous.selected.join()!==s.hud.selected.join())return empty("actual fixed rectangle context drift");const plan=check(previous.id,previous.box);return plan?{plan}:{plan:null,reason:"current isolated worker left fixed safe selection rectangle",details:{actors}};}
  const plans=[];for(const a of actors.filter(a=>a.kind==="worker"))for(const halfX of [18,22,26,30])for(const halfY of [18,22,26,30]){
   const [x,y]=a.point,box=[Math.round(x-halfX),Math.round(y-halfY),Math.round(x+halfX),Math.round(y+halfY)],plan=check(a.id,box);if(plan)plans.push(plan);
  }
  plans.sort((a,b)=>b.margin-a.margin||a.id-b.id);return plans.length?{plan:plans[0]}:empty("no current isolated single worker rectangle outside native/world HUD regions",{actors});
 },previous??null);
 let w=null;const workerDeadline=Date.now()+150000;while(Date.now()<workerDeadline&&!w){
  const a=await workerBoxWitness(null);if(!a.plan){(rec.actualExtraContext.workerDiscards??=[]).push({reason:a.reason,details:a.details});save();await page.waitForTimeout(200);continue}
  const shot=await grab(),at=Date.now(),b=await workerBoxWitness(a.plan),before=await stableContext(),last=await workerBoxWitness(a.plan),age=Date.now()-at;
  if(!b.plan||!last.plan||age<0||age>10000){(rec.actualExtraContext.workerDiscards??=[]).push({id:a.plan.id,age,reason:b.reason??last.reason??"actual current rectangle witness stale; no touch"});save();await page.waitForTimeout(200);continue;}
  rec.actualExtraContext.worker={target:a.plan,before,afterFrame:b.plan,beforeDispatch:last.plan,rawOnce:{kind:"box",pointA:a.plan.tl,pointB:a.plan.br,authorizedAtMs:Date.now(),startedAtMs:null,completedAtMs:null}};save();const persistedAge=Date.now()-at;
  if(persistedAge<0||persistedAge>10000){delete rec.actualExtraContext.worker;(rec.actualExtraContext.workerDiscards??=[]).push({id:a.plan.id,age:persistedAge,reason:"actual persisted worker box witness stale; no touch"});save();await page.waitForTimeout(200);continue;}
  w={a:a.plan,shot,at,before};
 }
 A(w,"actual fresh persisted uniquely isolated raw own worker box");const beforeWorker=w.before;A(Date.now()-w.at>=0&&Date.now()-w.at<=10000,"actual persisted own worker box selection freshness");rec.actualExtraContext.worker.rawOnce.startedAtMs=Date.now();
 const tp=p=>[{x:p[0],y:p[1],radiusX:1,radiusY:1,force:1,id:0}];await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:tp(w.a.tl)});await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:tp(w.a.br)});await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});rec.actualExtraContext.worker.rawOnce.completedAtMs=Date.now();capture("actual-worker-box-witness",w.shot,"actual fixed fresh one-finger rectangle selecting exactly one current own worker; no move or purchase");
'''
s=s[:lo]+box+s[hi:]
patch('wr.length===1&&wr[0].type==="tap"','wr.length===1&&wr[0].type==="box"')
patch('actual worker-only selection, native raw one accepted and correct source portrait','actual worker-only one-finger box selection, native raw one accepted and correct source portrait')
patch('x.type==="tap"||x.type==="lifecycle"||["deck_open","deck_close","build","train"]','x.type==="tap"||x.type==="box"||x.type==="lifecycle"||["deck_open","deck_close","build","train"]')
patch('capture("actual-568-context-page-two",await page.screenshot({scale:"css",timeout:45000}),"actual current native second-page cards and real source portrait, no paid tap");','c=await waitState(x=>x.controls.some(q=>q.action==="barracks"&&q.portrait==="complete-barracks"&&q.portraitLoaded)&&x.controls.some(q=>q.action==="stable"));\n const p2=c.controls.filter(q=>["barracks","stable"].includes(q.action));check(p2.length===2&&p2.every(q=>{const n=c.native.find(x=>x.action===q.action&&x.token===q.token),price=q.action==="barracks"?70:84;return n?.method==="command"&&JSON.stringify(n.display_cost)===JSON.stringify([0,price,0])&&q.prices.length===1&&q.prices[0].text===String(price)+(c.bank[1]<price?"!":"")&&q.prices[0].short===(c.bank[1]<price)}),"actual native 568 second-page barracks70W/stable84W exact price chips, no paid tap");rec.actualExtraContext.actualSecondPagePrices={rows:p2,bank:c.bank};save();capture("actual-568-context-page-two",await page.screenshot({scale:"css",timeout:45000}),"actual current native second-page cards and real source portrait, no paid tap");')
out.write_bytes(s.encode());print(H(s.encode()))
