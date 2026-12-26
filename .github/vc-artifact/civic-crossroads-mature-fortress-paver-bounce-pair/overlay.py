from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);mode=sys.argv[3];D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((T/'transfer-manifest.json').read_bytes());assert H(T/'transfer-manifest.json')=='98e2f883ecffc681dfde5c16efdefb9fced917ad38a222337d8f572c338f5dc8'
assert manifest['actual_pck_sha256']=='48c1acde3dfd6444925c66e0ce86e99e00169324789af866772645d10bd03026' and mode=='direct'
rows={'runtime/run-actual-combined.cjs': ('run-direct-current.cjs', '75d85ac0fd3f8dd9f06097b6fd64e277fdad764fc2b283a7b51f127d284b65e3', 'df190072c99e98333cc6555cb7933cb609d89273657580a6ab533d1b36994995'), 'runtime/current-terrain-pbr-r193.mjs': ('current-terrain-pbr-r193.mjs', '011a6ff172050ee190c91a84c7111ac13d73467d8401ade3169559a1fb92f158', 'ac418f06a334c9fa3fc917cd53b87e508024b7f0e46c74090368f694bfbe233b'), 'runtime/current-terrain-tufts.mjs': ('baseline-current-terrain-tufts.mjs', 'ad29ea4618e1c494bda00291fcb08fefdfa942876c7b0c5dcfa54081a542ad31', '00fd056868ce1d081e62dfb0ca5b8b6f1f541167cfac19b3418d37af2a0025c7')}
for path,(src,old,new) in rows.items():
 assert H(T/path)==old==manifest['files'][path]['sha256'] and H(D/src)==new
 (T/path).write_bytes((D/src).read_bytes())
for n,r in manifest['files'].items():assert H(T/n)==(rows[n][2] if n in rows else r['sha256'])
candidate={n:H(D/n) for n in ["dynamic-battle-scene.mjs","tevy-pilot.mjs","mature-fortress-court.mjs","mature-fortress-geometry.mjs"]}
for n,expected in [("dynamic-battle-scene.mjs","16e47bcd161eb7e4b1e22ec1d0cd198abdd479f5f27afcc6d40082275935dc06"),("tevy-pilot.mjs",'1c20cd4211680f29ec7ab875a65aa41050401e22c21c543f187c574f8ee2be5a')]:
 assert H(T/"runtime"/n)==expected
pin=json.loads((D/"actual-r269b-private-baseline-pin.json").read_bytes());assert pin["actual_pair_verified"] and pin["actual_software_webgpu_no_public"] and pin["actual_candidate_meadow_sha256"]==H(D/"current-terrain-pbr-r193.mjs")
O.write_bytes((json.dumps({"schema":"vc-actual-mature-fortress-pair-overlay/1","mode":mode,"baseline_overrides":{k:{"old_sha256":v[1],"new_sha256":v[2]} for k,v in rows.items()},"candidate_only":candidate,"exact_unchanged_files":len(manifest["files"])-len(rows),"pck_sha256":manifest["actual_pck_sha256"],"actual_r269b_prior_pair":pin,"public":False},sort_keys=True,indent=2)+"\n").encode())
