"""R45 actual native command belt and retained explicit production tray."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
PINS={"runtime/compatibility-expansion-r44-console.mjs":"28ac129ebb5d5d5f9a9f45f1d7a303a5c72b8a908603b6565b94755b914c7e87","runtime/contextual-command-r31.mjs":"a6bec528ebbf2535456b27af59f24fb999099168149fbd65c31ef776e92bde06","runtime/compatibility-command-desk-r20.mjs":"6fe98f43e53b95afb9a678280fc9b01e642d16cd7db5d8a05c31883e3b80e064","runtime/contextual-command-r30.mjs":"fa572d1acd285ff3cc151590d33fbfdeedd855d2ec062065463697e832f3b729"}
def one(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R45 command belt anchor {a[:100]}: {s.count(a)}")
    return s.replace(a,b,1)
def transform_console(s):
    s=one(s,'import {createR31ContextDeck} from "./contextual-command-r31.mjs";','import {createR45ContextDeck,mountCommandBelt} from "./compatibility-command-belt-r45.mjs";')
    s=one(s,'const r31ContextDeck=createR31ContextDeck();host.classList.add','const r31ContextDeck=createR45ContextDeck();const r45Belt=mountCommandBelt({host,bottom,deck,cmds,svg,busy:()=>active.size!==0||multi||!!nativeTouch,readLast:s=>r31ContextDeck.readLast(s)});host.classList.add')
    s=one(s,'r32Ribbon.sync(s,renderReady());campaign.sync();','r32Ribbon.sync(s,renderReady());r45Belt.sync(s,client.snapshot,renderReady());campaign.sync();')
    s=one(s,'if(!s?.active){rallyTarget.hide();','if(!s?.active){r45Belt.reset();rallyTarget.hide();')
    s=one(s,'hide(){rallyTarget.hide();','hide(){r45Belt.reset();rallyTarget.hide();')
    s=one(s,'dispose(){rallyTarget.dispose();','dispose(){r45Belt.dispose();rallyTarget.dispose();')
    return s
def overlay(src):
    src=Path(src)
    for name,sha in PINS.items():
        if hashlib.sha256((src/name).read_bytes()).hexdigest()!=sha:raise ValueError("exact R45 command belt source pin "+name)
    return {"runtime/compatibility-command-belt-r45.mjs":(HERE/"compatibility-command-belt-r45.mjs").read_bytes()}
