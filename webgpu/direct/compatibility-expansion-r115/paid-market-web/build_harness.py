from pathlib import Path
import ast
d=Path(__file__).parent
old=(d.parent/'vc-r113-native-staged-forest-web/capture_once.py').read_text()
t=ast.parse(old);vals={}
for n in t.body:
 if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ['READ','PASSIVE','ART_JS']:vals[n.targets[0].id]=ast.literal_eval(n.value).replace('R113','R115').replace('r113','r115')
# PASSIVE records native current pointer receipts; no injected commands.
prefix='''#!/usr/bin/env python3
"""Private R115, one real ordinary paid market Web session; no synthetic model commands."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
CAPTURE_BACKING=(960,540)
RUN_CAP_SECONDS=720
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\\n')
def identity(q):
 n=q['readback']['native'];return [n['session'],n['presentation_lease']['offer']['model_instance']]
def hud(q):return q['readback']['native']['hud']
def tick(q):return q['readback']['native']['tick']
def current_witness(q):return q['title']['native_paid_market_witness']
def value_js(obj):return json.dumps(obj,separators=(',',':'))
'''
for k,v in vals.items():prefix+=k+'='+repr(v)+'\n'
prefix+="WITNESS_JS=(D/'fresh-witness-functions.js').read_text()\n"
(d/'capture_market_once.py').write_text(prefix)
