/** Private, separate 6P live native receiver. No gameplay input dispatcher,
 * no draw lease, no hidden native canvas. Explicit read-only view. */
import {createSixAuthority,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';
const PROTOCOL='vc-crossroads-render/1';
export function installSixHost(target=window){
 if(target.ValleyCrownRenderBridge)throw Error('HOLD_R39_SIX host already installed');
 const authority=createSixAuthority();let last=null,scene=null,arena=null,canvas=null,button=null,close=null,status=null,frame=null,epoch=0,opening=false,shown=false,lastFault=null,seen=0,rejected=0,attached=false;
 function hide(){epoch++;opening=false;shown=false;scene?.dispose();scene=null;if(arena)arena.hidden=true;if(button)button.hidden=!last?.active;if(status)status.textContent='';}
 function setActive(a){
  last=a;
  if(!button)return;
  if(!a?.active){hide();button.hidden=true;return;}
  if(shown){scene?.sync(a);button.hidden=true;}else if(!opening)button.hidden=false;
 }
 function place(){
  if(!arena||!shown)return;
  const native=document.getElementById('canvas'),r=native?.getBoundingClientRect();if(!r||r.width<=0||r.height<=0){hide();return;}
  Object.assign(arena.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
 }
 function refresh(){
  if(!shown){frame=null;return;}
  place();const r=scene?.read();if(status){status.textContent=r?.actualFrame?'同步六人原生戰場・Tick '+r.tick+'・已渲染 '+r.rendered.length+'・未有來源 '+r.missing.length:'載入已核實美術…';if(r?.error)status.textContent='3D 預覽未確認：'+r.error;}
  frame=requestAnimationFrame(refresh);
 }
 async function open(e){
  if(!e?.isTrusted||!last?.active||opening||shown)return;
  if(!arena||!canvas)return;opening=true;button.hidden=true;arena.hidden=false;status.textContent='載入已核實美術…';const gen=++epoch;
  try{
   const mod=await import('./compatibility-six-scene-r39.mjs');
   if(gen!==epoch||!last?.active)return;
   const next=await mod.createSixScene({canvas,assetBase:new URL('../assets/',import.meta.url),pixelRatio:devicePixelRatio||1});
   if(gen!==epoch||!last?.active){next.dispose();return;}
   scene=next;opening=false;shown=true;place();scene.sync(last);if(!frame)frame=requestAnimationFrame(refresh);
  }catch(e){lastFault=String(e);hide();if(button){button.title='3D preview held: '+lastFault;button.textContent='3D 預覽未確認';}}
 }
 function ui(){
  if(button)return;
  button=document.createElement('button');button.type='button';button.id='vc-r39-six-preview';button.textContent='3D 戰場預覽';button.hidden=!last?.active;
  Object.assign(button.style,{position:'fixed',zIndex:'10001',bottom:'max(10px, env(safe-area-inset-bottom))',left:'50%',transform:'translateX(-50%)',minHeight:'44px',padding:'8px 16px',background:'#23332c',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'5px',font:'bold 14px system-ui',touchAction:'manipulation'});
  button.addEventListener('click',open);document.body.append(button);
  arena=document.createElement('section');arena.id='vc-r39-six-readonly';arena.hidden=true;Object.assign(arena.style,{position:'fixed',zIndex:'10002',inset:'0',background:'#17201b',overflow:'hidden',touchAction:'none'});
  // Explicit inspection masks input while shown. Closing restores original
  // native canvas unchanged. No gameplay forwarding or native state changes.
  canvas=document.createElement('canvas');canvas.id='vc-r39-six-render';Object.assign(canvas.style,{display:'block',width:'100%',height:'100%',visibility:'hidden'});arena.append(canvas);
  status=document.createElement('div');status.setAttribute('role','status');Object.assign(status.style,{position:'absolute',top:'8px',left:'8px',padding:'7px',color:'#efdeb2',background:'#17231fdd',font:'13px system-ui',border:'1px solid #b59a62'});arena.append(status);
  close=document.createElement('button');close.type='button';close.id='vc-r39-six-preview-close';close.textContent='返回原生戰局';Object.assign(close.style,{position:'absolute',right:'10px',bottom:'10px',minHeight:'44px',padding:'8px 12px',background:'#25352c',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui'});close.addEventListener('click',e=>{if(e.isTrusted)hide();});arena.append(close);
  const note=document.createElement('div');note.textContent='只讀實際戰場預覽・非正式可玩渲染';Object.assign(note.style,{position:'absolute',bottom:'12px',left:'10px',padding:'5px',background:'#18231fce',color:'#efdeb2',font:'11px system-ui'});arena.append(note);document.body.append(arena);
 }
 const host={enabled:true,protocol:PROTOCOL,six_authority_profile:SIX_PROFILE,attach(cb){if(typeof cb!=='function')throw Error('HOLD_R39_SIX native callback');attached=true;},detach(){attached=false;authority.clear();last=null;hide();},
  receive(encoded){try{
   const p=JSON.parse(encoded);if(p?.schema!==PROTOCOL)throw Error('wrong native packet schema');const raw=p.snapshot;
   if(last?.active&&raw?.active&&(raw.session<last.session||raw.session===last.session&&raw.sequence<=last.sequence))return; // never replay stale rows
   const a=authority.validate(raw);seen++;lastFault=null;setActive(a);
  }catch(e){rejected++;lastFault=String(e);authority.clear();last=null;hide();}}
 };
 target.ValleyCrownRenderBridge=host;
 target.ValleyCrownSixPresentation=Object.freeze({read:()=>({
  profile:SIX_PROFILE,nativeAttached:attached,acceptedPackets:seen,rejectedPackets:rejected,hostFault:lastFault,active:last?.active===true,session:last?.session??null,sequence:last?.sequence??null,tick:last?.tick??null,authority:last?.proof??null,
  nativeRows:last?.rows?Object.fromEntries(Object.entries(last.rows).map(([k,v])=>[k,v.length])):null,exactMasks:last?.masks?.size??0,previewOpen:shown,renderer:scene?.read()??null,readOnly:true,playable:false,nativeDrawLease:false,public:false
 })});
 if(document.body)ui();else document.addEventListener('DOMContentLoaded',ui,{once:true});
 return host;
}
