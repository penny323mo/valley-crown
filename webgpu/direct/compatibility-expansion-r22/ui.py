"""R22 tactical citadel HUD and three compact dispatch tabs.
Only presentation/readouts of authoritative displayed native state; no paid commands or input routes modified.
"""
from pathlib import Path
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R22 UI anchor {s.count(a)} {a[:90]}')
    return s.replace(a,b,1)
HUD=r'''
// The displayed native HUD is sole authority. Exact status strings report only
// the latest native event; they are not a running timer, queue or completion.
export function tacticalAge(s,ready){
 if(!ready||s?.active!==true||!Number.isSafeInteger(s.tick)||s.tick<0||![1,2,3].includes(s.hud?.age))return null;
 const n=s.hud.age,age=["","I","II","III"][n],label=["","建國","軍備","行會"][n];
 const h=s.hud,rows=Array.isArray(h.commands)?h.commands:[],exact=(a)=>rows.filter(r=>r.action===a&&["command","grand_slot"].includes(r.method)&&typeof r.token==="string"&&r.token&&rows.filter(x=>x.token===r.token).length===1).length===1;
 let state="plain",caption="時代 "+age;
 if(h.status==="時代II研發中。"&&n===1){state="reported";caption="回報：研發中";}
 else if(h.status==="行會研發中。"&&n===2){state="reported";caption="回報：行會研發";}
 else if(n===1&&exact("grand_age")||n===2&&exact("grand_guild")){state="exposed";caption="可見研發指令";}
 return {age,label,number:n,state,caption,tick:s.tick};
}
const HUD_CSS=`
/* A carved brass/iron battle instrument instead of separated consumer cards.
   Existing native buttons retain their exact dimensions, labels and hitboxes. */
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22 :is(.vc-map,.vc-inspector:not(.vc-empty-inspector),.vc-deck,.vc-resources,.vc-phase,.vc-economy-toggle,.vc-lifetop>.vc-life-action){
 border-color:#c2a269!important;border-radius:1px!important;
 background:repeating-linear-gradient(116deg,#f2d19709 0px,#f2d19709 1px,transparent 1px,transparent 8px),linear-gradient(145deg,#3b4940,#202e29 38%,#17221f 80%,#302d22)!important;
 box-shadow:0 4px 9px #10110ed0,inset 0 0 0 1px #111a17,inset 0 0 0 2px #8b704355,inset 0 2px #d4b47766!important;
}
.vc-battle.vc-citadel-r22 .vc-resource{border-right:1px solid #9c844e65;position:relative}
.vc-battle.vc-citadel-r22 .vc-resource strong{font-family:Georgia,"Noto Serif HK",serif;font-weight:800;color:#f8eaca;text-shadow:0 1px #0c120a;letter-spacing:.025em}
.vc-battle.vc-citadel-r22 .vc-resource small{color:#d5c7a6;font-weight:650}
.vc-battle.vc-citadel-r22 .vc-r9-cargo{color:#b7c7bb;font-size:9px}
.vc-battle.vc-citadel-r22 .vc-resource:nth-child(1) svg{stroke:#f5d697!important}
.vc-battle.vc-citadel-r22 .vc-resource:nth-child(2) svg{stroke:#b7d7a0!important}
.vc-battle.vc-citadel-r22 .vc-resource:nth-child(3) svg{stroke:#b7d6e5!important}
.vc-battle.vc-citadel-r22 .vc-phase strong{font:800 14px/1.15 Georgia,"Noto Serif HK",serif;letter-spacing:.035em;color:#ecd19c}
.vc-battle.vc-citadel-r22 .vc-phase small{color:#c7c5ad!important;font-variant-numeric:tabular-nums}
.vc-battle.vc-citadel-r22 .vc-phase[data-r22-age-signal=exposed]{outline:2px solid #e2bd65;outline-offset:-3px}
.vc-battle.vc-citadel-r22 .vc-phase[data-r22-age-signal=reported]{border-left:3px solid #95ba95!important}
.vc-battle.vc-citadel-r22 .vc-map canvas{border:1px solid #ad9463;box-shadow:0 0 0 2px #162220}
.vc-battle.vc-citadel-r22 .vc-inspect-text>strong{font-family:Georgia,"Noto Serif HK",serif;letter-spacing:.04em}
.vc-battle.vc-citadel-r22 .vc-inspector:not(.vc-empty-inspector) .vc-selection-portrait{box-shadow:inset 0 0 0 1px #d1b177;border:1px solid #b89c6d}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22 .vc-cmd{
 border-radius:1px!important;border-color:#a78c54!important;
 background:radial-gradient(ellipse at 50% 12%,#64766b 0%,#344940 46%,#172724 85%)!important;
 box-shadow:inset 0 0 0 1px #1b211c,inset 0 1px #b4a47380,0 2px 3px #0008!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22 .vc-cmd[data-funding-r8=short]{
 border-color:#bf8068!important;background:radial-gradient(ellipse at 50% 12%,#775d46,#3e302c 55%,#211e1a)!important
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22 .vc-cmd[data-funding-r8=funded]{border-top:2px solid #b4ce8b!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22 .vc-cmd[aria-pressed=true]{
 background:linear-gradient(#75684a,#463a26)!important;box-shadow:inset 0 0 0 1px #e5c886!important;color:#fff2c2
}
.vc-battle.vc-citadel-r22 .vc-cmd>.vc-label{color:#f5e8c8;font-weight:700}
.vc-battle.vc-citadel-r22 :is(.vc-native-deck-toggle,.vc-economy-toggle,.vc-phase,.vc-life-action):focus-visible{outline:2px solid #fff0ab;outline-offset:1px}
@media(max-width:760px) and (orientation:landscape){.vc-battle.vc-citadel-r22 .vc-phase strong{font-size:12px}}
`;
export function mountCitadelHUD(host,phase,age,timer){
 const style=document.createElement("style");style.textContent=HUD_CSS;host.classList.add("vc-citadel-r22");host.append(style);
 const text=(e,v)=>{if(e.textContent!==v)e.textContent=v};
 return {sync(s,ready){const p=tacticalAge(s,ready);
  if(!p){delete phase.dataset.r22AgeSignal;text(age,"時代 —");text(timer,"戰況 —");return;}
  phase.dataset.r22AgeSignal=p.state;phase.dataset.r22NativeAge=String(p.number);
  text(age,p.age+" · "+p.label);text(timer,p.state==="plain"?"戰況 "+p.tick:p.caption);
  phase.setAttribute("aria-label","時代 "+p.age+"；"+p.caption+"；原生戰況 "+p.tick+"；點查看發展路線");
 },dispose(){style.remove();host.classList.remove("vc-citadel-r22");}};
}
'''
TABS=r'''
// The tabs rearrange read-only sections only. Current owned visible selected
// facility can choose the initial tab, but never displace an already-open tab.
export function dispatchInitialTab(s){
 if(!s?.active||s.hud?.lifecycle_state!=="battle"||s.hud.pending||!Array.isArray(s.hud.selected)||!Array.isArray(s.sites))return "tech";
 const sel=s.hud.selected;
 if(sel.length!==0||!Number.isSafeInteger(s.hud.facility))return "tech";
 const rows=s.sites.filter(a=>a.id===s.hud.facility&&a.owner===s.seat&&a.selected===true&&visible(s,a));
 if(rows.length!==1)return "tech";
 const kind=rows[0].kind;
 return ["barracks","stable","siege_workshop","range"].includes(kind)?"industry":"tech";
}
'''
CSS=r'''
.vc-battle.vc-citadel-r22 .vc-economy-ledger[data-role="dispatch-rail"]{
 border:1px solid #be9f69;border-radius:1px;border-left:2px solid #d3b57e;background:repeating-linear-gradient(113deg,#dec38d07 0px,#dec38d07 1px,transparent 1px,transparent 10px),linear-gradient(165deg,#3a473d,#1a2b24 50%,#17231e);box-shadow:-4px 4px 16px #000a,inset 0 0 0 2px #94794a40;
}
.vc-r22-dispatch-nav{position:sticky;top:48px;z-index:1;display:grid;grid-template-columns:repeat(3,minmax(44px,1fr));gap:2px;padding:3px 0 4px;background:#24352e;border-bottom:1px solid #c4a66f}
.vc-r22-dispatch-tab{min-width:44px;min-height:44px;padding:1px 2px;border:1px solid #9c895a;border-radius:1px;background:linear-gradient(#354b3b,#26382d);color:#e2d4b2;font:700 12px/1.15 system-ui;touch-action:manipulation}
.vc-r22-dispatch-tab[aria-selected=true]{border-color:#e4c583;color:#fff2ce;background:linear-gradient(#736243,#4c402d);box-shadow:inset 0 1px #e7c9868c}
.vc-r22-dispatch-tab:focus-visible{outline:2px solid #fff2b0;outline-offset:-3px}
.vc-r22-dispatch-page[hidden]{display:none!important}.vc-r22-dispatch-page{min-width:0}
.vc-battle.vc-citadel-r22 .vc-r22-dispatch-page .vc-r20-tech{margin:4px 0;border:0;border-top:1px solid #bda06a55;background:none;padding:4px 0}
.vc-battle.vc-citadel-r22 .vc-r22-dispatch-page .vc-r21-goal-card{border-radius:0;border-left:2px solid #d7b676;background:linear-gradient(100deg,#4b4230,#27372b)}
.vc-r22-dispatch-page .vc-r21-budget-track{height:8px;border-radius:0}
.vc-r22-dispatch-page .vc-r20-stage{border-radius:0}
'''
def transform_console(s):
    s=once(s,'import {mountEconomyLedger,selectedCargoLabel} from "./compatibility-economy-ledger-r21.mjs";','import {mountEconomyLedger,selectedCargoLabel} from "./compatibility-economy-ledger-r22.mjs";\nimport {mountCitadelHUD} from "./compatibility-citadel-hud-r22.mjs";')
    s=once(s,'const lifetop=make("div","vc-lifetop");top.append(resources,phase,make("div","vc-top-spacer"),lifetop);host.append(top);','const lifetop=make("div","vc-lifetop");top.append(resources,phase,make("div","vc-top-spacer"),lifetop);host.append(top);\n const citadel=mountCitadelHUD(host,phase,age,timer);')
    s=once(s,'updateReserveRail(s,renderReady(),vals,cargoVals);setStableText(age,"時代 "+s.hud.age);setStableText(timer,"戰況 "+s.tick);','updateReserveRail(s,renderReady(),vals,cargoVals);citadel.sync(s,renderReady());')
    dispose_prefix='dispose(){keepAid.dispose();' if 'dispose(){keepAid.dispose();productionHandoff.dispose();construction.dispose();' in s else 'dispose(){'
    s=once(s,dispose_prefix+'productionHandoff.dispose();construction.dispose();',dispose_prefix+'citadel.dispose();productionHandoff.dispose();construction.dispose();')
    return s
def transform_economy(s):
    s=once(s,'export function mountEconomyLedger(',TABS+'\nexport function mountEconomyLedger(')
    s=once(s,'  panel.append(tech,buildingLine,siteTitle,siteList,siteEmpty);','''  const dispatchNav=node("div","vc-r22-dispatch-nav"),tabPages={},tabButtons={};
  dispatchNav.setAttribute("role","tablist");dispatchNav.setAttribute("aria-label","王國管理");
  for(const [k,title] of [["tech","進階"],["industry","軍備"],["workers","民生"]]){
    const b=btn(title,"vc-r22-dispatch-tab"),p=node("div","vc-r22-dispatch-page");
    b.id="vc-r22-dispatch-tab-"+k;p.id="vc-r22-dispatch-page-"+k;
    b.setAttribute("role","tab");b.setAttribute("aria-controls",p.id);p.setAttribute("role","tabpanel");p.setAttribute("aria-labelledby",b.id);
    tabButtons[k]=b;tabPages[k]=p;dispatchNav.append(b);bindRailPress(b,()=>selectDispatch(k));
  }
  function selectDispatch(k){
   if(!Object.hasOwn(tabPages,k))k="tech";panel.dataset.r22DispatchTab=k;
   for(const [name,b] of Object.entries(tabButtons)){b.setAttribute("aria-selected",String(name===k));tabPages[name].hidden=name!==k;}
   panel.scrollTop=0;
  }
  tabPages.tech.append(tech);tabPages.industry.append(buildingLine,siteTitle,siteList,siteEmpty);
  panel.append(dispatchNav,tabPages.tech,tabPages.industry,tabPages.workers);selectDispatch("tech");''')
    s=once(s,' panel.append(support);',' tabPages.workers.append(support);')
    s=once(s,'if(open){support.open=false;panel.scrollTop=0;techKey="";paintTech(getShown());}','if(open){support.open=true;selectDispatch(dispatchInitialTab(getShown()));techKey="";paintTech(getShown());}')
    s=once(s,'const RAIL_CSS=`','const RAIL_CSS=`\n'+CSS)
    return s
def overlay(p):
    r=Path(p)/'runtime'
    return {'runtime/compatibility-economy-ledger-r22.mjs':transform_economy((r/'compatibility-economy-ledger-r21.mjs').read_text()).encode(),
            'runtime/compatibility-citadel-hud-r22.mjs':HUD.encode()}
