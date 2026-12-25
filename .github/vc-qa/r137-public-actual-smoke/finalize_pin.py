"""Run only after actual complete Pages 388 exact live readback. No writes remotely."""
from pathlib import Path
import json,sys,hashlib,zipfile,base64,re,urllib.request
D=Path(__file__).resolve().parent; B=D.parent; H=lambda b:hashlib.sha256(b).hexdigest(); J=lambda p:json.loads(Path(p).read_bytes())
assert len(sys.argv)==9,'proof.zip proof-meta.json run-meta.json jobs-meta.json actual-raw-proof-dir actual-reviewed-private-proof.json expected-Pages-activation new-pin-path'
z,meta,run,jobs,raw,review=map(Path,sys.argv[1:7]);activation=sys.argv[7];out=Path(sys.argv[8]);assert not out.exists()
p=J(D/'expected.json'); m=J(meta);r=J(run);jj=J(jobs)['jobs'];tag=J(raw/'independent-tag-and-raw-proof.json');priv=J(review)
terminal=J(run.parent/'connector-terminal-run.json');assert terminal['id']==r['id'] and terminal['name']==r['name'] and terminal['workflow_id']==r['workflow_id'] and terminal['status']=='completed' and terminal['conclusion']=='success'
assert r['id']==m['workflow_run']['id'] and r['head_sha']==m['workflow_run']['head_sha']==activation and r['head_branch']==m['workflow_run']['head_branch']=='main' and r['event']=='push'
assert r['path'].split('@')[0]=='.github/workflows/reviewed-r137-cumulative-source-pages.yml'
assert m['name']=='r137-cumulative-source-pages-actual-public-proof' and not m['expired'] and m['size_in_bytes']==z.stat().st_size and H(z.read_bytes())==m['digest'].removeprefix('sha256:')
for name in ['stage','deploy','public-readback']:
 v=[x for x in jj if x['name']==name];assert len(v)==1 and v[0]['run_id']==r['id'] and v[0]['status']=='completed' and v[0]['conclusion']=='success',name
public=next(x for x in jj if x['name']=='public-readback')
assert any(s['name']=='Verify all 388 actual deployed public files byte-exact' and s['conclusion']=='success' for s in public['steps'])
assert tag['status']=='ACTUAL_R137_RAW_AND_TAG_PASS' and tag['tag']==p['tag'] and tag['commit']==p['raw_commit'] and tag['tree']==p['raw_tree'] and tag['all_40_anonymous_http_exact'] and tag['leaf_count']==40 and len(tag['prior_30_tags_preserved'])==30
for f,k in [('raw-receipt.json','official_raw_receipt_sha256'),('independent-raw-receipt.json','raw_receipt_sha256')]:
 q=J(raw/f);assert H((raw/f).read_bytes())==tag[k] and q['url']==p['raw_url'] and q['bytes']==p['pack']['bytes'] and q['sha256']==p['pack']['sha256'] and q['status']==200 and q['acao']=='*' and q['redirects']==0
assert priv['schema']=='vc-r137-crossroads-official-actual-web-r4b-matrix-v1' and H(review.read_bytes())=='5cb6a6c010adb88422c712006c45daf5ebbe64de9c2ca28874261b846e1c5e4e' and priv['actual_web_run']==51845591917 and priv['actual_web_activation']=='0413bd24205696e8d7d0da6ec3ad469b04e0b957' and priv['qualifying_harness_payload_sha256']=='c1bdd344b2fdd4835128481af83f0156a7d2dd16590ce0b9c2c95922cb7b46eb' and priv['independent_auditor_sha256']=='83ad5d4365490b6192a571cc1f098d9657157cb3d0b1a42cf6137ba2d96285c2' and priv['source_commit']==p['source_commit'] and priv['source_tree']==p['source_tree'] and priv['raw_pck_sha256']==p['pack']['sha256'] and priv['actual_web_independent_core_pass'] and priv['actual_selected_new_route_cold_pass'] and priv['actual_r137_target_visual_review_pass']
assert priv['ordinary_primary_user_args']==[] and set(priv['actual_web_matrix'])=={'2','4','6'} and priv['official_headless_r137_247_exit0_actual']
old=B/'recovery-r126-public-actual-source/actual-pages-proof.zip';assert H(old.read_bytes())=='adee1136446c7759b1d13ff1c9b8497fc8bf16398e7e5e0a9a68270deecc08b3'
def unpack(path):
 with zipfile.ZipFile(path) as f:
  assert f.testzip() is None and sorted(f.namelist())==['actual-live-receipt.json','receipt.json'];return f.read('receipt.json'),f.read('actual-live-receipt.json')
orb,olb=unpack(old); rb,lb=unpack(z);oldj=json.loads(olb);now=json.loads(lb);receipt=json.loads(rb)
newpath='preview/'+p['source_commit']+'/index.html';shared='shared/'+p['loader_sha256'][:16]+'.js'
assert len(oldj)==387 and len(now)==receipt['actual_count']==388 and set(now)-set(oldj)=={newpath} and receipt['actual_bytes']==sum(v['bytes'] for v in now.values())==990046546
assert receipt['actual_live_receipt_sha256']==H(lb)
for k,v in oldj.items():assert {x:y for x,y in v.items() if x!='attempt'}=={x:y for x,y in now[k].items() if x!='attempt'},k
assert now[newpath]['bytes']==p['launcher_bytes'] and now[newpath]['sha256']==p['launcher_sha256'] and now[shared]['bytes']==p['loader_bytes'] and now[shared]['sha256']==p['loader_sha256']
assert all(v['status']==200 for v in now.values())
ss=J(run.parent/'independent-all388-summary.json');sr=run.parent/'independent-all388-live-receipt.json';sj=J(sr);assert ss['status']=='ACTUAL_ALL388_INDEPENDENT_ANONYMOUS_HTTP_PASS' and ss['actual_count']==388 and ss['actual_bytes']==990046546 and ss['receipt_sha256']==H(sr.read_bytes()) and set(sj)==set(now)
assert all(sj[k]['redirects']==0 and all(sj[k][f]==v[f] for f in ('url','status','bytes','sha256')) for k,v in now.items())
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise RuntimeError('unexpected redirect')
opener=urllib.request.build_opener(NoRedirect())
def exact(url,n,sha,raw=False):
 req=urllib.request.Request(url,headers={'User-Agent':'Valley-Crown-Independent-Readback','Accept-Encoding':'identity',**({'Origin':p['origin']} if raw else {})})
 with opener.open(req,timeout=90) as rr:
  b=rr.read(n+1);assert rr.status==200 and rr.url==url and len(b)==n and H(b)==sha
  if raw:assert rr.headers['Access-Control-Allow-Origin']=='*'
  return b
loaderUrl=p['origin']+'/valley-crown/'+shared
L=exact(p['public_url'],p['launcher_bytes'],p['launcher_sha256']);exact(loaderUrl,p['loader_bytes'],p['loader_sha256'])
M=exact(p['manifest']['url'],p['manifest']['bytes'],p['manifest']['sha256'],True);assert json.loads(M)['source_commit']==p['source_commit'] and json.loads(M)['pack']==p['pack']
text=L.decode();x=re.search(r'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',text);assert x and json.loads(x[1])==dict(bytes=p['pack']['bytes'],commit=p['raw_commit'],format='vc-regional-primary-v1',mode='regional-primary',sha256=p['pack']['sha256'])
assert 'src="/valley-crown/'+shared+'" integrity="sha256-'+base64.b64encode(bytes.fromhex(p['loader_sha256'])).decode()+'" crossorigin="anonymous"' in text
out.write_text(json.dumps(dict(p,loader_url=loaderUrl,actual_publication_verified=True,browser_verified=False,exact_prior387_preserved=True,pages_run=r['id'],pages_activation=activation,pages_artifact=m['id'],pages_artifact_sha256=H(z.read_bytes()),pages_public_readback_job=public['id'],pages_receipt_sha256=H(rb),pages_live_sha256=H(lb),independent_all388_summary_sha256=H((run.parent/'independent-all388-summary.json').read_bytes()),independent_all388_live_sha256=H(sr.read_bytes()),raw_tag_proof_sha256=H((raw/'independent-tag-and-raw-proof.json').read_bytes()),private_matrix_proof_sha256=H(review.read_bytes())),indent=2)+'\n')
print('Actual Pages and exact anonymous launcher/loader/manifest readback ready for browser; browser not verified.',H(out.read_bytes()))
