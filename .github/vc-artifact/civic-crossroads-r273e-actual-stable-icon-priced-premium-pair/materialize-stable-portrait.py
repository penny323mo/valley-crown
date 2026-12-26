from pathlib import Path
import sys,json,hashlib,zipfile,io
D=Path(__file__).resolve().parent;T,R,Z,P=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());row=lambda b:{'bytes':len(b),'sha256':H(b)}
q=J(D/'actual-stable-portrait-source-proof.json');raw=Z.read_bytes();assert H(raw)==q['actual_archive_sha256']=='40466d7fdedb40f1aeec47797c88be43cbd3e4c88203b223c9a96b8c329d1612' and q['actual_artifact']==17913831381 and q['actual_backend']=='webgpu' and q['actual_offscreen_readback_gpu_pass'] and not q['actual_gameplay_screenshot'] and not q['public']
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert z.testzip() is None and z.read('actual.exit').decode('ascii').strip()=='0';b=z.read('actual/offscreen-readback.png');rr=z.read('actual/receipt.json')
 assert H(rr)==q['actual_receipt_sha256'];r=json.loads(rr);assert r['complete'] and r['actual_source_sha256']==q['actual_qualified_source_glb_sha256'] and not r['gameplay_screenshot'] and not r['public']
assert row(b)=={'bytes':42877,'sha256':q['actual_png_sha256']}
# Actual original bytes no processing; independent alpha proof was verified in prior native studio audit. PNG decoder optional local inspection follows separate source proof.
old=J(D/'actual-prior-priced-premium-pair-proof.json');z=P.read_bytes();assert H(z)=='bb74e0e924d21e927b759e492717ff185ba996e87409f0a4697bc11bef5dd9ae' and len(z)==805507
with zipfile.ZipFile(io.BytesIO(z))as a:
 assert a.testzip() is None
 orig=a.read('actual/actual-premium-same-current-ui.png');r0=a.read('actual/receipt.json')
assert H(r0)==old['actual_receipt_sha256'] and H(orig)=='837fd703acfd1585f16a8c7f007c53d8b6213da3e5dc5c02bcf15114730f4813';(R/'actual-prior-premium-same-current-ui.png').write_bytes(orig)
# Actual stored 7 old portraits and old source manifest preserved; append only new explicit distinct WebGPU source PNG/proof.
A=T/'assets';m=J(A/'verified-assets.json');prior=m['files'].copy();manifest=(A/'portraits/command-portraits.json').read_bytes();assert H(manifest)=='6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff'
for name,v in [('portraits/icons/stable-current-webgpu.png',b),('portraits/actual-stable-portrait-source-proof.json',(D/'actual-stable-portrait-source-proof.json').read_bytes())]:
 f=A/name;assert name not in prior and not f.exists();f.write_bytes(v);m['files'][name]=row(v)
assert all(m['files'][k]==v for k,v in prior.items()) and (A/'portraits/command-portraits.json').read_bytes()==manifest
(A/'verified-assets.json').write_bytes((json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
meta=J(R/'review-materialization.json');f=D/'verified-command-portraits-stable.mjs';dst=R/'runtime'/f.name;assert not dst.exists();v=f.read_bytes();dst.write_bytes(v);meta['runtime_rows'][f.name]=row(v);meta['actual_stable_portrait_source_artifact']=q['actual_artifact'];meta['actual_stable_portrait_source_backend']='webgpu';meta['actual_stable_portrait_source_png']=row(b);meta['actual_prior_premium_replay_png']=row(orig);meta['actual_icon_only_scope']=True;(R/'review-materialization.json').write_bytes((json.dumps(meta,sort_keys=True,indent=2)+'\n').encode())
print('actual stable portrait only exact materialization',H((R/'review-materialization.json').read_bytes()))
