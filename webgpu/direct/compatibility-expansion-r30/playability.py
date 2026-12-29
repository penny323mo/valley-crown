"""Additive R30 native contextual action deck; no shared original edits."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R30 playability anchor '+a)
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {mountQuickFacility}', 'import {selectedCommandContext,actualContextOpenIntent,createContextDeckOpening} from "./contextual-command-r30.mjs";\nimport {mountQuickFacility}')
 s=once(s,'const selectionPlate=mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg});','''const selectionPlate=mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg});
 const r30ContextOpen=createContextDeckOpening();host.classList.add("vc-r30-contextual-command");
 const r30ContextStyle=make("link");r30ContextStyle.rel="stylesheet";r30ContextStyle.href=new URL("./contextual-command-r30.css",import.meta.url).href;host.append(r30ContextStyle);''')
 s=once(s,' function updateDeckToggle(row){',''' function r30SelectionDeck(s){
  const context=renderReady()?selectedCommandContext(s):null;
  if(context)setStableAttr(deckToggle,"data-r30-context",context.title);else deckToggle.removeAttribute("data-r30-context");
  const intent=r30ContextOpen.observe(s,renderReady());if(!intent)return;
  // Selection was already confirmed by an actual current native snapshot.
  // Consume one presentation intent, only after this frame's normal work.
  // If a finger, modal, camera change, pending order or newer context appears,
  // abandon rather than retry. No economic or combat command is sent here.
  queueMicrotask(()=>{const now=client.snapshot;if(closed||host.hidden||document.hidden||!now?.active||!now.input_allowed||!now.view||!available()||!sameVisibleCamera()||active.size||multi||nativeTouch||host.querySelector('[aria-modal="true"]:not([hidden])')||host.querySelector('.vc-economy-toggle[aria-expanded="true"]'))return;
   const row=actualContextOpenIntent(snapshot,now,intent);
   if(!row||actualDeckToggle?.token!==row.token||actualDeckToggle?.action!=="deck_open")return;
   run(()=>{const rid=client.command(row.token);commandDesk.sent(rid,now,row);onGesture({type:"command",request_id:rid,token:row.token,action:row.action,origin:"r30-native-contextual-deck",presentation_only:true,selection_key:intent.key});});
  });
 }
 function updateDeckToggle(row){''')
 s=once(s,'const view=selectedCurrent(s),hasSelection=view.rows.length>0;const military=militarySelection(s);','''const view=selectedCurrent(s),r30Context=renderReady()?selectedCommandContext(s):null,r30Keep=r30Context?.kind==="keep",hasSelection=view.rows.length>0||r30Keep;
  if(r30Keep){view.title="主城";view.detail="主城已選取 · 城務指令";setStableAttr(inspect,"data-r30-native-keep","true");}else inspect.removeAttribute("data-r30-native-keep");
  const military=militarySelection(s);''')
 s=once(s,'quickFacility.sync(s,r,renderReady());\n }','quickFacility.sync(s,r,renderReady());r30SelectionDeck(s);\n }')
 s=once(s,'if(!s?.active){selectionPlate.reset();','if(!s?.active){r30ContextOpen.reset();selectionPlate.reset();')
 return s

def overlay(p):
 return {'runtime/'+n:Path(__file__).with_name(n).read_bytes() for n in ('contextual-command-r30.mjs','contextual-command-r30.css')}
