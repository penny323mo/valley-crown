"""R29 current-native completed military facility handoff, one contextual tap."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1: raise ValueError("production anchor "+a)
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'import {mountQuickWorker}', 'import {mountQuickFacility} from "./compatibility-quick-facility-r29.mjs";\nimport {mountQuickWorker}')
 a=' const intelligence=mountSelectionIntelligence('
 b=''' const quickFacility=mountQuickFacility({host,mapbox,canvas,deckToggle,deck,getShown:()=>snapshot,getCurrent:()=>client.snapshot,getEvidence:()=>result,ready:()=>available()&&active.size===0&&!multi,sameView:sameVisibleCamera,onPick(q){let rid=null;run(()=>{const state=client.snapshot;if(!available()||active.size!==0||multi||!sameVisibleCamera()||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||state.hud.pending||state.hud.rally===true||blockedWorld(q.at)||document.elementFromPoint(...q.xy)!==canvas){worldFeedback.reject(null,"戰場已更新 · 未送出兵營點擊");return;}rid=client.worldTap(q.at);marchReadback.clear();worldFeedback.sent(rid,state,{type:"tap",xy:q.xy,at:q.at,shown:snapshot});onGesture({type:"r29-facility-world-tap",request_id:rid,session:q.session,facility_id:q.id,at:q.at,displayed_sequence:q.displayed_sequence,live_sequence:q.sequence,native_world_tap_only:true});});return rid;}});
 const intelligence=mountSelectionIntelligence('''
 s=once(s,a,b)
 s=s.replace('quickWorker.hide();','quickWorker.hide();quickFacility.hide();')
 s=once(s,'quickWorker.sync(s,renderReady());','quickWorker.sync(s,renderReady());quickFacility.sync(s,r,renderReady());')
 s=once(s,'reply(p){marchReadback.reply','reply(p){quickFacility.reply(p);marchReadback.reply')
 s=once(s,'quickWorker.dispose();','quickWorker.dispose();quickFacility.dispose();')
 return s
def overlay(p):
 return {'runtime/compatibility-quick-facility-r29.mjs':Path(__file__).with_name('quick-facility.mjs').read_bytes()}
