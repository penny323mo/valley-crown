from pathlib import Path
import json,hashlib,sys,zipfile,io
D=Path(__file__).resolve().parent;T,O,Z=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
m=J(T/'transfer-manifest.json');p=J(D/'actual-price-official-pin.json');meta=J(D/'actual-price-artifact-meta.json');a=J(D/'source-delta.json');b=J(D/'actual-integrated-static-materialization.json')
assert H((T/'transfer-manifest.json').read_bytes())=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb' and m['actual_pck_sha256']==p['prior_pack']['sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4'
assert H((D/'actual-price-official-pin.json').read_bytes())=='503de7cb5c5b78629e8962001be951f8d0b62824c817dcb43c2336fc548970e3' and H((D/'actual-priced-browser-proof.json').read_bytes())==a['actual_priced_browser_proof_sha256']=='9e4a0d8510ddd7f991e85b8614819c51e2c8fd0e5e630cf397922cfafa68757f'
assert H((D/'actual-integrated-static-materialization.json').read_bytes())==a['actual_static_manifest_sha256']=='dce074a12166d3571beb35cf37a0785ce347e7864a478cb4daefbd4ce2d3da1f' and b['actual_native_price_pck_sha256']==p['pack']['sha256']==a['actual_native_price_pck_sha256'] and not a['public'] and not b['public']
raw=Z.read_bytes();assert R(raw)==p['actual_reference_outer']=={'bytes':meta['size_in_bytes'],'sha256':meta['digest'][7:]} and meta['id']==p['actual_reference_artifact']==17912915227
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert z.testzip()is None and set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 ref=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(ref)==p['actual_reference_audit_sha256'] and R(inner)==p['actual_inner'];r=json.loads(ref);assert r['pack']==p['pack']
with zipfile.ZipFile(io.BytesIO(inner))as z:
 assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))==60;site={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in site.items()}==r['files']
changes={};extras={}
for k,v in site.items():
 n='site/'+k;old=m['files'][n];assert R((T/n).read_bytes())==old
 if R(v)!=old:assert k=='index.pck' or k.endswith('.html');(T/n).write_bytes(v);changes[n]={'prior':old,'actual_new':R(v)}
assert len(changes)==15 and changes['site/index.pck']['actual_new']==p['pack']
for n,q in a['runtime_rows'].items():
 v=(D/q['source']).read_bytes();assert R(v)==q['candidate'] and q['prior']==m['files'].get(n)
 if q['prior'] is None:assert not (T/n).exists();extras[n]=R(v)
 else:assert R((T/n).read_bytes())==q['prior'];changes[n]={'prior':q['prior'],'actual_new':R(v)}
 (T/n).write_bytes(v)
for n,v in {'runtime-paid/actual-price-reference-audit.json':ref,'runtime-paid/independent-actual-price-official-pin.json':(D/'actual-price-official-pin.json').read_bytes(),'runtime-paid/actual-integrated-static-materialization.json':(D/'actual-integrated-static-materialization.json').read_bytes(),'runtime-paid/actual-priced-browser-proof.json':(D/'actual-priced-browser-proof.json').read_bytes()}.items():
 assert n not in m['files'] and not (T/n).exists();(T/n).write_bytes(v);extras[n]=R(v)
assert all(R((T/k).read_bytes())==(changes[k]['actual_new']if k in changes else v)for k,v in m['files'].items())
O.write_bytes((json.dumps({'schema':'vc-current-balanced-price-expired-intent-exact-private-live-overlay/1','actual_prior_safe_pck':m['actual_pck_sha256'],'actual_new_price_pck':p['pack'],'actual_static_candidate_manifest_sha256':a['actual_static_manifest_sha256'],'changes_only':changes,'added_exact':extras,'all_other_actual_transfer_bytes_exact':True,'public':False},sort_keys=True,indent=2)+'\n').encode())
