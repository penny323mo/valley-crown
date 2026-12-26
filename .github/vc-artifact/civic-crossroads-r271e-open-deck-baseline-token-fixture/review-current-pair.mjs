/** Explicit read-only same-packet actual browser visual review. Never attach
 * native host or send gameplay actions. A signed actual raw capture is a
 * prerequisite. This module does not invent data, controls, or screenshots. */
import {createDynamicBattle} from './dynamic-battle-scene.mjs';
import {validateSnapshot} from './bridge-client.mjs';
import {mountBattleConsole as mountBaseline} from './baseline/battle-console-portraits.mjs';
import {mountBattleConsole as mountPremium} from './battle-console-portraits.mjs';
import {loadVerifiedCommandPortraits as loadBaselinePortraits} from './baseline/verified-command-portraits.mjs';
import {loadVerifiedCommandPortraits as loadPremiumPortraits} from './verified-command-portraits.mjs';
const C=(v,m)=>{if(!v)throw Error('HOLD current same-packet premium review: '+m)};
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
export async function createReadOnlyCurrentPair({parent,packetURL,packetPin,captureProof,sceneOptions,portraitOptions,viewport}){
 C(parent instanceof HTMLElement&&viewport.join(',')===[innerWidth,innerHeight].join(',')&&['844,390','568,320'].includes(viewport.join(',')),'actual mobile viewport');
 const opening=captureProof?.scope==='opening-no-selection'&&captureProof.actual_real_native_resume_reply===true&&captureProof.actual_raw_worker_selected===false&&captureProof.actual_same_displayed_packet===false&&captureProof.actual_packet_is_earlier_real_native_resume_reply_not_displayed_original===true&&captureProof.actual_raw_paid_deck_open===false&&captureProof.actual_original_browser_receipt_sha256==='a6e942ffe1b3463138f4aa62f2eccc48d6230dbae07c9629454e5b312a8c9e14'&&captureProof.actual_original_independent_safe_scope_sha256==='22f1b73540999408f97c7610fd88fe73be52e4d0819a716e9c3b0372fc52fe2d';
 const selected=captureProof?.actual_raw_worker_selected===true&&captureProof.actual_same_displayed_packet===true;
 C(captureProof?.actual_live_browser===true&&(opening||selected)&&captureProof.actual_no_fallback===true&&captureProof.actual_safe_viewport===true&&captureProof.actual_backend==='webgpu'&&captureProof.public===false&&captureProof.packet_sha256===packetPin.sha256,'actual native opening or exact live selected worker capture proof');
 const url=new URL(packetURL,location.href);C(url.origin===location.origin,'same origin exact packet');const r=await fetch(url,{cache:'no-store',redirect:'error'});C(r.ok,'actual packet available');const b=await r.arrayBuffer();C(b.byteLength===packetPin.bytes&&await sha(b)===packetPin.sha256,'immutable actual capture exact bytes');const raw=JSON.parse(new TextDecoder().decode(b)),s=validateSnapshot(raw,{nonwoodArt:true});
 C(s.active&&s.lineage===3&&s.seat===0&&s.input_allowed===true&&s.hud.lifecycle_state==='battle'&&s.session===captureProof.session&&s.sequence===captureProof.sequence&&s.tick===captureProof.tick&&(opening?s.hud.selected.length===0&&s.hud.facility===-1&&s.hud.commands.length===1&&s.hud.commands[0].action==='deck_open':s.hud.selected.length===1&&s.actors.some(a=>a.id===s.hud.selected[0]&&a.seat===0&&a.selected&&a.kind==='worker')),'exact actual opening/selected worker state');
 C((opening?captureProof.worker_id===null:s.hud.selected[0]===captureProof.worker_id)&&JSON.stringify(s.hud.commands.map(x=>[x.token,x.method,x.action,x.label]))===JSON.stringify(captureProof.commands),'actual current native command rows exact');
 C(captureProof.scope==="actual-opened-worker-deck"&&captureProof.actual_raw_deck_open===true&&captureProof.actual_raw_paid_deck_open===false&&captureProof.actual_no_paid_or_save===true&&s.hud.commands.length===7&&s.hud.commands.some(x=>x.action==="deck_close"),"exact actual opened deck capture no payment");
 const actualPaidRows=s.hud.commands.filter(x=>Array.isArray(x.display_cost)&&x.display_cost.length===3&&x.display_cost.some(Boolean));
 C(!captureProof.actual_raw_paid_deck_open||actualPaidRows.length>0,'genuine actual paid deck rows');
 const reject=()=>{throw Error('read-only same-packet visual review; no game request')};let requestAttempts=0;const deny=()=>{requestAttempts++;reject()};
 const client=Object.freeze({snapshot:s,command:deny,lifecycle:deny,worldTap:deny,worldBox:deny,camera:deny,placementPreview:deny});
 const canvas=document.createElement('canvas');canvas.className='vc-world';
 const layer=document.createElement('main'); layer.dataset.actualSamePacketReview='true';Object.assign(layer.style,{position:'fixed',inset:'0',overflow:'hidden',margin:'0',padding:'0'});parent.append(layer);
 const shield=document.createElement('div');shield.dataset.reviewInputShield='true';Object.assign(shield.style,{position:'fixed',inset:'0',zIndex:'2147483647',pointerEvents:'auto',background:'transparent'});parent.append(shield);
 let activeView=null,scene=null,frame=null,basePortraits=null,premiumPortraits=null,arm=null;
 const before=JSON.stringify(raw),fixedNow=1000;
 async function mount(which){
  C(['baseline','premium'].includes(which)&&arm!==which,'distinct review arm');
  if(activeView)activeView.dispose();const portraits=which==='baseline'?(basePortraits??=await loadBaselinePortraits(portraitOptions)):(premiumPortraits??=await loadPremiumPortraits(portraitOptions));
  activeView=(which==='baseline'?mountBaseline:mountPremium)({parent:layer,client,canvas,onNativeMenu:deny,onHold:reject,onGesture:deny,expectedBackend:'webgpu',verifiedPortraits:portraits,placementPreview:!opening,...(which==='premium'?{premiumCurrent:true}:{})});
  if(!scene){scene=await createDynamicBattle({...sceneOptions,canvas,expectedBackend:'webgpu'});frame=scene.sync(s,fixedNow);C(frame.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&frame.actual_backend==='webgpu'&&frame.missing.length===0&&frame.session===s.session&&frame.sequence===s.sequence&&frame.tick===s.tick&&!frame.actual_world_geometry_loaded,'actual genuine current scene');}
  const rendered=scene.frame(fixedNow);C(rendered?.actual_render_frame===true&&rendered.source_sequence===s.sequence&&rendered.simulation_advanced_by_renderer===false,"actual same immutable frame redraw");
  activeView.sync(s,frame);await document.fonts.ready;
  await Promise.all([...activeView.host.querySelectorAll('img')].map(x=>x.decode()));await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  const d=await scene.firstFrameEvidence(),rect=canvas.getBoundingClientRect();C(d.actual_gpu_queue_completed&&!d.device_lost&&!d.uncaptured_errors.length,'actual healthy WebGPU');C(rect.x===0&&rect.y===0&&rect.width===viewport[0]&&rect.height===viewport[1],'same exact mobile canvas');C(requestAttempts===0&&JSON.stringify(raw)===before,'no input or source mutation');arm=which;
  const dom=[...activeView.host.querySelectorAll("button[data-actual-action]")].filter(x=>!x.closest("[hidden]")&&getComputedStyle(x).display!=="none").map(x=>{const r=x.getBoundingClientRect();return{action:x.dataset.actualAction,token:x.dataset.actualToken,label:x.getAttribute("aria-label"),rect:[r.x,r.y,r.width,r.height],portrait:x.querySelector("img[data-actual-portrait]")?.dataset.actualPortrait??null,hasPrice:!!x.querySelector(".vc-command-price")};});
  const bust=activeView.host.querySelector(".vc-selection-portrait img[data-actual-crop]"),actualBust=bust?{source:bust.dataset.actualPortrait,crop:bust.dataset.actualCrop,loaded:bust.complete&&bust.naturalWidth===256}:null;
  // Return actual DOM witness before any fixture-only gate so the actual
  // browser original PNG is preserved even if the gate holds. The existing
  // baseline closure uses native token, but not all baseline DOM buttons
  // expose data-actual-token. Do not modify the actual baseline.
  const domCheck=dom.every(x=>s.hud.commands.filter(c=>c.action===x.action&&c.label===x.label&&(which==="baseline"?(x.token===undefined||x.token===c.token):x.token===c.token)).length===1&&x.rect[2]>=43.9&&x.rect[3]>=43.9&&!x.hasPrice);
  const exactPremium=which==="baseline"?null:dom.length===s.hud.commands.length&&new Set(dom.map(x=>x.token)).size===dom.length&&dom.some(x=>x.action==="barracks"&&x.portrait==="complete-barracks")&&actualBust?.source==="worker-team0"&&actualBust.crop==="78,26,96,96"&&actualBust.loaded;
  return {arm,actual_opened_deck_visible_dom:dom,actual_dom_exact_native_labels:domCheck,actual_dom_strict_premium_tokens:exactPremium,actual_dom_baseline_token_attribute_missing:which==="baseline"?dom.filter(x=>x.token===undefined).length:0,actual_source_bust:actualBust,actual_browser:true,actual_same_packet_review:true,source_packet:packetPin,source_session:s.session,source_sequence:s.sequence,source_tick:s.tick,worker:s.hud.selected[0]??null,actual_review_scope:captureProof.scope,actual_original_native_reply_not_same_displayed_frame:opening,actual_paid_rows:actualPaidRows.map(x=>({token:x.token,action:x.action,method:x.method,label:x.label,price:x.display_cost})),actual_native_commands:s.hud.commands.map(x=>({token:x.token,label:x.label,action:x.action,method:x.method})),actual_screen_viewport:viewport,actual_same_gpu_scene_instance:true,actual_same_fixed_render_time:fixedNow,actual_frame_redraw:rendered,actual_device:d,actual_no_requests:true,readonly_overlay:true,public:false};
 }
 return {mount,dispose(){activeView?.dispose();scene?.dispose();basePortraits?.dispose();premiumPortraits?.dispose();shield.remove();layer.remove();},get requestAttempts(){return requestAttempts;}};
}
