"""R29 native safe-hold recovery guide; no lifecycle calls, automatic actions, or new storage authority."""
from pathlib import Path
GUIDE = r'''
function createR29RecoveryGuide(){
  let held=null,lastSequence=-1,saveConfirm=false,saved=false,titleConfirm=false,titleHint=false,saveFrom="";
  const clear=()=>{held=null;lastSequence=-1;saveConfirm=false;saved=false;titleConfirm=false;titleHint=false;saveFrom="";};
  const row=(s,action)=>{const rows=s?.hud?.lifecycle_commands;if(!Array.isArray(rows))return null;const m=rows.filter(x=>x.action===action&&typeof x.token==="string"&&x.token.startsWith("lifecycle:")&&typeof x.label==="string"&&x.label.length>0);return m.length===1?m[0]:null;};
  const states=(state,text)=>({state,text});
  function read(s){
    if(s?.active!==true){
      if(held&&saved&&titleConfirm&&s?.active===false){titleHint=true;held=null;}
      if(titleHint)return states("title","原存檔已獲遊戲確認儲存。請手動選擇 4 人木材前線的存檔繼續；不會自動載入。");
      clear();return null;
    }
    if(!heldSafe(s)){clear();return null;}
    const n=s.native_viewport_recovery,h=s.hud;
    if(!h||n.actual_tick!==s.tick||!Number.isInteger(s.sequence)||!Number.isInteger(s.tick)||n.actual_model_identity==null){clear();return states("hold","已安全暫停；請使用原生選單。");}
    const k=[s.session,s.tick,n.actual_model_identity].join("/");
    if(held!==k){clear();held=k;}
    if(s.sequence<lastSequence)return null;
    lastSequence=s.sequence;
    const label=typeof h.lifecycle_label==="string"?h.lifecycle_label:"";
    if(h.lifecycle_state==="confirm"){
      if(row(s,"confirm_save")&&row(s,"cancel_save")){
        saveConfirm=true;titleConfirm=false;
        return states("confirm-save",label+"｜請自行確認；如為覆蓋，舊存檔會被取代。");
      }
      if(row(s,"confirm_title")&&row(s,"cancel_title")){
        titleConfirm=true;saveConfirm=false;
        return states("confirm-title",label+"｜"+(saved?"本次儲存已確認。":"未確認本次儲存，返回不會自動儲存。"));
      }
    }
    if(h.lifecycle_state==="saving"){
      return states("saving","正在由遊戲儲存，請等候結果；不要關閉。");
    }
    if(h.lifecycle_state==="paused"){
      if(label==="本局進度已儲存" && saveConfirm && saveFrom!==label){saved=true;}
      if(label.startsWith("未能儲存"))saved=false;
      saveConfirm=false;titleConfirm=false;saveFrom=label;
      if(saved && row(s,"request_title"))return states("saved","本局已儲存。可手動選擇「"+row(s,"request_title").label+"」，再到存檔續玩。");
      if(label.startsWith("未能儲存"))return states("save-failed",label+"｜不要返回或關閉；可重試儲存。");
      if(row(s,"request_save")&&row(s,"request_title"))return states("hold","戰局已安全暫停。選「"+row(s,"request_save").label+"」並確認，再選「"+row(s,"request_title").label+"」。返回不會自動儲存。");
    }
    return states("hold","已安全暫停；只可使用畫面上的原生選單。");
  }
  return {read,clear};
}
const r29RecoveryGuide=createR29RecoveryGuide();
function r29ShowRecovery(guide){
  if(!guide){nativeMenuBadge.hidden=true;nativeMenuBadge.removeAttribute("data-r29-recovery-state");return;}
  nativeMenuBadge.dataset.r29RecoveryState=guide.state;
  nativeMenuBadge.textContent=guide.text;nativeMenuBadge.hidden=false;
}
'''
CSS = '''
/* Passive guide; native canvas and its original confirmation controls own all actions. */
#vc-native-menu-badge[data-r29-recovery-state]{
  top:calc(env(safe-area-inset-top,0px) + 8px);max-width:min(680px,calc(100vw - 32px));
  white-space:normal;text-wrap:balance;line-height:1.30;font-size:clamp(11px,1.5vw,14px);
  padding:5px 10px;text-align:center;pointer-events:none;
}
#vc-native-menu-badge[data-r29-recovery-state="saved"],
#vc-native-menu-badge[data-r29-recovery-state="title"]{border-color:#7fa68e;}
#vc-native-menu-badge[data-r29-recovery-state="save-failed"]{border-color:#d48a68;}
'''
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R29 recovery exact anchor mismatch: '+a)
    return s.replace(a,b,1)
def transform_launch(s):
    s=once(s,'function revealSafe(s){',GUIDE+'\nfunction revealSafe(s){')
    s=once(s,'nativeMenuBadge.hidden=false;overlay("",false);if(!nativeMenuPending)','r29ShowRecovery(r29RecoveryGuide.read(s));overlay("",false);if(!nativeMenuPending)')
    s=once(s,'async function handleSnapshot(s){','async function handleSnapshot(s){if(s?.active&&!heldSafe(s))r29ShowRecovery(r29RecoveryGuide.read(s));')
    s=once(s,'}titleState();return;}','}r29ShowRecovery(r29RecoveryGuide.read(s));titleState();return;}')
    return s
def transform_html(s):
    return once(s,'</head>','<link rel="stylesheet" href="runtime/compatibility-recovery-guide-r29.css">\n</head>')
def overlay(p):
    return {'runtime/compatibility-recovery-guide-r29.css':CSS.encode()}
