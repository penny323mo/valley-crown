"""R29 menu-only release checking; no automatic redirect or storage mutations."""
JS=r'''
const R29_BUILD="r29",R29_PUBLIC_ROOT="https://penny323mo.github.io/valley-crown/";
function r29ExactPointer(p){
 if(!p||p.schema!=="valley-crown-latest/1"||typeof p.release!=="string"||!/^r[1-9][0-9]{0,8}$/.test(p.release)||p.entry!=="play/compatibility-expansion-"+p.release+".html"||typeof p.source_manifest_sha256!=="string"||typeof p.entry_sha256!=="string"||!(/^[a-f0-9]{64}$/).test(p.source_manifest_sha256)||!(/^[a-f0-9]{64}$/).test(p.entry_sha256))return null;
 return {release:p.release,entry:p.entry,manifest:p.source_manifest_sha256,digest:p.entry_sha256};
}
function r29CreateUpdateController({isIdle,isPublished,fetchFn,sha256,now,navigate,paint}){
 const idle=()=>isIdle()&&isPublished();
 let last=-Infinity,flight=null,generation=0,target=null,message="";
 const state=()=>({target,message,pending:!!flight});
 function invalidate(){generation++;if(flight)flight.abort();flight=null;target=null;message="";}
 async function check(force=false){
  if(!idle()){invalidate();return;}
  if(flight||!force&&now()-last<120000)return;
  last=now();target=null;message="正在檢查版本…";
  const gen=++generation,controller=new AbortController();flight=controller;paint(state());
  const opt={cache:"no-store",credentials:"same-origin",redirect:"error",signal:controller.signal};
  const current=()=>generation===gen&&idle()&&!controller.signal.aborted;
  const timer=setTimeout(()=>controller.abort(),12000);
  try{
   const pointerURL=new URL("latest.json",R29_PUBLIC_ROOT);pointerURL.searchParams.set("_",String(now()));
   const res=await fetchFn(pointerURL,opt);
   if(!current())return;if(!res.ok||res.url!==pointerURL.href)throw Error("pointer unavailable");
   const p=r29ExactPointer(await res.json());if(!current())return;if(!p)throw Error("pointer invalid");
   if(Number(p.release.slice(1))<=Number(R29_BUILD.slice(1))){message="目前版本 "+R29_BUILD.toUpperCase();return;}
   const url=new URL(p.entry,R29_PUBLIC_ROOT);url.searchParams.set("release",p.manifest);url.searchParams.set("vc_entry_sha256",p.digest);
   const entry=await fetchFn(url,opt);if(!current())return;if(!entry.ok||entry.url!==url.href)throw Error("entry unavailable");
   if(await sha256(await entry.arrayBuffer())!==p.digest)throw Error("entry digest mismatch");if(!current())return;
   target={release:p.release,url:url.href};message="新版本 "+p.release.toUpperCase()+" 可用";
  }catch(e){if(generation===gen&&idle())message="未能確認最新版本，可稍後再試";}
  finally{clearTimeout(timer);if(generation===gen){flight=null;if(idle())paint(state());else invalidate();}}
 }
 function activate(e){if(!e?.isTrusted||!idle()||!target||flight)return false;const url=target.url;invalidate();navigate(url);return true;}
 return {state,check,activate,invalidate};
}
'''
# Public host qualification is deliberately false for today's private candidate.
HOST=r'''
function r29MenuIdle(){
 if(document.visibilityState!=="visible"||fatal||loading||game||started||r28QuickRunning||nativeMenuPending||client.snapshot?.active===true)return false;
 const a=entry.read(),b=title.read();const visible=[a,b].filter(q=>q.visible&&q.snapshot?.active);
 return visible.length===1&&!visible[0].pending&&visible[0].snapshot.state!=="busy";
}
function r29Published(){
 const url=new URL(location.href);
 return window.ValleyCrownR6HostStatus?.public_rollout===true&&url.origin===new URL(R29_PUBLIC_ROOT).origin&&url.pathname===new URL("play/compatibility-expansion-"+R29_BUILD+".html",R29_PUBLIC_ROOT).pathname;
}
function r29PaintRelease(state){
 document.querySelectorAll(".vc-r29-release").forEach(panel=>{
  panel.querySelector(".vc-r29-release-message").textContent=state.message;
  panel.querySelector(".vc-r29-update").hidden=!state.target;
  panel.querySelector(".vc-r29-update").textContent=state.target?"更新至 "+state.target.release.toUpperCase():"";
  panel.querySelector(".vc-r29-check").hidden=!r29Published();
  panel.querySelector(".vc-r29-check").disabled=state.pending;
 });
}
const r29Updates=r29CreateUpdateController({isIdle:r29MenuIdle,isPublished:r29Published,fetchFn:(...args)=>fetch(...args),sha256:async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),v=>v.toString(16).padStart(2,"0")).join(""),now:()=>Date.now(),navigate:url=>location.replace(url),paint:r29PaintRelease});
function r29MenuChanged(){
 queueMicrotask(()=>{if(!r29MenuIdle()){r29Updates.invalidate();r29PaintRelease(r29Updates.state());return;}r29PaintRelease(r29Updates.state());void r29Updates.check();});
}
function r29MountReleasePanel(main){
 const panel=document.createElement("footer");panel.className="vc-r29-release";
 const stamp=document.createElement("span");stamp.className="vc-r29-build";stamp.textContent=(r29Published()?"遊戲版本 ":"試玩版本 ")+R29_BUILD.toUpperCase();
 const message=document.createElement("span");message.className="vc-r29-release-message";message.setAttribute("aria-live","polite");
 const button=(className,label,fn)=>{const b=document.createElement("button");b.type="button";b.className=className;b.textContent=label;b.addEventListener("click",fn);return b;};
 const check=button("vc-r29-check","檢查更新",e=>{if(e.isTrusted&&r29MenuIdle())void r29Updates.check(true);});
 const update=button("vc-r29-update","",e=>r29Updates.activate(e));update.hidden=true;
 const restart=button("vc-r29-restart","重新載入主選單",e=>{if(!e.isTrusted||!r29MenuIdle())return;r29Updates.invalidate();location.reload();});
 check.hidden=!r29Published();panel.append(stamp,message,check,update,restart);main.append(panel);r29MenuChanged();
}
window.addEventListener("pageshow",r29MenuChanged);
document.addEventListener("visibilitychange",r29MenuChanged);
'''
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'entry source mismatch {a[:150]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_launch(s):
 # Functions referenced from native render are hoisted; state initialized before engine bridge starts.
 s=once(s,'let r28QuickRunning=false;','let r28QuickRunning=false;\n'+JS+HOST)
 s=once(s,'s.labels.PocketSubtitle||"戰場入口"','(!allowLegacy?"木材前線 · 2 對 2":s.labels.PocketSubtitle||"戰場入口")')
 s=once(s,'if(s.labels.PocketTitle)brand.append(el("p","vct-mode",s.labels.PocketTitle));if(!allowLegacy)brand.append(el("p","vct-native-note","本測試版本只開放四人木材戰場。"));','if(allowLegacy&&s.labels.PocketTitle)brand.append(el("p","vct-mode",s.labels.PocketTitle));')
 s=once(s,'if(note.textContent)main.append(note);','if(allowLegacy&&note.textContent)main.append(note);')
 s=once(s,'main.append(status);shell.append(brand,main);root.replaceChildren(shell);show(true);','main.append(status);if(s.state!=="busy"&&!pending)r29MountReleasePanel(main);shell.append(brand,main);root.replaceChildren(shell);show(true);r29MenuChanged();')
 s=once(s,'const mode=s.labels.PocketMode;if(mode)brand.append(el("p","vct-mode",mode));','const mode=qualifiedTimber4Only?"木材前線 · 2 對 2":s.labels.PocketMode;if(mode)brand.append(el("p","vct-mode",mode));')
 s=once(s,'const note=s.labels.PocketSlotStatus;if(note)brand.append(el("p","vct-native-note",note));if(qualifiedTimber4Only)brand.append(el("p","vct-native-note","目前開放四人木材前線。其他地圖待開發。"));','const note=s.labels.PocketSlotStatus;if(!qualifiedTimber4Only&&note)brand.append(el("p","vct-native-note",note));')
 s=once(s,'shell.append(brand,main);root.replaceChildren(shell);setVisible(true);','if(s.state!=="busy"&&!pending)r29MountReleasePanel(main);shell.append(brand,main);root.replaceChildren(shell);setVisible(true);r29MenuChanged();')
 s=once(s,'const titleState=()=>{if(fatal||loading||game)return;','const titleState=()=>{r29MenuChanged();if(fatal||loading||game)return;')
 return s
def transform_html(s):
 return once(s,'</style>','''/* R29 version and menu-only update controls */
.vc-r29-release{display:flex;gap:8px;align-items:center;flex-wrap:wrap;border-top:1px solid #a8864a55;margin-top:14px;padding-top:12px;color:#d7c598;font-size:clamp(11px,1.6vw,14px)}
.vc-r29-release button{min-height:36px;background:#22332e;color:#f3e3ba;border:1px solid #a8864a88;border-radius:4px;padding:6px 10px;font:inherit;cursor:pointer}
.vc-r29-release button:disabled{opacity:.5}.vc-r29-release button[hidden]{display:none}.vc-r29-build{font-weight:700;letter-spacing:.07em}.vc-r29-release-message:empty{display:none}
</style>''')
def transform_console(s):
 return once(s,'setStableText(lifeKicker,"霧谷王旗  /  對局");','setStableText(lifeKicker,"霧谷王旗  /  對局  ·  R29");')
