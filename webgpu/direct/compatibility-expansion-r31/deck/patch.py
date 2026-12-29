from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R31 deck anchor: '+a[:180])
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {selectedCommandContext,actualContextOpenIntent,createContextDeckOpening} from "./contextual-command-r30.mjs";','''import {selectedCommandContext} from "./contextual-command-r30.mjs";
import {createR31ContextDeck} from "./contextual-command-r31.mjs";''')
 s=once(s,'const r30ContextOpen=createContextDeckOpening();host.classList.add("vc-r30-contextual-command");','const r31ContextDeck=createR31ContextDeck();host.classList.add("vc-r30-contextual-command","vc-r31-contextual-command");')
 s=once(s,'  if(!e.isTrusted)return;\n  compatTouch=null;','  if(!e.isTrusted)return;\n  r31ContextDeck.cancel();\n  compatTouch=null;')
 s=once(s,'if(!e.isTrusted||touchGeneratedClick(e))return;if(!nativeControlContext(b))','if(!e.isTrusted||touchGeneratedClick(e))return;r31ContextDeck.cancel();if(!nativeControlContext(b))')
 s=once(s,'  nativeControls.get(q.b)?.();','  r31ContextDeck.cancel();nativeControls.get(q.b)?.();')
 s=once(s,'const intent=r30ContextOpen.observe(s,renderReady());if(!intent)return;','const intent=r31ContextDeck.observe(s,renderReady(),performance.now());if(!intent)return;')
 s=once(s,'const row=actualContextOpenIntent(snapshot,now,intent);\n   if(!row||actualDeckToggle?.token!==row.token||actualDeckToggle?.action!=="deck_open")return;','''const row=r31ContextDeck.resolve(snapshot,now,intent);
   if(!row||actualDeckToggle?.token!==row.token||actualDeckToggle?.action!==intent.action)return;''')
 s=once(s,'run(()=>{const rid=client.command(row.token);commandDesk.sent(rid,now,row);onGesture({type:"command",request_id:rid,token:row.token,action:row.action,origin:"r30-native-contextual-deck",presentation_only:true,selection_key:intent.key});});','''run(()=>{const rid=client.command(row.token);
    // Preserve exact paid-training receipt in the command desk. The automatic
    // presentation collapse is independently visible in native routing.
    if(intent.action==="deck_open")commandDesk.sent(rid,now,row);
    onGesture({type:"command",request_id:rid,token:row.token,action:row.action,origin:intent.origin,presentation_only:true,selection_key:intent.key,confirmed_training_request_id:intent.requestId??null});});''')
 s=once(s,'const intended=client.snapshot;const rid=client.command(cmd.token);marchReadback.clear();commandDesk.sent(rid,intended,cmd);','const intended=client.snapshot;const rid=client.command(cmd.token);r31ContextDeck.trackTraining(rid,intended,cmd,performance.now());marchReadback.clear();commandDesk.sent(rid,intended,cmd);')
 s=once(s,'if(!s?.active){r30ContextOpen.reset();','if(!s?.active){r31ContextDeck.reset();')
 s=once(s,'sync,reply(p){quickFacility.reply(p);','sync,reply(p){r31ContextDeck.reply(p,client.snapshot,performance.now());quickFacility.reply(p);')
 s=once(s,'hide(){keepAid.hide();','hide(){r31ContextDeck.cancel();keepAid.hide();')
 s=once(s,'dispose(){keepAid.dispose();','dispose(){r31ContextDeck.reset();keepAid.dispose();')
 return s

def overlay(src):
 return {'runtime/contextual-command-r31.mjs':Path(__file__).with_name('contextual-command-r31.mjs').read_bytes()}
