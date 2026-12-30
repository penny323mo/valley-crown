"""Add native-camera stock locator to exact R40 console, no engine mutation."""
from pathlib import Path
HERE=Path(__file__).resolve().parent

def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R41 stock locator anchor {a[:90]}: {s.count(a)}')
    return s.replace(a,b,1)

def transform_console(s):
    s=one(s,'import {mountBuildingLens} from "./compatibility-building-lens-r39.mjs";','import {mountBuildingLens} from "./compatibility-building-lens-r39.mjs";\nimport {mountStockLocator} from "./compatibility-stock-locator-r41.mjs";')
    s=one(s,'let resourceOrders=null;const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();resourceOrders?.invalidate();};','let resourceOrders=null,stockLocator=null;const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();resourceOrders?.invalidate();stockLocator?.hide();};')
    s=one(s,'resourceOrders?.invalidate();economy.dismissForWorldGesture();','resourceOrders?.invalidate();stockLocator?.hide();economy.dismissForWorldGesture();')
    s=one(s,'marchReadback.clear();groupTask.clear();rid=client.worldTap(q.at);','marchReadback.clear();groupTask.clear();stockLocator?.hide();rid=client.worldTap(q.at);')
    anchor=' function sync(s,r){'
    payload=''' stockLocator=mountStockLocator({host,mapbox:buildingDock,canvas,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result,ready:()=>available()&&sameVisibleCamera()&&!active.size&&!multi&&!nativeTouch&&!host.querySelector('[aria-modal="true"]:not([hidden])')&&!host.querySelector('.vc-economy-toggle[aria-expanded="true"]'),onCamera(q){let rid=null;run(()=>{const state=client.snapshot;if(!available()||!sameVisibleCamera()||active.size||multi||nativeTouch||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||state.hud.pending||state.hud.rally===true||JSON.stringify(state.hud.selected.slice().sort((a,b)=>a-b))!==JSON.stringify(q.selected_ids))return;economy.dismissForWorldGesture();r31ContextDeck.cancel();resetGesture();rid=client.camera(q.pan,1);onGesture({type:"r41-native-stock-locate",request_id:rid,session:q.session,sequence:q.sequence,tick:q.tick,stock_id:q.stock_id,resource_kind:q.kind,selected_ids:q.selected_ids,cell:q.cell,pan:q.pan,native_camera_only:true,assignment_issued:false});});return rid;},onReceipt:onGesture});
'''
    s=one(s,anchor,payload+anchor)
    s=one(s,'drawMap(s);atlas.sync(s);','stockLocator.sync();drawMap(s);atlas.sync(s);')
    s=one(s,'reply(p){resourceOrders.reply(p);lens.reply(p);','reply(p){stockLocator.reply(p);resourceOrders.reply(p);lens.reply(p);')
    s=one(s,'dispose(){resourceOrders.dispose();lens.dispose();','dispose(){stockLocator.dispose();resourceOrders.dispose();lens.dispose();')
    return s

def overlay(src):
    return {'runtime/compatibility-stock-locator-r41.mjs':(HERE/'compatibility-stock-locator-r41.mjs').read_bytes()}
