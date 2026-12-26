#!/usr/bin/env python3
"""Exact close witness materializer; prior canonical asset catalog unchanged."""
import sys,zipfile,hashlib,json
from pathlib import Path
Z,P,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=json.loads(P.read_bytes())
assert p['schema']=='vc-private-actual-native-v25-close-pin/1' and p['private'] and not p['public'] and p['actual_native_close'] is True and p['actual_native_wire_pass'] is True
assert p['actual_bridge_source_sha256']=='9adfa9e62731a7f2c573f4daf33db3ec4cc84d379a6a6515877406d4e0e69be6' and Z.stat().st_size==p['artifact_bytes'] and H(Z.read_bytes())==p['artifact_sha256'] and not O.exists()
with zipfile.ZipFile(Z)as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 def get(n,h=None):
  b=z.read('results/'+n);assert h is None or H(b)==h,(n,H(b),h);return b
 wire=get('independent-actual-v25-wire-close-audit.json',p['actual_wire_close_audit_sha256']);w=json.loads(wire)
 source=get('independent-actual-ash-source-audit.json',p['actual_native_source_audit_sha256']);a=json.loads(source)
 matrix=get('actual-ash-source-matrix.json',p['actual_source_matrix_sha256']);m=json.loads(matrix)
 assert w['actual_native_source_qualified'] and w['actual_persistent_wire_default_off_parity'] and w['actual_retreat_and_partial_negative'] and w['actual_native_camera_size']==12 and w['actual_close_native_authorized'] and w['actual_source_geometry_identical_to_prior_actual'] and w['actual_native_wire_bridge_source_sha256']==p['actual_bridge_source_sha256'] and w['actual_native_source_capture_receipt_sha256']==H(matrix) and not w['public']
 assert a['actual_native_source_qualified'] and a['actual_zero_native_errors'] and a['actual_native_target_seat']==2 and a['actual_source_matrix_sha256']==H(matrix) and m['actual_native_close'] and get('actual.exit')==b'0\n' and json.loads(get('actual-strict-cleanup-log.json'))['strict_no_cleanup_or_script_errors']
 expected={'barracks':(6,'8900bbb3ef6810a0b7a28a5a10b4693b34a7c28d6adaa9f7d4b3f91db7d2e257'),'housing':(2,'549e27bc5c35e9be56c14afe3db958fefd29d42dcd4f79f6d33eb606031db7bd'),'town_center':(2,'bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81'),'market':(10,'649626231289afba278fa57faef70509dfdd6fbe56ca29352e7be3b4965b0fb7')}
 files={'independent-actual-v25-wire-close-audit.json':wire,'actual-ash-source-matrix-seat-2.json':matrix,'independent-actual-ash-source-audit.json':source}
 assert len(m['actual_source_geometry_receipts'])==4
 for r in m['actual_source_geometry_receipts']:
  row=r['actual_native_row'];kind=row['kind'];id,h=expected[kind];assert row['id']==id and r['actual_geometry_sha256']==h and H(get(r['actual_geometry_file']))==h
  pre=f'ash-{kind}-{id}';phase=m['actual_captured'][row['key']]
  for tag,key in [('native-packet.json','actual_packet_sha256'),('native-authority.json','actual_authority_sha256'),('native.png','actual_native_png_sha256')]:files[pre+'-'+tag]=get(pre+'-'+tag,phase[key])
  v=json.loads(files[pre+'-native-packet.json']);assert v['view']['orthographic_size']==12 and v['view']['logical_rect']==[0,0,1168,540] and v['ash_settlement_authority']==json.loads(files[pre+'-native-authority.json'])
 O.mkdir()
 for k,b in files.items():(O/k).write_bytes(b)
 proof={'schema':'vc-actual-native-12m-close-witness-materialized/1','actual_native_source_geometry_unchanged':True,'actual_native_wire_qualified':True,'actual_native_camera_size':12,'files':{k:{'sha256':H(b),'bytes':len(b)}for k,b in files.items()},'public':False}
 print(json.dumps(proof,sort_keys=True))
