from pathlib import Path
import hashlib,json,zipfile,sys
Q=Path(__file__).resolve().parent
assert len(sys.argv)==3
f,out=map(Path,sys.argv[1:]);p=json.loads((Q/'actual-prior-art-pins.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert f.stat().st_size==p['prior_r197_actual_outer_bytes'] and H(f.read_bytes())==p['prior_r197_actual_artifact_sha256'];assert not out.exists();out.mkdir()
with zipfile.ZipFile(f) as z:
 assert z.testzip() is None and set(z.namelist())==set(p['prior_r197_actual_members']) and len(z.namelist())==len(set(z.namelist()))
 for n,r in p['prior_r197_actual_members'].items():
  b=z.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256'];dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
j=lambda n:json.loads((out/n).read_bytes())
r=j('actual-ab-visual-proof.json');n=j('native/receipt.json');s=j('native/actual-native-packet.json')
assert r['actual_same_packet_both_webgl2'] and r['source_packet_sha256']==p['actual_source_packet_sha256']==H((out/'native/actual-native-packet.json').read_bytes()) and n['checks']==529 and n['actual_stock_rows']==12 and not n['failures']
assert s['tick']==r['actual_native_tick']==0 and s['sequence']==r['actual_native_sequence']==4 and s['session']==1 and len(s['stock_art_current']['rows'])==12
assert r['actual_old_tree_count']==18 and r['actual_new_tree_count']==30 and r['actual_baseline_draws']==r['actual_candidate_draws']==132
assert not r['public'] and not r['live_gameplay'] and all((out/x).read_text().strip()=='0' for x in ['native/actual.exit','baseline.exit','canopy.exit'])
