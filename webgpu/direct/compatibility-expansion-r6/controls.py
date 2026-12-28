"""R6 stable, native-authority-only command controls for the exact R5 console.

Preserve actual command button DOM identities and geometry when only observed
economic state changes. A trusted touch is still an exact same command, owner,
selection, native and HTML rect, lifecycle and affordability class at both
ends, with the currently displayed and current native authorizations rechecked.
No synthesized command, optimistic spend, actor, retry, or native modification.
"""
from pathlib import Path
MODULE="runtime/compatibility-stable-command-r6.mjs"
JS=r"""import {actualPrice} from "./verified-command-portraits.mjs";
const finite=Number.isFinite;
const validRect=r=>Array.isArray(r)&&r.length===4&&r.every(finite);
const exactBank=b=>Array.isArray(b)&&b.length===3&&b.every(n=>Number.isSafeInteger(n)&&n>=0);
const intact=s=>!!(s?.active&&s.hud&&Number.isSafeInteger(s.session));
/** Full native and displayed command authority, without unrelated frame data.
 * Bank tick and changing fog do not define an HTML command identity.
 * A changing price or affordability class does; the final native call alone
 * owns payment, selection and any pending command effects. */
export function actualPressSignature(s,{life,action,token,label,method,rect}){
 if(!intact(s)||!validRect(rect)||rect[2]<44||rect[3]<44||!action||!token||!label)return null;
 const h=s.hud;
 if(!life&&(!s.input_allowed||h.lifecycle_state!=="battle"))return null;
 const rows=(life?h.lifecycle_commands:h.commands)?.filter(x=>x.token===token&&x.action===action&&x.label===label&&(life||(x.method??null)===method));
 if(rows?.length!==1)return null;
 const row=rows[0];if(!validRect(row.rect))return null;
 if(life)return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect]);
 const price=actualPrice(row);
 if(price&&!exactBank(h.bank))return null;
 // Newly sampled bank may be larger or smaller while the touch is held.
 // Do not use or authorize a stale price/affordability class at release;
 // compare shown and authoritative live source at both ends.
 const funding=price?price.map((n,i)=>h.bank[i]>=n):null;
 if(!Array.isArray(h.selected)||!s.view)return null;
 return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect,row.display_cost??null,h.selected,h.pending,h.facility,h.deck_category??null,s.view,funding]);
}
export function commandLayoutKey({snapshot,page,cols,structured,grouped,toggle,commands}){
 return JSON.stringify([snapshot?.session,page,cols,structured,grouped,grouped?[toggle.token,toggle.action,toggle.label]:null,
  snapshot.hud.selected,snapshot.hud.facility,snapshot.hud.pending,snapshot.hud.deck_category??null,
  commands.map(c=>[c.token,c.action,c.method,c.label,c.display_cost??null])]);
}
export function setStableText(node,text){if(node.textContent!==text)node.textContent=text;}
export function setStableAttr(node,name,value){if(node.getAttribute(name)!==value)node.setAttribute(name,value);}
export function setEnabled(node,yes){if(node.disabled===yes)node.disabled=!yes;}
export function installStableCommandStyle(host){
 const style=document.createElement("style");style.textContent=`
 /* Reserve the shortage annotation's row even for a funded command: a deposit
    cannot change the card's footprint or lift a second finger onto another card. */
 .vc-battle.vc-command-r2.vc-premium-current .vc-deck .vc-cost-chip:has(>.vc-econ-deficit){display:grid;grid-template-columns:auto auto;grid-template-rows:auto auto;justify-items:center;row-gap:0}
 .vc-premium-current .vc-command-price .vc-econ-deficit{display:block;grid-column:1/-1;min-height:1em;line-height:1;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:9px}
 .vc-premium-current .vc-command-price .vc-econ-deficit[data-funded="true"]{visibility:hidden}
 .vc-premium-current button[data-actual-token]{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
 .vc-premium-current button[data-native-press="true"]{outline:2px solid #eac778;outline-offset:-2px;box-shadow:inset 0 1px 7px #f6d18066!important}
 `;host.append(style);return style;
}
"""

def once(s,a,b):
 if s.count(a)!=1:raise ValueError("R6 controls anchor "+a[:120])
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r5.mjs";','import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r5.mjs";\nimport {actualPressSignature,commandLayoutKey,setStableText,setStableAttr,setEnabled,installStableCommandStyle} from "./compatibility-stable-command-r6.mjs";')
 s=once(s,'const worldFeedback=mountWorldFeedback({host,canvas});','const worldFeedback=mountWorldFeedback({host,canvas});installStableCommandStyle(host);')
 old='''  function signature(s){const h=s.hud;if(!life&&(!s.input_allowed||h.lifecycle_state!=="battle"))return null;
   const rows=(life?h.lifecycle_commands:h.commands)?.filter(x=>x.token===token&&x.action===action&&x.label===b.getAttribute("aria-label"));
   if(rows?.length!==1)return null;const row=rows[0];if(!Array.isArray(row.rect)||row.rect.length!==4||!row.rect.every(Number.isFinite))return null;
   if(life)return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect]);
   const costlessCategory=row.method==="set_deck_category"&&["build","train","economy"].includes(action)&&row.display_cost==null;
   if(costlessCategory&&(JSON.stringify(now.hud.bank)!==JSON.stringify(shown.hud.bank)||now.terrain?.current_b64!==shown.terrain?.current_b64))return null;
   return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect,row.display_cost??null,h.selected,h.pending,h.facility,costlessCategory?null:h.bank,h.deck_category??null,s.view,costlessCategory?null:s.terrain?.current_b64,s.terrain?.explored_b64]);
  }
  const a=signature(now),d=signature(shown);return a!==null&&a===d?a:null;'''
 new='''  const args={life,action,token,label:b.getAttribute("aria-label"),method:b.dataset.actualMethod??null,rect};
  const a=actualPressSignature(now,args),d=actualPressSignature(shown,args);return a!==null&&a===d?a:null;'''
 s=once(s,old,new)
 s=once(s,'function bindNativeButton(b,f){nativeControls.set(b,f);b.addEventListener("click",e=>{if(!e.isTrusted||touchGeneratedClick(e))return;f();});}\n function cancelNativeTouch(){if(nativeTouch)nativeTouch.valid=false;}','''function bindNativeButton(b,f){nativeControls.set(b,f);b.addEventListener("click",e=>{if(!e.isTrusted||touchGeneratedClick(e))return;if(!nativeControlContext(b)){worldFeedback.reject(null,"指令已更新 · 請再點擊");return;}f();});}
 function cancelNativeTouch(){if(nativeTouch){nativeTouch.valid=false;delete nativeTouch.b.dataset.nativePress;}}''')
 s=once(s,'nativeTouch=b?{b,id:e.pointerId,x:e.clientX,y:e.clientY,context,valid:!!context&&nativeTouchInside(b,e)}:null;','nativeTouch=b?{b,id:e.pointerId,x:e.clientX,y:e.clientY,context,valid:!!context&&nativeTouchInside(b,e)}:null;if(nativeTouch?.valid)b.dataset.nativePress="true";')
 s=once(s,'if(Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||nativeControlContext(q.b)!==q.context)q.valid=false;','if(Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||nativeControlContext(q.b)!==q.context)cancelNativeTouch();')
 s=once(s,'nativeTouch=null;\n  compatTouch={id:q.id,x:e.clientX,y:e.clientY,b:q.b};\n  if(!q.valid||!e.isPrimary||Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||!nativeTouchInside(q.b,e)||nativeControlContext(q.b)!==q.context)return;', '''nativeTouch=null;delete q.b.dataset.nativePress;
  compatTouch={id:q.id,x:e.clientX,y:e.clientY,b:q.b};
  if(!e.isPrimary||Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||!nativeTouchInside(q.b,e))return;
  if(!q.valid||nativeControlContext(q.b)!==q.context){worldFeedback.reject(null,"指令已更新 · 請再點擊");return;}''')
 s=once(s,'deckToggle.textContent=row.label;deckToggle.title=row.label;deckToggle.setAttribute("aria-label",row.label);deckToggle.dataset.actualAction=row.action;deckToggle.dataset.actualToken=row.token;deckToggle.disabled=!available();','''setStableText(deckToggle,row.label);setStableAttr(deckToggle,"title",row.label);setStableAttr(deckToggle,"aria-label",row.label);setStableAttr(deckToggle,"data-actual-action",row.action);setStableAttr(deckToggle,"data-actual-token",row.token);setStableAttr(deckToggle,"data-actual-method",row.method);setEnabled(deckToggle,available());''')
 s=once(s,'throw Error("實際指令切換已失效");','{worldFeedback.reject(null,"指令切換已更新 · 請再點擊");return;}')
 # Lifecycle token identities do not change on an unrelated render availability flip.
 s=once(s,'rows.map(c=>[c.token,c.action,c.label]),renderReady()','rows.map(c=>[c.token,c.action,c.label,c.method??null])')
 s=once(s,'lifeModal.hidden=state==="battle"||!renderReady();if(k===lifeKey)return;','lifeModal.hidden=state==="battle"||!renderReady();if(k===lifeKey){for(const b of [...lifetop.children,...lifeButtons.children])setEnabled(b,renderReady());return;}')
 s=once(s,'function buttons(force=false){','''const commandCards=new Map();
 function refreshCommandCards(){
  const enabled=available();
  for(const {b,cmd,prices} of commandCards.values()){
   const p=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);
   b.classList.toggle("vc-resource-short",!!p?.some(x=>x.short));
   b.classList.toggle("vc-resource-ready",!!p&&p.some(x=>x.amount>0)&&!p.some(x=>x.short));setEnabled(b,enabled);
   for(const {i,chip,deficit} of prices){
    const short=!!p?.[i]?.short,lack=short?p[i].amount-snapshot.hud.bank[i]:0;
    chip.classList.toggle("vc-observed-short",short);
    if(short)setStableAttr(chip,"title","尚欠 "+lack);else if(chip.hasAttribute("title"))chip.removeAttribute("title");
    setStableText(deficit,short?"欠"+lack:"欠0");setStableAttr(deficit,"data-funded",String(!short));setStableAttr(deficit,"aria-hidden",String(!short));
   }
  }
 }
 function buttons(force=false){''')
 s=once(s,'page=0;cmds.replaceChildren();pages.hidden=true;key="";return;','page=0;if(key!==""||cmds.hasChildNodes())cmds.replaceChildren();commandCards.clear();pages.hidden=true;key="";return;')
 old='const nk=JSON.stringify([snapshot?.session,page,cols,structured,grouped,grouped?[actualDeckToggle.token,actualDeckToggle.action,actualDeckToggle.label,snapshot.hud.deck_category??null]:null,commands.map(c=>[c.token,c.action,c.label,c.display_cost??null,observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map((x,i)=>x.short?x.amount-snapshot.hud.bank[i]:0)??null]),available()]);if(nk===key&&!force)return;key=nk;'
 new='''const nk=commandLayoutKey({snapshot,page,cols,structured,grouped,toggle:actualDeckToggle,commands});
  // ResizeObserver is only a layout signal. Never detach a live button just
  // because the already laid out DOM was observed or a bank counter changed.
  if(nk===key){refreshCommandCards();return;}key=nk;commandCards.clear();'''
 s=once(s,old,new)
 old='''   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=verifiedPortraits?.element(cmd,snapshot.hud);b.append(portrait??svg(cmdIcon(cmd)),s);const price=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);if(price&&verifiedPortraits){const row=make("span","vc-command-price");for(let i=0;i<3;i++)if(price[i].amount){const chip=make("span","vc-cost-chip");chip.classList.toggle("vc-observed-short",price[i].short);chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)));if(price[i].short){const lack=price[i].amount-snapshot.hud.bank[i];chip.title="尚欠 "+lack;chip.append(make("small","vc-econ-deficit","欠"+lack));}row.append(chip);}b.append(row);}b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;
   // Resource shortage is an observed presentation, not a new disable rule.
   b.classList.toggle("vc-resource-short",!!price?.some(x=>x.short));
   b.classList.toggle("vc-resource-ready",!!price&&price.some(x=>x.amount>0)&&!price.some(x=>x.short));b.disabled=!available();if(structured){'''
 new='''   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=verifiedPortraits?.element(cmd,snapshot.hud);b.append(portrait??svg(cmdIcon(cmd)),s);
   const price=actualPrice(cmd),prices=[];
   if(price&&verifiedPortraits){
    const row=make("span","vc-command-price");
    for(let i=0;i<3;i++)if(price[i]){
     const chip=make("span","vc-cost-chip"),deficit=make("small","vc-econ-deficit","欠0");deficit.style.minWidth="calc(1em + "+String(String(price[i]).length)+"ch)";
     chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i])),deficit);row.append(chip);prices.push({i,chip,deficit});
    }
    b.append(row);
   }
   b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;b.dataset.actualMethod=cmd.method;
   commandCards.set(cmd.token,{b,cmd,prices});
   // Only actual native command eligibility controls disabling.
   if(structured){'''
 s=once(s,old,new)
 s=once(s,'throw Error("指令已失效，請重新選取");','{worldFeedback.reject(null,"指令已更新 · 請重新選取");return;}')
 s=once(s,'cmds.replaceChildren(frag);prev.disabled=','cmds.replaceChildren(frag);refreshCommandCards();prev.disabled=')
 # Keep stable command geometry/state and suppress unneeded text mutations of shared counters.
 s=once(s,'vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));age.textContent="時代 "+s.hud.age;timer.textContent="戰況 "+s.tick;', 'vals.forEach((v,i)=>setStableText(v,String(s.hud.bank[i])));setStableText(age,"時代 "+s.hud.age);setStableText(timer,"戰況 "+s.tick);')
 return s

def overlay(package):return {MODULE:JS.encode()}

def apply(root:Path):
 """Standalone test copy only. Root integrator should use transform_console +
 overlay to add a separately named route, leaving exact R5 bytes alone."""
 root=Path(root)
 src=root/"runtime/compatibility-expansion-r5-console.mjs"
 dst=root/"runtime/compatibility-expansion-r6-console.mjs"
 if dst.exists() or (root/MODULE).exists():raise ValueError("R6 output already exists")
 dst.write_text(transform_console(src.read_text()))
 (root/MODULE).write_bytes(JS.encode())
