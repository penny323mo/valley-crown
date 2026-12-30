/** R45 field command belt. All actual native buttons/handlers remain the
 * existing console nodes. No new action, clone, queue inference or skip. */
import {createR31ContextDeck} from './contextual-command-r31.mjs';
import {selectedCommandContext} from './contextual-command-r30.mjs';
import {captureTraining,trainingRow} from './compatibility-command-desk-r20.mjs';
const integer=Number.isSafeInteger;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const short=s=>String(s??'').replace(/\s+/g,' ').trim().slice(0,20);
const tokenSignature=r=>JSON.stringify([r.token,r.method,r.action,r.label,r.rect,r.display_cost??null]);
const categoryTitle={build:'建造',train:'訓練',economy:'資源'};

/** Existing selection-opening/combat-collapse policy, but explicit
 * production UI stays open after exact native training confirmation. */
export function createR45ContextDeck(base=createR31ContextDeck()){
 let pending=null,last=null;
 function cancel(){pending=null;base.cancel();}
 function reset(){pending=last=null;base.reset();}
 function trackTraining(id,s,row,wall){
  // The existing handler has already sent one native command; do not send
  // another and do not infer a paid order from this call.
  last=null;pending=null;base.trackTraining(id,s,row,wall);
  const t=captureTraining(s,row),ctx=selectedCommandContext(s);
  const role=t&&trainingRow(t.kind,row);
  if(integer(id)&&id>0&&ctx?.kind==='facility'&&ctx.id===t?.site&&role)pending={id,session:s.session,key:ctx.key,facility:t.site,role:role.role,action:row.action};
 }
 function reply(p,live,wall){
  const q=pending;
  const confirmed=base.reply(p,live,wall);
  if(q&&p?.request_id===q.id&&p.session===q.session){
   pending=null;
   if(confirmed)last={...q,nativeSequence:live.sequence,nativeTick:live.tick,exactNativeEnqueue:true};
  }
  return confirmed;
 }
 function observe(s,ready,wall){
  const ctx=ready?selectedCommandContext(s):null;
  if(last&&(!ctx||ctx.key!==last.key||s.session!==last.session))last=null;
  const intent=base.observe(s,ready,wall);
  // R31's native confirmation was real, but do not auto-send deck_close;
  // leave the selected production tray open for another explicit paid tap.
  if(intent?.origin==='r31-native-training-deck-collapse')return null;
  return intent;
 }
 return {cancel,reset,trackTraining,reply,observe,resolve:base.resolve,readLast(s){
  const ctx=selectedCommandContext(s);return last&&ctx?.key===last.key&&s.session===last.session&&s.sequence>=last.nativeSequence?{...last}:null;
 }};
}

/** Token and row set must exactly match the existing native visible
 * controls at both current and displayed state; no speculative action cards. */
export function deriveBelt(shown,live,ready,domRows){
 try{
  const a=ready&&selectedCommandContext(shown),b=ready&&selectedCommandContext(live);
  if(!a||!b||a.key!==b.key||a.kind!==b.kind||shown.session!==live.session||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>8||shown.hud.pending||live.hud.pending||shown.hud.rally===true||live.hud.rally===true||shown.hud.deck_category!==live.hud.deck_category||!Array.isArray(domRows))return null;
  const rows=shown.hud.commands,now=live.hud.commands;
  if(rows.length!==now.length||rows.length!==domRows.length||rows.length!==new Set(rows.map(r=>r.token)).size||rows.length<5||rows.length>10||new Set(domRows.map(r=>r.token)).size!==domRows.length)return null;
  const actions=[],nav=[];
  for(const row of domRows){
   const x=rows.filter(r=>r.token===row.token),y=now.filter(r=>r.token===row.token);
   if(x.length!==1||y.length!==1||tokenSignature(x[0])!==tokenSignature(y[0])||!row.token||!row.label||row.label!==x[0].label||row.method!==x[0].method||row.action!==x[0].action)return null;
   if(row.rail==='action'&&['command','grand_slot'].includes(row.method))actions.push(row);
   else if(row.rail==='nav'&&(row.method==='set_deck_category'||row.method==='presentation_control'&&['deck_close','deck_prev','deck_next'].includes(row.action)))nav.push(row);
   else return null;
  }
  if(!actions.length||actions.length>4||nav.length<4||nav.length>6||nav.filter(r=>r.action==='deck_close'&&r.method==='presentation_control').length!==1||nav.filter(r=>r.method==='set_deck_category').length!==3||new Set(nav.filter(r=>r.method==='set_deck_category').map(r=>r.action)).size!==3||!nav.filter(r=>r.method==='set_deck_category').every(r=>Object.hasOwn(categoryTitle,r.action)))return null;
  const category=categoryTitle[shown.hud.deck_category]??null;
  return {key:a.key,title:a.title,context:a.kind,facility:a.kind==='facility'?a.id:null,category,actions:actions.length,nav:nav.length,signature:JSON.stringify(domRows.map(r=>[r.rail,r.token,r.action,r.method,r.label])),actualNativeCardsOnly:true};
 }catch{return null;}
}
const finiteRect=r=>r&&[r.left,r.top,r.right,r.bottom,r.width,r.height].every(Number.isFinite)&&r.width>0&&r.height>0;
const contains=(a,b)=>b.left>=a.left-.5&&b.top>=a.top-.5&&b.right<=a.right+.5&&b.bottom<=a.bottom+.5;
const overlaps=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
export function beltAdmission(plan,width){
 // Reserve true 44 px nav targets and 70 px minimum readable action slots
 // plus separators and 12 px outer padding. No hidden extra control.
 return !!plan&&Number.isFinite(width)&&width>=Math.max(plan.nav*44+(plan.nav-1)*2,plan.actions*70+(plan.actions-1)*3)+12;
}
export function auditBeltLayout({host,bottom,deck,header,controls,hit,portrait}){
 if(![host,bottom,deck,header].every(finiteRect)||!contains(host,bottom)||!contains(bottom,deck)||!contains(deck,header)||deck.height>host.height*(portrait?.40:.48)||!Array.isArray(controls)||!controls.length)return false;
 const rects=[];
 for(const c of controls){
  const r=c.rect;
  if(!finiteRect(r)||r.width<44||r.height<44||!contains(deck,r)||overlaps(header,r)||!c.fits||rects.some(x=>overlaps(x,r)))return false;
  if(!hit(c,r.left+r.width/2,r.top+r.height/2))return false;
  rects.push(r);
 }
 return true;
}

const CSS=`
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-deck.vc-field-grouped{
 display:flex!important;flex-direction:column!important;gap:3px!important;min-height:0!important;height:auto!important;max-height:none!important;padding:5px!important;box-sizing:border-box!important;overflow:visible!important;
 background:linear-gradient(180deg,#9d81504d 0 2px,transparent 2px),repeating-linear-gradient(95deg,#d5b8860a 0 1px,transparent 1px 5px),linear-gradient(160deg,#504536,#252e27 34%,#101e1b 90%)!important;border:1px solid #a78b59!important;box-shadow:inset 0 0 0 1px #151b16,inset 0 0 0 3px #af945337,0 4px 9px #0009!important;border-radius:0!important;
}
.vc-battle .vc-r45-deck-head{display:flex;align-items:center;justify-content:space-between;gap:5px;min-width:0;font:750 11px/1.15 system-ui,-apple-system,"PingFang TC",sans-serif;color:#eddeb8;pointer-events:none;padding:2px 3px 3px;border-bottom:1px solid #8a7749}
.vc-battle .vc-r45-deck-head svg{width:16px;height:16px;flex:0 0 16px;fill:none;stroke:#e7c77f;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.vc-battle .vc-r45-deck-head strong{min-width:0;flex:1;white-space:normal;font-weight:850;overflow-wrap:anywhere}
.vc-battle .vc-r45-deck-head small{color:#c7d9ba;font-size:10px;text-align:end;white-space:normal;max-width:45%;overflow-wrap:anywhere}
.vc-battle .vc-r45-deck-head[hidden]{display:none!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-deck.vc-field-grouped .vc-cmds{
 display:grid!important;grid-template-columns:minmax(0,1fr)!important;grid-template-rows:auto auto!important;gap:3px!important;align-items:stretch!important;min-width:0!important;grid-auto-flow:row!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-deck.vc-field-grouped :is(.vc-field-nav-rail,.vc-field-action-rail){border:0!important;padding:0!important;max-width:none!important;min-width:0!important;width:auto!important;background:none!important;box-shadow:none!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-rail{grid-row:1!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-rail{grid-row:2!important}
.vc-battle.vc-command-r2.vc-premium-current[data-r45-command-belt=active] .vc-field-rail-caption,.vc-battle.vc-command-r2.vc-premium-current[data-r45-command-belt=active] .vc-deck.vc-field-grouped .vc-deck-caption{display:none!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons{
 display:grid!important;grid-template-columns:repeat(var(--vc45-actions),minmax(70px,1fr))!important;gap:3px!important;align-items:stretch!important;min-width:0!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons{
 display:grid!important;grid-template-columns:repeat(var(--vc45-nav),minmax(44px,1fr))!important;gap:2px!important;align-items:stretch!important;min-width:0!important;padding-top:2px!important;border-top:1px solid #9e80564d;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd{
 display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:2px!important;min-width:44px!important;min-height:60px!important;height:auto!important;max-height:none!important;max-width:none!important;box-sizing:border-box!important;padding:3px!important;overflow:visible!important;
 border-radius:0!important;border:1px solid #ae935c!important;background:radial-gradient(ellipse at 50% 10%,#6a694a,#2f4237 54%,#192921 100%)!important;box-shadow:inset 0 0 0 1px #151f18,inset 0 2px #ead0a144,0 2px 2px #0f1812!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd>:is(.vc-real-command-portrait,svg){
 flex:none!important;display:block!important;width:37px!important;height:36px!important;max-width:100%!important;object-fit:contain!important;filter:drop-shadow(0 2px 2px #0d160e88)!important;pointer-events:none;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd>.vc-label{
 font:800 11px/1.15 system-ui,-apple-system,"PingFang TC",sans-serif!important;color:#f6e7be!important;text-shadow:0 1px #070f0b!important;background:none!important;border:0!important;padding:0!important;min-width:0!important;max-width:100%!important;white-space:normal!important;overflow-wrap:anywhere!important;text-align:center!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd>.vc-command-price:not([hidden]){
 display:flex!important;flex-wrap:wrap!important;justify-content:center!important;align-items:center!important;gap:1px 3px!important;min-width:0!important;max-width:100%!important;font-size:10px!important;line-height:1.12!important
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd>:is(.vc-production-role-r12,.vc-native-budget-r8,.vc-r18-payment){
 position:static!important;max-width:100%!important;min-width:0!important;font-size:9px!important;line-height:1.1!important;white-space:normal!important;overflow-wrap:anywhere!important;text-align:center!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd[data-funding-r8=short]{border-color:#bb8b6e!important;background:radial-gradient(ellipse at 50% 15%,#71503e,#382b25 65%,#211c17)!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd[data-funding-r8=funded]{border-top:2px solid #b7c48a!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons>button{
 display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:1px!important;min-width:44px!important;min-height:44px!important;height:auto!important;max-width:none!important;box-sizing:border-box!important;padding:2px!important;margin:0!important;overflow:visible!important;border-radius:0!important;background:linear-gradient(180deg,#504b3a,#292f25)!important;box-shadow:inset 0 1px #d4bb7840!important;font-size:10px!important;line-height:1.1!important;color:#e4d6b3!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons>button>:is(svg,.vc-real-command-portrait){width:18px!important;height:18px!important;object-fit:contain!important;flex:none!important;pointer-events:none}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons>.vc-cmd>.vc-label{font-size:10px!important;line-height:1.1!important;white-space:normal!important;overflow-wrap:anywhere!important;max-width:100%!important;text-align:center!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons>button[aria-pressed=true]{border-color:#e9cc86!important;background:linear-gradient(180deg,#8c784e,#473b23)!important;color:#fff0c4!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-nav-buttons>.vc-native-deck-toggle:after{font-size:9px!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-deck button:focus-visible{outline:2px solid #ffe2a3!important;outline-offset:-2px!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-deck button[data-native-press=true]{filter:brightness(1.2)!important;box-shadow:inset 0 2px 5px #0008,inset 0 0 0 2px #e6cc82!important}
@media(orientation:landscape) and (max-height:440px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r30-contextual-command.vc-r26-command-dais.vc-r23-instrument[data-r45-command-belt=active] .vc-field-action-buttons>.vc-cmd>:is(.vc-real-command-portrait,svg){width:30px!important;height:29px!important}
}
`;
function visible(e){return !e.hidden&&e.getClientRects().length>0&&getComputedStyle(e).visibility==='visible'&&getComputedStyle(e).display!=='none';}
export function mountCommandBelt({host,bottom,deck,cmds,svg,busy=()=>false,readLast=()=>null}){
 const head=document.createElement('div'),title=document.createElement('strong'),meta=document.createElement('small'),style=document.createElement('style');
 head.className='vc-r45-deck-head';head.hidden=true;head.append(svg('command'),title,meta);deck.insertBefore(head,cmds);style.textContent=CSS;host.append(style);
 let key='',contentKey='',active=false;
 const attrs=()=>[...deck.querySelectorAll('.vc-field-action-buttons>button,.vc-field-nav-buttons>button')].filter(b=>!b.hidden).map(b=>({b,rail:b.parentElement.classList.contains('vc-field-action-buttons')?'action':'nav',token:b.dataset.actualToken,method:b.dataset.actualMethod,action:b.dataset.actualAction,label:b.getAttribute('aria-label')}));
 function clear(){active=false;head.hidden=true;delete host.dataset.r45CommandBelt;delete head.dataset.r45Context;delete head.dataset.r45LastEnqueue;deck.style.removeProperty('--vc45-actions');deck.style.removeProperty('--vc45-nav');}
 function reset(){clear();key='';contentKey='';}
 function fallback(){clear();host.dataset.r45CommandBelt='fallback';}
 function check(rows){
  const H=host.getBoundingClientRect(),B=bottom.getBoundingClientRect(),D=deck.getBoundingClientRect(),T=head.getBoundingClientRect();
  if(rows.some(x=>!visible(x.b)))return false;
  return auditBeltLayout({host:H,bottom:B,deck:D,header:T,portrait:H.width<H.height,controls:rows.map(x=>({b:x.b,rect:x.b.getBoundingClientRect(),fits:x.b.scrollWidth<=x.b.clientWidth+2&&x.b.scrollHeight<=x.b.clientHeight+2})),hit:(c,x,y)=>{const h=host.ownerDocument.elementFromPoint(x,y);return h===c.b||!!h&&c.b.contains(h);}});
 }
 return {
  sync(shown,live,ready){
   if(!ready||host.hidden||deck.hidden||!deck.classList.contains('vc-field-grouped')){if(!busy())reset();return;}
   if(busy())return;
   const rows=attrs(),p=deriveBelt(shown,live,ready,rows);
   if(!p){reset();return;}
   const H=host.getBoundingClientRect(),D=deck.getBoundingClientRect(),k=JSON.stringify([Math.round(H.width),Math.round(H.height),p.key,p.signature,p.category]);
   const q=readLast(shown),label=p.category?p.title+' · '+p.category:p.title,info=q?'上次排入 '+short(q.role):p.actions+' 項指令';
   const ck=JSON.stringify([rows.map(r=>r.b.textContent),Math.round(D.width),p.title,p.category,info]);
   if(k===key){if(!active||ck===contentKey)return;contentKey=ck;title.textContent=label;meta.textContent=info;if(q)head.dataset.r45LastEnqueue=String(q.id);else delete head.dataset.r45LastEnqueue;if(!check(rows))fallback();return;}
   key=k;contentKey=ck;
   if(!beltAdmission(p,D.width)){fallback();return;}
   title.textContent=label;meta.textContent=info;head.dataset.r45Context=p.key;if(q)head.dataset.r45LastEnqueue=String(q.id);else delete head.dataset.r45LastEnqueue;
   deck.style.setProperty('--vc45-actions',String(p.actions));deck.style.setProperty('--vc45-nav',String(p.nav));host.dataset.r45CommandBelt='active';head.hidden=false;active=true;
   // One synchronous bounded measurement on context/layout changes; if
   // any control overlaps/clips or cannot actually be hit, restore baseline.
   if(!check(rows))fallback();
  },reset,dispose(){reset();head.remove();style.remove();}
 };
}
