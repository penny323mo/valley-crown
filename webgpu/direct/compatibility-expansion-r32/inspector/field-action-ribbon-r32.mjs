/** Layout-only. This has no interaction listeners, native commands, new
 * action buttons, price inference, synthetic clicks or exclusion changes. */
const visible=e=>!e.hidden&&e.getClientRects().length>0&&getComputedStyle(e).visibility==='visible';
const rect=e=>e.getBoundingClientRect();
const within=(r,o)=>r.left>=o.left-1&&r.right<=o.right+1&&r.top>=o.top-1&&r.bottom<=o.bottom+1;
const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
const finiteRect=r=>[r.left,r.top,r.right,r.bottom,r.width,r.height].every(Number.isFinite);
export function auditRibbon(controls,outer,hit){
 const boxes=[];
 for(const b of controls){
  const r=rect(b);
  if(!finiteRect(r)||r.width<44||r.height<44||!within(r,outer)||b.scrollWidth>b.clientWidth+2||b.scrollHeight>b.clientHeight+2)return false;
  if(boxes.some(v=>overlap(v,r)))return false;
  const h=hit((r.left+r.right)/2,(r.top+r.bottom)/2);
  if(h!==b&&!b.contains(h))return false;
  boxes.push(r);
 }
 return true;
}
export function mountR32Ribbon({host,inspect,deck}){
 let key='',contentKey='',frame=0,dead=false;
 const allButtons=()=>[...deck.querySelectorAll('button')];
 const buttons=()=>allButtons().filter(visible);
 const reset=()=>{cancelAnimationFrame(frame);frame=0;key='';contentKey='';delete host.dataset.r32Ribbon;};
 const use=(value)=>{if(host.dataset.r32Ribbon!==value)host.dataset.r32Ribbon=value;};
 const check=()=>{
  frame=0;if(dead||host.dataset.r32Ribbon!=='compact')return;
  const h=rect(host),d=rect(deck),i=rect(inspect),bs=buttons();
  const hit=(x,y)=>host.ownerDocument.elementFromPoint(x,y);
  const ok=finiteRect(h)&&finiteRect(i)&&within(i,h)&&(!inspect.classList.contains('vc-intel-openable')||(i.width>=44&&i.height>=44&&inspect.contains(hit((i.left+i.right)/2,(i.top+i.bottom)/2))))&&(!visible(deck)||(finiteRect(d)&&within(d,h)&&auditRibbon(bs,d,hit)));
  if(!ok)use('fallback');
 };
 function sync(s,ready){
  if(dead||!ready||s?.active!==true||s.paused===true||s.input_allowed!==true||s.hud?.lifecycle_state!=='battle'){reset();return;}
  const h=rect(host),kind=inspect.dataset.r24Plate;
  if(h.width<720||h.height>560||h.width<=h.height||!['facility','single'].includes(kind)||s.hud.pending||s.hud.rally===true){reset();return;}
  const bs=allButtons().filter(b=>!b.hidden);const fingerprint=JSON.stringify([Math.round(h.width),Math.round(h.height),s.session,kind,deck.hidden,bs.map(b=>[b.dataset.actualToken,b.dataset.actualAction,b.getAttribute('aria-label')])]);
  const words=JSON.stringify(bs.map(b=>b.textContent));
  // A text/cost change can revalidate active compact layout, but a failed
  // layout never restarts on bank/deficit text churn alone.
  if(fingerprint===key){
   if(words===contentKey||host.dataset.r32Ribbon!=='compact')return;
   contentKey=words;cancelAnimationFrame(frame);frame=requestAnimationFrame(check);return;
  }
  key=fingerprint;contentKey=words;cancelAnimationFrame(frame);use('compact');frame=requestAnimationFrame(check);
 }
 return {sync,reset,dispose(){dead=true;reset();}};
}
