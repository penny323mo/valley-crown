import {worldToLogical} from "./bridge-client.mjs";
const NS="http://www.w3.org/2000/svg",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),size=21;
const cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const key=c=>c.join(",");
export function previewScope(s){return !!(s?.active&&s.input_allowed&&s.lineage===3&&s.terrain?.hex===false&&s.terrain.width===257&&s.terrain.radius===128&&s.hud?.pending==="barracks"&&s.hud.selected.length===1&&s.actors.find(a=>a.id===s.hud.selected[0]&&a.seat===s.seat&&a.kind==="worker"&&a.selected));}
const context=s=>({session:s.session,worker:s.hud.selected[0],view:s.view});
const footprintCurrent=(s,p)=>p?.footprint?.every(c=>{const t=s.terrain,i=(c[1]+t.radius)*t.width+c[0]+t.radius;return !!t.current[i]&&!!t.explored[i];})===true;
export function validateActualPreview(reply,s,request){
 const p=reply?.placement_preview,t=s?.terrain;
 if(!previewScope(s)||reply.accepted!==true||reply.reason!=="read_only_current_barracks_preview"||reply.request_id!==request.id||reply.session!==s.session||p?.schema!=="vc-current-barracks-preview/1"||p.kind!=="barracks"||p.session!==s.session||p.worker!==request.context.worker||p.worker!==s.hud.selected[0]||p.tick!==reply.snapshot?.tick||p.tick!==s.tick||!eq(context(s),request.context)||p.model_mutated!==false||p.payment!==false||typeof p.legal!=="boolean"||!cell(p.cell)||!Array.isArray(p.footprint)||p.footprint.length!==size)return null;
 const wanted=new Set();for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)if(Math.abs(x)+Math.abs(z)<=3)wanted.add(key([p.cell[0]+x,p.cell[1]+z]));
 for(const c of p.footprint){if(!cell(c)||!wanted.delete(key(c))||Math.max(...c.map(Math.abs))>=t.radius)return null;const i=(c[1]+t.radius)*t.width+c[0]+t.radius;if(!t.current[i]||!t.explored[i])return null;}
 return wanted.size===0?p:null;
}
// Pure presentation: only explicit trusted canvas taps initiate probe. Native
// preview never charges. Confirmation requires a second trusted tap and fresh
// exact native positive response; ordinary native placement is final judge.
export function mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld}){
 if(typeof client.placementPreview!=="function")throw Error("explicit authoritative placement preview unavailable");
 const overlay=document.createElementNS(NS,"svg"),text=document.createElement("div");
 overlay.setAttribute("aria-hidden","true");overlay.dataset.actualPlacementOverlay="barracks";Object.assign(overlay.style,{position:"absolute",inset:0,width:"100%",height:"100%",pointerEvents:"none",zIndex:1});
 text.dataset.actualPlacementLabel="barracks";Object.assign(text.style,{position:"absolute",left:"50%",top:"17%",transform:"translateX(-50%)",padding:"6px 10px",borderRadius:"5px",color:"#fff",background:"#13211de8",font:"bold 12px sans-serif",pointerEvents:"none",zIndex:2,whiteSpace:"nowrap"});
 overlay.hidden=true;text.hidden=true;host.append(overlay,text);
 let pending=null,shown=null,intent=null,ready=false,disposed=false;
 function clear(){pending=null;shown=null;intent=null;overlay.replaceChildren();overlay.style.display="none";delete overlay.dataset.actualPreviewState;delete overlay.dataset.actualPreviewCell;text.hidden=true;}
 function draw(p,s,recheck=false){const v=s.view,[x,y,w,h]=v.logical_rect,m=s.terrain.cell_m;overlay.setAttribute("viewBox",`${x} ${y} ${w} ${h}`);overlay.replaceChildren();
 for(const c of p.footprint){const el=document.createElementNS(NS,"polygon"),pts=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]].map(d=>worldToLogical(v,[(c[0]+d[0])*m,.02,(c[1]+d[1])*m]).join(",")).join(" ");el.setAttribute("points",pts);el.setAttribute("fill",recheck?"#a8a38a44":p.legal?"#78ce7166":"#e65b5166");el.setAttribute("stroke",recheck?"#eee1b6":p.legal?"#bbf4a2":"#ff9f94");if(recheck)el.setAttribute("stroke-dasharray","4 3");el.setAttribute("stroke-width","1.5");overlay.append(el);}
 overlay.dataset.actualPreviewState=recheck?"recheck":p.legal?"legal":"illegal";overlay.dataset.actualPreviewCell=key(p.cell);overlay.style.display="";text.hidden=false;text.textContent=recheck?"位置待確認 · 再點相同位置重新核實":p.legal?"可建造 · 再點相同位置確認":"不可建造 · 請另選位置";
 }
 clear();
 return {scope:previewScope,clear,sync(s,nextReady){ready=nextReady;if(!previewScope(s)||!nextReady&&s?.hud?.lifecycle_state!=="battle"||shown&&!eq(shown.context,context(s))||intent&&!eq(intent.context,context(s))||pending&&!eq(pending.context,context(s))){clear();return;}
 // The original 30-tick authority remains unchanged. An expired green turns
 // neutral immediately. Retain only a user's deliberate same-cell intent, not
 // a legal authorization; no worldTap until a fresh actual native legal reply.
 if((shown&&!footprintCurrent(s,shown.preview))||(intent&&!footprintCurrent(s,intent.target))){clear();return;}
 if(shown&&s.tick-shown.preview.tick>30){if(shown.preview.legal&&intent){const target=intent.target;shown=null;draw(target,s,true);}else clear();}
},
 tap(at){if(disposed||!ready||!previewScope(client.snapshot)||blockedWorld(at)||pending)return;const s=client.snapshot,c=context(s),confirm=!!intent&&eq(intent.context,c)&&footprintCurrent(s,intent.target)&&Math.hypot(...at.map((n,i)=>n-intent.at[i]))<=8;
 // Only a second deliberate same-point tap can carry the old selected
 // target's geometry. The old result's legal bit/tick is never reused.
 const previous=confirm?intent.target:null,wasExpired=confirm&&!shown;
 if(!confirm){intent=null;shown=null;overlay.replaceChildren();overlay.style.display="none";delete overlay.dataset.actualPreviewState;delete overlay.dataset.actualPreviewCell;text.hidden=true;}
 const id=client.placementPreview(at);pending={id,context:c,at:[...at],previous,wasExpired,atMs:performance.now()};onGesture({type:"placement-preview",request_id:id,at,confirmIntent:confirm,expiredIntentRecheck:wasExpired});},
 reply(r){if(!pending||r?.request_id!==pending.id)return false;const q=pending;pending=null;const s=client.snapshot,p=performance.now()-q.atMs<=10000?validateActualPreview(r,s,q):null;if(!p){clear();text.hidden=false;text.textContent="位置已失效 · 請重新選擇";return true;}
 shown={preview:p,context:q.context,at:q.at};draw(p,s);
 // Intent stores only cell/footprint and actual originating input context,
 // not a cached "legal" bit or a reusable payment authorization.
 intent=p.legal?{target:{cell:[...p.cell],footprint:p.footprint.map(c=>[...c])},context:q.context,at:[...q.at]}:null;
 if(document.visibilityState==="visible"&&canvas.isConnected&&q.previous&&p.legal&&eq(q.previous.cell,p.cell)&&eq(q.previous.footprint,p.footprint)&&footprintCurrent(s,p)&&!blockedWorld(q.at)){clear();const id=client.worldTap(q.at);onGesture({type:"tap",request_id:id,at:q.at,actualPreviewConfirmation:{request_id:q.id,cell:p.cell,worker:p.worker,tick:p.tick,session:p.session,expiredIntentRecheck:q.wasExpired}});}
 return true;},
 dispose(){disposed=true;clear();overlay.remove();text.remove();}};
}
