"""Add R37 actual-native selected actor duty marker and matching HUD legend."""
from pathlib import Path

def one(s,old,new):
    if s.count(old)!=1:raise ValueError(f'R37 duty selection expected exact anchor {old[:90]!r}: {s.count(old)}')
    return s.replace(old,new,1)

def transform_scene(s):
    s=one(s,'import {createActualSelectionBatches} from "./compatibility-actual-selection-r15.mjs";','import {createNativeDutySelectionBatches as createActualSelectionBatches} from "./compatibility-native-selection-duty-r37.mjs";')
    return s

def transform_console(s):
    s=one(s,'import {createGroupTaskReadback,paintGroupTask} from "./compatibility-group-task-r36.mjs";','import {createGroupTaskReadback,paintGroupTask} from "./compatibility-group-task-r36.mjs";\nimport {mountDutyLegend} from "./compatibility-native-selection-duty-r37.mjs";')
    s=one(s,'const selectionPlate=mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg});','const selectionPlate=mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg});const r37DutyLegend=mountDutyLegend({host,inspectorText,squad});')
    s=one(s,'selectionPlate.sync(s,client.snapshot,renderReady());','selectionPlate.sync(s,client.snapshot,renderReady());r37DutyLegend.sync(s,r,renderReady());')
    s=one(s,'selectionPlate.reset();clearMarchAndGroup();','selectionPlate.reset();r37DutyLegend.reset();clearMarchAndGroup();')
    s=one(s,'hide(){r31ContextDeck.cancel();keepAid.hide();','hide(){r31ContextDeck.cancel();r37DutyLegend.reset();keepAid.hide();')
    s=one(s,'selectionPlate.dispose();productionHandoff.dispose();','selectionPlate.dispose();r37DutyLegend.dispose();productionHandoff.dispose();')
    return s

def overlay(src):
    return {'runtime/compatibility-native-selection-duty-r37.mjs':(Path(__file__).parent/'compatibility-native-selection-duty-r37.mjs').read_bytes()}
