import {validate,admitted,exactRoute,verifiedBytes} from './contract.mjs';
const $=s=>document.querySelector(s);
const status=$('#status'),roster=$('#roster'),held=$('#held'),version=$('#version');
const shellBase=new URL('./',location.href);
// Deployment contract: immutable front-door-rN-<digest>/ directly under app root.
const base=new URL('../',shellBase);
const noWorker=()=>!navigator.serviceWorker?.controller;
let selecting=false,previewToken=0,previewUrl=null;
async function showPreview(r){
 const seq=++previewToken,fig=$('#mode-preview'),im=$('#preview-image');
 fig.hidden=true;if(previewUrl){URL.revokeObjectURL(previewUrl);previewUrl=null;im.removeAttribute('src')}
 if(!r.preview)return;
 const p=r.preview;try{const bytes=await verifiedBytes(new URL(p.filename,shellBase),p.sha256,1200000,p.bytes);if(seq!==previewToken||selecting)return;previewUrl=URL.createObjectURL(new Blob([bytes],{type:'image/webp'}));im.src=previewUrl;im.alt=modeLabels[r.id]+' 實際戰場預覽';fig.hidden=false;}catch(err){if(seq===previewToken)fig.hidden=true;}
}
const messages={duel:'單挑',crossroads:'聯軍',parallel:'三線戰場'};
const modeLabels={duel:'1 對 1',crossroads:'2 對 2',parallel:'3 對 3'};
const text=(el,s)=>{el.textContent=s};
try{
 if(!noWorker())throw Error('old service worker still controls entry');
 const sha=$('meta[name=vc-manifest-sha]').content;
 const bytes=await verifiedBytes(new URL('front-door-manifest.json',shellBase),sha,16384);
 const m=validate(JSON.parse(new TextDecoder().decode(bytes)));
 text(version,m.scope==='approved-release'?'版本 '+m.release:'開發中 · 尚未開放');
 const usable=m.modes.filter(r=>admitted(m,r));
 if(!usable.length){text(status,'目前未有通過完整試玩驗證嘅戰局。');}
 for(const r of usable){
 const b=document.createElement('button'),crest=document.createElement('span'),label=document.createElement('span'),small=document.createElement('small');
 b.className='start';crest.className='herald';crest.textContent='◆';label.textContent=modeLabels[r.id]+'   '+messages[r.id];small.textContent='開始戰局';
 b.append(crest,label,small);roster.append(b);
 b.addEventListener('focus',()=>showPreview(r));b.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')showPreview(r)});
 b.addEventListener('click',async e=>{
 if(!e.isTrusted||selecting||!noWorker())return;selecting=true;
 for(const q of roster.querySelectorAll('button'))q.disabled=true;
 text(status,'正在核對戰局版本…');
 try{
 const target=exactRoute(base,m,r);
 await verifiedBytes(target,r.entry_sha256,131072,r.entry_bytes);
 if(!noWorker())throw Error('stale controller');
 // Destination must already be independently proven one-start native handoff.
 // Fragment is explicit fresh New intent; no simulated input and no auto retry.
 target.hash='new='+r.id+'&intent='+crypto.randomUUID()+'&release='+m.release;
 target.searchParams.set('launch',crypto.randomUUID());location.replace(target.href);
 }catch(err){selecting=false;for(const q of roster.querySelectorAll('button'))q.disabled=false;text(status,'未能確認最新戰局。請重新開啟此入口。');}
 });
 }
 if(usable.length)showPreview(usable[0]);
 else if(m.observedPreview){
 const p=m.observedPreview;try{const bytes=await verifiedBytes(new URL(p.filename,shellBase),p.sha256,1200000,p.bytes);previewUrl=URL.createObjectURL(new Blob([bytes],{type:'image/png'}));const im=$('#preview-image');im.src=previewUrl;im.alt='2 對 2 真實原生開局截圖，未完成試玩驗證';text($('#mode-preview figcaption'),'2 對 2 實際開局 · 未完成試玩驗證');$('#mode-preview').hidden=false;}catch(err){}
 }
 // Held modes are simple noninteractive note, not a disabled card maze.
 const heldModes=m.modes.filter(r=>!admitted(m,r));if(heldModes.length)text(held,heldModes.map(r=>modeLabels[r.id]).join(' · ')+' 尚未開放');
 // No asset packs fetched, no synthetic native click. Pointer freshness
 // is separately enforced at stable root before this immutable page.
}catch(err){text(status,'未能確認最新遊戲版本。未載入任何舊戰局。');}
