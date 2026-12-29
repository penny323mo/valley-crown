"""R32 shallow landscape command ribbon. No native action or exclusion mutation."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R32 inspector exact anchor {s.count(a)}: {a[:120]}')
    return s.replace(a,b,1)

def transform_console(s):
    s='import {mountR32Ribbon} from "./field-action-ribbon-r32.mjs";\n'+s
    s=once(s,'const r31FieldHUD=mountFieldCommandHUD({host,top,msg,nativeText:msgText});','const r31FieldHUD=mountFieldCommandHUD({host,top,msg,nativeText:msgText});const r32Ribbon=mountR32Ribbon({host,inspect,deck});')
    s=once(s,'selectionPlate.sync(s,client.snapshot,renderReady());','selectionPlate.sync(s,client.snapshot,renderReady());r32Ribbon.sync(s,renderReady());')
    s=once(s,'if(!s?.active){r31ContextDeck.reset();','if(!s?.active){r32Ribbon.reset();r31ContextDeck.reset();')
    s=once(s,'r31FieldHUD.dispose();','r31FieldHUD.dispose();r32Ribbon.dispose();')
    return s

def transform_html(s):
    return once(s,'</head>','<link rel="stylesheet" href="runtime/field-action-ribbon-r32.css">\n</head>')

def overlay(src):
    return {'runtime/'+name:Path(__file__).with_name(name).read_bytes() for name in ('field-action-ribbon-r32.mjs','field-action-ribbon-r32.css')}
