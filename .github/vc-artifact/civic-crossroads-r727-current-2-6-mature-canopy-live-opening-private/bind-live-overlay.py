from pathlib import Path
import sys,json,hashlib
old,oldReceipt,new,generated,out=map(Path,sys.argv[1:6]);H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
assert H(oldReceipt.read_bytes())=='89f261421257ee36ba8115bb155a1e29c8b5d0ceee944a4a2dfb3fd0b97e7be7'
r=json.loads(oldReceipt.read_bytes());assert len(r['added'])==15 and r['changed']=={} and not r['public'] and not r['playable']
rec=generated.read_bytes();assert H(rec)=='f736edcc7d05beab446354b9f2df4e79975cb1af6dae08b575e601eef2800710'
n=json.loads(rec);assert n['actual_live_pending'] and n['explicit_opt_in']=='candidateMatureCountCanopy' and not n['public']
oldfiles={k:(old/k).read_bytes()for k in r['added']};assert all(row(b)==r['added'][k]for k,b in oldfiles.items())
changes={k:(new/k).read_bytes() for k in n['changed']};assert all(row(b)==n['changed'][k]for k,b in changes.items())
assert set(changes)&set(oldfiles)=={'runtime/hosted-integrate-count-safe.mjs','runtime/dynamic-battle-scene-count-safe.mjs'}
assert set(changes)-set(oldfiles)=={'runtime/current-woods-pilot-count-mature.mjs'}
f={**oldfiles,**changes};assert len(f)==16
r['schema']='vc-r727-current-native-count-mature-canopy-live-private-sibling-source/1';r['added']={k:row(b)for k,b in f.items()};r['actual_count_woodland_uses_prior_three_tree_geometry_with_current_source_asset_pins']=False;r['actual_mature_count_canopy_opt_in_only']=True;r['actual_mature_count_canopy_live_pending']=True;r['actual_mature_count_canopy_source_receipt_sha256']=H(rec);r['prior_count_overlay_receipt_sha256']=H(oldReceipt.read_bytes())
for k,b in f.items():
 p=out/'delta'/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
p=out/'count-live-overlay-receipt.json';p.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode());print(p.stat().st_size,H(p.read_bytes()))
