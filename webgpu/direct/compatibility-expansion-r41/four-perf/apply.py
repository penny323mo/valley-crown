"""Private R41 additive HUD preview batching; R40 source and action validation remain exact."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE='a1bb2d07100a4e972aac60e4802f4f1c88fa98e2186d351228d8a36e46e3f4f0'
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R41 four-perf anchor {a[:90]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'from "./compatibility-resource-orders-r40.mjs";','from "./compatibility-resource-orders-r41.mjs";')
 s=once(s,'resourceOrders.sync();','const actualR41ResourcePreview=resourceOrders.sync();if(r&&actualR41ResourcePreview)r.actualR41ResourcePreview=actualR41ResourcePreview;')
 return s
def overlay(src):
 old=src/'runtime/compatibility-resource-orders-r40.mjs'
 if hashlib.sha256(old.read_bytes()).hexdigest()!=BASE:raise ValueError('resource order R40 input differs')
 return {'runtime/compatibility-resource-orders-r41.mjs':(HERE/'compatibility-resource-orders-r41.mjs').read_bytes()}
