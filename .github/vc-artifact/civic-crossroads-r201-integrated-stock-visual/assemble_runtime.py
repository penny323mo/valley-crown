from pathlib import Path
import hashlib,json,sys,shutil
assert len(sys.argv)==5
Q,OLD,BASE,OUT=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();J=lambda p:json.loads(p.read_bytes())
p=J(OLD/'actual-r187-base-git-blobs.json')
assert len(p)==70 and set(p)=={str(x.relative_to(BASE)) for x in BASE.rglob('*') if x.is_file()}
for n,v in p.items():assert G((BASE/n).read_bytes())==v,n
for line in (OLD/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ');assert H((OLD/n).read_bytes())==h
m=J(OLD/'runtime-overlay-files.json')
assert not OUT.exists();OUT.mkdir();src=OUT/'base-runtime';src.mkdir()
for n in m['base']:
 b=(BASE/n).read_bytes();dst=src/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
for n,v in m['overlay'].items():
 b=(OLD/n).read_bytes();assert H(b)==v;dst=src/n;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();dst.write_bytes(b)
assert J(src/'actual-official-pin.json')['pckSha256']=='357fe13d04dcc01f3fec5bacffdacadb61b2cb4476686c298e0e988f939acc3e'
names=['dynamic-battle-scene.mjs','bridge-client.mjs','tevy-pilot.mjs','tevy-catalog-loader.mjs','current-terrain-pbr.mjs','live-directed-daylight.mjs','current-woods-pilot.mjs','current-terrain-pbr-r193.mjs','current-fog-veil.mjs','current-terrain-tufts.mjs','keep-envelope-candidate.mjs','opening-composition.mjs','battle-console.mjs','battle-console.css','console-contract.mjs']
pins=J(Q/'actual-prior-art-pins.json');dst=OUT/'combined';dst.mkdir()
for n in names:
 donor=Q/n if (Q/n).is_file() else src/n
 if donor.parent==Q:assert H(donor.read_bytes())==pins['source_files'][n]
 shutil.copyfile(donor,dst/n)
(OUT/'actual-integrated-source-binding.json').write_text(json.dumps({'old_r188_exact_marker':'67f0527324661b18cdc4f0ccd0ec08219ae1b4b3','prior_r187_exact_source':'9129f1e4b8564974316a47bd54687aaa7bab3a47','combined':{n:H((dst/n).read_bytes()) for n in names},'actual_prior_packet_sha256':pins['actual_source_packet_sha256'],'frozen_visual_scope':True,'public':False},sort_keys=True,indent=2)+'\n')
