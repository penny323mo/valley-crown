"""R39 exact UI-only transformations. Imports have no side effects."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
def once(s,a,b):
 assert s.count(a)==1,(a[:160],s.count(a))
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'import {mountConstructionTracker} from "./compatibility-construction-tracker-r18.mjs";','import {mountConstructionTracker} from "./compatibility-construction-tracker-r39.mjs";\nimport {mountBuildingLens} from "./compatibility-building-lens-r39.mjs";')
 s=once(s,'from "./compatibility-direct-own-keep-r22.mjs"','from "./compatibility-direct-own-keep-r39.mjs"')
 s=once(s,'const keepAid=mountKeepAid({host,canvas,','const buildingDock=make("div","vc-r39-building-dock");mapbox.append(buildingDock);const keepAid=mountKeepAid({host,canvas,mapbox:buildingDock,')
 s=once(s,'const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});','''const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});
 const lens=mountBuildingLens({host,mapbox:buildingDock,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result,ready:()=>available()&&sameVisibleCamera()&&!active.size&&!multi&&!nativeTouch&&!host.querySelector('[aria-modal="true"]:not([hidden])'),onCamera(q){let rid=null;run(()=>{const state=client.snapshot;if(!available()||!sameVisibleCamera()||active.size||multi||nativeTouch||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||state.hud.pending||state.hud.rally===true)return;economy.dismissForWorldGesture();rid=client.camera(q.pan,q.zoom);onGesture({type:"r39-building-lens",request_id:rid,session:q.session,entity_type:q.type,entity_id:q.id,pan:q.pan,zoom:q.zoom,native_camera_only:true});});return rid;},onReceipt:onGesture});''')
 s=once(s,'keepAid.sync();commandDesk.sync','keepAid.sync();lens.sync();commandDesk.sync')
 s=once(s,'if(!s?.active){r32Ribbon.reset()','if(!s?.active){lens.hide();r32Ribbon.reset()')
 s=once(s,'reply(p){r31ContextDeck.reply','reply(p){lens.reply(p);r31ContextDeck.reply')
 s=once(s,'worldFeedback.reply(p,client.snapshot);if(!r38Result.selection_confirmed)','const shownReceipt=worldFeedback.reply(p,client.snapshot);if(shownReceipt&&!r38Result.selection_confirmed)')
 s=once(s,'hide(){r38Detach=null;','hide(){lens.hide();r38Detach=null;')
 s=once(s,'dispose(){r38Detach=null;','dispose(){lens.dispose();r38Detach=null;')
 return s
def tracker(s):
 # Keep exact native work summary and inspector phase rail. Do not put
 # opaque world plaques over any model; use real native ground outlines.
 start='  // Pending placement and native menus take precedence.'
 end='  hide(overlay,kept.size===0);'
 assert s.count(start)==s.count(end)==1
 i=s.index(start);j=s.index(end,i)+len(end)
 return s[:i]+'''  // Complete and in-progress identity remains in actual message summary and
  // selected-building inspector. The world stays free of opaque site panels.
  clearPins();
  overlay.dataset.r39WorldPlaques="off";'''+s[j:]
def keep(s):
 s=once(s,'mountKeepAid({host,canvas,getShown','mountKeepAid({host,canvas,mapbox,getShown')
 start=s.index(" const st=document.createElement('style');st.textContent=");end=s.index("let press=null,closed=false;",start)
 old=s[start:end]
 new=''' const st=document.createElement('style');st.textContent='.vc-battle .vc-r39-building-dock{display:flex;flex-wrap:wrap;gap:2px;align-items:stretch;width:100%;min-width:0}.vc-r39-building-dock:has(>button:not([hidden])){margin-top:3px}.vc-battle .vc-r39-building-dock>button{min-width:44px;min-height:44px;flex:1 0 44px;width:auto}.vc-battle .vc-native-keep-aid{position:static;transform:none;display:grid;grid-template-rows:17px 13px;align-content:center;justify-items:center;gap:1px;padding:2px;color:#f3e3ad;background:linear-gradient(#3b493cdb,#10221de0);border:1px solid #d6bd80;box-shadow:0 2px 7px #0008;touch-action:manipulation;font-size:10px;line-height:1}.vc-native-keep-aid svg{width:22px;height:18px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linejoin:round}.vc-native-keep-aid[data-press=true]{border-color:#fff0cb;background:#655732}.vc-native-keep-aid[hidden]{display:none!important}';
 host.append(st);mapbox.append(b);b.dataset.r39KeepDock="true";'''
 s=s[:start]+new+s[end:]
 s=once(s,"const r=host.getBoundingClientRect();b.style.left=(q.xy[0]-r.left)+'px';b.style.top=(q.xy[1]-r.top)+'px';b.hidden=false;","b.hidden=false;")
 return s
def overlay(src):
 p=Path(src)/'runtime'
 return {'runtime/compatibility-building-lens-r39.mjs':(HERE/'compatibility-building-lens-r39.mjs').read_bytes(),
         'runtime/compatibility-construction-tracker-r39.mjs':tracker((p/'compatibility-construction-tracker-r18.mjs').read_text()).encode(),
         'runtime/compatibility-direct-own-keep-r39.mjs':keep((p/'compatibility-direct-own-keep-r22.mjs').read_text()).encode()}
