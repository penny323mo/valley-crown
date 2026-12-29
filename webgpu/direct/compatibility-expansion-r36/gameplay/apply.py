"""Composable R36 group task readback, additive exact native UI only."""
from pathlib import Path

def one(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f'R36 group task expected exactly one anchor: {old[:110]!r}')
    return s.replace(old, new, 1)

def transform_console(s):
    s=one(s,'import {createNativeMarchReadback,paintMarchReadback} from "./compatibility-native-march-r19.mjs";',
        'import {createNativeMarchReadback,paintMarchReadback} from "./compatibility-native-march-r19.mjs";\nimport {createGroupTaskReadback,paintGroupTask} from "./compatibility-group-task-r36.mjs";')
    s=one(s,'const marchReadback=createNativeMarchReadback();',
        'const marchReadback=createNativeMarchReadback(),groupTask=createGroupTaskReadback();\n const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();};')
    # Clear on all existing selection, orders, hide, disposal. Keep exact
    # conditional syntax/ordering by replacing calls with a single helper.
    a='marchReadback.clear();'
    if s.count(a)!=13: raise ValueError(f'R36 changed march cancellation anchors {s.count(a)}')
    s=s.replace(a,'clearMarchAndGroup();')
    s=one(s,'const clearMarchAndGroup=()=>{clearMarchAndGroup();groupTask.clear();};','const clearMarchAndGroup=()=>{marchReadback.clear();groupTask.clear();};')
    # worldTap remains exactly one single native call. Capture only for
    # direct contextual taps; other actions clear the observation.
    s=one(s,'else marchReadback.sent(rid,state,target.at,!!q.actorIntent);worldFeedback.sent',
        'else marchReadback.sent(rid,state,target.at,!!q.actorIntent);groupTask.sent(rid,state,snapshot,{type:"tap",directActor:!!q.actorIntent,hostile:!!target.hostileContact,militaryGround:!!target.militaryGround});worldFeedback.sent')
    s=one(s,'marchReadback.reply(p,client.snapshot);if(commandDesk.reply',
        'marchReadback.reply(p,client.snapshot);const r36Gather=groupTask.reply(p,client.snapshot);if(r36Gather)onGesture(r36Gather);if(commandDesk.reply')
    s=one(s,'const actualGroup=groupSelection(s);groupModes.hidden=!actualGroup||actualGroup.rows.length<2;',
        'const actualGroup=groupSelection(s);groupModes.hidden=!actualGroup||actualGroup.rows.length<2;\n  const r36Task=groupTask.observe(s,client.snapshot,renderReady());')
    s=one(s,'setStableText(groupModes,summary.text+" · "+(military?"點空地行軍":"點空地行軍／點目標下令"));',
        'if(!r36Task)setStableText(groupModes,summary.text+" · "+(military?"點空地行軍":"點空地行軍／點目標下令"));')
    s=one(s,'setStableAttr(groupModes,"aria-label","實際部隊狀態："+summary.text);',
        'if(!r36Task)setStableAttr(groupModes,"aria-label","實際部隊狀態："+summary.text);')
    s=one(s,'setStableText(groupModes,groupModeSummary(actualGroup.rows).text+" · "+mixedCue.text);groupModes.setAttribute("title","村民 "+mixedCue.workers+" · 戰鬥 "+mixedCue.combat+"；原生逐個單位判定指令");',
        'if(!r36Task){setStableText(groupModes,groupModeSummary(actualGroup.rows).text+" · "+mixedCue.text);groupModes.setAttribute("title","村民 "+mixedCue.workers+" · 戰鬥 "+mixedCue.combat+"；原生逐個單位判定指令");}')
    s=one(s,'paintMarchReadback(groupModes,marchReadback.observe(s,renderReady()));',
        'const marchStatus=marchReadback.observe(s,renderReady());if(marchStatus||!r36Task||groupModes.dataset.r19March!==undefined)paintMarchReadback(groupModes,marchStatus);paintGroupTask(groupModes,r36Task);')
    return s

def overlay(src):
    return {'runtime/compatibility-group-task-r36.mjs':(Path(__file__).parent/'compatibility-group-task-r36.mjs').read_bytes()}
