from pathlib import Path
import sys,hashlib,json,base64,zlib,runpy
BASE,SRC,REF,PROOF=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();D=lambda b:{'bytes':len(b),'sha256':H(b)}
P=BASE/'package';old=(BASE/'manifest.json').read_bytes();assert H(old)=='8bf4bef094f5edae6df154e721d6c6d39fe5e42a0f016f10c95bc3ba7e933c04'
base=json.loads(old);assert len(base['files'])==847 and set(base['files'])=={f.relative_to(P).as_posix()for f in P.rglob('*')if f.is_file()}
for n,r in base['files'].items():assert D((P/n).read_bytes())==r,n
parts=sorted(SRC.glob('source-delta.*.b64'));assert len(parts)==32
z=base64.b64decode(b''.join(f.read_bytes().strip()for f in parts),validate=True);assert H(z)=='5e35e1853e2dc51a79d25a73122c7f3ad25b305e2d7f3f34605b70ce8a79ba84'
d=json.loads(zlib.decompress(z));m=base64.b64decode(d['manifest_b64'],validate=True);r=base64.b64decode(d['receipt_b64'],validate=True)
assert H(m)=='2bc77687f26f678eef14dbf8657cc977610c0e93b0a8741dd95bcc9c2beaa844' and H(r)=='4e1b0365b47afcb31a2df2da80151afc933d79c3c1acd8ac63cc620d5c2d8b36'
f=json.loads(m);q=json.loads(r);assert f['file_count']==862 and f['payload_bytes']==163504557 and f['private'] and not f['public'] and not f['publish'] and q['actual_full_logical_source_verified'] and q['actual_live_pending'] and not q['public'] and q['actual_exact_847d_manifest_sha256']==H(old)
delta={n:base64.b64decode(b,validate=True)for n,b in d['delta'].items()};assert len(delta)==25 and set(delta)|{'index.pck'}==set(q['actual_final_changed_paths']+q['actual_final_added_paths'])
assert H((SRC/'bind-847d-nine-native.py').read_bytes())=='c382d69a76f1f7318ef537fa6f52fed4646e29ab60bc79acd21e98ed6074ae12'
mod=runpy.run_path(str(SRC/'bind-847d-nine-native.py'))
u,chg=mod['bind'](base,(P/'vc-launch.js').read_bytes(),(P/'vc-static-config.js').read_bytes(),(P/'index.html').read_bytes(),(P/'assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json').read_bytes(),(SRC/'ACTUAL-COMPILED-COUNT-UNION-PROOF.json').read_bytes(),REF.read_bytes(),PROOF.read_bytes())
assert H(mod['J'](u))=='2c6c3a30935cff365ccdbcbd428418ab046a0a6bff27657d6e1bad76c9f8022e' and D(chg['index.pck'])==f['files']['index.pck']
for n in ['index.html','assets/current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json']:assert delta[n]==chg[n]
delta['index.pck']=chg['index.pck'];old_files=json.loads(old)['files']
assert set(f['files'])==set(old_files)|set(delta) and set(n for n,x in f['files'].items()if old_files.get(n)!=x)==set(delta)
for n,b in delta.items():assert D(b)==f['files'][n],n
# Exact immutable base was verified before write; mutate only disposable
# runner package, not source checkout, no full package duplicate.
for n,b in delta.items():x=P/n;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
(BASE/'manifest.json').write_bytes(m);(BASE/'sparse-composition-receipt.json').write_bytes(r)
assert {x.relative_to(P).as_posix()for x in P.rglob('*')if x.is_file()}==set(f['files'])
for n,row in f['files'].items():assert D((P/n).read_bytes())==row,n
print('Exact 862 coherent native source package',H(m),len(f['files']),f['payload_bytes'])
