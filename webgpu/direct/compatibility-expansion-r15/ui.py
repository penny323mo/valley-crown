"""R15 native lifecycle presentation and mobile group command readability.

All actions, labels, tokens, signatures, dispatch handlers and receipts remain
the original native controls. UI distinguishes pending confirmations/saving
from completed state; it never claims persistence from button presses.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R15 UI anchor {s.count(a)}: {a[:110]}")
    return s.replace(a,b,1)

def transform_html(s):
    a='<link rel="stylesheet" href="runtime/compatibility-compact-deck-r14.css">'
    return once(s,a,a+'\n<link rel="stylesheet" href="runtime/compatibility-lifecycle-r15.css">')

def transform_console(s):
    s=once(s,'const lifeNames={battle:"戰場",paused:"暫停",confirm:"確認操作",saving:"儲存中",match_menu:"對局選單",map:"戰術地圖",debrief:"戰局結果",orientation:"畫面方向",inactive:"未有對局"};',
      '''const lifeNames={battle:"戰場",paused:"戰局已暫停",confirm:"確認操作",saving:"儲存中",match_menu:"對局選單",map:"戰術地圖",debrief:"戰局結果",orientation:"畫面方向",inactive:"未有對局"};
 const lifeKicker=make("div","vc-life-kicker-r15"),lifeContext=make("div","vc-life-context-r15"),lifeNote=make("p","vc-life-note-r15");
 lifeTitle.id="vc-life-title-r15";lifeModal.setAttribute("role","dialog");lifeModal.setAttribute("aria-modal","true");lifeModal.setAttribute("aria-labelledby",lifeTitle.id);
 lifeCard.prepend(lifeKicker);lifeDetail.before(lifeContext);lifeButtons.after(lifeNote);lifeNote.setAttribute("aria-live","polite");
 function nativeLifePresentation(s,rows,state){
   const actions=new Set(rows.map(c=>c.action));
   const pendingSave=state==="confirm"&&actions.has("confirm_save")&&!actions.has("confirm_title");
   const pendingTitle=state==="confirm"&&actions.has("confirm_title")&&!actions.has("confirm_save");
   const title=pendingSave?"確認儲存此戰局":pendingTitle?"確認返回主選單":lifeNames[state]||"遊戲狀態";
   const notes={
     paused:"暫停期間可使用下方目前可用的對局指令。",
     saving:"正在等待遊戲回應；尚未確認儲存完成，請勿關閉畫面。",
     confirm:pendingSave?"確認後由遊戲處理儲存，按鈕本身不代表已完成。":pendingTitle?"返回前請確認原生提示；未有儲存完成證據。":"請先閱讀上方遊戲提示，再選擇操作。",
     map:"地圖僅顯示已探索地形及目前可見資料。",
   };
   const bank=Array.isArray(s.hud?.bank)&&s.hud.bank.length===3&&s.hud.bank.every(Number.isFinite)?s.hud.bank:null;
   const age=Number.isFinite(s.hud?.age)?"時代 "+s.hud.age:"";
   const tick=Number.isFinite(s.tick)?"戰況 "+s.tick:"";
   return {title,note:notes[state]??"",context:[age,tick,bank?"糧 "+bank[0]+" · 木 "+bank[1]+" · 鐵 "+bank[2]:""].filter(Boolean).join("   ·   "),kind:pendingSave?"save":pendingTitle?"title":state};
 }''')
    s=once(s,'lifeTitle.textContent=lifeNames[state]||"遊戲狀態";lifeDetail.textContent=s.hud.lifecycle_label||"";lifeMap.hidden=lifeLegend.hidden=mapCoverage.hidden=state!=="map";',
      '''const p=nativeLifePresentation(s,rows,state);
  setStableText(lifeTitle,p.title);setStableText(lifeKicker,"霧谷王旗  /  對局");setStableText(lifeContext,p.context);setStableText(lifeNote,p.note);
  lifeContext.hidden=!p.context||state==="map";lifeNote.hidden=!p.note;
  setStableAttr(lifeModal,"data-native-lifecycle-state",state);setStableAttr(lifeModal,"data-native-lifecycle-kind",p.kind);
  setStableText(lifeDetail,s.hud.lifecycle_label||"");lifeDetail.hidden=!lifeDetail.textContent;
  lifeMap.hidden=lifeLegend.hidden=mapCoverage.hidden=state!=="map";''')
    # Original native token, label and trusted handler remain untouched.
    # Mark multi-selected group using native selectedCurrent rows, no new commands.
    s=once(s,'squad.hidden=group.size===0;detail.classList.toggle("vc-squad-summary",group.size>0);',
      '''squad.hidden=group.size===0;detail.classList.toggle("vc-squad-summary",group.size>0);
  host.classList.toggle("vc-native-squad-r15",view.rows.length>1&&group.size>0);
  if(group.size>0){setStableAttr(squad,"aria-label","目前已選 "+view.rows.length+" 個單位");setStableAttr(squad,"data-native-selected-total",String(view.rows.length));}else{squad.removeAttribute("data-native-selected-total");squad.removeAttribute("aria-label");}''')
    return s

CSS=r"""
/* Presented lifecycle state follows the exact native snapshot; no action
   becomes available solely because of CSS or UI presentation. */
.vc-command-r2.vc-premium-current .vc-life-modal{
 z-index:35;box-sizing:border-box;padding:max(6px,env(safe-area-inset-top)) max(6px,env(safe-area-inset-right)) max(6px,env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));
 grid-template:minmax(0,1fr)/minmax(0,1fr);background:radial-gradient(ellipse at center,#1524249f,#07100ce0);
}
.vc-command-r2.vc-premium-current .vc-life-modal[hidden]{display:none!important}
.vc-command-r2.vc-premium-current .vc-life-card{
 width:min(452px,100%);min-height:0;max-height:100%;box-sizing:border-box;overflow:auto;overscroll-behavior:contain;
 padding:18px 22px;text-align:start;display:flex;flex-direction:column;gap:10px;
 border:1px solid #c6ab75!important;border-radius:8px!important;
 background:linear-gradient(145deg,#31413c,#172523 58%,#101918)!important;
 box-shadow:inset 0 0 0 3px #152622,0 16px 60px #000a!important;
}
.vc-command-r2.vc-premium-current .vc-life-card h2{font-size:clamp(19px,3vw,24px);margin:0;color:#f5e2b5!important;letter-spacing:.045em}
.vc-command-r2.vc-premium-current .vc-life-card p{margin:0;line-height:1.4;overflow-wrap:anywhere}
.vc-command-r2.vc-premium-current .vc-life-kicker-r15{font-size:10px;letter-spacing:.15em;color:#d4b47c;font-weight:800}
.vc-command-r2.vc-premium-current .vc-life-context-r15{font-size:11px;line-height:1.35;color:#f1d8a0;background:#0e1a17a6;border:1px solid #ac936555;padding:7px 9px;border-radius:3px;font-variant-numeric:tabular-nums}
.vc-command-r2.vc-premium-current .vc-life-note-r15{font-size:12px;color:#dbcfa8!important}
.vc-command-r2.vc-premium-current .vc-life-card [hidden]{display:none!important}
.vc-command-r2.vc-premium-current .vc-life-card .vc-life-buttons{
 display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;align-items:stretch
}
.vc-command-r2.vc-premium-current .vc-life-card .vc-life-action{
 min-height:48px;min-width:44px;width:100%;font-size:14px!important;letter-spacing:.02em;white-space:normal;overflow-wrap:anywhere;
 padding:8px 7px!important;display:grid;place-items:center;text-align:center;line-height:1.2;
 border-radius:4px!important;
}
.vc-command-r2.vc-premium-current .vc-life-card [data-actual-lifecycle-action="resume"]{
 grid-column:1/-1;order:-2
}
.vc-command-r2.vc-premium-current .vc-life-card :is([data-actual-lifecycle-action="resume"],[data-actual-lifecycle-action="confirm_save"]){
 background:linear-gradient(170deg,#d2ad64,#8b6137)!important;color:#21180e!important;border-color:#ffdf9a!important;font-weight:900;box-shadow:inset 0 1px #ffefb9a8,0 3px 6px #0006!important;
}
.vc-command-r2.vc-premium-current .vc-life-card :is([data-actual-lifecycle-action="request_title"],[data-actual-lifecycle-action="confirm_title"]){
 color:#ffd8c3!important;background:linear-gradient(165deg,#653e33,#2b1b19)!important;border-color:#c27b5a!important;
}
.vc-command-r2.vc-premium-current .vc-life-card :is([data-actual-lifecycle-action="cancel_save"],[data-actual-lifecycle-action="cancel_title"]){order:-1}
.vc-command-r2.vc-premium-current .vc-life-modal[data-native-lifecycle-state="saving"] .vc-life-buttons:empty{display:none}
.vc-command-r2.vc-premium-current .vc-life-modal[data-native-lifecycle-state="saving"] .vc-life-context-r15{border-left:3px solid #cca66c}
.vc-command-r2.vc-premium-current .vc-life-modal[data-native-lifecycle-state="map"] .vc-life-card{align-items:center;text-align:center}
.vc-command-r2.vc-premium-current .vc-life-modal[data-native-lifecycle-state="map"] .vc-life-buttons{width:100%}
.vc-command-r2.vc-premium-current .vc-life-card .vc-life-action:disabled{opacity:.45!important}
@media(max-height:390px){.vc-command-r2.vc-premium-current .vc-life-card{padding:11px 14px;gap:7px}}
@media(max-height:305px){.vc-command-r2.vc-premium-current .vc-life-card{gap:5px;padding:8px 10px}.vc-command-r2.vc-premium-current .vc-life-card h2{font-size:18px}.vc-command-r2.vc-premium-current .vc-life-card .vc-life-action{min-height:44px;font-size:12px!important}.vc-command-r2.vc-premium-current .vc-life-kicker-r15{display:none}}
/* Native selected multi-unit group: distinct chips and wider inspect surface.
   Neither a chip nor the count is an invented button; actual world gesture,
   native box selection, and all command tokens retain their handlers. */
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-inspector{border-color:#b3aa76!important;box-shadow:inset 0 0 0 1px #87ad8b55,0 3px 10px #0008!important}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-register{display:flex;flex-wrap:wrap;gap:3px}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-chip{min-width:28px;display:flex;gap:3px;align-items:center;justify-content:center;padding:3px 4px!important;background:#152b26!important;border:1px solid #b4c19a99!important;border-radius:3px;color:#f0e4b5;font-size:11px}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-chip svg{width:15px;height:15px;color:#adcfb1}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-chip b{font-size:12px;font-variant-numeric:tabular-nums}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-field-action-buttons .vc-cmd{border-color:#bdad7d!important}
@media(orientation:landscape) and (min-width:700px) and (max-width:1024px){
 .vc-command-r2.vc-premium-current.vc-field-grouped.vc-native-squad-r15 .vc-bottom{grid-template-columns:clamp(74px,12vw,104px) clamp(128px,20vw,174px) minmax(0,1fr)}
}
[data-actual-title-action="continue"]:not(:disabled),[data-actual-title-action="continue_variant"]:not(:disabled){
 border-color:#b7ca9a!important;box-shadow:inset 0 1px #dce5b26b,0 3px 9px #0006!important;
}
[data-actual-title-action="continue"]:disabled,[data-actual-title-action="continue_variant"]:disabled{opacity:.5!important}
"""

def overlay(p):
    return {'runtime/compatibility-lifecycle-r15.css':CSS.encode()}
