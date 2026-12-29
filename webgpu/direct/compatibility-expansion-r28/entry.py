"""R28 explicit one-tap Timber4 match opening, no fabricated native route or save write."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R28 entry anchor {s.count(a)}: {a[:100]}')
 return s.replace(a,b,1)
FLOW=r'''
// One deliberate trusted New Match action may traverse the existing native
// entry/title menu. Each exact current enabled token is admitted once,
// with its matching lease, request ID, generation and accepted reply.
const r28QuickSteps=[
 ['entry','primary','open_maps',0,0,'開啟戰局選擇'],
 ['entry','map_selector','open_civic',0,0,'選擇城區攻防'],
 ['entry','civic_title','open_crossroads',0,0,'選擇多路戰場'],
 ['title','crossroads_title','new',4,0,'建立四人戰局'],
 ['title','new_variant','new_variant',4,3,'開始木材前線']
];
let r28QuickRunning=false;
async function startR28QuickMatch(e){
 if(!e?.isTrusted||r28QuickRunning||started||loading||fatal)return;
 const opening=entry.read();
 if(!opening.visible||opening.pending||opening.snapshot?.state!=='primary')return;
 r28QuickRunning=true;
 const cover=document.createElement('aside');cover.className='vc-r28-quick-opening';cover.setAttribute('role','status');cover.setAttribute('aria-live','polite');
 const titleText=document.createElement('h2');titleText.textContent='霧谷王旗';
 const message=document.createElement('p');cover.append(titleText,message);document.body.append(cover);
 const delay=()=>new Promise(resolve=>setTimeout(resolve,70)),deadline=performance.now()+75000;
 const until=async fn=>{while(performance.now()<deadline){const q=fn();if(q)return q;await delay();}throw Error('等候原生戰局確認逾時');};
 let lastAction='';
 try{
  for(const [domain,state,action,count,lineage,label] of r28QuickSteps){
   const controller=domain==='entry'?entry:title;
   message.textContent=label+'…';
   const row=await until(()=>{const q=controller.read(),s=q.snapshot;if(!q.visible||q.pending||!s?.active||s.state!==state)return null;
    const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(domain==='entry'||r.count===count&&r.lineage===lineage));return rows.length===1?rows[0]:null;});
   const req=controller.route(row);if(!req)throw Error('原生選項已變動');
   lastAction=action;
   const ack=await until(()=>controller.read().replies.find(r=>r.lease===req.lease&&r.request_id===req.request_id&&r.generation===req.generation&&r.token===req.token));
   if(!ack.accepted)throw Error('原生戰局拒絕：'+ack.reason);
   log('actual-r28-quick-title-step',{action,domain,generation:req.generation,request_id:req.request_id,accepted:true});
  }
  log('actual-r28-quick-title-complete',{steps:5,accepted:true,native_only:true});
  cover.remove();
 }catch(err){
  log('actual-r28-quick-title-hold',{action:lastAction,error:String(err)});
  message.textContent='未能開始新戰局。請返回原有選單。';
  const back=document.createElement('button');back.textContent='返回選單';back.addEventListener('click',()=>cover.remove(),{once:true});cover.append(back);
 }finally{r28QuickRunning=false;}
}
'''
CSS=r'''
.vc-r28-quick-opening{position:fixed;inset:0;z-index:2147483640;display:grid;align-content:center;justify-items:center;gap:16px;padding:max(18px,env(safe-area-inset-top)) max(20px,env(safe-area-inset-right)) max(18px,env(safe-area-inset-bottom)) max(20px,env(safe-area-inset-left));background:linear-gradient(90deg,#091410e8,#10201b9f),url(vc-loading-keyart-5749d0bb507d.webp) center/cover;color:#f4e4b9;text-align:center;font-family:system-ui,sans-serif;box-sizing:border-box}
.vc-r28-quick-opening h2{font:750 clamp(30px,7vw,64px)/1.15 "Songti TC","Noto Serif TC",serif;margin:0;letter-spacing:.12em;text-shadow:0 3px 8px #000}
.vc-r28-quick-opening p{border-top:1px solid #b4965a;padding:14px 32px;margin:0;font-size:16px;background:#0c1a147d}
.vc-r28-quick-opening button{min-height:48px;padding:8px 22px;border:1px solid #c2a166;background:#253c2d;color:#f1e5c4}
.vct-root button[data-vc-r28-start]{min-height:58px;font-size:clamp(18px,2.5vw,28px);letter-spacing:.06em}
.vct-root .vc-r28-mode-copy{color:#c9cfbb;font-size:14px;margin:8px 4px 14px}
'''
def transform_launch(s):
 s=once(s,'parent=document.body,onVisible=()=>{},allowLegacy=true}={})','parent=document.body,onVisible=()=>{},allowLegacy=true,quickStart=null}={})')
 s=once(s,'pending=q;retain(requests,q);lastRender="";render();callback(JSON.stringify(q));','pending=q;retain(requests,q);lastRender="";render();callback(JSON.stringify(q));return q;')
 s=once(s,'const list=el("div","vct-list");\n  for(const row of s.rows){','''const list=el("div","vct-list");
  if(!allowLegacy&&s.state==="primary"&&typeof quickStart==="function"){
   const ready=s.rows.filter(r=>r.enabled&&r.action==="open_maps").length===1;
   const b=el("button","vct-button vct-primary","開始新戰局　2 對 2");b.type="button";b.dataset.vcR28Start="timber4";b.disabled=!ready||!!pending;b.addEventListener("click",quickStart);
   list.append(b,el("p","vc-r28-mode-copy","木材前線 · 四人對戰 · 採集、發展城鎮及攻陷敵方主城"));
  }
  for(const row of s.rows){''')
 s=once(s,'b.append(el("span","",row.label));b.addEventListener("click",()=>request(row));list.append(b);','b.append(el("span","",!allowLegacy&&s.state==="primary"&&row.action==="open_maps"?"戰局選單／存檔":row.label));if(!allowLegacy&&s.state==="primary")b.classList.add("vct-back");b.addEventListener("click",()=>request(row));list.append(b);')
 s=once(s,'return Object.freeze({root,read:()=>window.ValleyCrownEntryTitleStatus.read()});','return Object.freeze({root,route:request,read:()=>window.ValleyCrownEntryTitleStatus.read()});')
 s=once(s,'try{transport(JSON.stringify(req));}catch(e){onEvidence({kind:"actual-title-transport-error",error:String(e)});}','try{transport(JSON.stringify(req));return req;}catch(e){onEvidence({kind:"actual-title-transport-error",error:String(e)});return null;}')
 s=once(s,'return Object.freeze({root,read:()=>window.ValleyCrownTitleStatus.read()});','return Object.freeze({root,route:request,read:()=>window.ValleyCrownTitleStatus.read()});')
 s=once(s,'for(const n of counts){','for(const n of counts.filter(n=>!qualifiedTimber4Only||n===4)){')
 s=once(s,'for(const row of s.rows.filter(r=>r.action!=="cancel")){','for(const row of s.rows.filter(r=>r.action!=="cancel"&&routeQualified(r))){')
 s=once(s,'本測試版本僅四人木材戰場；其他地圖及存檔未開放。','目前開放四人木材前線。其他地圖待開發。')
 s=once(s,'allowLegacy:false,onVisible:v=>{entryVisible=v;titleState();}','allowLegacy:false,quickStart:startR28QuickMatch,onVisible:v=>{entryVisible=v;titleState();}')
 s=once(s,'const signature=s=>JSON.stringify([s.session,s.tick,s.view,',FLOW+'\nconst signature=s=>JSON.stringify([s.session,s.tick,s.view,')
 return s
def transform_html(s):
 return once(s,'<link rel="stylesheet" href="runtime/compatibility-loading-r26.css">','<link rel="stylesheet" href="runtime/compatibility-loading-r26.css">\n<link rel="stylesheet" href="runtime/compatibility-quick-opening-r28.css">')
def overlay(p):return {'runtime/compatibility-quick-opening-r28.css':CSS.encode()}
