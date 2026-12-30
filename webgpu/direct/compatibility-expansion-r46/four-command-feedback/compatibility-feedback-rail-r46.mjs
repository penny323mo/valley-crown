import {mountFieldCommandHUD,normalizedReceipt,sameReceipt} from './field-command-hud-r31.mjs';
/** Keep one compact actual event in the existing central HUD rail, removing
 * only the exact native echo and exact same-resource shortcut response.
 * Persistent cargo, unique native warning, build hint, command/payment
 * receipt and all real input regions remain independently visible. */
const equal=(a,b)=>!!normalizedReceipt(a)&&normalizedReceipt(a)===normalizedReceipt(b);
export function feedbackEcho({visible,tone,proof,nativeEcho,nativeText,body,requestId,session,material,resourceId,resourceSession,resourcePhase,resourceText}){
 const known=['exact-native-material-ack','exact-current-native-material','inherited-exact-gather','inherited-actor-selection','inherited-group-selection','inherited-keep-selection','inherited-native-movement','exact-current-native-movement','inherited-native-hostile-report'];
 const nativeDuplicate=visible&&['success','neutral'].includes(tone)&&(sameReceipt(nativeText,body)||(known.includes(proof)&&equal(nativeEcho,nativeText)));
 const shortcut=visible&&requestId&&session&&requestId===resourceId&&session===resourceSession&&((tone==='waiting'&&resourcePhase==='waiting'&&resourceText==='等待原生確認')||(proof==='exact-native-material-ack'&&tone==='success'&&resourcePhase==='material-ack'&&['0','1','2'].includes(String(material))&&resourceText===('原生確認 '+['糧食','木材','鐵礦'][Number(material)])));
 return {nativeDuplicate:!!nativeDuplicate,resourceDuplicate:!!shortcut};
}
export function mountFeedbackRail(args){
 const {host,msg,nativeText}=args,base=mountFieldCommandHUD(args),feedback=msg.querySelector('.vc-world-feedback-label');if(!feedback)throw Error('R46 feedback node missing');
 const style=document.createElement('style');style.textContent=`
.vc-battle.vc-r46-field-feedback .vc-r31-status-rail[data-r46-native-echo=true] .vc-r31-native-status{display:none!important}
.vc-battle.vc-r46-field-feedback .vc-r40-gather-status[data-r46-echo=true]{display:none!important}
.vc-battle.vc-r46-field-feedback.vc-r31-field-hud .vc-r31-status-rail>.vc-world-feedback-label:not([hidden]){max-width:min(100%,330px);min-width:104px;display:grid;grid-template-columns:23px minmax(0,1fr);gap:5px;padding:4px 10px 4px 7px;border-radius:1px;border-left:3px solid #ceb479;background:linear-gradient(110deg,#263228f7,#171e18f7);font:700 12px/1.15 system-ui,-apple-system,"PingFang TC",sans-serif;text-align:left;box-shadow:0 2px 4px #0d15129e,inset 0 1px #ffffff1a;pointer-events:none}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-label .vc-world-feedback-symbol{display:grid;place-items:center;width:23px;height:23px;background:radial-gradient(ellipse at 45% 30%,#bda37344,#172018);border:1px solid #ada07188;color:#e9d4a2;box-sizing:border-box}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-symbol svg{width:18px;height:18px;overflow:visible;pointer-events:none}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-copy{display:grid;gap:1px;min-width:0;text-align:left}
.vc-battle.vc-r46-field-feedback .vc-r46-feedback-title{font-size:12px;line-height:1.13;color:inherit;font-weight:780}
.vc-battle.vc-r46-field-feedback .vc-r46-feedback-detail:not([hidden]){font-size:10px;font-weight:550;line-height:1.16;color:inherit;opacity:.86;overflow-wrap:anywhere}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-label[data-tone=success]{border-left-color:#b5d398;color:#e3edc2}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-label[data-tone=error]{border-left-color:#df9c7c;color:#ffe0c6;background:linear-gradient(105deg,#473027f5,#271a17f5)}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-label[data-tone=waiting]{border-left-color:#d8ba75;color:#f1dba0}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring{width:28px;height:28px;border-width:1.5px;box-sizing:border-box;box-shadow:0 0 0 3px #b8ab7255;pointer-events:none}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring::before,.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring::after{content:"";position:absolute;inset:50% auto auto 50%;width:38px;height:1px;clip-path:polygon(0 0,24% 0,24% 100%,0 100%,0 0,76% 0,100% 0,100% 100%,76% 100%,76% 0);background:currentColor;transform:translate(-50%,-50%);opacity:.8}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring::after{transform:translate(-50%,-50%) rotate(90deg)}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring[data-r46-kind=attack]{color:#eca68a}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring[data-r46-kind=wood]{color:#d4b48a}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring[data-r46-kind=iron]{color:#b5c8cc}
.vc-battle.vc-r46-field-feedback .vc-world-feedback-ring[data-r46-kind=food]{color:#e1c77b}
@media (orientation:portrait){.vc-battle.vc-r46-field-feedback.vc-r31-field-hud .vc-r31-status-rail>.vc-world-feedback-label:not([hidden]){max-width:100%}}
`;host.append(style);host.classList.add('vc-r46-field-feedback');
 let resource=null;
 function flag(el,name,on){if(!el)return;const old=el.dataset[name]==='true';if(old!==on){if(on)el.dataset[name]='true';else delete el.dataset[name];}}
 function refresh(){
  const q=feedbackEcho({visible:!feedback.hidden,tone:feedback.dataset.tone,proof:feedback.dataset.r46Proof,nativeEcho:feedback.dataset.r46NativeEcho,nativeText:nativeText.textContent,body:feedback.querySelector('.vc-world-feedback-copy')?.textContent,requestId:feedback.dataset.r46Request,session:feedback.dataset.r46Session,material:feedback.dataset.r46Material,resourceId:resource?.dataset.r46Request,resourceSession:resource?.dataset.r46Session,resourcePhase:resource?.dataset.r46Phase,resourceText:resource?.textContent});
  flag(msg,'r46NativeEcho',q.nativeDuplicate);flag(resource,'r46Echo',q.resourceDuplicate);
 }
 const observer=new MutationObserver(refresh),resourceObserver=new MutationObserver(refresh);
 observer.observe(nativeText,{childList:true,characterData:true,subtree:true});
 observer.observe(feedback,{childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:['hidden','data-tone','data-r46-proof','data-r46-native-echo','data-r46-request','data-r46-session','data-r46-material']});
 function connectResource(){if(resource?.isConnected)return;resourceObserver.disconnect();resource=host.querySelector('.vc-r40-gather-status');if(resource)resourceObserver.observe(resource,{childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:['data-r46-request','data-r46-session','data-r46-phase']});}
 return {sync(status,hint){base.sync(status,hint);connectResource();refresh();},dispose(){observer.disconnect();resourceObserver.disconnect();flag(msg,'r46NativeEcho',false);flag(resource,'r46Echo',false);base.dispose();style.remove();host.classList.remove('vc-r46-field-feedback');}};
}
