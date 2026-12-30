"""R42 exact additive selected worker native readback. No gameplay command."""
from pathlib import Path
HERE=Path(__file__).resolve().parent

def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R42 selected worker duty anchor {a[:90]}: {s.count(a)}')
    return s.replace(a,b,1)

def transform_console(s):
    s=one(s,'import {mountStockLocator} from "./compatibility-stock-locator-r41.mjs";',
          'import {mountStockLocator} from "./compatibility-stock-locator-r42.mjs";\nimport {deriveWorkerDuty,workerDutyDetail,paintWorkerDuty} from "./compatibility-selected-worker-duty-r42.mjs";')
    s=one(s,'writeInspectorDetail(detail,view);\n  // Display counts','const workerDuty=deriveWorkerDuty(s,client.snapshot,r,renderReady()),workerDetail=workerDutyDetail(workerDuty);if(workerDetail)view.detail=workerDetail;writeInspectorDetail(detail,view);paintWorkerDuty(detail,workerDuty);\n  // Display counts')
    return s

def overlay(src):
    locator=(src/'runtime/compatibility-stock-locator-r41.mjs').read_text()
    # Only wording: a native-camera move is not evidence that a direct tap
    # is free of world obstacles, or that a stock was assigned to the worker.
    locator=one(locator,"+' · 點採集'","+' · 資源位置'")
    locator=one(locator,"'已定位 · 點資源採集'","'已定位 · 點戰場確認'")
    return {'runtime/compatibility-selected-worker-duty-r42.mjs':(HERE/'compatibility-selected-worker-duty-r42.mjs').read_bytes(),
            'runtime/compatibility-stock-locator-r42.mjs':locator.encode()}
