/** Visual presentation only: existing native facts, input regions, commands and
 *  world acknowledgement lifetime are unchanged. This module never sends a
 *  request, invents hit points, marks training complete or handles world taps. */
const NS="http://www.w3.org/2000/svg";
const relief={
  food:[
    ["M11.8 22L12.2 3.7M7 21l4.8-2M17 21l-5.2-2","none","#d6ab59",1.4],
    ["M12 17C6 16 3.4 13.1 4 10.1c5.7.3 8 2.7 8 6.9Z","#bd8744","#72512f",.6],
    ["M12 17c6-1 8.6-3.9 8-6.9-5.7.3-8 2.7-8 6.9Z","#ebba61","#72512f",.6],
    ["M12 11.8C7 11 4.8 8 5.4 5.8c4.5.3 6.6 2.5 6.6 6Z","#e1ad60","#72512f",.55],
    ["M12 11.8c5-.8 7.2-3.8 6.6-6-4.5.3-6.6 2.5-6.6 6Z","#f8d488","#72512f",.55],
    ["M12 8.2C8.9 5.5 9 2.8 12 1c3 1.8 3.1 4.5 0 7.2Z","#e9ba72","#72512f",.55],
    ["M12 4.1v14.5M7.4 13.2l3.2 2.7M16 13.1l-3.2 2.7M8 8.2l2.6 2.4M15.9 8.2l-2.5 2.4","none","#ffe9b5",.6],
    ["M8.6 19.1c2 .9 4.8 1 6.9 0l-.6 2.3H9.3Z","#ad7350","#603e2e",.65]
  ],
  wood:[
    ["M3.1 11.4l11.2-8.1 6.4 1.2 1.5 4.8-10.8 9-6.7-.9Z","#785038","#3b2a21",.7],
    ["M6.3 12.1 16.1 5.2 20.5 5.9l-8.8 7.5Z","#b68b50","none",0],
    ["M4.4 12.9l9.8-7.1M6.9 15l10.5-7.6M11.2 17.1l9.4-7.6","none","#d3b27a",.65],
    ["M2 15.6l11.6-7.4 6.3 1.5 1.6 4.7-11.8 8.1L3 21.1Z","#8f653e","#35291f",.85],
    ["M6 15.7l10.8-6.3 3 1.2L8.5 17.4Z","#c39e65","none",0],
    ["M5.2 18l13.7-6.6M8.5 20.5 20 13.1","none","#5d432e",.8],
    ["M2 15.6l4.3-.7 4.1 2.6-.7 5L3 21.1l-1-2.2Z","#d7b981","#543b28",.8],
    ["M3.9 17.5l2.4-.6 2.1 1.6-.5 2.3-3.5-.5Z","none","#8b6843",.65],
    ["M5.2 18.4l1.3-.2.6 1.2-1.4.3Z","#926c43","none",0]
  ],
  iron:[
    ["M1.7 15.8l3.1-6.1 5.7-2.1 4.5 4.4 6.1.3 1.9 5.1-5.9 5.2-11.1-1.3Z","#485052","#2e3431",.7],
    ["M3.2 15.3l5.1-3.5 4.8 4.9-3.1 4.8-4.4-1.3Z","#687378","none",0],
    ["M13.1 16.7l4.1-4.3 3.8 1.2 1.4 3.8-5.2 4.5-2.7-1.5Z","#8b8980","none",0],
    ["M5.5 10.4l3-6.3 7.7-2.4 4.1 6.2-2.7 6.6-7.1 1.7Z","#a5b2b6","#414a4b",.75],
    ["M8.5 4.1l7.7-2.4 2.3 3.9-7.1 3.2Z","#d5e1e0","none",0],
    ["M11.4 8.8l7.1-3.2 1.8 2.3-2.7 6.6-3.1-2Z","#70898b","none",0],
    ["M8.5 4.1l2.9 4.7 3.1 3.7-4 3.7-5-5.8Z","#8e9da1","none",0],
    ["M8.5 4.1l2.9 4.7 7.1-3.2M11.4 8.8l3.1 3.7","none","#e2edea",.7],
    ["M5.6 16.8l3.5-.9 2.2 1.6-2.2 1.9-2.4-.5Z","#c2cdcb","none",0],
    ["M16.8 17.8l3.4-1-1.2 2.3-2.6.5Z","#d5b38a","none",0]
  ]
};
export function makeResourceRelief(name,doc=document){
  if(!Object.hasOwn(relief,name))return null;
  const root=doc.createElementNS(NS,"svg");
  root.setAttribute("viewBox","0 0 24 24");
  root.setAttribute("aria-hidden","true");
  root.setAttribute("focusable","false");
  root.setAttribute("class","vc-r31-resource-relief");
  root.setAttribute("data-r31-resource-art",name);
  for(const [d,fill,stroke,width] of relief[name]){
    const p=doc.createElementNS(NS,"path");
    for(const [n,v] of Object.entries({d,fill,stroke,"stroke-width":width,"stroke-linecap":"round","stroke-linejoin":"round"}))p.setAttribute(n,String(v));
    root.append(p);
  }
  return root;
}
export function normalizedReceipt(s){
  return typeof s==="string"?s.trim().replace(/[。！？.!?]+$/u,"").replace(/\s+/gu,""):"";
}
export function sameReceipt(native,world){
  const a=normalizedReceipt(native),b=normalizedReceipt(world);
  if(!a||!b)return false;
  if(a===b)return true;
  // Two already-recorded identical keep selection expressions only.
  return ["已選主城","已選取主城"].includes(a)&&["已選主城","已選取主城"].includes(b);
}
const stable=(e,value)=>{const v=typeof value==="string"?value:"";if(e.textContent!==v)e.textContent=v;};
export function mountFieldCommandHUD({host,top,msg,nativeText}){
  const feedback=host.querySelector(".vc-world-feedback-label");
  if(!feedback||!feedback.querySelector(".vc-world-feedback-copy"))throw Error("R31 requires the actual feedback node");
  const hint=document.createElement("span");
  nativeText.classList.add("vc-r31-native-status");
  hint.className="vc-r31-native-hint";hint.hidden=true;
  // Both status surfaces occupy a single inert rail. The original feedback
  // node and its ARIA live role stay intact; touch ring stays on the battlefield.
  msg.classList.add("vc-r31-status-rail");
  msg.insertBefore(feedback,nativeText);
  nativeText.after(hint);
  host.classList.add("vc-r31-field-hud");
  const link=document.createElement("link");link.rel="stylesheet";link.href=new URL("./field-command-hud-r31.css",import.meta.url).href;host.append(link);
  function syncStatusLayout(){
    const worldCopy=feedback.querySelector(".vc-world-feedback-copy")?.textContent??"";
    // Only collapse equivalent copies while a real admitted receipt is
    // visible; never collapse error/waiting/unknown text or instructions.
    const duplicate=!feedback.hidden&&["success","neutral"].includes(feedback.dataset.tone)&&sameReceipt(nativeText.textContent,worldCopy);
    if((msg.dataset.r31Duplicate==="true")!==duplicate){
      if(duplicate)msg.dataset.r31Duplicate="true";else delete msg.dataset.r31Duplicate;
    }
    if(nativeText.hidden!==(nativeText.textContent.trim()===""))nativeText.hidden=nativeText.textContent.trim()==="";
  }
  const observer=new MutationObserver(syncStatusLayout);
  observer.observe(nativeText,{childList:true,characterData:true,subtree:true});
  observer.observe(feedback,{childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:["hidden","data-tone"]});
  let topOffset=null;
  function syncHeader(){
    const root=host.getBoundingClientRect(),head=top.getBoundingClientRect();
    const y=Math.max(0,Math.ceil(head.bottom-root.top+5));
    if(root.width>0&&root.height>0&&head.height>0&&Number.isFinite(y)&&y!==topOffset){
      topOffset=y;host.style.setProperty("--vc-r31-status-top",y+"px");
    }
  }
  const resize=new ResizeObserver(syncHeader);resize.observe(top);resize.observe(host);
  syncStatusLayout();syncHeader();
  return {
    sync(status,instruction){
      stable(nativeText,status);stable(hint,instruction);
      hint.hidden=!hint.textContent.trim();syncStatusLayout();
    },
    dispose(){observer.disconnect();resize.disconnect();link.remove();hint.remove();feedback.remove();host.classList.remove("vc-r31-field-hud");host.style.removeProperty("--vc-r31-status-top");}
  };
}
