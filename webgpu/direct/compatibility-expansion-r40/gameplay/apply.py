"""R40 additive exact native resource shortcuts; import-safe."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R40 anchor {a[:90]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_console(s):
 s=one(s,'import {mountBuildingLens} from "./compatibility-building-lens-r39.mjs";','import {mountBuildingLens} from "./compatibility-building-lens-r39.mjs";\nimport {mountResourceOrders,resourceOrderTarget} from "./compatibility-resource-orders-r40.mjs";')
 s=one(s,'const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();};','let resourceOrders=null;const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();resourceOrders?.invalidate();};')
 s=one(s,'listen(canvas,"pointerdown",e=>run(()=>{if(!e.isTrusted||!available()||!pointInside(canvas,e))return;','listen(canvas,"pointerdown",e=>run(()=>{if(!e.isTrusted||!available()||!pointInside(canvas,e))return;resourceOrders?.invalidate();')
 s=one(s,' const lens=mountBuildingLens({',' const lens=mountBuildingLens({')
 anchor=' function sync(s,r){'
 payload=''' resourceOrders=mountResourceOrders({host,mapbox:buildingDock,canvas,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result,ready:()=>available()&&sameVisibleCamera()&&!active.size&&!multi&&!nativeTouch&&!host.querySelector('[aria-modal="true"]:not([hidden])')&&!host.querySelector('.vc-economy-toggle[aria-expanded="true"]'),onOrder(q){let rid=null;run(()=>{const state=client.snapshot;if(!available()||!sameVisibleCamera()||active.size||multi||nativeTouch||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||blockedWorld(q.at)||document.elementFromPoint(...q.xy)!==canvas)return;const t=resourceOrderTarget(snapshot,state,result,canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,q.kind);if(!t||t.stock_id!==q.stock_id||JSON.stringify(t.selected_ids)!==JSON.stringify(q.selected_ids))return;economy.dismissForWorldGesture();r31ContextDeck.cancel();resetGesture();marchReadback.clear();groupTask.clear();rid=client.worldTap(q.at);groupTask.sent(rid,state,snapshot,{type:"tap",directActor:false,hostile:false,militaryGround:false});worldFeedback.sent(rid,state,{type:"tap",actor:null,xy:q.xy,at:q.at,shown:snapshot});onGesture({type:"r40-native-resource-order",request_id:rid,session:q.session,sequence:q.sequence,tick:q.tick,stock_id_intended:q.stock_id,resource_kind:q.kind,cell:q.cell,at:q.at,selected_ids:q.selected_ids,worker_before:q.worker_before,eligible_empty_ids:q.eligible_empty_ids,native_world_tap_only:true});});return rid;},onReceipt:r=>{const {kind,...receipt}=r;onGesture(kind===undefined?receipt:{...receipt,resource_kind:kind});}});\n'''
 s=one(s,anchor,payload+anchor)
 s=one(s,'if(!s?.active){lens.hide();','if(!s?.active){resourceOrders.hide();lens.hide();')
 s=one(s,'campaign.sync();intelligence.sync();drawMap(s);','campaign.sync();intelligence.sync();resourceOrders.sync();drawMap(s);')
 s=one(s,'reply(p){lens.reply(p);','reply(p){resourceOrders.reply(p);lens.reply(p);')
 s=one(s,'hide(){lens.hide();','hide(){resourceOrders.hide();lens.hide();')
 s=one(s,'dispose(){lens.dispose();','dispose(){resourceOrders.dispose();lens.dispose();')
 return s
def overlay(src):
 return {'runtime/compatibility-resource-orders-r40.mjs':(HERE/'compatibility-resource-orders-r40.mjs').read_bytes()}
