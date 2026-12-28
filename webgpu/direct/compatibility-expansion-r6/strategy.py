"""R6 native construction ledger + paid placement receipt.
Clones exact R5 dependencies. Does not mutate prior paths or issue autonomous commands.
"""
from pathlib import Path

ECON='runtime/compatibility-economy-ledger-r6.mjs'
PLACEMENT='runtime/authoritative-placement-receipt-r6.mjs'
STYLE='runtime/compatibility-economy-ledger-r6.css'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R6 strategy source mismatch: '+a[:110])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'./compatibility-economy-ledger-r4.mjs','./compatibility-economy-ledger-r6.mjs')
    return once(s,'./authoritative-placement-preview.mjs','./authoritative-placement-receipt-r6.mjs')

def transform_html(s):
    return once(s,'runtime/compatibility-economy-ledger-r4.css','runtime/compatibility-economy-ledger-r6.css')

# All phase markers displayed are discrete actual native milestones, never timers or invented percentages.
def economy(s):
    import maps
    s=maps.economy(s)
    s=once(s,'const sites=s.sites.filter(a=>a.owner===s.seat&&visible(s,a)),building=sites.filter(a=>a.done===false),complete=sites.filter(a=>a.done===true);',
           'const sites=s.sites.filter(a=>a.owner===s.seat&&Number.isSafeInteger(a.id)&&a.id>=0&&visible(s,a)&&typeof a.done==="boolean").sort((a,b)=>Number(a.done)-Number(b.done)||a.id-b.id),building=sites.filter(a=>a.done===false),complete=sites.filter(a=>a.done===true);')
    s=once(s,'return {workers,modes,cargo,stocks,building,complete,selected,bank:s.hud.bank.slice()};','return {workers,modes,cargo,stocks,sites,building,complete,selected,bank:s.hud.bank.slice()};')
    s=once(s,'export function focusTarget(shown,now,kind){','export function focusTarget(shown,now,kind,siteId=null){')
    s=once(s,'const candidates=q=>kind==="idle"?q.workers.filter(a=>a.mode==="idle"):kind==="build"?q.building:kind.startsWith("stock-")?q.stocks[Number(kind.slice(6))]?.rows??[]:[];',
           '''const candidates=q=>kind==="idle"?q.workers.filter(a=>a.mode==="idle"):kind==="build"?q.building:kind==="site"&&Number.isSafeInteger(siteId)?q.sites.filter(a=>a.id===siteId):kind.startsWith("stock-")?q.stocks[Number(kind.slice(6))]?.rows??[]:[];
 if(kind==="site"){
  const p=candidates(prev)[0],n=candidates(live)[0];
  if(!p||!n||p.kind!==n.kind||JSON.stringify(p.cell)!==JSON.stringify(n.cell))return null;
 }''')
    s=once(s,'const buildingLine=node("div","vc-econ-building"),fundTitle=',
           '''const buildingLine=node("div","vc-econ-building"),siteTitle=node("h3",null,"我方可見設施"),siteList=node("div","vc-econ-sitelist"),siteEmpty=node("p","vc-econ-note","目前未見設施；主城另在戰術地圖顯示。"),fundTitle=''')
    s=once(s,'panel.append(modeTitle,modeGrid,focusRail,buildingLine,fundTitle,market,bankNote,delta,context);',
           'panel.append(modeTitle,modeGrid,focusRail,buildingLine,siteTitle,siteList,siteEmpty,fundTitle,market,bankNote,delta,context);\n const siteRows=new Map();')
    s=once(s,'function go(kind,e){\n  if(!e.isTrusted||!ready()||!sameView())return;\n  const q=focusTarget(getShown(),getCurrent(),kind);if(!q)return;\n  onFocus(q,kind);setOpen(false);\n }',
           '''function go(kind,e,id=null){
  if(!e.isTrusted||!ready()||!sameView())return;
  const q=focusTarget(getShown(),getCurrent(),kind,id);if(!q){text(context,"目標或地圖已更新，未發出任何指令。");return;}
  onFocus(q,kind);setOpen(false);
 }
 function clearSites(){for(const r of siteRows.values())r.row.remove();siteRows.clear();}
 function showSites(list,canFocus){
  const keep=new Set(list.map(s=>s.id));for(const [id,r] of siteRows){if(!keep.has(id)){r.row.remove();siteRows.delete(id);}}
  let at=siteList.firstChild;
  for(const a of list){
   let r=siteRows.get(a.id);
   if(!r){const row=node("div","vc-econ-site-row"),copy=node("div","vc-econ-site-copy"),name=node("strong"),status=node("small"),milestones=node("div","vc-econ-site-milestones"),steps=["I","II","III","IV"].map((s,i)=>{const el=node("span",null,s);el.title="工程階段 "+(i+1);milestones.append(el);return el;}),focus=btn("定位");
    row.dataset.nativeSiteId=String(a.id);copy.append(name,status,milestones);row.append(copy,focus);focus.addEventListener("click",e=>go("site",e,a.id));r={row,name,status,milestones,steps,focus};siteRows.set(a.id,r);
   }
   if(r.row!==at)siteList.insertBefore(r.row,at);at=r.row.nextSibling;
   text(r.name,(SITE[a.kind]??a.kind)+" #"+a.id);const p=sitePhase(a);
   text(r.status,a.done===true?"原生已完成":actualSiteMilestone(a));r.row.dataset.siteState=a.done?"complete":p===null?"unconfirmed-progress":String(p);
   r.milestones.hidden=a.done||p===null;
   // Four labels indicate ordering, not elapsed time or progress percentage.
   r.milestones.setAttribute("aria-label",p===null?"":("原生工程階段 "+(p+1)+"/4"));
   r.steps.forEach((step,i)=>{step.classList.toggle("vc-econ-site-past",p!==null&&i<p);step.classList.toggle("vc-econ-site-now",p!==null&&i===p);});
   r.focus.disabled=!canFocus;r.focus.setAttribute("aria-label","定位"+(SITE[a.kind]??a.kind)+" #"+a.id);
  }
  siteEmpty.hidden=list.length!==0;
 }''')
    # Clear stale session's rows. This also prevents a newly opened UI from preserving
    # outdated same integer IDs across matches.
    s=once(s,'if(!q){lastSession=null;baseBank=null;lastDelta=null;return;}','if(!q){lastSession=null;baseBank=null;lastDelta=null;clearSites();return;}')
    s=once(s,'lastSession=s.session;baseTick=s.tick;baseBank=q.bank;lastDelta=null;setOpen(false);','lastSession=s.session;baseTick=s.tick;baseBank=q.bank;lastDelta=null;clearSites();setOpen(false);')
    s=once(s,'const builds=q.building.map(a=>(SITE[a.kind]??a.kind)+"（"+actualSiteMilestone(a)+"）");\n  text(buildingLine,"已完成 "+q.complete.length+" 幢 · 未完成 "+q.building.length+" 幢"+(builds.length?" ｜ "+builds.join("、"):""));',
           'text(buildingLine,"已完成 "+q.complete.length+" 幢 · 未完成 "+q.building.length+" 幢（僅目前可見）");showSites(q.sites,canFocus);')
    return s

def placement(s):
    s=once(s,'// Pure presentation: only explicit trusted canvas taps initiate probe. Native',
           '''// Receipt correlation is independent from preview legality. An accepted
// routed_input is not sufficient to show a new site; only a new actual visible,
// same-kind, same-cell native row in its matching reply confirms placement.
export function classifyPlacementReceipt(r,s,q){
 if(!r||!q||r.request_id!==q.id||r.session!==q.session||r.snapshot?.session!==q.session||typeof r.accepted!=="boolean")return null;
 if(r.accepted===false)return {tone:"error",label:"原生未接受建造指令 · 請重新選址"};
 const site=r.snapshot.sites?.find(a=>a.owner===q.seat&&a.kind==="barracks"&&!q.ids.includes(a.id)&&eq(a.cell,q.cell)&&typeof a.done==="boolean"&&Array.isArray(a.footprint)&&a.footprint.length===size&&a.footprint.every(cell)&&a.footprint.map(key).sort().join("|")===q.footprint.map(key).sort().join("|"));
 const live=s?.session===q.session&&site&&s.sites?.find(a=>a.id===site.id&&a.owner===q.seat&&a.kind==="barracks"&&eq(a.cell,site.cell));
 if(live&&footprintCurrent(s,q))return {tone:"success",label:site.done?"原生已確認兵營完工":"原生已確認兵營工地 · 請等村民建造",siteId:site.id};
 const native=typeof r.snapshot.hud?.status==="string"?r.snapshot.hud.status.trim().slice(0,90):"";
 return {tone:"neutral",label:native?"原生已收到 · "+native:"原生已收到 · 未確認出現新兵營工地"};
}
// Pure presentation: only explicit trusted canvas taps initiate probe. Native''')
    s=once(s,'zIndex:2,whiteSpace:"nowrap"','zIndex:2,maxWidth:"86%",textAlign:"center",whiteSpace:"normal"')
    s=once(s,'overlay.hidden=true;text.hidden=true;host.append(overlay,text);',
           '''overlay.hidden=true;text.hidden=true;text.setAttribute("role","status");text.setAttribute("aria-live","polite");
 const notice=document.createElement("div");notice.className="vc-placement-receipt-r6";notice.hidden=true;notice.setAttribute("role","status");notice.setAttribute("aria-live","polite");host.append(overlay,text,notice);''')
    s=once(s,'let pending=null,shown=null,intent=null,ready=false,disposed=false;',
           '''let pending=null,shown=null,intent=null,ready=false,disposed=false,receipt=null,noticeSession=null,probeTimer=null,receiptTimer=null;
 function clearProbeTimer(){if(probeTimer!==null){clearTimeout(probeTimer);probeTimer=null;}}
 function resetNotice(){if(receiptTimer!==null){clearTimeout(receiptTimer);receiptTimer=null;}receipt=null;noticeSession=null;notice.hidden=true;delete notice.dataset.siteId;delete notice.dataset.tone;}
 function markNotice(sid,tone,label,siteId=null,ttl=0){if(receiptTimer!==null)clearTimeout(receiptTimer);receiptTimer=null;noticeSession=sid;notice.dataset.tone=tone;notice.textContent=label;notice.hidden=false;if(siteId!==null)notice.dataset.siteId=String(siteId);else delete notice.dataset.siteId;if(ttl>0)receiptTimer=setTimeout(resetNotice,ttl);}
''')
    s=once(s,'function clear(){pending=null;shown=null;intent=null;','function clear(all=true){clearProbeTimer();if(all)resetNotice();pending=null;shown=null;intent=null;')
    s=once(s,'text.textContent=recheck?"位置待確認 · 再點相同位置重新核實":p.legal?"可建造 · 再點相同位置確認":"不可建造 · 請另選位置";',
           '''text.dataset.placementTone=recheck?"neutral":p.legal?"legal":"illegal";text.textContent=recheck?"位置待確認 · 再點相同位置重新核實":p.legal?"原生核准位置 · 再點同格確認建造":"原生未核准位置 · 請另選空地";''')
    s=once(s,'sync(s,nextReady){ready=nextReady;if(!previewScope(s)',
           'sync(s,nextReady){ready=nextReady;if(!s?.active||s.hud?.lifecycle_state!=="battle"||noticeSession!==null&&noticeSession!==s.session)resetNotice();if(!previewScope(s)')
    s=once(s,'pending&&!eq(pending.context,context(s))){clear();return;}',
           'pending&&!eq(pending.context,context(s))){clear(false);return;}')
    s=once(s,'if((shown&&!footprintCurrent(s,shown.preview))||(intent&&!footprintCurrent(s,intent.target))){clear();return;}',
           'if((shown&&!footprintCurrent(s,shown.preview))||(intent&&!footprintCurrent(s,intent.target))){clear(false);return;}')
    s=once(s,'else clear();}\n},','else clear(false);}\n},')
    s=once(s,'if(disposed||!ready||!previewScope(client.snapshot)||blockedWorld(at)||pending)return;',
           'if(disposed||!ready||!previewScope(client.snapshot)||blockedWorld(at)||pending||receipt)return;resetNotice();')
    s=once(s,'pending={id,context:c,at:[...at],previous,wasExpired,atMs:performance.now()};onGesture',
           '''pending={id,context:c,at:[...at],previous,wasExpired,atMs:performance.now()};text.hidden=false;text.dataset.placementTone="neutral";text.textContent="等待原生位置核實 · 尚未付款";
 probeTimer=setTimeout(()=>{if(pending?.id!==id)return;clear(false);markNotice(s.session,"neutral","位置未有回覆 · 請重新點選",null,3200);},10000);onGesture''')
    s=once(s,'reply(r){if(!pending||r?.request_id!==pending.id)return false;const q=pending;pending=null;',
           '''reply(r){if(receipt&&r?.request_id===receipt.id){const q=receipt,result=classifyPlacementReceipt(r,client.snapshot,q);if(result){receipt=null;markNotice(q.session,result.tone,result.label,result.siteId??null,3800);return true;}}
 if(!pending||r?.request_id!==pending.id)return false;const q=pending;pending=null;clearProbeTimer();''')
    s=once(s,'if(!p){clear();text.hidden=false;text.textContent="位置已失效 · 請重新選擇";return true;}',
           'if(!p){clear(false);markNotice(s?.session??q.context.session,"neutral","位置已失效或不可核實 · 請重新選擇",null,3200);return true;}')
    s=once(s,'clear();const id=client.worldTap(q.at);onGesture',
           '''const priorIds=s.sites.filter(a=>a.owner===s.seat&&a.kind==="barracks").map(a=>a.id);
 clear(false);const id=client.worldTap(q.at);receipt={id,session:s.session,seat:s.seat,cell:[...p.cell],footprint:p.footprint.map(c=>[...c]),ids:priorIds};
 markNotice(s.session,"neutral","已確認位置 · 等待原生建造回覆");receiptTimer=setTimeout(()=>{if(receipt?.id!==id)return;receipt=null;markNotice(s.session,"neutral","未取得建造回覆 · 請先查看工地，避免重複付款",null,4300);},10000);onGesture''')
    s=once(s,'overlay.remove();text.remove();','overlay.remove();text.remove();notice.remove();')
    return s

CSS=r'''
/* R6 native site register: focus only and exact milestone labels. */
.vc-econ-sitelist{display:grid;gap:4px;margin-bottom:6px}
.vc-econ-site-row{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:6px;padding:4px 6px;background:linear-gradient(105deg,#162b26,#1f332a);border:1px solid #8c805652;border-left:3px solid #c9a76f}
.vc-econ-site-row[data-site-state="complete"]{border-left-color:#a7c38d}
.vc-econ-site-copy{display:grid;gap:2px;min-width:0}
.vc-econ-site-copy strong{font-size:12px;color:#f4deb3}
.vc-econ-site-copy>small{font-size:10px;color:#cfceba}
.vc-econ-site-milestones{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;margin:2px 0 0}
.vc-econ-site-milestones[hidden]{display:none}
.vc-econ-site-milestones span{text-align:center;color:#a19f89;background:#122420;border:1px solid #71725a;font-size:10px;padding:1px}
.vc-econ-site-milestones .vc-econ-site-past{background:#48513b;color:#dfcfaa}
.vc-econ-site-milestones .vc-econ-site-now{color:#ffe3a7;background:#52402c;border-color:#e0bb78;font-weight:800}
.vc-placement-receipt-r6{position:absolute;z-index:6;left:50%;top:max(82px,calc(env(safe-area-inset-top) + 80px));transform:translateX(-50%);max-width:min(88%,430px);padding:7px 10px;pointer-events:none;color:#eee0bb;background:#15261fe8;border:1px solid #b99a65;box-shadow:0 3px 10px #000a;border-radius:4px;font:700 12px/1.4 system-ui,sans-serif;text-align:center}
.vc-placement-receipt-r6[data-tone="success"]{background:#213b28ed;border-color:#a7c38d;color:#e5f2c9}
.vc-placement-receipt-r6[data-tone="error"]{background:#3a211eed;border-color:#d9a490;color:#ffe0c9}
.vc-placement-receipt-r6[hidden]{display:none}
@media(orientation:portrait){.vc-placement-receipt-r6{top:max(114px,calc(env(safe-area-inset-top) + 108px))}}
'''

def overlay(p):
    p=Path(p)
    return {
        ECON:economy((p/'runtime/compatibility-economy-ledger-r4.mjs').read_text()).encode(),
        PLACEMENT:placement((p/'runtime/authoritative-placement-preview.mjs').read_text()).encode(),
        STYLE:((p/'runtime/compatibility-economy-ledger-r4.css').read_text()+CSS).encode()
    }

def apply(root):
    """Standalone additive output only, does not change any prior file."""
    p=Path(root)
    if (p/'package').is_dir():p=p/'package'
    out=overlay(p)
    out['runtime/compatibility-expansion-r6-strategy-console.mjs']=transform_console((p/'runtime/compatibility-expansion-r5-console.mjs').read_text()).encode()
    for n in out:
        if (p/n).exists():raise ValueError('R6 strategy path exists: '+n)
    for n,b in out.items():(p/n).write_bytes(b)
    return sorted(out)
