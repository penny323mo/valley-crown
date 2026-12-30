"""Isolated R42 resource shortcut click-time witness overlay. No engine data mutation."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE='65dce5b95df09a3334b371bc461008db1f0994c5656b1c75ca4d3f2e67fcf44a'
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R42 resource event anchor {a[:100]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'from "./compatibility-resource-orders-r41.mjs";','from "./compatibility-resource-orders-r42.mjs";')
 s=once(s,'onOrder(q){let rid=null;run(()=>{const state=client.snapshot;if(!available()','onOrder(q,witness){let rid=null;run(()=>{const state=client.snapshot;if(!available()')
 s=once(s,'eligible_empty_ids:q.eligible_empty_ids,native_world_tap_only:true','eligible_empty_ids:q.eligible_empty_ids,click_event_r42:witness,native_world_tap_only:true')
 return s
def overlay(src):
 old=src/'runtime/compatibility-resource-orders-r41.mjs'
 if hashlib.sha256(old.read_bytes()).hexdigest()!=BASE:raise ValueError('R41 resource order input differs')
 return {'runtime/compatibility-resource-orders-r42.mjs':(HERE/'compatibility-resource-orders-r42.mjs').read_bytes()}
