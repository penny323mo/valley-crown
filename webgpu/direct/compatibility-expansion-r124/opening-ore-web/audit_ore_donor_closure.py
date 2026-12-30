#!/usr/bin/env python3
"""Independent read-only exact R124 existing exported ore donor closure. No export/run."""
import argparse,pathlib,json,hashlib,sys,re
D=pathlib.Path(__file__).resolve().parent;W=D.parent
S=W/'vc-r124-four-cinematic-ore-forge-private-source'
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
a=argparse.ArgumentParser();a.add_argument('export',type=pathlib.Path);a.add_argument('--export-sha',required=True);a.add_argument('out',type=pathlib.Path);a=a.parse_args()
r=a.export/'export-receipt.json';need(sha(r)==a.export_sha,'exact actual export receipt')
e=json.loads(r.read_text());need(e['schema']=='vc-r124-private-native-only-actual-export/1' and e['actual_export'] and not e['public'] and e['source_receipt_sha256']=='6b22aa782a56e72b4929cdcda458d38170905e66b8bc4244e7ea0fe1d7fbbda1','exact actual R124 export')
p=a.export/'output/frontier-r124-native-playable-private.pck';need(sha(p)==e['pack_sha256'],'exact actual exported pack bytes')
pack=Pack(p);source=json.loads((S/'actual-source-files.json').read_text());imports=json.loads((S/'actual-import-files.json').read_text())
need(sha(S/'project/art/landscape/photo-ore-cluster.glb')==source['art/landscape/photo-ore-cluster.glb']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74','exact original photogrammetry donor source bytes')
rows={}
for k in sorted(source):
 if not k.startswith('art/landscape/photo-ore-cluster') or not k.endswith('.import'):continue
 raw=(S/'project'/k).read_bytes();need(bsha(raw)==source[k] and raw.count(b'[deps]')==1,'exact source import metadata')
 remap=raw.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
 targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',remap)
 need(k in pack.entries and pack.read(k)==remap and targets,'actual exact runtime remap '+k)
 actual={}
 for t in targets:
  name=t.decode();need(name in pack.entries and name in imports and bsha(pack.read(name))==imports[name],'actual exact runtime donor target '+name);actual[name]=imports[name]
 rows[k]={'runtime_remap_sha256':bsha(remap),'actual_imported_targets':actual}
need(len(rows)==4,'exact donor scene plus three original material maps')
prior=W/'vc-r121-four-passive-performance-private-source/actual-native-receipt.json';v=json.loads(prior.read_text())
need(sha(prior)=='dddca7eb01cc810c9ded8daeb74c01600d049d6e61359a13263ae248a5bc58b8' and v['actual_native_exit']==0 and v['actual']['pass'] and v['actual']['actual_unchanged_native_state'] and not v['actual_browser'],'prior actual R121 passive native method proof')
q={'schema':'vc-r124-actual-export-ore-donor-independent-closure/1','actual_export_receipt_sha256':a.export_sha,'actual_pack_sha256':e['pack_sha256'],'actual_original_glb_source_sha256':source['art/landscape/photo-ore-cluster.glb'],'actual_runtime_remaps':rows,'actual_prior_passive_native_receipt_sha256':sha(prior),'actual_browser':False,'actual_raster':False,'public':False}
with a.out.open('x') as f:json.dump(q,f,indent=2,sort_keys=True);f.write('\n')
print(sha(a.out))
