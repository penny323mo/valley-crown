"""Additive R31 status rail. Operates on a console copy, never source hardlinks."""
from pathlib import Path

def _one(s,old,new):
    if s.count(old)!=1:
        raise ValueError(f"R31 HUD expected exactly one occurrence: {old!r}, got {s.count(old)}")
    return s.replace(old,new,1)

def transform_console(s: str) -> str:
    s='import {makeResourceRelief,mountFieldCommandHUD} from "./field-command-hud-r31.mjs";\n'+s
    s=_one(s,'box.append(svg(k),title,v,cargo);','box.append(makeResourceRelief(k)??svg(k),title,v,cargo);')
    s=_one(s,'const commandDesk=mountNativeCommandDesk({host,msg});','const commandDesk=mountNativeCommandDesk({host,msg});const r31FieldHUD=mountFieldCommandHUD({host,top,msg,nativeText:msgText});')
    s=_one(s,'msgText.textContent=[s.hud.status,contextHint(s,!!placement?.scope(s))].filter(Boolean).join(" · ");','r31FieldHUD.sync(s.hud.status,contextHint(s,!!placement?.scope(s)));')
    s=_one(s,'commandDesk.dispose();intelligence.dispose();worldFeedback.dispose();','commandDesk.dispose();intelligence.dispose();worldFeedback.dispose();r31FieldHUD.dispose();')
    return s

def overlay(src: Path):
    here=Path(__file__).resolve().parent
    return {"runtime/"+f:(here/f).read_bytes() for f in ("field-command-hud-r31.mjs","field-command-hud-r31.css")}
